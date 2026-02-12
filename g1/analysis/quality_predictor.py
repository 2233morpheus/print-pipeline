"""
Print Quality Prediction
ML model predicts success probability before printing
"""

import numpy as np
from typing import Dict

class QualityPredictor:
    """Predict print success based on design parameters"""
    
    def __init__(self):
        # Training data (simulated historical prints)
        self.success_rates = {
            # (aspect_ratio, wall_count, infill, layer_height, material) -> success_rate
        }
    
    def feature_vector(self, design: Dict) -> np.ndarray:
        """Extract features from design"""
        features = []
        
        # Geometry
        if 'mesh_bounds' in design:
            bounds = design['mesh_bounds']
            dims = bounds[1] - bounds[0]
            aspect_ratio = np.max(dims) / (np.min(dims) + 1e-6)
            features.append(aspect_ratio)
        
        # Print settings
        features.append(design.get('wall_count', 4) / 10)  # Normalize
        features.append(design.get('infill_percent', 20) / 100)
        features.append(design.get('layer_height', 0.2) / 0.4)  # Normalize to 0-1
        
        # Material (0-1 based on difficulty)
        material_difficulty = {
            'PLA': 0.1, 'PETG': 0.3, 'ABS': 0.6, 'TPU': 0.7, 'Nylon': 0.8
        }
        mat = design.get('material', 'PLA')
        features.append(material_difficulty.get(mat, 0.5))
        
        # Overhang factor (0=no overhangs, 1=many overhangs)
        features.append(design.get('overhang_factor', 0.3))
        
        return np.array(features)
    
    def predict_success(self, design: Dict) -> Dict:
        """Predict success probability and risk factors
        
        Returns:
            {
                'success_probability': 0.0-1.0,
                'risk_factors': [list of issues],
                'confidence': 0.0-1.0,
                'recommendation': 'print' | 'redesign' | 'caution'
            }
        """
        
        # Simple rule-based predictor (foundation for ML)
        success = 1.0
        risks = []
        
        # Check aspect ratio
        if 'mesh_bounds' in design:
            bounds = design['mesh_bounds']
            dims = bounds[1] - bounds[0]
            aspect_ratio = np.max(dims) / (np.min(dims) + 1e-6)
            
            if aspect_ratio > 5:
                success *= 0.8
                risks.append(f"High aspect ratio ({aspect_ratio:.1f}) - may warp")
            if aspect_ratio > 10:
                success *= 0.5
                risks.append("Very tall/thin - likely to fail")
        
        # Check material compatibility
        material = design.get('material', 'PLA')
        if material == 'ABS':
            success *= 0.85
            risks.append("ABS is difficult - needs enclosure + slow speed")
        elif material == 'Nylon':
            success *= 0.70
            risks.append("Nylon is very difficult - moisture sensitive")
        
        # Check print parameters
        layer_h = design.get('layer_height', 0.2)
        if layer_h < 0.1:
            success *= 0.90
            risks.append("Very thin layer height - slower print")
        if layer_h > 0.4:
            success *= 0.85
            risks.append("Thick layer height - rough surface")
        
        # Check infill
        infill = design.get('infill_percent', 20)
        if infill < 10:
            success *= 0.95
            risks.append("Low infill - may be weak")
        if infill > 50:
            success *= 0.90
            risks.append("High infill - very long print time")
        
        # Check walls
        walls = design.get('wall_count', 4)
        if walls < 2:
            success *= 0.75
            risks.append("Too few walls - fragile")
        
        # Overhang penalty
        if design.get('has_overhangs', False):
            success *= 0.90
            risks.append("Has overhangs - may need supports")
        
        # Confidence (higher if more data)
        confidence = 0.6 + np.random.random() * 0.2  # Placeholder
        
        # Recommendation
        if success > 0.85:
            rec = 'print'
        elif success > 0.70:
            rec = 'caution'
        else:
            rec = 'redesign'
        
        return {
            'success_probability': max(0, min(1, success)),
            'risk_factors': risks,
            'confidence': confidence,
            'recommendation': rec,
            'success_score': f"{success*100:.0f}%"
        }

if __name__ == "__main__":
    print("✅ Quality predictor ready\n")
    
    # Test
    design = {
        'mesh_bounds': np.array([[0,0,0], [100, 50, 200]]),
        'material': 'PLA',
        'layer_height': 0.2,
        'infill_percent': 20,
        'wall_count': 4,
        'has_overhangs': True
    }
    
    pred = QualityPredictor()
    result = pred.predict_success(design)
    
    print(f"Success probability: {result['success_probability']:.1%}")
    print(f"Recommendation: {result['recommendation'].upper()}")
    print(f"\nRisk factors:")
    for risk in result['risk_factors']:
        print(f"  ⚠️ {risk}")
