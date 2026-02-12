# Texture Mapping on 3D Printed Surfaces

## Overview
Texture mapping in 3D printing encodes surface detail (color, pattern, relief) directly into the printed object. Unlike screen rendering, physical textures must be expressed through geometry or multi-material techniques.

## Techniques

### 1. Geometric Texture (Relief/Emboss)
Convert texture images to height displacement on mesh surface.
- **How:** UV-map texture → displace vertices along normals by pixel brightness
- **Resolution:** Limited by nozzle size (0.4mm = ~0.4mm minimum feature)
- **Best for:** Logos, text, decorative patterns
- **Implementation:**
```python
for v, uv in zip(vertices, uv_coords):
    pixel = texture_image[int(uv[1] * h), int(uv[0] * w)]
    v += normal * pixel * max_displacement
```

### 2. Lithophane Textures
Encode grayscale images in wall thickness. When backlit, light transmission reveals the image.
- **Thickness range:** 0.4mm (bright) to 3mm (dark)
- **Material:** White PLA, natural PLA
- **Layer height:** 0.12mm for detail
- **Print orientation:** Vertical for best quality
- **G1 has:** `lib/photo_to_3d.py::lithophane_from_photo()`

### 3. Color Textures via Filament Changes (M600)
- Pause at specific layers to swap filament color
- Plan color regions by Z-height
- Works on stock Ender 3 V2 (Marlin M600 support)
- Best for: flat color regions, layered designs

### 4. Painting/Hydrographic Transfer (Post-Processing)
- **Spray paint + stencil:** Manual but high quality
- **Hydro dipping:** Dip printed part in water with floating ink film
- **UV-curing paint:** For durable finishes
- **Vinyl wrap:** For smooth surfaces

### 5. Multi-Material Texture (MMU)
- Prusa MMU, ERCF, or manual filament swapping
- Encode texture as per-region material assignments
- G1 module: `lib/multimateria_printing.py`

### 6. Surface Finish Techniques
| Technique | Resolution | Effort | Durability |
|-----------|-----------|--------|------------|
| Geometric relief | ~0.5mm | Low (automated) | Excellent |
| Lithophane | ~0.3mm | Low (automated) | Good |
| M600 color swap | Per-layer | Medium | Excellent |
| Paint/stencil | ~0.1mm | High | Moderate |
| Hydro dip | Photo-quality | Medium | Good |
| Vinyl wrap | Photo-quality | Medium | Moderate |

## Ender 3 V2 Recommendations
1. **Easiest:** Geometric relief (G1 can automate)
2. **Best quality:** Lithophane (G1 can automate)
3. **Color without MMU:** M600 filament change (G1 can generate G-code)
4. **Photo-realistic:** Hydro dip post-processing

## G1 Pipeline Integration
```python
from lib.photo_to_3d import lithophane_from_photo, photo_to_3d, PhotoConfig

# Relief texture
mesh, info = photo_to_3d("texture.png", "relief.stl", PhotoConfig(mode="heightmap", max_depth=1.5))

# Lithophane
mesh, info = lithophane_from_photo("photo.jpg", "litho.stl", width_mm=120)
```
