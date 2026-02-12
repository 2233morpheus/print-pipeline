"""
Advanced Constraint-Based CAD Solver
Solves geometric constraints for parametric design
"""

import numpy as np
from scipy.optimize import minimize
from typing import List, Dict, Tuple

class GeometricConstraint:
    """Base class for geometric constraints"""
    
    def __init__(self, name: str):
        self.name = name
    
    def evaluate(self, geometry: Dict) -> float:
        """Return constraint violation (0 = satisfied)"""
        raise NotImplementedError

class DistanceConstraint(GeometricConstraint):
    """Distance between two points"""
    
    def __init__(self, p1_name: str, p2_name: str, distance_mm: float):
        super().__init__(f"distance_{p1_name}_{p2_name}")
        self.p1 = p1_name
        self.p2 = p2_name
        self.target = distance_mm
    
    def evaluate(self, geometry: Dict) -> float:
        p1 = geometry[self.p1]
        p2 = geometry[self.p2]
        actual = np.linalg.norm(p2 - p1)
        return (actual - self.target) ** 2

class ParallelConstraint(GeometricConstraint):
    """Two lines are parallel"""
    
    def __init__(self, line1: str, line2: str):
        super().__init__(f"parallel_{line1}_{line2}")
        self.line1 = line1
        self.line2 = line2
    
    def evaluate(self, geometry: Dict) -> float:
        dir1 = geometry[self.line1]
        dir2 = geometry[self.line2]
        dir1 = dir1 / (np.linalg.norm(dir1) + 1e-6)
        dir2 = dir2 / (np.linalg.norm(dir2) + 1e-6)
        # Cross product should be zero
        cross = np.cross(dir1, dir2)
        return np.linalg.norm(cross) ** 2

class PerpendicularConstraint(GeometricConstraint):
    """Two lines are perpendicular"""
    
    def __init__(self, line1: str, line2: str):
        super().__init__(f"perpendicular_{line1}_{line2}")
        self.line1 = line1
        self.line2 = line2
    
    def evaluate(self, geometry: Dict) -> float:
        dir1 = geometry[self.line1]
        dir2 = geometry[self.line2]
        dir1 = dir1 / (np.linalg.norm(dir1) + 1e-6)
        dir2 = dir2 / (np.linalg.norm(dir2) + 1e-6)
        # Dot product should be zero
        return np.dot(dir1, dir2) ** 2

class AngleConstraint(GeometricConstraint):
    """Angle between two lines"""
    
    def __init__(self, line1: str, line2: str, angle_deg: float):
        super().__init__(f"angle_{line1}_{line2}")
        self.line1 = line1
        self.line2 = line2
        self.target_rad = np.radians(angle_deg)
    
    def evaluate(self, geometry: Dict) -> float:
        dir1 = geometry[self.line1]
        dir2 = geometry[self.line2]
        dir1 = dir1 / (np.linalg.norm(dir1) + 1e-6)
        dir2 = dir2 / (np.linalg.norm(dir2) + 1e-6)
        cos_angle = np.dot(dir1, dir2)
        cos_angle = np.clip(cos_angle, -1, 1)
        actual_angle = np.arccos(abs(cos_angle))
        return (actual_angle - self.target_rad) ** 2

class ConstraintSolver:
    """Solve geometric constraints"""
    
    def __init__(self):
        self.constraints: List[GeometricConstraint] = []
        self.geometry: Dict = {}
    
    def add_constraint(self, constraint: GeometricConstraint):
        """Add a constraint"""
        self.constraints.append(constraint)
    
    def set_initial_geometry(self, geometry: Dict):
        """Set initial geometry state"""
        self.geometry = geometry
    
    def solve(self, max_iterations: int = 100) -> Tuple[Dict, float]:
        """Solve all constraints"""
        
        # Flatten geometry to vector for optimization
        keys = sorted(self.geometry.keys())
        x0 = np.concatenate([self.geometry[k].flatten() if isinstance(self.geometry[k], np.ndarray) else [self.geometry[k]] for k in keys])
        
        def objective(x):
            # Reconstruct geometry
            idx = 0
            geom = {}
            for k in keys:
                if isinstance(self.geometry[k], np.ndarray):
                    size = self.geometry[k].size
                    geom[k] = x[idx:idx+size].reshape(self.geometry[k].shape)
                    idx += size
                else:
                    geom[k] = x[idx]
                    idx += 1
            
            # Evaluate all constraints
            total_violation = sum(c.evaluate(geom) for c in self.constraints)
            return total_violation
        
        # Optimize
        result = minimize(objective, x0, method='BFGS', options={'maxiter': max_iterations})
        
        # Reconstruct final geometry
        idx = 0
        final_geom = {}
        for k in keys:
            if isinstance(self.geometry[k], np.ndarray):
                size = self.geometry[k].size
                final_geom[k] = result.x[idx:idx+size].reshape(self.geometry[k].shape)
                idx += size
            else:
                final_geom[k] = result.x[idx]
                idx += 1
        
        return final_geom, result.fun

if __name__ == "__main__":
    print("✅ Constraint solver ready\n")
    
    # Test: Rectangle with constraints
    solver = ConstraintSolver()
    
    initial = {
        'point_a': np.array([0., 0., 0.]),
        'point_b': np.array([100., 0., 0.]),
        'point_c': np.array([100., 50., 0.]),
        'point_d': np.array([0., 50., 0.]),
    }
    
    solver.set_initial_geometry(initial)
    solver.add_constraint(DistanceConstraint('point_a', 'point_b', 100.0))
    solver.add_constraint(DistanceConstraint('point_b', 'point_c', 50.0))
    solver.add_constraint(DistanceConstraint('point_c', 'point_d', 100.0))
    solver.add_constraint(DistanceConstraint('point_d', 'point_a', 50.0))
    
    solution, violation = solver.solve()
    print(f"Solution violation: {violation:.6f}")
    print(f"Point A: {solution['point_a']}")
    print(f"Point B: {solution['point_b']}")
