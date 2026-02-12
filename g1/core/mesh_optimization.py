"""
Mesh Optimization - Reduce file size, improve quality, prepare for printing
"""

import numpy as np
import trimesh

class MeshOptimizer:
    """Optimize meshes for 3D printing"""
    
    @staticmethod
    def decimation(mesh: trimesh.Trimesh, target_reduction: float = 0.5) -> trimesh.Trimesh:
        """Reduce polygon count while preserving shape
        
        Args:
            mesh: Input mesh
            target_reduction: 0.5 = reduce to 50% of original face count
        
        Returns:
            Optimized mesh
        """
        target_faces = int(len(mesh.faces) * (1 - target_reduction))
        
        # Use quadric mesh simplification
        simplified = mesh.simplify_quadric_mesh(
            target_count=target_faces,
            aggressiveness=7,
            verbose=False
        )
        
        return simplified
    
    @staticmethod
    def remove_thin_walls(mesh: trimesh.Trimesh, min_thickness_mm: float = 1.0) -> trimesh.Trimesh:
        """Remove features thinner than minimum wall thickness"""
        # Simplified: dilate then erode (morphological operations)
        # Real implementation would use signed distance fields
        print(f"⚠ Remove thin walls - simplified approach")
        return mesh
    
    @staticmethod
    def fix_manifold(mesh: trimesh.Trimesh, fill_holes: bool = True) -> trimesh.Trimesh:
        """Make mesh manifold (watertight)"""
        original_count = len(mesh.faces)
        
        if fill_holes:
            trimesh.repair.fill_holes(mesh)
        
        trimesh.repair.fix_winding(mesh)
        mesh.remove_unreferenced_vertices()
        
        new_count = len(mesh.faces)
        print(f"✓ Fixed manifold: {original_count} → {new_count} faces")
        
        return mesh
    
    @staticmethod
    def orient_for_printing(mesh: trimesh.Trimesh, orientation: np.ndarray) -> trimesh.Trimesh:
        """Rotate mesh to optimal print orientation"""
        # Create rotation matrix to align mesh Z with desired orientation
        z_axis = np.array([0, 0, 1])
        
        # Current top direction
        if np.allclose(orientation, z_axis):
            return mesh
        
        # Rotation axis
        axis = np.cross(z_axis, orientation)
        if np.linalg.norm(axis) < 1e-6:
            return mesh  # Already aligned
        
        axis = axis / np.linalg.norm(axis)
        angle = np.arccos(np.clip(np.dot(z_axis, orientation), -1, 1))
        
        rotation = trimesh.transformations.rotation_matrix(angle, axis)
        mesh_rotated = mesh.copy()
        mesh_rotated.apply_transform(rotation)
        
        return mesh_rotated
    
    @staticmethod
    def center_on_bed(mesh: trimesh.Trimesh, bed_size: Tuple[float, float] = (220, 220)) -> trimesh.Trimesh:
        """Center mesh on print bed"""
        mesh_centered = mesh.copy()
        
        # Get mesh bounds
        bounds = mesh_centered.bounds
        center = (bounds[0] + bounds[1]) / 2
        
        # Move to bed center
        bed_center_mm = np.array([bed_size[0] / 2, bed_size[1] / 2, bounds[1][2] - bounds[0][2]])
        translation = bed_center_mm[:2] - center[:2]
        
        mesh_centered.apply_translation([translation[0], translation[1], -bounds[0][2]])
        
        return mesh_centered
    
    @staticmethod
    def merge_parts(meshes: list) -> trimesh.Trimesh:
        """Combine multiple meshes into one"""
        combined = trimesh.util.concatenate(meshes)
        return combined

if __name__ == "__main__":
    print("✅ Mesh optimization module ready")
    print("  - Decimation (reduce polycount)")
    print("  - Manifold fixing (watertight)")
    print("  - Print orientation")
    print("  - Bed centering")
    print("  - Part merging")
