"""
Design Optimization Engine
Machine learning for material selection, orientation, print time/cost optimization
"""

import numpy as np
from typing import Dict, Tuple

class PrintDatabase:
    """Learning database from past prints"""
    
    def __init__(self):
        self.prints = []  # History of prints with outcomes
    
    def record_print(self, print_data: Dict):
        """Record a print result
        
        print_data = {
            'material': 'PLA',
            'orientation': [0, 0, 1],  # Z-up
            'infill': 20,
            'layer_height': 0.2,
            'print_time_hours': 5.2,
            'success': True,
            'dimensional_error_mm': 0.2,
            'surface_quality': 8/10,
            'strength_test_mpa': 45,
        }
        """
        self.prints.append(print_data)
    
    def get_success_rate(self, material: str) -> float:
        """Get success rate for material"""
        material_prints = [p for p in self.prints if p['material'] == material]
        if not material_prints:
            return 0.5  # Default unknown
        
        successes = sum(1 for p in material_prints if p['success'])
        return successes / len(material_prints)

class MaterialSelector:
    """ML-based material selection"""
    
    def __init__(self, database: PrintDatabase):
        self.db = database
    
    def recommend_material(self, requirements: Dict) -> Tuple[str, float]:
        """Recommend best material based on requirements
        
        requirements = {
            'strength_needed': 'high',  # low, medium, high
            'flexibility': 'rigid',      # rigid, flexible, very_flexible
            'temperature': 60,           # °C max operating temp
            'surface_quality': 8,        # 1-10 desired finish
            'print_difficulty': 'easy',  # easy, medium, hard
            'budget': 'cheap',          # cheap, medium, expensive
        }
        
        Returns:
            (material_name, confidence_score)
        """
        materials = ['PLA', 'PETG', 'ABS', 'TPU', 'Nylon']
        scores = {}
        
        for mat in materials:
            score = 0
            
            # Strength match
            strength_map = {
                'PLA': 50, 'PETG': 53, 'ABS': 40, 'TPU': 46, 'Nylon': 85
            }
            strength_score = strength_map[mat] / 100
            if requirements.get('strength_needed') == 'high':
                score += strength_score * 2
            else:
                score += strength_score
            
            # Temperature
            temp_map = {
                'PLA': 60, 'PETG': 80, 'ABS': 100, 'TPU': 80, 'Nylon': 120
            }
            if temp_map[mat] >= requirements.get('temperature', 60):
                score += 1
            
            # Difficulty inverse (easier = better for user)
            difficulty_map = {
                'PLA': 0.9, 'PETG': 0.7, 'ABS': 0.4, 'TPU': 0.3, 'Nylon': 0.2
            }
            score += difficulty_map[mat]
            
            # Past success rate (learning)
            success_rate = self.db.get_success_rate(mat)
            score *= success_rate
            
            scores[mat] = score
        
        best_material = max(scores.items(), key=lambda x: x[1])
        confidence = best_material[1] / sum(scores.values())
        
        return best_material[0], confidence

class OrientationOptimizer:
    """Optimize print orientation for speed, strength, supports"""
    
    @staticmethod
    def score_orientation(mesh_bounds: np.ndarray, orientation: np.ndarray, 
                         priority: str = 'balanced') -> float:
        """Score an orientation
        
        Args:
            mesh_bounds: [[x_min, y_min, z_min], [x_max, y_max, z_max]]
            orientation: [x, y, z] unit vector (Z-up direction)
            priority: 'speed', 'strength', 'balanced'
        
        Returns:
            Score 0-1 (higher is better)
        """
        dims = mesh_bounds[1] - mesh_bounds[0]
        height = np.dot(dims, orientation)
        
        # Metrics
        # 1. Print time (proportional to height)
        height_score = 1 / (height + 10)  # Lower height = faster
        
        # 2. Support material (overhangs > 45°)
        support_score = 0.5  # Simplified
        
        # 3. Strength (layers perpendicular to loading = weak)
        # Assume vertical load, so orientation affects strength
        strength_score = abs(orientation[2])  # Z-component importance
        
        # Weigh by priority
        if priority == 'speed':
            return 0.7 * height_score + 0.3 * support_score
        elif priority == 'strength':
            return 0.4 * height_score + 0.6 * strength_score
        else:  # balanced
            return 0.4 * height_score + 0.3 * support_score + 0.3 * strength_score
    
    @staticmethod
    def find_best_orientation(mesh_bounds: np.ndarray, priority: str = 'balanced') -> Tuple[np.ndarray, float]:
        """Search for best orientation
        
        Returns:
            (best_orientation_vector, score)
        """
        best_score = 0
        best_orient = np.array([0, 0, 1])  # Default Z-up
        
        # Test common orientations
        test_orients = [
            [0, 0, 1],  # Z-up (default)
            [1, 0, 0],  # X-up
            [0, 1, 0],  # Y-up
            [1, 1, 0] / np.sqrt(2),  # Diagonal
            [1, 1, 1] / np.sqrt(3),  # 3D diagonal
        ]
        
        for orient in test_orients:
            orient = np.array(orient)
            orient = orient / np.linalg.norm(orient)
            
            score = OrientationOptimizer.score_orientation(mesh_bounds, orient, priority)
            
            if score > best_score:
                best_score = score
                best_orient = orient
        
        return best_orient, best_score

class CostOptimizer:
    """Optimize for cost (time + material + quality)"""
    
    @staticmethod
    def estimate_cost(material: str, volume_cm3: float, print_time_hours: float,
                     infill_percent: int = 20) -> Dict:
        """Estimate print cost
        
        Returns:
            {
                'material_cost_eur': float,
                'electricity_cost_eur': float,
                'total_cost_eur': float,
                'time_hours': float,
            }
        """
        # Material cost (€/kg)
        material_cost_per_kg = {
            'PLA': 15, 'PETG': 20, 'ABS': 18, 'TPU': 30, 'Nylon': 25
        }
        
        # Material density (g/cm³)
        density = {
            'PLA': 1.24, 'PETG': 1.27, 'ABS': 1.04, 'TPU': 1.21, 'Nylon': 1.14
        }
        
        # Electricity cost (€/kWh)
        electricity_per_kwh = 0.30  # Germany typical
        
        # Volume needed (accounting for infill)
        effective_volume = volume_cm3 * (infill_percent / 100)
        
        # Material mass (grams)
        mass_g = effective_volume * density.get(material, 1.24)
        material_cost = (mass_g / 1000) * material_cost_per_kg.get(material, 15)
        
        # Electricity (Ender 3 V2 = ~100W)
        electricity_cost = (print_time_hours * 0.1) * electricity_per_kwh
        
        total_cost = material_cost + electricity_cost
        
        return {
            'material_cost_eur': material_cost,
            'electricity_cost_eur': electricity_cost,
            'total_cost_eur': total_cost,
            'time_hours': print_time_hours,
            'mass_grams': mass_g
        }

if __name__ == "__main__":
    print("✅ Design optimization engine ready")
    print("  - Material learning database")
    print("  - ML material selector")
    print("  - Orientation optimizer (speed/strength/balanced)")
    print("  - Cost calculator (material + electricity)")
