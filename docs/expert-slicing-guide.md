# Expert Advanced Slicing Guide

## Tree Supports Algorithm

### Problem
Traditional supports (grid from base) waste material (30-50% of support volume).

### Tree Solution
Build graph from overhangs to build plate, connecting via shortest path.

### Algorithm

1. **Detect overhangs** (faces with normal angle > 45° to Z)
   - Get 3D centroid of each overhang face
   - These are leaf nodes

2. **Identify build plate region**
   - All points at Z=0
   - Root nodes: closest points on plate to overhangs

3. **Grow tree** (A* pathfinding)
   - For each leaf, find shortest path to closest root
   - Path via intermediate nodes (branches)
   - Minimize branch count + length

4. **Generate cylinders**
   - Each segment = cylinder with tapering
   - Diameter decreases toward tips (saves material)
   - Typical: 2mm base → 0.8mm tip

### Benefits
- 30-50% less support material
- Faster removal (fewer connection points)
- Easier post-processing

## Gyroid Infill Structure

### Equation
```
sin(x)*cos(y) + sin(y)*cos(z) + sin(z)*cos(x) = 0
```

### Properties
- **Isotropic** - Same strength in all directions
- **Minimal surface** - Mathematically optimal
- **5-10% stronger** than grid infill at same %

### Implementation

1. **Create 3D voxel grid**
   - Resolution: mesh_size / cell_size

2. **Evaluate gyroid at each voxel**
   - f(x,y,z) = gyroid_equation
   - Sign determines inside/outside

3. **Extract isosurface** (f = 0)
   - Use marching cubes algorithm
   - Returns triangle mesh of surface

4. **Frequency control**
   - Low freq (1-2): Large cells, coarse
   - High freq (5-10): Small cells, fine
   - Typical: 4-6 cells across part

### Trade-offs
- More complex than grid (longer compute)
- Harder for some printers (bridging issues)
- Not well supported in consumer slicers

## Variable Layer Height

### Strategy

**Curvature-based**: Thin layers where model changes shape fast

```
layer_height = min_h + (max_h - min_h) * (1 - normalized_curvature)
```

### Benefits
- **Fine details** (0.1mm) - Smooth curves
- **Flat regions** (0.4mm) - Speed boost
- **30-40% faster** overall

### Curvature Calculation

For each vertex:
```
curvature = std(face_normals_nearby)
```

High curvature = sharp features → thin layer

### Challenges

1. **Layer adhesion** - Very thin layers may not bond well
2. **Nozzle pressure** - Variable flow rates needed
3. **Firmware support** - Need M486 or similar dynamic layer height

### Practical Limits
- Min: 0.08mm (risky, reliability drops)
- Comfortable: 0.1-0.3mm range
- Max: 0.4-0.5mm (visible bands)

## Implementation

### Tree Supports
```python
from lib.advanced_slicing import TreeSupports

overhangs = TreeSupports.detect_overhang_points(mesh, angle_threshold=45)
supports = TreeSupports.build_tree(
    root_points=base_points,
    leaf_points=overhangs,
    max_length=50,
    branch_diameter=2
)
support_mesh = TreeSupports.export_supports(supports, "supports.stl")
```

### Gyroid
```python
from lib.advanced_slicing import GyroidInfill

gyroid_field = GyroidInfill.generate_gyroid_mesh(
    bounds=mesh.bounds,
    density=5,  # Frequency
    thickness=1.5  # Wall thickness
)
```

### Variable Layers
```python
from lib.advanced_slicing import VariableLayerHeight

heights = VariableLayerHeight.optimize_heights(mesh)
layer_schedule = VariableLayerHeight.generate_layer_schedule(mesh, mesh.bounds)
```

## Research & References

- **Tree supports**: Original Ultimaker patent (2015)
- **Gyroid**: Minimal surfaces, mathematics of 3D structures
- **Variable layer height**: Cura's adaptive layer height algorithm
- Advanced slicing papers: ACM SIGGRAPH, 3D printing conferences

