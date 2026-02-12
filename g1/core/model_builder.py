"""
G1 3D Model Builder Library
Reusable primitives, boolean ops, organic shapes, mesh quality tools.
Uses trimesh for robust geometry.
"""

import numpy as np
import trimesh
from trimesh.creation import cylinder as _cylinder, box as _box
from typing import Optional, Tuple, List
import os


# ── Primitives ──────────────────────────────────────────────────────────────

def sphere(radius: float = 1.0, center: tuple = (0, 0, 0), subdivisions: int = 3) -> trimesh.Trimesh:
    """Create a UV sphere."""
    mesh = trimesh.creation.icosphere(subdivisions=subdivisions, radius=radius)
    mesh.apply_translation(center)
    return mesh


def box(extents: tuple = (1, 1, 1), center: tuple = (0, 0, 0)) -> trimesh.Trimesh:
    """Create a box with given extents (width, depth, height)."""
    mesh = _box(extents=extents)
    mesh.apply_translation(center)
    return mesh


def cylinder(radius: float = 1.0, height: float = 1.0, center: tuple = (0, 0, 0), sections: int = 32) -> trimesh.Trimesh:
    """Create a cylinder centered at given position."""
    mesh = _cylinder(radius=radius, height=height, sections=sections)
    mesh.apply_translation(center)
    return mesh


def cone(radius: float = 1.0, height: float = 2.0, center: tuple = (0, 0, 0), sections: int = 32) -> trimesh.Trimesh:
    """Create a cone (cylinder with top radius 0)."""
    mesh = trimesh.creation.cone(radius=radius, height=height, sections=sections)
    mesh.apply_translation(center)
    return mesh


# ── Boolean Operations (via trimesh native) ────────────────────────────────

def boolean_union(a: trimesh.Trimesh, b: trimesh.Trimesh) -> trimesh.Trimesh:
    """Boolean union of two meshes."""
    try:
        result = a.union(b)
        return result
    except Exception as e:
        print(f"Warning: union failed ({e}), returning original mesh")
        return a


def boolean_difference(a: trimesh.Trimesh, b: trimesh.Trimesh) -> trimesh.Trimesh:
    """Boolean difference (a - b)."""
    try:
        result = a.difference(b)
        return result
    except Exception as e:
        print(f"Warning: difference failed ({e}), returning original mesh")
        return a


def boolean_intersection(a: trimesh.Trimesh, b: trimesh.Trimesh) -> trimesh.Trimesh:
    """Boolean intersection."""
    try:
        result = a.intersection(b)
        return result
    except Exception as e:
        print(f"Warning: intersection failed ({e}), returning original mesh")
        return a


# ── Organic Shape Tools ─────────────────────────────────────────────────────

def revolve(profile_points: np.ndarray, axis: str = 'z', segments: int = 64) -> trimesh.Trimesh:
    """
    Revolve a 2D profile around an axis to create a solid of revolution.
    profile_points: Nx2 array of (radius, height) points.
    """
    n = len(profile_points)
    angles = np.linspace(0, 2 * np.pi, segments, endpoint=False)
    
    vertices = []
    for angle in angles:
        ca, sa = np.cos(angle), np.sin(angle)
        for r, z in profile_points:
            vertices.append([r * ca, r * sa, z])
    
    vertices = np.array(vertices)
    
    # Create faces (quad strip)
    faces = []
    for i in range(segments - 1):
        for j in range(n - 1):
            v0 = i * n + j
            v1 = i * n + (j + 1)
            v2 = (i + 1) * n + (j + 1)
            v3 = (i + 1) * n + j
            faces.append([v0, v1, v2])
            faces.append([v0, v2, v3])
    
    mesh = trimesh.Trimesh(vertices=vertices, faces=np.array(faces))
    return mesh


def loft(profiles: List[np.ndarray], closed: bool = True) -> trimesh.Trimesh:
    """
    Loft between multiple 2D profiles (cross-sections).
    profiles: List of Nx2 arrays
    """
    if len(profiles) < 2:
        raise ValueError("Need at least 2 profiles to loft")
    
    vertices = []
    for profile in profiles:
        vertices.extend(profile)
    vertices = np.array(vertices)
    
    faces = []
    n_profiles = len(profiles)
    n_points = len(profiles[0])
    
    for i in range(n_profiles - 1):
        for j in range(n_points - 1):
            v0 = i * n_points + j
            v1 = i * n_points + (j + 1)
            v2 = (i + 1) * n_points + (j + 1)
            v3 = (i + 1) * n_points + j
            faces.append([v0, v1, v2])
            faces.append([v0, v2, v3])
    
    mesh = trimesh.Trimesh(vertices=vertices, faces=np.array(faces))
    return mesh


def sweep_circle_along_path(path: np.ndarray, radius: float, segments: int = 16) -> trimesh.Trimesh:
    """Sweep a circle along a 3D path to create a tube."""
    vertices = []
    n_path = len(path)
    
    for i, pt in enumerate(path):
        # Create circle at this point
        if i == 0:
            direction = path[1] - path[0]
        elif i == len(path) - 1:
            direction = path[i] - path[i-1]
        else:
            direction = (path[i+1] - path[i-1]) / 2
        
        direction = direction / np.linalg.norm(direction)
        
        # Create perpendicular axes
        if abs(direction[2]) < 0.9:
            perp1 = np.cross(direction, [0, 0, 1])
        else:
            perp1 = np.cross(direction, [1, 0, 0])
        perp1 = perp1 / np.linalg.norm(perp1)
        perp2 = np.cross(direction, perp1)
        
        for j in range(segments):
            angle = 2 * np.pi * j / segments
            offset = radius * np.cos(angle) * perp1 + radius * np.sin(angle) * perp2
            vertices.append(pt + offset)
    
    vertices = np.array(vertices)
    
    faces = []
    for i in range(n_path - 1):
        for j in range(segments):
            v0 = i * segments + j
            v1 = i * segments + (j + 1) % segments
            v2 = (i + 1) * segments + ((j + 1) % segments)
            v3 = (i + 1) * segments + j
            faces.append([v0, v1, v2])
            faces.append([v0, v2, v3])
    
    mesh = trimesh.Trimesh(vertices=vertices, faces=np.array(faces))
    return mesh


def shell_offset(mesh: trimesh.Trimesh, thickness: float) -> trimesh.Trimesh:
    """Create a thin shell by offset (hollows out a mesh)."""
    mesh_out = mesh.copy()
    mesh_out.invert()
    mesh_offset = mesh_out.apply_scale(1.0 - thickness / mesh.extents.max())
    
    try:
        result = mesh.union(mesh_offset)
        return result
    except:
        return mesh


# ── Mesh Quality ────────────────────────────────────────────────────────────

def check_mesh(mesh: trimesh.Trimesh) -> dict:
    """Return mesh quality info."""
    return {
        'vertices': len(mesh.vertices),
        'faces': len(mesh.faces),
        'is_watertight': mesh.is_watertight,
        'volume': mesh.volume,
        'bounds_min': mesh.bounds[0].tolist(),
        'bounds_max': mesh.bounds[1].tolist(),
    }


def repair_mesh(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    """Repair mesh: remove unreferenced vertices, stitch holes."""
    mesh.remove_unreferenced_vertices()
    mesh.fill_holes()
    return mesh


def export_stl(mesh: trimesh.Trimesh, filepath: str, orient_for_printing: bool = True) -> str:
    """Export mesh to STL file. Optionally orient for printing (base down)."""
    if orient_for_printing:
        mesh = mesh.copy()
        # Auto-orient: place largest face down
        # Find face with largest area
        face_areas = trimesh.triangles.area(mesh.triangles)
        largest_idx = np.argmax(face_areas)
        largest_face = mesh.faces[largest_idx]
        face_verts = mesh.vertices[largest_face]
        
        # Calculate face normal
        edge1 = face_verts[1] - face_verts[0]
        edge2 = face_verts[2] - face_verts[0]
        face_normal = np.cross(edge1, edge2)
        face_normal /= np.linalg.norm(face_normal)
        
        # Rotate so normal points up (Z+)
        target = np.array([0, 0, 1])
        if np.linalg.norm(face_normal - target) > 0.01:
            axis = np.cross(face_normal, target)
            if np.linalg.norm(axis) > 0.01:
                axis /= np.linalg.norm(axis)
                angle = np.arccos(np.clip(np.dot(face_normal, target), -1, 1))
                mesh.apply_obb()
    
    mesh.export(filepath)
    return filepath


# ── Composite Shapes ────────────────────────────────────────────────────────

def hollow_cylinder(od: float, id: float, height: float) -> trimesh.Trimesh:
    """Create a hollow cylinder via boolean difference.
    
    Args:
        od: Outer diameter (mm)
        id: Inner diameter (mm)
        height: Height (mm)
    
    Returns:
        Hollow cylinder mesh (watertight)
    """
    outer = cylinder(radius=od/2, height=height)
    inner = cylinder(radius=id/2, height=height)
    result = boolean_difference(outer, inner)
    result = repair_mesh(result)
    return result


def ring(od: float, id: float, thickness: float) -> trimesh.Trimesh:
    """Create a flat ring (torus-like shape).
    
    Args:
        od: Outer diameter
        id: Inner diameter
        thickness: Ring thickness (height)
    
    Returns:
        Ring mesh
    """
    return hollow_cylinder(od=od, id=id, height=thickness)
