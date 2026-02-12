"""
G1 Preview Renderer
Renders STL meshes to PNG images for preview before printing.
Uses matplotlib for reliable rendering without GPU.
"""

import numpy as np
import trimesh
import os
from typing import Optional, List, Tuple


def render_mesh(
    mesh: trimesh.Trimesh,
    output_path: str,
    views: List[str] = None,
    resolution: Tuple[int, int] = (1200, 900),
    title: str = None,
) -> str:
    """
    Render a mesh to PNG with multiple views in a grid.
    
    views: list of 'front', 'side', 'top', 'perspective' (default: all 4)
    Returns: output file path
    """
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    
    if views is None:
        views = ['perspective', 'front', 'side', 'top']
    
    n_views = len(views)
    cols = min(n_views, 2)
    rows = (n_views + cols - 1) // cols
    
    fig = plt.figure(figsize=(resolution[0] / 100, resolution[1] / 100), dpi=100)
    if title:
        fig.suptitle(title, fontsize=14, fontweight='bold')
    
    # Subsample faces for performance
    faces = mesh.faces
    verts = mesh.vertices
    if len(faces) > 20000:
        idx = np.random.choice(len(faces), 20000, replace=False)
        faces = faces[idx]
    
    # Compute bounds for consistent scaling
    center = mesh.centroid
    max_extent = mesh.extents.max()
    
    view_params = {
        'front': (0, 0),
        'side': (0, 90),
        'top': (90, 0),
        'perspective': (30, -45),
        'back': (0, 180),
        'bottom': (-90, 0),
    }
    
    for idx, view_name in enumerate(views):
        ax = fig.add_subplot(rows, cols, idx + 1, projection='3d')
        
        # Create polygon collection
        triangles = verts[faces]
        
        # Simple shading based on face normals
        face_normals = np.cross(
            triangles[:, 1] - triangles[:, 0],
            triangles[:, 2] - triangles[:, 0]
        )
        norms = np.linalg.norm(face_normals, axis=1, keepdims=True)
        norms[norms == 0] = 1
        face_normals /= norms
        
        light_dir = np.array([0.5, 0.3, 0.8])
        light_dir /= np.linalg.norm(light_dir)
        intensity = np.abs(face_normals @ light_dir)
        intensity = 0.3 + 0.7 * intensity  # ambient + diffuse
        
        colors = np.zeros((len(faces), 4))
        colors[:, 0] = 0.2 * intensity  # R
        colors[:, 1] = 0.6 * intensity  # G  
        colors[:, 2] = 0.9 * intensity  # B
        colors[:, 3] = 1.0  # Alpha
        
        poly = Poly3DCollection(triangles, facecolors=colors, edgecolors='none', linewidths=0.1)
        ax.add_collection3d(poly)
        
        # Set limits
        half = max_extent / 2 * 1.1
        ax.set_xlim(center[0] - half, center[0] + half)
        ax.set_ylim(center[1] - half, center[1] + half)
        ax.set_zlim(center[2] - half, center[2] + half)
        
        elev, azim = view_params.get(view_name, (30, -45))
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(view_name.capitalize(), fontsize=10)
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_zlabel('Z')
        
        # Clean look
        ax.xaxis.pane.fill = False
        ax.yaxis.pane.fill = False
        ax.zaxis.pane.fill = False
    
    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    plt.savefig(output_path, dpi=100, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    
    return output_path


def render_single_view(
    mesh: trimesh.Trimesh,
    output_path: str,
    view: str = 'perspective',
    resolution: Tuple[int, int] = (800, 600),
) -> str:
    """Render a single view of the mesh."""
    return render_mesh(mesh, output_path, views=[view], resolution=resolution)


def render_sliced_preview(
    mesh: trimesh.Trimesh,
    output_path: str,
    n_layers: int = 10,
    resolution: Tuple[int, int] = (800, 600),
) -> str:
    """Render a cross-section / sliced view showing internal structure."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    
    z_min, z_max = mesh.vertices[:, 2].min(), mesh.vertices[:, 2].max()
    heights = np.linspace(z_min + 0.5, z_max - 0.5, n_layers)
    
    fig, axes = plt.subplots(2, 5, figsize=(resolution[0] / 100, resolution[1] / 100))
    fig.suptitle('Layer Cross-Sections', fontsize=12)
    
    for i, (ax, h) in enumerate(zip(axes.flat, heights)):
        section = mesh.section(plane_origin=[0, 0, h], plane_normal=[0, 0, 1])
        ax.set_title(f'Z={h:.1f}mm', fontsize=8)
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)
        
        if section is not None:
            try:
                path2d = section.to_planar()[0]
                for entity in path2d.entities:
                    pts = path2d.vertices[entity.points]
                    ax.plot(pts[:, 0], pts[:, 1], 'b-', linewidth=0.8)
            except Exception:
                ax.text(0.5, 0.5, 'err', transform=ax.transAxes, ha='center')
    
    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    plt.savefig(output_path, dpi=100, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return output_path
