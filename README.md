# G1 Print Pipeline

> A Python toolkit for 3D print optimization: from design to G-code with FEM analysis, ML-driven material selection, and advanced slicing.

![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)
![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)

## What It Does

G1 takes a 3D model (or even a photo) and produces optimized, print-ready G-code. Along the way it can:

- **Analyze stress** with a finite element solver to find weak points
- **Optimize orientation** using genetic algorithms to minimize supports and maximize strength
- **Select materials** with an ML system that learns from your print history
- **Generate advanced G-code** with tree supports, gyroid infill, and variable layer heights
- **Reconstruct 3D models** from photos (stereo vision or single-image depth estimation)
- **Predict print quality** before you waste filament

## Architecture

```
Photo/CAD/STL
     |
     v
[Mesh Processing] --> [FEM Stress Analysis] --> [Orientation Optimizer]
     |                                                |
     v                                                v
[Material Selection (ML)] --> [Advanced Slicer] --> [G-code]
     |                            |
     v                            v
[Quality Prediction]     [Tree Supports + Gyroid Infill]
```

## Modules

### Core
| Module | Description |
|---|---|
| `model_builder.py` | Mesh primitives, booleans (union/diff/intersect), revolve, loft, shell |
| `parametric_cad.py` | Part families, design tables, assemblies, circular/linear arrays |
| `mesh_optimization.py` | Decimation, manifold repair, print orientation, bed centering |
| `materials.py` | Material property database (PLA, PETG, ABS, TPU, Nylon, etc.) |

### Analysis
| Module | Description |
|---|---|
| `fem_solver.py` | Linear elasticity FEM with sparse matrices, von Mises stress, safety factors |
| `fea.py` | Practical stress estimation, orientation recommendations, cost estimator |
| `tolerance.py` | ISO 286 tolerances, snap-fit calculator, stack-up analysis, shrinkage compensation |
| `quality_predictor.py` | ML-based print success prediction with risk scoring |

### Optimization
| Module | Description |
|---|---|
| `design_optimizer.py` | Learning database, ML material selector, cost calculator |
| `genetic_algorithm.py` | Multi-objective orientation optimization (supports vs strength vs time) |
| `reinforcement_learning.py` | Q-learning agent that improves material selection over time |
| `design_variations.py` | Parameter sweeps, random variants, objective-driven generation |

### Vision
| Module | Description |
|---|---|
| `photo_to_3d.py` | Heightmap, silhouette, revolution, and lithophane modes |
| `stereo_vision.py` | Stereo triangulation, disparity maps, point cloud reconstruction |
| `image_processor.py` | Dimension extraction from photos with calibration |
| `renderer_v2.py` | Software rasterizer with Phong shading and shadow mapping |

### Slicing
| Module | Description |
|---|---|
| `slicer_v2.py` | Adaptive layers, honeycomb/gyroid infill, retraction, fan control |
| `advanced_slicing.py` | Tree support generation, variable layer height, gyroid math |
| `gcode_enhanced.py` | Overhang detection, variable layers, gyroid infill patterns |
| `full_pipeline.py` | End-to-end: input -> material -> mesh -> FEM -> slice -> G-code |

## Quick Start

```bash
git clone https://github.com/2233morpheus/print-pipeline.git
cd print-pipeline
pip install -r requirements.txt
```

### Generate a part and slice it

```python
from g1.core.model_builder import create_cylinder, export_stl
from g1.analysis.fem_solver import SimpleFEM
from g1.slicing.slicer_v2 import slice_mesh, ENDER3_PLA_V2

# Create a hollow cylinder
mesh = create_cylinder(outer_radius=20, inner_radius=10, height=50)

# Analyze stress
fem = SimpleFEM(mesh)
results = fem.analyze(load_force=50)
print(f"Safety factor: {results.safety_factor:.1f}x")

# Slice for Ender 3
gcode = slice_mesh(mesh, ENDER3_PLA_V2, "output/part.gcode")
print(f"Estimated print time: {gcode.time_estimate}")
```

### Photo to 3D model

```python
from g1.vision.photo_to_3d import photo_to_mesh

mesh = photo_to_mesh("photo.jpg", mode="heightmap")
mesh.export("output/from_photo.stl")
```

### Optimize orientation with genetic algorithm

```python
from g1.optimization.genetic_algorithm import OrientationOptimizer

optimizer = OrientationOptimizer(mesh)
best = optimizer.evolve(generations=50)
print(f"Best orientation: {best.rotation} (score: {best.fitness:.2f})")
```

## Printer Support

Built for **Creality Ender 3 V2** (220x220x250mm) but profiles are configurable:

```python
from g1.slicing.slicer_v2 import PrintProfile

my_printer = PrintProfile(
    name="My Printer",
    bed_x=300, bed_y=300, bed_z=400,
    nozzle_dia=0.4,
    layer_height=0.2,
    nozzle_temp=200,
    bed_temp=60,
)
```

## Documentation

Comprehensive guides in [`docs/`](docs/):

- [Materials Guide](docs/materials-guide.md) - PLA, PETG, ABS, TPU, Nylon and more
- [Design for 3D Printing](docs/design-for-printing.md) - Tolerances, wall thickness, snap fits
- [Advanced Slicing](docs/advanced-slicing.md) - Variable layers, tree supports, infill patterns
- [FEM Analysis](docs/expert-fem-guide.md) - Stress analysis theory and implementation
- [Photo to 3D](docs/expert-stereo-vision.md) - Stereo vision and depth reconstruction
- [Quick Reference](docs/quick-reference.md) - One-page cheat sheet

## Tech Stack

- **Python 3.11+**
- **trimesh** - Mesh processing
- **manifold3d** - Boolean operations
- **numpy/scipy** - Linear algebra, sparse FEM solver
- **scikit-image** - Contour extraction, marching squares
- **matplotlib** - Visualization fallback
- **Pillow** - Image processing
- [ ] Automated print monitoring and alerts
- [ ] Timelapse recording

## License

MIT License. See [LICENSE](LICENSE).
---

**Built by Khaled, part of the Lightyear project**

Lightyear is an end-to-end photo-to-3D printing platform combining design, optimization, monitoring, and remote control into one seamless workflow.

- [lightyear](https://github.com/2233morpheus/lightyear) — User-facing pipeline
- [print-pipeline](https://github.com/2233morpheus/print-pipeline) — Design & optimization
- [print-monitor](https://github.com/2233morpheus/print-monitor) — AI failure detection
- [octoprint-remote](https://github.com/2233morpheus/octoprint-remote) — Remote infrastructure
## Author

**Khaled Elmajed** ([@2233morpheus](https://github.com/2233morpheus))

Use Control + Shift + m to toggle the tab key moving focus. Alternatively, use esc then tab to move to the next interactive element on the page.
Attach files by dragging & dropping, selecting or pasting them.



## License

MIT License. See [LICENSE](LICENSE).

## Author

**Khaled Elmajed** ([@2233morpheus](https://github.com/2233morpheus))

Built with [G1 Maker Agent](https://github.com/2233morpheus) - an AI-powered 3D printing assistant.
