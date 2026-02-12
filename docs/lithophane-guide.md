# Lithophane Generation Guide

## What is a Lithophane?
A lithophane is a thin 3D printed panel where image detail is encoded in wall thickness. When backlit (lamp, window, LED), light passes through thin areas (bright pixels) and is blocked by thick areas (dark pixels), revealing a detailed grayscale image.

## How It Works
- **Dark pixel** → thick wall (2.5-3.0mm) → blocks light → appears dark
- **Bright pixel** → thin wall (0.4-0.8mm) → transmits light → appears bright
- Result: photographic detail visible when illuminated from behind

## G1 Automated Pipeline

### Generate a Lithophane
```python
from lib.photo_to_3d import lithophane_from_photo

mesh, info = lithophane_from_photo(
    "family_photo.jpg",
    "output/stl/family_litho.stl",
    width_mm=120,          # Physical width
    max_thickness=3.0,     # Dark areas
    min_thickness=0.4,     # Bright areas  
    resolution=200,        # Detail level
)
print(info)
```

### Output Info
```
{
    'width_mm': 120,
    'height_mm': 90,
    'thickness_range': '0.4-3.0mm',
    'print_orientation': 'vertical (standing up) for best detail',
    'recommended_settings': {
        'layer_height': 0.12,
        'infill': '100%',
        'walls': 1,
        'material': 'white PLA or natural PLA',
        'speed': '30mm/s'
    }
}
```

## Print Settings (Ender 3 V2)

### Critical Settings
| Parameter | Value | Why |
|-----------|-------|-----|
| Layer height | 0.12mm | Maximum detail |
| Infill | 100% | Solid for light transmission |
| Walls | 1-2 | Thickness IS the image |
| Material | White/Natural PLA | Best light transmission |
| Speed | 25-30mm/s | Quality over speed |
| Nozzle temp | 200-210°C | Good layer adhesion |
| Bed temp | 60°C | Standard PLA |
| Cooling | 100% | Prevent warping |

### Print Orientation
- **ALWAYS print vertically** (standing up on edge)
- Horizontal printing creates visible layer lines in the image
- Vertical: layers run across the image = smooth appearance
- Add a brim (5mm) for bed adhesion

### Frame/Stand
- Add 2-3mm frame around edges for structural support
- Design a stand or use poster tack to mount
- LED strip behind for illumination

## Photo Preparation Tips
1. **High contrast works best** — boost contrast in photo editor
2. **Convert to grayscale first** to preview result
3. **Crop tight** — remove unnecessary background
4. **Faces:** ensure good lighting, clear features
5. **Resolution:** 150-300 pixels across is sufficient (0.4mm nozzle limit)

## Advanced Techniques

### Curved Lithophane
Wrap the lithophane around a cylinder for lamp shades:
```python
# After generating flat lithophane, bend it
import numpy as np
radius = width_mm / (2 * np.pi)  # Full wrap
for v in mesh.vertices:
    angle = v[0] / radius
    v[0] = radius * np.cos(angle)
    v[1] = radius * np.sin(angle)
```

### Lithophane Lamp
- Print 4 panels (4 photos)
- Assemble into box shape
- LED tea light inside
- Great gift!

### Negative Lithophane
- Invert: thick = bright, thin = dark
- View by reflected light instead of transmitted
- Works without backlighting

## Troubleshooting
| Problem | Cause | Fix |
|---------|-------|-----|
| Image too dark | Max thickness too high | Reduce to 2.5mm |
| No detail visible | Resolution too low | Increase to 200+ |
| Breaks easily | Min thickness too low | Increase to 0.6mm |
| Layer lines visible | Printed flat | Print vertically |
| Warping | Poor adhesion | Add brim, use glue stick |
| Blurry image | Photo too low-res | Use higher res source |

## Material Comparison
| Material | Transmission | Detail | Durability |
|----------|-------------|--------|------------|
| White PLA | ★★★★★ | ★★★★★ | ★★★ |
| Natural PLA | ★★★★ | ★★★★ | ★★★ |
| White PETG | ★★★★ | ★★★ | ★★★★★ |
| Clear PETG | ★★★ | ★★ | ★★★★★ |
| ABS | ★★ | ★★★ | ★★★★ |
