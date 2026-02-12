"""
Enhanced G-code Generator
Adds: variable layer height, support detection, better infill
"""

import trimesh
import numpy as np
from lib.slicer import PrintProfile

class EnhancedSlicer:
    """Better G-code generation with advanced features"""
    
    @staticmethod
    def detect_overhangs(mesh: trimesh.Trimesh, angle_threshold: float = 45) -> list:
        """Detect faces that need support (overhang > threshold)"""
        # Normals pointing up
        normals = mesh.face_normals
        vertical = np.array([0, 0, 1])
        
        # Dot product with vertical
        angles = np.arccos(np.dot(normals, vertical) / (np.linalg.norm(normals, axis=1) + 1e-6))
        angles_deg = np.degrees(angles)
        
        # Overhangs: angle > threshold
        overhang_faces = angles_deg > angle_threshold
        return np.where(overhang_faces)[0].tolist()
    
    @staticmethod
    def variable_layer_height(mesh: trimesh.Trimesh) -> list:
        """Generate variable layer heights - finer near details"""
        bounds = mesh.bounds
        z_min, z_max = bounds[0][2], bounds[1][2]
        height = z_max - z_min
        
        # Strategy: 0.1mm near bottom/top (details), 0.3mm in middle (speed)
        layers = []
        z = z_min + 0.28  # First layer
        
        zones = {
            "bottom_detail": (z_min, z_min + height * 0.2, 0.1),
            "middle_speed": (z_min + height * 0.2, z_max - height * 0.2, 0.3),
            "top_detail": (z_max - height * 0.2, z_max, 0.1),
        }
        
        layers_list = []
        for zone, (z1, z2, lh) in zones.items():
            z = z1 + lh
            while z < z2:
                layers_list.append({"z": z, "layer_height": lh, "zone": zone})
                z += lh
        
        return sorted(layers_list, key=lambda x: x["z"])
    
    @staticmethod
    def gyroid_infill_pattern(layer_z: float, spacing: float = 2) -> list:
        """Generate gyroid-like infill pattern (approximated)"""
        # Simplified: use sine wave pattern for visual gyroid effect
        pattern = []
        for x in np.arange(0, 220, spacing):
            y = 110 + 30 * np.sin(x / 20 + layer_z / 5)
            pattern.append((x, y))
        return pattern

if __name__ == "__main__":
    print("✅ Enhanced G-code features ready!")
