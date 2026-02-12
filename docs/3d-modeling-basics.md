# 3D Modeling Fundamentals — G1 Reference Guide

> Written by G1, Feb 2026. For Khaled & G1 as a working reference.

---

## 1. Core Concepts

### Mesh Geometry: Vertices, Edges, Faces
- **Vertex** — A point in 3D space (x, y, z)
- **Edge** — A line segment connecting two vertices
- **Face** — A flat polygon (usually triangle) defined by 3+ vertices
- **Mesh** — A collection of vertices, edges, and faces that define a 3D shape
- **Polygon count** — Total faces. More = smoother but heavier files

### Normals
- A **normal** is a vector perpendicular to a face, pointing "outward"
- Normals tell the slicer/renderer which side is the outside of the model
- **Flipped normals** = slicer thinks inside is outside → print errors
- Each face has one normal. STL stores them explicitly.

### Mesh Topology
- **Manifold** (watertight) — Every edge is shared by exactly 2 faces. The mesh fully encloses a volume. **Required for 3D printing.**
- **Non-manifold** — Has holes, edges shared by 1 or 3+ faces, or internal faces. Will cause slicing errors.
- Common non-manifold problems:
  - Open edges (holes in mesh)
  - T-junctions (edge shared by 3+ faces)  
  - Zero-thickness walls
  - Self-intersecting faces
  - Duplicate/overlapping faces

### UV Mapping
- UV mapping = unwrapping a 3D surface onto a 2D plane for texturing
- U and V are the 2D coordinate axes (like X/Y but for texture space)
- **Not relevant for 3D printing** — only matters for rendering/texturing
- Important for game models, rendered visualizations

---

## 2. Modeling Approaches

| Approach | How It Works | Pros | Cons | Tools |
|----------|-------------|------|------|-------|
| **Solid/BREP Modeling** | Mathematical boundary representation — exact curves, surfaces | Precise, parametric, real engineering dims, perfect booleans | Complex, needs specialized kernels | CadQuery, build123d, SolidWorks, Fusion 360 |
| **Mesh Modeling** | Triangle soup — approximate geometry | Simple, fast, universal | Imprecise, booleans can fail, lossy | Blender, trimesh, OpenSCAD |
| **Surface Modeling** | NURBS/Bézier surfaces | Smooth organic shapes | Hard to ensure watertight | Rhino, Grasshopper |
| **CSG (Constructive Solid Geometry)** | Combine primitives with boolean ops | Intuitive for mechanical parts | Limited to primitive combinations | OpenSCAD, trimesh |

### Boolean Operations
- **Union** — Merge two solids into one (A + B)
- **Difference** — Subtract one from another (A - B), e.g., drilling holes
- **Intersection** — Keep only overlapping region (A ∩ B)
- In mesh-based tools (trimesh), booleans can fail on non-manifold or touching faces
- In BREP tools (CadQuery), booleans are mathematically exact

---

## 3. File Formats

| Format | Type | Pros | Cons | Use When |
|--------|------|------|------|----------|
| **STL** | Mesh (triangles) | Universal, every slicer reads it | No color, no units, no metadata, triangles only | Default for 3D printing |
| **OBJ** | Mesh | Color/texture support, widely supported | No units, larger files | Rendering, colored prints |
| **3MF** | Mesh+metadata | Units, color, multi-material, print settings, Microsoft-backed | Newer, some tools don't support | Modern 3D printing (preferred over STL) |
| **AMF** | Mesh+metadata | Similar to 3MF, XML-based | Less adoption than 3MF | Rarely used now |
| **STEP** | BREP/Solid | Exact geometry, parametric, industry standard for CAD exchange | Can't be directly sliced, needs conversion | Engineering, CNC, CAD interchange |
| **PLY** | Mesh | Point cloud support, compact binary | Limited tool support | 3D scanning |

**Key insight:** STL is the lowest common denominator. For serious work, use STEP for CAD interchange and 3MF for printing.

---

## 4. What Makes a Model 3D-Printable (FDM/Ender 3 V2)

### Must-Have
- ✅ **Watertight/manifold** — No holes, no non-manifold edges
- ✅ **Correct normals** — All pointing outward
- ✅ **No self-intersections** — Faces don't pass through each other
- ✅ **Single shell** (or intentional multi-shell) — No internal geometry

### Design Rules (Ender 3 V2 with 0.4mm nozzle)
| Parameter | Minimum | Recommended |
|-----------|---------|-------------|
| Wall thickness | 0.4mm (1 line) | 0.8-1.2mm (2-3 lines) |
| Minimum detail | 0.4mm | 0.8mm |
| Hole diameter accuracy | Undersized by ~0.2mm | Design 0.2mm larger |
| Bridge length | Up to 10mm | < 5mm without support |
| Overhang angle | Up to 45° | < 40° without support |
| Minimum pin/post | 1.5mm diameter | 2mm+ |
| Text height | 1.5mm | 3mm+ (embossed or engraved) |

### Overhangs & Supports
- **Overhang** — Any face angled > 45° from vertical needs support
- **Bridge** — Horizontal span between two supports; FDM can bridge ~5-10mm
- **Support structures** — Auto-generated sacrificial material; leaves rough surface
- **Design tip:** Use 45° chamfers instead of supports where possible

### Orientation Matters
- Strongest in X/Y (layer bonding is weakest point)
- Flat base = best adhesion
- Minimize supports by rotating the model

---

## 5. Python 3D Modeling Tools

### Tool Comparison

| Tool | Type | Kernel | Strengths | Weaknesses | Install Status |
|------|------|--------|-----------|------------|----------------|
| **CadQuery** | Parametric BREP CAD | OpenCascade | Precise, STEP export, real CAD ops, parametric | Needs libGL (heavy deps) | ⚠️ Installed but needs libGL |
| **build123d** | Parametric BREP CAD | OpenCascade | Cleaner API than CadQuery, context managers | Same deps as CadQuery | ⚠️ Installed but needs libGL |
| **trimesh** | Mesh manipulation | Pure Python + manifold3d | Lightweight, booleans, analysis, repair, STL I/O | Mesh-only (no BREP), imprecise | ✅ Working |
| **OpenSCAD** | CSG modeling | CGAL | Solid booleans, great for mechanical parts | Separate binary needed, own language | ❌ Not installed |
| **SolidPython** | Python→OpenSCAD | CGAL (via OpenSCAD) | Python syntax for OpenSCAD | Still needs OpenSCAD binary | ❌ Not installed |
| **numpy-stl** | STL I/O | NumPy | Fast STL read/write, low-level control | No modeling, just I/O | ✅ Working |

### trimesh — What We Have (and underuse)

trimesh is more powerful than we've been using. Key capabilities:

```python
import trimesh

# === Primitives ===
box = trimesh.creation.box(extents=[20, 20, 5])
cyl = trimesh.creation.cylinder(radius=3, height=10)
sphere = trimesh.creation.icosphere(radius=5)
cone = trimesh.creation.cone(radius=5, height=10)
torus = trimesh.creation.torus(major_radius=10, minor_radius=2)
capsule = trimesh.creation.capsule(radius=3, height=10)
annulus = trimesh.creation.annulus(r_min=3, r_max=5, height=2)

# === Booleans (needs manifold3d) ===
result = trimesh.boolean.difference([box, cyl])  # box minus cylinder
result = trimesh.boolean.union([box, cyl])
result = trimesh.boolean.intersection([box, cyl])

# === Extrusion ===
from shapely.geometry import Polygon
polygon = Polygon([(0,0), (10,0), (10,10), (5,15), (0,10)])
mesh = trimesh.creation.extrude_polygon(polygon, height=5)

# === Revolution ===
# Revolve a 2D profile around an axis
import numpy as np
linestring = np.array([[0,0], [1,0], [1,1], [0.5,1.5], [0,1.5]])
mesh = trimesh.creation.revolve(linestring, sections=64)

# === Sweep ===
# Sweep a polygon along a path
# trimesh.creation.sweep_polygon(polygon, path)

# === Mesh Analysis ===
mesh = trimesh.creation.box(extents=[10, 10, 10])
print(f"Watertight: {mesh.is_watertight}")
print(f"Volume: {mesh.is_volume}")
print(f"Manifold: {mesh.body_count}")
print(f"Bounds: {mesh.bounds}")
print(f"Center of mass: {mesh.center_mass}")
print(f"Volume: {mesh.volume}")
print(f"Surface area: {mesh.area}")

# === Mesh Repair ===
mesh.fill_holes()
mesh.fix_normals()
trimesh.repair.fix_inversion(mesh)
trimesh.repair.fix_normals(mesh)
trimesh.repair.fix_winding(mesh)

# === Transforms ===
mesh.apply_translation([10, 0, 0])
mesh.apply_scale(2.0)
# Rotation via 4x4 matrix
T = trimesh.transformations.rotation_matrix(np.radians(45), [0, 0, 1])
mesh.apply_transform(T)

# === Export ===
mesh.export('output.stl')
mesh.export('output.obj')
mesh.export('output.ply')
mesh.export('output.3mf')  # if lib3mf available
```

### CadQuery — The Gold Standard (when libGL is available)

```python
import cadquery as cq

# Simple parametric box with hole
result = (
    cq.Workplane("XY")
    .box(20, 20, 5)
    .faces(">Z")        # select top face
    .hole(5)             # drill 5mm hole
)

# Pillow block bearing mount
length, height, diam, thickness, padding = 30.0, 40.0, 22.0, 10.0, 8.0
result = (
    cq.Workplane("XY")
    .box(length, height, thickness)
    .faces(">Z").workplane().hole(diam)
    .faces(">Z").workplane()
    .rect(length - padding, height - padding, forConstruction=True)
    .vertices()
    .cboreHole(2.4, 4.4, 2.1)  # counterbore holes
)

# Export
cq.exporters.export(result, "part.step")  # STEP (exact)
cq.exporters.export(result, "part.stl")   # STL (mesh)
cq.exporters.export(result, "part.3mf")   # 3MF
```

### build123d — Modern CadQuery Alternative

```python
from build123d import *

# Same box with hole, cleaner syntax
with BuildPart() as part:
    Box(20, 20, 5)
    with Locations((0, 0, 2.5)):
        Hole(2.5, 5)

# Fillet edges
with BuildPart() as part:
    Box(20, 20, 5)
    fillet(part.edges(), radius=1)

# Export
part.part.export_step("part.step")
part.part.export_stl("part.stl")
```

---

## 6. Best Practices for G1's 3D Modeling Pipeline

### Current Workflow (trimesh-based)
1. Create geometry with trimesh primitives + booleans
2. Validate: `mesh.is_watertight`, `mesh.is_volume`
3. Repair if needed: `fill_holes()`, `fix_normals()`
4. Export STL
5. Generate G-code with custom slicer logic

### Ideal Workflow (when CadQuery/build123d work)
1. Design in CadQuery/build123d (exact BREP geometry)
2. Export STEP for archival (lossless)
3. Export STL/3MF for slicing
4. Slice with PrusaSlicer CLI or custom G-code

### Design Tips
- **Start with 2D sketches**, extrude to 3D (how real CAD works)
- **Use parameters** — never hardcode dimensions, use variables
- **Boolean subtract** for holes, don't try to model holes directly in mesh
- **Check watertight** before every export
- **Add fillets/chamfers** to reduce stress concentrations and improve printability
- **Orient for printing** — consider layer direction during design

---

## 7. Fixing CadQuery/build123d

Both packages are installed but need `libGL.so.1` (OpenGL). To fix:

```bash
# Need root access to install:
sudo apt-get install -y libgl1-mesa-glx
# Or on newer systems:
sudo apt-get install -y libgl1
```

Once libGL is available, both CadQuery and build123d will work, giving us:
- Exact BREP geometry (no triangle approximation)
- STEP file export (industry standard)
- Proper parametric modeling
- Fillets, chamfers, lofts, sweeps — real CAD operations

---

## 8. Resources

- [CadQuery Docs](https://cadquery.readthedocs.io/)
- [build123d Docs](https://build123d.readthedocs.io/)
- [trimesh Docs](https://trimesh.org/)
- [3MF Specification](https://3mf.io/)
- [Manifold (boolean engine)](https://github.com/elalish/manifold)
- [OpenCascade](https://www.opencascade.com/) — The kernel behind CadQuery/build123d

---

*Last updated: 2026-02-11*
