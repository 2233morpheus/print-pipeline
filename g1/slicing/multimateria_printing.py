"""
Multi-Material Printing Support
For printers with MMU (Prusa) or tool changers
"""

import numpy as np
import trimesh
from typing import List, Tuple

class MultiMaterialDesign:
    """Design parts with multiple materials"""
    
    def __init__(self):
        self.parts = {}  # {material: [meshes]}
    
    def add_part(self, material: str, mesh: trimesh.Trimesh, layer_range: Tuple[int, int] = None):
        """Add a part in specific material"""
        if material not in self.parts:
            self.parts[material] = []
        
        self.parts[material].append({
            'mesh': mesh,
            'layers': layer_range
        })
    
    def design_with_supports(self, part_mesh: trimesh.Trimesh, 
                           support_material: str = 'HIPS',
                           part_material: str = 'PLA') -> Dict:
        """Part in one material, supports in another (easier removal)"""
        return {
            'part': {'mesh': part_mesh, 'material': part_material},
            'supports': {'material': support_material, 'breakaway': True}
        }
    
    def color_block_design(self, base_height_mm: float = 10) -> Dict:
        """Multi-color by layer height
        
        Example: Red base 10mm, then blue top
        """
        return {
            'strategy': 'color_block',
            'transition_height_mm': base_height_mm,
            'description': 'Change filament at Z height for color transition'
        }
    
    def gradient_fill(self, num_colors: int = 5) -> Dict:
        """Gradient color scheme across height"""
        return {
            'strategy': 'gradient',
            'num_colors': num_colors,
            'filament_changes': num_colors - 1
        }
    
    def mixed_material_strength(self, critical_zones: List[trimesh.Trimesh], 
                               strong_material: str = 'Nylon') -> Dict:
        """Strong material in stress zones, cheap material elsewhere"""
        return {
            'strategy': 'hybrid_strength',
            'critical_zones': len(critical_zones),
            'strong_material': strong_material,
            'cheap_material': 'PLA',
            'benefit': 'Cost optimization + strength where needed'
        }

class MMUToolChanger:
    """G-code generation for tool changers (Prusa MMU, etc)"""
    
    @staticmethod
    def generate_color_change_gcode(layer_number: int, new_filament_index: int) -> List[str]:
        """Generate M600 filament change command
        
        M600 tells printer to:
        1. Retract and lift
        2. Park at change position
        3. Wait for user to insert new filament
        4. Resume print
        """
        return [
            f"; Filament change at layer {layer_number}",
            f"M600 E0 X{110} Y{110} Z{100}",  # Park position
            f"; Insert filament #{new_filament_index + 1}"
        ]
    
    @staticmethod
    def generate_mmu_sequence(color_sequence: List[int]) -> List[str]:
        """Generate sequence for MMU (auto tool change)"""
        gcode = []
        
        for layer, filament_idx in enumerate(color_sequence):
            gcode.append(f"; Layer {layer}: Filament #{filament_idx}")
            gcode.append(f"T{filament_idx}  ; Select tool")
            gcode.append(f"G1 E10 F300  ; Prime")
        
        return gcode

if __name__ == "__main__":
    print("✅ Multi-material printing module ready")
    print("  - Multi-part assembly")
    print("  - Support material optimization (HIPS vs PLA)")
    print("  - Color block design")
    print("  - Gradient fill")
    print("  - Hybrid strength (strong zones + cheap fill)")
    print("  - M600 filament change")
    print("  - MMU tool sequencing")
