"""
Design Variation Generator
Auto-create design variants for parameter exploration
"""

import numpy as np
import trimesh
from typing import List, Dict

class VariationGenerator:
    """Generate design variants for exploration"""
    
    @staticmethod
    def parameter_sweep(base_design: Dict, parameters: Dict) -> List[Dict]:
        """Create variants by sweeping parameters
        
        Args:
            base_design: Base design dict
            parameters: {
                'length': [50, 60, 70],
                'width': [30, 40],
                'infill': [10, 20, 30]
            }
        
        Returns:
            List of design variants
        """
        variants = []
        param_names = list(parameters.keys())
        param_values = list(parameters.values())
        
        # Generate all combinations
        def generate_combos(idx, current):
            if idx == len(param_names):
                variant = base_design.copy()
                variant.update(current)
                variants.append(variant)
                return
            
            param_name = param_names[idx]
            for value in param_values[idx]:
                current[param_name] = value
                generate_combos(idx + 1, current)
        
        generate_combos(0, {})
        return variants
    
    @staticmethod
    def random_variants(base_design: Dict, num_variants: int = 5,
                       variation_range: float = 0.2) -> List[Dict]:
        """Generate random variants with small perturbations
        
        Args:
            base_design: Base design
            num_variants: How many to generate
            variation_range: ±20% change per parameter
        """
        variants = []
        
        for _ in range(num_variants):
            variant = base_design.copy()
            
            # Randomly perturb numeric parameters
            for key, value in variant.items():
                if isinstance(value, (int, float)) and key not in ['material']:
                    variation = 1 + np.random.uniform(-variation_range, variation_range)
                    variant[key] = value * variation
            
            variants.append(variant)
        
        return variants
    
    @staticmethod
    def optimized_variants(base_design: Dict, objective: str = 'cost') -> List[Dict]:
        """Generate variants optimized for different objectives
        
        Args:
            base_design: Base design
            objective: 'cost', 'speed', 'strength', 'balanced'
        """
        variants = []
        
        # Cost-optimized: low infill, thin walls, fast print
        if objective in ['cost', 'balanced']:
            variants.append({
                **base_design,
                'infill_percent': 10,
                'wall_count': 2,
                'layer_height': 0.3,
                'name': 'cost-optimized'
            })
        
        # Speed-optimized: coarse layers, minimal infill
        if objective in ['speed', 'balanced']:
            variants.append({
                **base_design,
                'infill_percent': 15,
                'wall_count': 2,
                'layer_height': 0.4,
                'name': 'speed-optimized'
            })
        
        # Strength-optimized: high infill, many walls, fine layers
        if objective in ['strength', 'balanced']:
            variants.append({
                **base_design,
                'infill_percent': 30,
                'wall_count': 5,
                'layer_height': 0.15,
                'name': 'strength-optimized'
            })
        
        # Balanced
        if objective == 'balanced':
            variants.append({
                **base_design,
                'infill_percent': 20,
                'wall_count': 4,
                'layer_height': 0.2,
                'name': 'balanced'
            })
        
        return variants
    
    @staticmethod
    def compare_variants(variants: List[Dict]) -> Dict:
        """Compare variants for decision making"""
        comparison = {}
        
        for v in variants:
            name = v.get('name', f"variant_{len(comparison)}")
            
            # Estimate metrics
            volume = v.get('volume_cm3', 100)
            infill = v.get('infill_percent', 20)
            walls = v.get('wall_count', 4)
            layer_h = v.get('layer_height', 0.2)
            
            # Simple estimates
            density_factor = (walls * 0.5 + infill / 100) / 3  # 0-1
            mass = volume * 1.24 * density_factor  # g
            time = volume * 10 * (1 / layer_h)  # rough estimate
            cost = mass * 15 / 1000 + time * 0.1 * 0.3 / 60  # €
            
            comparison[name] = {
                'mass_grams': mass,
                'print_time_hours': time / 60,
                'cost_eur': cost,
                'strength_rating': int(density_factor * 10),
                'quality_rating': int((layer_h == 0.2) * 10),  # Arbitrary
            }
        
        return comparison

if __name__ == "__main__":
    print("✅ Design variation generator ready\n")
    
    # Test
    base = {'length': 50, 'width': 50, 'height': 30, 'volume_cm3': 75}
    
    print("=== PARAMETER SWEEP ===")
    params = {'length': [40, 50, 60], 'infill_percent': [15, 20]}
    sweep_variants = VariationGenerator.parameter_sweep(base, params)
    print(f"Generated {len(sweep_variants)} variants")
    
    print("\n=== OPTIMIZED VARIANTS ===")
    opt_variants = VariationGenerator.optimized_variants(base, 'balanced')
    comparison = VariationGenerator.compare_variants(opt_variants)
    
    for name, metrics in comparison.items():
        print(f"\n{name}:")
        print(f"  Mass: {metrics['mass_grams']:.0f}g")
        print(f"  Time: {metrics['print_time_hours']:.1f}h")
        print(f"  Cost: €{metrics['cost_eur']:.2f}")
        print(f"  Strength: {metrics['strength_rating']}/10")
