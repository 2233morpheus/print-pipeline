"""
Basic FEA (Finite Element Analysis) for G1
Simplified stress analysis for print optimization
(Full gmsh/FEniCS requires libGL - using trimesh-based approach instead)
"""

import numpy as np
import trimesh

class SimpleFEA:
    """Simplified FEA for 3D printing - practical design feedback"""
    
    def __init__(self, stl_path: str):
        self.mesh = trimesh.load(stl_path)
        self.vertices = self.mesh.vertices
        self.faces = self.mesh.faces
        self.print_orientation = np.array([0, 0, 1])  # Default: Z-up
    
    def estimate_stress(self, load_force_n: float, load_area_mm2: float = 100) -> dict:
        """Rough stress estimation for design guidance"""
        stress_mpa = (load_force_n * 1000) / load_area_mm2 / 1000  # MPa
        pla_tensile = 50
        safety_factor = pla_tensile / stress_mpa if stress_mpa > 0 else float('inf')
        direction_factor = 1.0 if load_force_n < 10 else 0.8 if load_force_n < 50 else 0.6
        effective_safety = safety_factor * direction_factor
        
        return {
            "stress_mpa": stress_mpa,
            "material": "PLA",
            "tensile_strength": pla_tensile,
            "safety_factor": round(safety_factor, 2),
            "direction_factor": direction_factor,
            "effective_safety": round(effective_safety, 2),
            "status": "SAFE" if effective_safety > 1.5 else "WARNING" if effective_safety > 1.0 else "RISK",
            "recommendation": self._get_recommendation(effective_safety)
        }
    
    def optimize_orientation(self) -> dict:
        """Recommend optimal print orientation"""
        bounds = self.mesh.bounds
        dims = bounds[1] - bounds[0]
        longest = np.argmax(dims)
        
        return {
            "default": "Z-up (0, 0, 1) - standard, few supports",
            "for_max_strength": f"Orient along longest axis ({['X', 'Y', 'Z'][longest]})",
            "dimensions_xyz": [f"{d:.1f}mm" for d in dims],
            "layers_per_orientation": {
                "Z-up": int(dims[2] / 0.2),
                "Y-up": int(dims[1] / 0.2),
                "X-up": int(dims[0] / 0.2),
            }
        }
    
    def _get_recommendation(self, sf: float) -> str:
        if sf > 2.0: return "✅ Over-specified. Can reduce infill."
        elif sf > 1.5: return "✅ Safe design."
        elif sf > 1.0: return "⚠️  Marginal. Increase walls/infill."
        else: return "❌ Likely to fail. Redesign needed."
    
    def estimate_material_needed(self) -> dict:
        """Estimate material and print time"""
        vol = self.mesh.volume
        mass_g = vol * 1.24e-3
        time_min = vol / 10
        
        return {
            "volume_mm3": round(vol, 0),
            "mass_grams": round(mass_g, 1),
            "print_time_hours": round(time_min / 60, 1),
            "cost_eur": round((mass_g / 1000) * 15, 2),
            "note": "Estimates are rough."
        }
    
    def mesh_quality_check(self) -> dict:
        """Check mesh readiness"""
        bounds = self.mesh.bounds
        min_dim = np.min(bounds[1] - bounds[0])
        issues = []
        
        if not self.mesh.is_watertight:
            issues.append("❌ Not watertight")
        if min_dim < 1.0:
            issues.append(f"⚠️ Min feature {min_dim:.2f}mm < 1mm")
        
        if not issues:
            issues = ["✅ Mesh OK"]
        
        return {
            "watertight": self.mesh.is_watertight,
            "vertices": len(self.mesh.vertices),
            "faces": len(self.mesh.faces),
            "volume": round(self.mesh.volume, 1),
            "min_feature_mm": round(min_dim, 2),
            "issues": issues
        }

if __name__ == "__main__":
    print("✅ FEA module ready (simplified, no libGL needed)")
