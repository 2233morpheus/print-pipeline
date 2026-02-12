"""
Tolerance & Fit System for G1
ISO 286 tolerances + 3D print compensation
"""

import json

# ISO 286 Standard Tolerances (simplified, common grades)
ISO_TOLERANCES = {
    # Format: "h7": {"upper": 0, "lower": -0.025} for nominal 10mm
    # These are actual values for 10mm nominal; scale for other sizes
    
    # Hole tolerances (uppercase)
    "H7": {"upper": 0.025, "lower": 0, "fit": "clearance"},
    "H8": {"upper": 0.040, "lower": 0, "fit": "clearance"},
    "H9": {"upper": 0.063, "lower": 0, "fit": "clearance"},
    "H10": {"upper": 0.10, "lower": 0, "fit": "clearance"},
    "H11": {"upper": 0.16, "lower": 0, "fit": "clearance"},
    
    # Shaft tolerances (lowercase)
    "g6": {"upper": 0.009, "lower": -0.009, "fit": "clearance"},
    "f7": {"upper": 0, "lower": -0.025, "fit": "clearance"},
    "e8": {"upper": -0.020, "lower": -0.060, "fit": "clearance"},
    "h6": {"upper": 0, "lower": -0.013, "fit": "transition"},
    "k6": {"upper": 0.015, "lower": 0.002, "fit": "transition"},
    "p6": {"upper": 0.029, "lower": 0.016, "fit": "interference"},
    "s6": {"upper": 0.041, "lower": 0.028, "fit": "interference"},
}

# 3D Print Shrinkage & Compensation (PLA on Ender 3 V2)
PRINT_COMPENSATION = {
    "xy_shrinkage_pct": -0.5,    # XY shrinks ~0.5%
    "z_variance_mm": 0.2,         # Z layer stacking variance
    "surface_roughness": 0.4,     # Ra mm (avg roughness)
    "layer_height": 0.2,          # Standard layer height
}

class ToleranceCalculator:
    """Calculate tolerances for FDM prints"""
    
    def __init__(self, nominal_mm: float, material: str = "PLA"):
        self.nominal = nominal_mm
        self.material = material
    
    def get_iso_tolerance(self, tolerance_class: str) -> dict:
        """Get ISO 286 tolerance for a given class
        
        Args:
            tolerance_class: e.g., "H7", "f7", "h6"
        
        Returns:
            {"upper": +x, "lower": -y, "fit": "clearance|transition|interference"}
        """
        if tolerance_class not in ISO_TOLERANCES:
            print(f"Unknown tolerance: {tolerance_class}")
            return None
        
        base = ISO_TOLERANCES[tolerance_class].copy()
        # Scale for different nominal sizes (simplified linear scaling)
        # Real ISO 286 is more complex, but this is practical
        scale = self.nominal / 10.0
        base["upper"] *= scale
        base["lower"] *= scale
        return base
    
    def apply_print_shrinkage(self, nominal: float, axis: str = "xy") -> float:
        """Apply shrinkage compensation
        
        Args:
            nominal: Nominal dimension (mm)
            axis: "xy" or "z"
        
        Returns:
            Actual size to print for (mm)
        """
        if axis == "xy":
            shrink = PRINT_COMPENSATION["xy_shrinkage_pct"] / 100
            return nominal * (1 - shrink)
        else:  # z
            # Z has layer stacking variance, not shrinkage
            return nominal
    
    def snap_fit_design(self, beam_width: float, beam_thickness: float) -> dict:
        """Design a snap-fit feature for PLA
        
        Args:
            beam_width: Width of snap beam (mm)
            beam_thickness: Thickness of snap beam (mm)
        
        Returns:
            Design recommendations
        """
        # For PLA, snap fit works with ~1mm deflection
        # Rule of thumb: cantilever length ≈ 5-10x thickness for 1mm deflection
        
        min_length = beam_thickness * 5
        max_length = beam_thickness * 10
        
        # Chamfer for engaging snap
        chamfer = 0.5
        
        # Undercut (depression for snap to flex into)
        undercut_depth = 0.8
        
        return {
            "beam_length_range": f"{min_length:.1f}-{max_length:.1f}mm",
            "engaging_chamfer": f"{chamfer}mm at 45°",
            "undercut_depth": f"{undercut_depth}mm",
            "material": "PLA (soften at 60-70°C for assembly)",
            "engagement_force": "Low (snap-fit should require <5N)",
            "print_note": "Use 100% infill for snap areas, print orientation parallel to bed"
        }
    
    def tolerance_stack_up(self, tolerances: list) -> dict:
        """Calculate tolerance stack-up (worst-case and RSS)
        
        Args:
            tolerances: List of tolerance dicts with "upper" and "lower" keys
        
        Returns:
            {"worst_case": total, "rss": statistical, "nominal_range": (min, max)}
        """
        worst_case_upper = sum(t["upper"] for t in tolerances)
        worst_case_lower = sum(t["lower"] for t in tolerances)
        
        # Root sum of squares (RSS) - statistical method
        rss = (sum(t["upper"]**2 for t in tolerances))**0.5
        
        nominal_total = self.nominal
        
        return {
            "nominal": nominal_total,
            "worst_case_upper": worst_case_upper,
            "worst_case_lower": worst_case_lower,
            "worst_case_total_tolerance": worst_case_upper - worst_case_lower,
            "rss_tolerance": 2 * rss,
            "min_size": nominal_total + worst_case_lower,
            "max_size": nominal_total + worst_case_upper,
        }

class PartFit:
    """Hole/shaft fit analysis"""
    
    def __init__(self, hole_nom: float, shaft_nom: float, 
                 hole_tolerance: str, shaft_tolerance: str):
        self.hole = ToleranceCalculator(hole_nom)
        self.shaft = ToleranceCalculator(shaft_nom)
        self.hole_tol_class = hole_tolerance
        self.shaft_tol_class = shaft_tolerance
    
    def analyze_fit(self) -> dict:
        """Analyze clearance/interference between hole and shaft"""
        hole_tol = self.hole.get_iso_tolerance(self.hole_tol_class)
        shaft_tol = self.shaft.get_iso_tolerance(self.shaft_tol_class)
        
        hole_max = self.hole.nominal + hole_tol["upper"]
        hole_min = self.hole.nominal + hole_tol["lower"]
        shaft_max = self.shaft.nominal + shaft_tol["upper"]
        shaft_min = self.shaft.nominal + shaft_tol["lower"]
        
        # Calculate clearances
        max_clearance = hole_max - shaft_min  # Most loose
        min_clearance = hole_min - shaft_max   # Tightest (could be negative = interference)
        
        return {
            "hole": {"min": hole_min, "max": hole_max, "class": self.hole_tol_class},
            "shaft": {"min": shaft_min, "max": shaft_max, "class": self.shaft_tol_class},
            "max_clearance": max_clearance,
            "min_clearance": min_clearance,
            "fit_type": "clearance" if min_clearance > 0 else "interference" if max_clearance < 0 else "transition",
            "print_compensation": {
                "hole_actual_size": self.hole.apply_print_shrinkage(self.hole.nominal),
                "shaft_actual_size": self.shaft.apply_print_shrinkage(self.shaft.nominal),
            }
        }

if __name__ == "__main__":
    print("=== Tolerance Calculator Demo ===\n")
    
    # Example 1: H7/f7 fit for 10mm
    calc = ToleranceCalculator(10, "PLA")
    tol_h7 = calc.get_iso_tolerance("H7")
    tol_f7 = calc.get_iso_tolerance("f7")
    print(f"H7 tolerance for 10mm: {tol_h7}")
    print(f"f7 tolerance for 10mm: {tol_f7}")
    
    # Example 2: Snap fit design
    snap = calc.snap_fit_design(beam_width=5, beam_thickness=1.5)
    print(f"\nSnap-fit design (5mm wide, 1.5mm thick beam):")
    for key, val in snap.items():
        print(f"  {key}: {val}")
    
    # Example 3: Fit analysis
    print(f"\nAnalyzing H7/f7 fit on 10mm:")
    fit = PartFit(10, 10, "H7", "f7")
    analysis = fit.analyze_fit()
    print(f"  Max clearance: {analysis['max_clearance']:.3f}mm")
    print(f"  Min clearance: {analysis['min_clearance']:.3f}mm")
    print(f"  Fit type: {analysis['fit_type']}")
    
    print("\n✅ Tolerance system ready!")

# SLA/DLP RESIN-SPECIFIC TOLERANCES & SHRINKAGE
# Updated 2026-02-11 based on Khaled's feedback

SLA_TOLERANCES = {
    "Standard Resin": {
        "xy_tolerance_mm": 0.1,      # XY resolution limit
        "z_tolerance_mm": 0.025,     # Layer stacking
        "wall_thickness_min": 0.5,   # mm
        "cure_shrinkage_pct": 2.0,   # Post-cure shrinkage
        "oven_cure_temp": 60,        # °C (for standard UV resin)
        "oven_cure_time": 30,        # minutes
        "curing_notes": "Shrinkage happens during post-cure oven. Measure after cooling."
    },
    "Tough Resin": {
        "xy_tolerance_mm": 0.08,
        "z_tolerance_mm": 0.02,
        "wall_thickness_min": 0.8,
        "cure_shrinkage_pct": 2.5,
        "oven_cure_temp": 80,
        "oven_cure_time": 60,
        "curing_notes": "Longer cure time than standard. Higher shrinkage due to filled formula."
    },
    "Flexible Resin": {
        "xy_tolerance_mm": 0.12,
        "z_tolerance_mm": 0.03,
        "wall_thickness_min": 1.0,
        "cure_shrinkage_pct": 3.0,
        "oven_cure_temp": 60,
        "oven_cure_time": 45,
        "curing_notes": "High shrinkage due to elastomer chemistry. Tight tolerances difficult."
    },
    "Dental/Castable": {
        "xy_tolerance_mm": 0.05,
        "z_tolerance_mm": 0.015,
        "wall_thickness_min": 0.3,
        "cure_shrinkage_pct": 4.0,
        "oven_cure_temp": 150,       # Castable resins cure differently
        "oven_cure_time": 120,
        "curing_notes": "For lost-wax casting. High temp cure. Extreme shrinkage."
    }
}

class SLATolerance:
    """SLA/DLP-specific tolerance calculator"""
    
    def __init__(self, resin_type: str = "Standard Resin"):
        if resin_type not in SLA_TOLERANCES:
            print(f"Unknown resin type: {resin_type}")
            self.resin = SLA_TOLERANCES["Standard Resin"]
            self.resin_type = "Standard Resin"
        else:
            self.resin = SLA_TOLERANCES[resin_type]
            self.resin_type = resin_type
    
    def compensate_for_shrinkage(self, nominal_mm: float, axis: str = "xy") -> float:
        """Calculate print size to compensate for cure shrinkage
        
        Args:
            nominal_mm: Desired final size after curing
            axis: "xy" or "z"
        
        Returns:
            Size to print (before shrinkage)
        """
        shrink_pct = self.resin["cure_shrinkage_pct"]
        
        # If nominal size shrinks by X%, print size must be Y% larger
        # shrink_pct% of print_size = shrinkage_amount
        # final = print_size - shrinkage = nominal
        # shrinkage = print_size * shrink_pct / 100
        # final = print_size * (1 - shrink_pct/100)
        # print_size = final / (1 - shrink_pct/100)
        
        shrink_factor = 1 - (shrink_pct / 100)
        print_size = nominal_mm / shrink_factor
        
        return print_size
    
    def get_cure_schedule(self) -> dict:
        """Get recommended post-cure schedule"""
        return {
            "resin": self.resin_type,
            "wash": "IPA or water (depends on resin, check datasheet)",
            "dry_time_min": 10,
            "oven_temp_c": self.resin["oven_cure_temp"],
            "oven_time_min": self.resin["oven_cure_time"],
            "post_cure_handling": "Let cool completely before measuring (shrinkage completes during cooling)",
            "notes": self.resin["curing_notes"]
        }
    
    def tolerance_with_cure(self, nominal_mm: float, tolerance_class: str = "standard") -> dict:
        """Calculate total tolerance accounting for cure shrinkage
        
        Args:
            nominal_mm: Target dimension
            tolerance_class: "standard" (±0.2mm), "tight" (±0.1mm), "loose" (±0.5mm)
        
        Returns:
            Detailed tolerance with cure compensation
        """
        shrink = self.resin["cure_shrinkage_pct"]
        print_size = self.compensate_for_shrinkage(nominal_mm)
        
        tolerances = {
            "standard": {"plus": 0.2, "minus": -0.2},
            "tight": {"plus": 0.1, "minus": -0.1},
            "loose": {"plus": 0.5, "minus": -0.5}
        }
        
        tol = tolerances.get(tolerance_class, tolerances["standard"])
        
        return {
            "target_size_mm": nominal_mm,
            "print_size_mm": round(print_size, 3),
            "expected_after_cure": round(print_size * (1 - shrink/100), 3),
            "tolerance_plus_mm": tol["plus"],
            "tolerance_minus_mm": tol["minus"],
            "total_tolerance_mm": abs(tol["plus"] - tol["minus"]),
            "shrinkage_loss_mm": round(shrink/100 * print_size, 3),
            "resin_type": self.resin_type,
            "cure_schedule": self.get_cure_schedule()
        }

if __name__ == "__main__":
    print("=== SLA Tolerance Calculator ===\n")
    
    # Example: Tough resin part, need 50mm final size
    calc = SLATolerance("Tough Resin")
    tol = calc.tolerance_with_cure(50, "tight")
    
    print(f"Resin: {tol['resin_type']}")
    print(f"Target final size: {tol['target_size_mm']}mm")
    print(f"Print this size: {tol['print_size_mm']}mm")
    print(f"Shrinkage loss: {tol['shrinkage_loss_mm']}mm")
    print(f"Tolerance: ±{tol['tolerance_plus_mm']}mm")
    print(f"\nCure schedule:")
    for k, v in tol['cure_schedule'].items():
        print(f"  {k}: {v}")
    
    print("\n✅ SLA tolerances ready!")
