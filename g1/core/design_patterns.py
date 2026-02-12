"""
Advanced Design Patterns for 3D Printing
Reusable parametric components: snap-fits, press-fits, threads, living hinges, etc.
"""

import trimesh
import numpy as np
import math

class SnapFit:
    """Parametric snap-fit component for PLA"""
    
    @staticmethod
    def cantilever_snap(beam_width: float, beam_thickness: float, 
                       beam_length: float, undercut_depth: float = 0.8,
                       engagement_chamfer: float = 0.5) -> dict:
        """Design a cantilever snap fit
        
        Args:
            beam_width: Width of snap beam (mm)
            beam_thickness: Thickness of snap beam (mm)
            beam_length: Length of cantilever (mm)
            undercut_depth: Depth of engaging undercut (mm)
            engagement_chamfer: Chamfer angle at engaging edge (mm)
        
        Returns:
            Design parameters + recommendations
        """
        # Calculate deflection needed
        # PLA Young's modulus ≈ 2700 MPa
        young = 2700
        moment_inertia = (beam_width * beam_thickness**3) / 12
        
        # For 1mm deflection at free end
        target_deflection = 1.0
        required_force = (3 * young * moment_inertia * target_deflection) / (beam_length**3)
        
        return {
            "design": {
                "beam_width_mm": beam_width,
                "beam_thickness_mm": beam_thickness,
                "beam_length_mm": beam_length,
                "undercut_depth_mm": undercut_depth,
                "engagement_chamfer_mm": engagement_chamfer,
            },
            "performance": {
                "deflection_at_1n_force": f"~0.{int(1000/required_force)}mm" if required_force > 0 else "very soft",
                "engagement_force_approx_n": f"{required_force:.1f}N",
                "snap_type": "Cantilever flex snap (easiest for FDM)"
            },
            "print_recommendations": {
                "infill_percent": 100,  # Snap areas need full infill
                "orientation": "Parallel to build platform (snap parallel to bed)",
                "support": "Yes, under snap arm",
                "wall_thickness_mm": 2.0
            },
            "assembly": {
                "method": "Snap into place with slight flex",
                "force_required_n": f"{required_force:.1f}",
                "disassembly": "Can be snapped off (reusable a few times)",
                "durability_cycles": "100-500 cycles typical for PLA"
            }
        }
    
    @staticmethod
    def torsion_snap(diameter: float, engagement_depth: float = 1.0) -> dict:
        """Twist-to-engage snap (for rotational assembly)"""
        return {
            "design": {
                "diameter_mm": diameter,
                "engagement_depth_mm": engagement_depth,
                "twist_angle_deg": 15,  # Typical engagement angle
            },
            "print_recommendations": {
                "infill_percent": 100,
                "orientation": "Vertical (snap axis along Z)",
                "wall_thickness_mm": 2.0
            },
            "assembly": {
                "method": "Insert part, twist 15° to lock",
                "release_method": "Twist back 15° to disengage",
                "durability_cycles": "200+ cycles"
            }
        }

class PressAndSnapFit:
    """Combined press-fit + snap for redundant holding"""
    
    @staticmethod
    def design(hole_diameter: float, shaft_diameter: float, 
              insertion_depth: float) -> dict:
        """Press-fit with snap retention"""
        interference = shaft_diameter - hole_diameter  # mm
        
        return {
            "hole_diameter_mm": hole_diameter,
            "shaft_diameter_mm": shaft_diameter,
            "interference_mm": interference,
            "insertion_depth_mm": insertion_depth,
            "snap_groove_depth_mm": 0.5,
            "recommendations": {
                "material_combination": "PLA shaft + PETG or ABS hole (slightly softer)",
                "insertion_method": "Press with 100-500N force",
                "retention_method": "Press fit + snap groove",
                "disassembly": "Difficult (designed to be permanent)",
                "notes": "Snap groove prevents accidental pop-out"
            }
        }

class LivingHinge:
    """Parametric living hinge (flexible joint)"""
    
    @staticmethod
    def hinge(thickness_mm: float, width_mm: float, 
             hinge_length_mm: float, flex_angle_deg: float = 90) -> dict:
        """Design a living hinge
        
        Args:
            thickness_mm: Minimum thickness at hinge (critical parameter!)
            width_mm: Width of hinge joint
            hinge_length_mm: Length along hinge axis
            flex_angle_deg: Maximum intended flex angle
        
        Returns:
            Design + warnings
        """
        # PLA brittleness - minimum thickness ~0.8mm for reliable flexing
        if thickness_mm < 0.8:
            warning = "⚠️  RISK: PLA too thin, likely to snap"
        elif thickness_mm < 1.0:
            warning = "⚠️  WARNING: Use TPU or PETG for better flexing"
        elif thickness_mm < 1.5:
            warning = "✓ Marginal, should work but limited cycles"
        else:
            warning = "✓ Safe for moderate repeated flexing"
        
        # Rough estimate: PLA can flex ~5-10° per mm thickness
        max_cycles = {
            0.8: 10,
            1.0: 50,
            1.5: 200,
            2.0: 500,
        }
        cycles = max_cycles.get(thickness_mm, 50)
        
        return {
            "design": {
                "hinge_thickness_mm": thickness_mm,
                "hinge_width_mm": width_mm,
                "hinge_length_mm": hinge_length_mm,
                "max_flex_angle": flex_angle_deg,
            },
            "material_assessment": warning,
            "durability": {
                "estimated_flex_cycles": cycles,
                "notes": "Cycles before crack initiation"
            },
            "print_orientation": "Hinge axis perpendicular to build layers (Y or X, not Z)",
            "post_processing": "Dry-flex 10 times before use to pre-crack polymer and stabilize",
            "design_pattern": "Gradual thickness transition, not sharp corners"
        }

class ThreadedInsert:
    """Heat-set insert parametric design"""
    
    @staticmethod
    def design(screw_size: str = "M3") -> dict:
        """Design for heat-set threaded insert
        
        Args:
            screw_size: "M2", "M3", "M4", "M5", "M6"
        
        Returns:
            Hole size + insertion guide
        """
        insert_specs = {
            "M2": {"hole_diameter_mm": 3.0, "depth_mm": 5.0, "insert_od_mm": 3.5},
            "M3": {"hole_diameter_mm": 4.5, "depth_mm": 6.0, "insert_od_mm": 4.7},
            "M4": {"hole_diameter_mm": 5.7, "depth_mm": 8.0, "insert_od_mm": 6.1},
            "M5": {"hole_diameter_mm": 7.0, "depth_mm": 10.0, "insert_od_mm": 7.5},
            "M6": {"hole_diameter_mm": 8.5, "depth_mm": 12.0, "insert_od_mm": 9.0},
        }
        
        spec = insert_specs.get(screw_size, insert_specs["M3"])
        
        return {
            "screw_size": screw_size,
            "hole_specs": {
                "diameter_mm": spec["hole_diameter_mm"],
                "depth_mm": spec["depth_mm"],
                "tolerance": "H7 (clearance fit)",
                "note": "Print with 100% infill around insert"
            },
            "insertion_process": {
                "tool": f"Soldering iron or heat insert tool ({screw_size})",
                "temperature_c": 220,
                "insertion_time_sec": 3,
                "pressure": "Light pressure, let heat do the work",
                "cooling": "Wait 30 seconds before removing pressure"
            },
            "insertion_tips": [
                "Use a brass heat-set insert (standard quality)",
                "Print hole slightly loose (H7 tolerance)",
                "Heat insert with soldering iron tip",
                "Push straight down gently, don't twist",
                "Remove tool, wait for cooling",
                "Do NOT use screw until completely cooled"
            ],
            "reliability": "Excellent - insert won't pull out or rotate"
        }

class SnapFitWithCompression:
    """Snap fit + compression seal (for boxes/enclosures)"""
    
    @staticmethod
    def enclosure_clasp(wall_thickness: float, compression_depth: float = 1.0) -> dict:
        """Design a snap clasp for enclosure boxes"""
        return {
            "design": {
                "wall_thickness_mm": wall_thickness,
                "snap_arm_thickness_mm": wall_thickness * 0.6,
                "compression_depth_mm": compression_depth,
                "engagement_length_mm": 5.0
            },
            "sealing": {
                "gasket_groove": "Optional, 1mm wide x 0.5mm deep",
                "compression_force": "Self-locking after snap engagement"
            },
            "quantities": {
                "typical_box": "4 clasps (one per side)",
                "recommended_spacing": "1 per 50mm of edge"
            },
            "assembly": {
                "method": "Align and press edges together until snap audible click",
                "force_approx_n": 20,
                "disassembly": "Pry with flat tool (flathead screwdriver)"
            }
        }

if __name__ == "__main__":
    print("=" * 60)
    print("ADVANCED DESIGN PATTERNS")
    print("=" * 60)
    
    # Example 1: Snap fit
    print("\n[1] CANTILEVER SNAP FIT")
    snap = SnapFit.cantilever_snap(beam_width=5, beam_thickness=1.5, beam_length=10)
    print(f"Engagement force: {snap['performance']['engagement_force_approx_n']}")
    
    # Example 2: Living hinge
    print("\n[2] LIVING HINGE")
    hinge = LivingHinge.hinge(thickness_mm=1.0, width_mm=20, hinge_length_mm=30)
    print(f"Material assessment: {hinge['material_assessment']}")
    print(f"Estimated cycles: {hinge['durability']['estimated_flex_cycles']}")
    
    # Example 3: Heat-set insert
    print("\n[3] HEAT-SET INSERT (M3)")
    insert = ThreadedInsert.design("M3")
    print(f"Hole diameter: {insert['hole_specs']['diameter_mm']}mm")
    print(f"Insertion temp: {insert['insertion_process']['temperature_c']}°C")
    
    print("\n" + "=" * 60)
    print("✅ Design patterns library ready!")
    print("=" * 60)
