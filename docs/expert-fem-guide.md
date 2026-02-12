# Expert FEM Guide - Linear Elasticity Solver

## Theory: Linear Elasticity

FEM solves the equilibrium equation: **K·u = F**

Where:
- **K** = Stiffness matrix (relates force to displacement)
- **u** = Displacement field (DOF per node)
- **F** = Applied force vector

## 3D Tetrahedral Elements

Each element with 4 nodes contributes to K:

```
Ke = ∫∫∫ BT·C·B dV

Where:
- B = Strain-displacement matrix (relates displacement to strain)
- C = Constitutive matrix (material properties E, ν)
```

## For 3D Printing

### Challenges
1. **Anisotropy** - PLA stronger along layer lines (Z) than perpendicular
2. **Print orientation** - Same part, different Z-up angle = different strength
3. **Void effects** - Infill % dramatically affects strength

### Solution
- Solve FEM for multiple orientations
- Find orientation with max safety factor
- Account for infill by scaling E value

## Implementation Notes

### Sparse Matrix Assembly
- STL has ~1000-10000 elements
- Dense K would be slow (NxN where N = 3*vertices)
- Use sparse CSR format for ~100x speedup

### Boundary Conditions
- Fixed nodes (build plate): u = 0
- Free nodes: natural (no force)

### Load Cases
```python
# Example: Cantilever beam
node_id = 100  # Tip
force = [0, -10, 0]  # 10N downward
fixed_nodes = list(range(0, 50))  # Base fixed
```

### Von Mises Stress
Safety metric that combines principal stresses:

```
σ_vm = sqrt((σ1-σ2)² + (σ2-σ3)² + (σ3-σ1)²) / sqrt(2)
```

## Orientation Optimization Algorithm

1. **Generate candidate orientations**
   - Every 15° in spherical coordinates
   - Focus on axis-aligned + diagonals

2. **For each orientation:**
   - Rotate mesh
   - Build K matrix
   - Apply realistic loads (self-weight, grip force)
   - Solve Ku = F
   - Compute Von Mises stress
   - Calculate safety factor SF = σ_yield / σ_max

3. **Select orientation with highest SF**

## Material Anisotropy Modeling

For FDM prints:
```
E_xy = E (parallel to layers)
E_z ≈ 0.7 * E (perpendicular, weaker)
```

More sophisticated: Layer orientation affects stiffness tensor direction.

## Implementation Roadmap

### Phase 1 (Done)
- Linear elastic FEM for isotropic materials
- Stiffness matrix assembly
- Sparse solver (scipy.sparse.linalg)

### Phase 2 (Next)
- Tetrahedral mesh generation from STL
- 3D strain-displacement matrix B
- Material-dependent stress computation

### Phase 3
- Anisotropic material models
- Frequency analysis (natural frequencies)
- Non-linear analysis (large deformation)

## References

- Zienkiewicz et al., "The Finite Element Method" (standard reference)
- Wikipedia: FEM, Constitutive relations, Von Mises stress
- NAFEMS: FEM best practices

## Quick CLI Usage

```python
from lib.fem_solver import FEMSolver
import trimesh

# Load model
mesh = trimesh.load("part.stl")

# Create solver
fem = FEMSolver(mesh, material="PLA")

# Find best orientation
best_orient = fem.optimal_orientation()

# Solve with loads
u = fem.solve(load_node=100, force_vector=[0, -20, 0], 
              fixed_nodes=list(range(0, 50)))

# Get stress
stress = fem.compute_stress(u)
sf = fem.safety_factor_map(stress)
```

