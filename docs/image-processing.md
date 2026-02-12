# Image Processing for 3D Modeling - Photo to 3D

## Problem Solved
Previously: All 3D models were hardcoded geometry (e.g., cockle shell ribs=26, specific dome curve)
Now: Extract dimensions directly from photos using computer vision

## Pipeline: Photo → Dimensions → 3D Model

### Step 1: Ruler Calibration
- Place a ruler (with known length) in the photo alongside the object
- Let `DimensionExtractor` auto-detect the ruler or specify its region
- System learns: X pixels = Y mm

### Step 2: Object Detection
- Convert image to HSV color space
- Segment foreground (object) from background (light background assumed)
- Find contours and bounding box

### Step 3: Dimension Extraction
- Width (mm) = bounding box width (pixels) / pixels per mm
- Length (mm) = bounding box height (pixels) / pixels per mm
- Depth (mm) = estimated from shading (darker = deeper, rough heuristic)

### Step 4: 3D Model Generation
Once dimensions extracted, build 3D geometry:
```python
dimensions = extractor.extract_object_dimensions()  # (width, length, depth)
shell = ParametricPart.generate_shell(*dimensions)  # Returns STL mesh
```

## Depth Estimation Methods

### Single Image (Current)
- Brightness analysis: darker regions suggest depth/curvature
- Fast but approximate (~20% error typical)
- Works well for: shells, organic shapes, objects with shadows

### Multi-View (Future)
- Two photos from different angles + camera baseline
- Requires feature matching + triangulation
- Much more accurate but needs calibration

### Structured Light (Future)
- Project stripe pattern, capture shadows
- Requires special setup

### Photogrammetry (Future)
- Many photos + SfM (Structure from Motion)
- Industrial quality but slow

## Limitations & Known Issues

1. **Background assumption** - Works best on light, uniform backgrounds
2. **Ruler requirement** - Must include a reference scale in photo
3. **Depth uncertainty** - Single-image depth is rough (±20%)
4. **Occlusion** - Hidden parts won't be detected
5. **Irregular shapes** - Very asymmetric objects may not mesh well

## Code Example

```python
from lib.image_processor import DimensionExtractor

# Load photo with ruler visible
extractor = DimensionExtractor("cockle_shell.jpg", ruler_length_mm=100)

# Auto-detect or manually specify ruler region
extractor.calibrate_ruler()  # Auto-detect

# Extract dimensions
width, length, depth = extractor.extract_object_dimensions()
# Result: (65.2, 58.1, 18.3) mm

# Generate 3D model
from lib.parametric_cad import ParametricPart
shell = ParametricPart.parametric_shell(
    width=width, 
    length=length, 
    depth=depth,
    ribs=26
)
shell.export("cockleshell_from_photo.stl")
```

## Future Improvements

- [ ] Machine learning classifier for object type (shell, cone, box)
- [ ] Stereo vision for accurate depth
- [ ] Integrated photogrammetry
- [ ] Automatic ruler detection + labeling
- [ ] Point cloud generation + surface reconstruction
