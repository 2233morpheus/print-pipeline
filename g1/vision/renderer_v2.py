"""
G1 Software Renderer v2 — Pure Python Rasterizer
=================================================
Replaces matplotlib 3D with a proper triangle rasterizer.
Features:
  - Scanline triangle rasterization with Z-buffer
  - Phong shading (ambient + diffuse + specular)
  - Shadow mapping (single directional light)
  - Multi-view rendering (perspective, front, side, top)
  - Pure Python + NumPy (no GPU)

Author: G1 Maker Agent
"""

import numpy as np
from PIL import Image
import trimesh
import os
from typing import List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class Light:
    direction: np.ndarray  # normalized direction TO light
    color: np.ndarray = None  # RGB 0-1
    intensity: float = 1.0

    def __post_init__(self):
        self.direction = self.direction / np.linalg.norm(self.direction)
        if self.color is None:
            self.color = np.array([1.0, 1.0, 1.0])


@dataclass
class Material:
    ambient: np.ndarray = None   # RGB
    diffuse: np.ndarray = None   # RGB
    specular: np.ndarray = None  # RGB
    shininess: float = 32.0

    def __post_init__(self):
        if self.ambient is None:
            self.ambient = np.array([0.05, 0.12, 0.22])
        if self.diffuse is None:
            self.diffuse = np.array([0.18, 0.55, 0.85])
        if self.specular is None:
            self.specular = np.array([0.8, 0.8, 0.8])


@dataclass
class Camera:
    position: np.ndarray
    target: np.ndarray
    up: np.ndarray = None
    fov: float = 45.0  # degrees
    ortho: bool = False

    def __post_init__(self):
        if self.up is None:
            self.up = np.array([0.0, 0.0, 1.0])


def _look_at(eye, target, up):
    """Build 4x4 view matrix (world -> camera)."""
    f = target - eye
    f = f / np.linalg.norm(f)
    r = np.cross(f, up)
    rn = np.linalg.norm(r)
    if rn < 1e-8:
        up2 = np.array([1.0, 0.0, 0.0])
        r = np.cross(f, up2)
        rn = np.linalg.norm(r)
    r = r / rn
    u = np.cross(r, f)

    M = np.eye(4)
    M[0, :3] = r
    M[1, :3] = u
    M[2, :3] = -f
    M[0, 3] = -np.dot(r, eye)
    M[1, 3] = -np.dot(u, eye)
    M[2, 3] = np.dot(f, eye)
    return M


def _perspective(fov_deg, aspect, near, far):
    """4x4 perspective projection matrix."""
    f = 1.0 / np.tan(np.radians(fov_deg) / 2)
    M = np.zeros((4, 4))
    M[0, 0] = f / aspect
    M[1, 1] = f
    M[2, 2] = (far + near) / (near - far)
    M[2, 3] = (2 * far * near) / (near - far)
    M[3, 2] = -1
    return M


def _ortho(left, right, bottom, top, near, far):
    """4x4 orthographic projection matrix."""
    M = np.eye(4)
    M[0, 0] = 2 / (right - left)
    M[1, 1] = 2 / (top - bottom)
    M[2, 2] = -2 / (far - near)
    M[0, 3] = -(right + left) / (right - left)
    M[1, 3] = -(top + bottom) / (top - bottom)
    M[2, 3] = -(far + near) / (far - near)
    return M


def _transform_verts(verts, mvp, w, h):
    """Apply MVP and viewport transform. Returns (screen_xy Nx2, depths Nx1)."""
    n = len(verts)
    v4 = np.hstack([verts, np.ones((n, 1))])  # Nx4
    clip = (mvp @ v4.T).T  # Nx4

    # Perspective divide
    w_clip = clip[:, 3:4]
    w_clip[w_clip == 0] = 1e-8
    ndc = clip[:, :3] / w_clip  # Nx3

    # Viewport
    sx = (ndc[:, 0] * 0.5 + 0.5) * w
    sy = (1.0 - (ndc[:, 1] * 0.5 + 0.5)) * h  # flip Y
    depth = ndc[:, 2]

    return np.column_stack([sx, sy]), depth


def _edge_function(a, b, c):
    """2D edge function (cross product)."""
    return (c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])


def rasterize(
    mesh: trimesh.Trimesh,
    camera: Camera,
    width: int = 800,
    height: int = 600,
    lights: List[Light] = None,
    material: Material = None,
    bg_color: np.ndarray = None,
    shadow: bool = False,
) -> np.ndarray:
    """
    Rasterize mesh to an RGB uint8 image (H, W, 3).
    Uses scanline rasterization with Z-buffer and Phong shading.
    """
    if lights is None:
        lights = [
            Light(direction=np.array([0.5, 0.3, 0.8])),
            Light(direction=np.array([-0.3, -0.5, 0.4]), intensity=0.3),
        ]
    if material is None:
        material = Material()
    if bg_color is None:
        bg_color = np.array([240, 245, 250], dtype=np.uint8)

    verts = mesh.vertices.copy()
    faces = mesh.faces
    face_normals = mesh.face_normals.copy()

    # Subsample for performance
    max_faces = 50000
    if len(faces) > max_faces:
        idx = np.random.choice(len(faces), max_faces, replace=False)
        faces = faces[idx]
        face_normals = face_normals[idx]

    # Build MVP
    center = mesh.centroid
    extent = mesh.extents.max()
    dist = extent * 2.5

    view = _look_at(camera.position, camera.target, camera.up)

    if camera.ortho:
        half = extent * 0.7
        aspect = width / height
        proj = _ortho(-half * aspect, half * aspect, -half, half, 0.01, dist * 4)
    else:
        proj = _perspective(camera.fov, width / height, 0.01, dist * 4)

    mvp = proj @ view

    # Transform vertices
    screen, depths = _transform_verts(verts, mvp, width, height)

    # Init buffers
    color_buf = np.full((height, width, 3), bg_color, dtype=np.float64)
    z_buf = np.full((height, width), 1e30, dtype=np.float64)

    # View direction for specular
    view_dir = camera.position - camera.target
    view_dir = view_dir / np.linalg.norm(view_dir)

    # Shadow map (simple: compute light-space depth for shadow test)
    shadow_map = None
    shadow_mvp = None
    sm_size = 256
    if shadow and len(lights) > 0:
        light_pos = center + lights[0].direction * dist * 2
        light_view = _look_at(light_pos, center, np.array([0, 0, 1]))
        half_s = extent * 1.2
        light_proj = _ortho(-half_s, half_s, -half_s, half_s, 0.01, dist * 6)
        shadow_mvp = light_proj @ light_view
        shadow_map = np.full((sm_size, sm_size), 1e30)

        # Render depth from light's perspective
        sm_screen, sm_depths = _transform_verts(verts, shadow_mvp, sm_size, sm_size)
        for fi in range(len(faces)):
            f = faces[fi]
            v0s, v1s, v2s = sm_screen[f[0]], sm_screen[f[1]], sm_screen[f[2]]
            d0, d1, d2 = sm_depths[f[0]], sm_depths[f[1]], sm_depths[f[2]]

            min_x = max(int(min(v0s[0], v1s[0], v2s[0])), 0)
            max_x = min(int(max(v0s[0], v1s[0], v2s[0])) + 1, sm_size)
            min_y = max(int(min(v0s[1], v1s[1], v2s[1])), 0)
            max_y = min(int(max(v0s[1], v1s[1], v2s[1])) + 1, sm_size)

            area = _edge_function(v0s, v1s, v2s)
            if abs(area) < 0.5:
                continue

            for py in range(min_y, max_y):
                for px in range(min_x, max_x):
                    p = np.array([px + 0.5, py + 0.5])
                    w0 = _edge_function(v1s, v2s, p)
                    w1 = _edge_function(v2s, v0s, p)
                    w2 = _edge_function(v0s, v1s, p)
                    if (w0 >= 0 and w1 >= 0 and w2 >= 0) or (w0 <= 0 and w1 <= 0 and w2 <= 0):
                        w0 /= area; w1 /= area; w2 /= area
                        z = w0 * d0 + w1 * d1 + w2 * d2
                        if z < shadow_map[py, px]:
                            shadow_map[py, px] = z

    # Rasterize triangles
    for fi in range(len(faces)):
        f = faces[fi]
        v0, v1, v2 = screen[f[0]], screen[f[1]], screen[f[2]]
        d0, d1, d2 = depths[f[0]], depths[f[1]], depths[f[2]]
        normal = face_normals[fi]

        # Bounding box
        min_x = max(int(min(v0[0], v1[0], v2[0])), 0)
        max_x = min(int(max(v0[0], v1[0], v2[0])) + 1, width)
        min_y = max(int(min(v0[1], v1[1], v2[1])), 0)
        max_y = min(int(max(v0[1], v1[1], v2[1])) + 1, height)

        area = _edge_function(v0, v1, v2)
        if abs(area) < 0.5:
            continue

        # Phong shading (flat per face)
        color = material.ambient.copy()
        for light in lights:
            # Diffuse
            ndotl = max(np.dot(normal, light.direction), 0.0)
            color += material.diffuse * ndotl * light.intensity * light.color

            # Specular (Blinn-Phong)
            half_vec = light.direction + view_dir
            half_vec = half_vec / (np.linalg.norm(half_vec) + 1e-8)
            ndoth = max(np.dot(normal, half_vec), 0.0)
            spec = ndoth ** material.shininess
            color += material.specular * spec * light.intensity * light.color

        color = np.clip(color, 0, 1)

        # Shadow factor
        shadow_factor = 1.0

        # Scanline fill
        for py in range(min_y, max_y):
            for px in range(min_x, max_x):
                p = np.array([px + 0.5, py + 0.5])
                w0 = _edge_function(v1, v2, p)
                w1 = _edge_function(v2, v0, p)
                w2 = _edge_function(v0, v1, p)

                if (w0 >= 0 and w1 >= 0 and w2 >= 0) or (w0 <= 0 and w1 <= 0 and w2 <= 0):
                    w0 /= area; w1 /= area; w2 /= area
                    z = w0 * d0 + w1 * d1 + w2 * d2

                    if z < z_buf[py, px]:
                        z_buf[py, px] = z

                        # Shadow test
                        if shadow_map is not None and shadow_mvp is not None:
                            world_pt = w0 * verts[f[0]] + w1 * verts[f[1]] + w2 * verts[f[2]]
                            pt4 = np.append(world_pt, 1.0)
                            lclip = shadow_mvp @ pt4
                            if lclip[3] != 0:
                                lndc = lclip[:3] / lclip[3]
                                lsx = int((lndc[0] * 0.5 + 0.5) * sm_size)
                                lsy = int((1 - (lndc[1] * 0.5 + 0.5)) * sm_size)
                                if 0 <= lsx < sm_size and 0 <= lsy < sm_size:
                                    if lndc[2] > shadow_map[lsy, lsx] + 0.005:
                                        shadow_factor = 0.4

                        final = color * shadow_factor
                        color_buf[py, px] = final * 255

    return np.clip(color_buf, 0, 255).astype(np.uint8)


def _camera_for_view(center, extent, view_name):
    """Create camera for a named view."""
    dist = extent * 2.5
    cams = {
        'perspective': Camera(center + np.array([dist * 0.7, -dist * 0.7, dist * 0.5]), center),
        'front': Camera(center + np.array([0, -dist, 0]), center, ortho=True),
        'side': Camera(center + np.array([dist, 0, 0]), center, ortho=True),
        'top': Camera(center + np.array([0, 0, dist]), center, up=np.array([0, 1, 0]), ortho=True),
        'back': Camera(center + np.array([0, dist, 0]), center, ortho=True),
    }
    return cams.get(view_name, cams['perspective'])


def render_mesh(
    mesh: trimesh.Trimesh,
    output_path: str,
    views: List[str] = None,
    resolution: Tuple[int, int] = (1200, 900),
    title: str = None,
    shadow: bool = False,
) -> str:
    """
    Render mesh to PNG with multiple views tiled.
    Drop-in replacement for renderer.py's render_mesh.
    """
    if views is None:
        views = ['perspective', 'front', 'side', 'top']

    center = mesh.centroid
    extent = mesh.extents.max()

    n = len(views)
    cols = min(n, 2)
    rows = (n + cols - 1) // cols
    tile_w = resolution[0] // cols
    tile_h = resolution[1] // rows

    canvas = np.full((resolution[1], resolution[0], 3), 240, dtype=np.uint8)

    for i, vname in enumerate(views):
        cam = _camera_for_view(center, extent, vname)
        img = rasterize(mesh, cam, tile_w, tile_h, shadow=shadow)

        r, c = divmod(i, cols)
        y0 = r * tile_h
        x0 = c * tile_w
        canvas[y0:y0 + tile_h, x0:x0 + tile_w] = img

    # Add title and view labels using PIL
    pil_img = Image.fromarray(canvas)
    try:
        from PIL import ImageDraw, ImageFont
        draw = ImageDraw.Draw(pil_img)
        if title:
            draw.text((10, 5), title, fill=(30, 30, 30))
        for i, vname in enumerate(views):
            r, c = divmod(i, cols)
            draw.text((c * tile_w + 5, r * tile_h + 5), vname.upper(), fill=(80, 80, 80))
    except Exception:
        pass

    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    pil_img.save(output_path)
    return output_path


def render_single_view(
    mesh: trimesh.Trimesh,
    output_path: str,
    view: str = 'perspective',
    resolution: Tuple[int, int] = (800, 600),
    shadow: bool = False,
) -> str:
    """Render single view."""
    return render_mesh(mesh, output_path, views=[view], resolution=resolution, shadow=shadow)


if __name__ == "__main__":
    # Quick test with a sphere
    m = trimesh.creation.icosphere(subdivisions=3, radius=20)
    render_mesh(m, "/tmp/renderer_v2_test.png", title="Renderer V2 Test", shadow=False)
    print("✅ Renderer V2 test image saved to /tmp/renderer_v2_test.png")
