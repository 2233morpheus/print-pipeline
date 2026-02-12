# Multi-Color Printing on Ender 3 V2

## Overview
The Ender 3 V2 is a single-extruder printer, but several techniques enable multi-color prints.

## Technique 1: M600 Filament Change (Best for Ender 3)

### How It Works
- Insert `M600` G-code command at specific layer heights
- Printer pauses, beeps, moves head aside
- You swap filament manually, resume print
- Each color is a Z-range (layers)

### G-code Example
```gcode
; Layer 20 - switch to red
M600 ; Filament change
; Continue printing...
```

### G1 Implementation
```python
from lib.multimateria_printing import MultiMaterialPrinting

mmp = MultiMaterialPrinting()
gcode = mmp.generate_m600_gcode(
    mesh, 
    color_changes={
        5.0: "white",    # Z=5mm switch to white
        15.0: "red",     # Z=15mm switch to red
        25.0: "blue",    # Z=25mm switch to blue
    }
)
```

### Tips
- Plan color boundaries at flat horizontal surfaces
- Allow 2-3 layers of transition (purge old color)
- Keep changes to 3-5 max (manual effort)
- Nozzle temp may need adjustment between materials

## Technique 2: Color Mixing via Gradient
- Load two colors of filament spliced together
- Creates gradient effects along Z
- Tools: Palette/Mosaic splicer, or manual heat-splice

## Technique 3: Painting Specific Layers
- Pause at key layers
- Paint exposed surface with acrylic
- Resume printing (next layers cover painted area partially)
- Good for embedded colored features

## Technique 4: Multi-Part Assembly
- Print each color as separate STL
- Design interlocking features (snap-fit, press-fit, dovetail)
- Assemble after printing
- **Most reliable multi-color method**

### G1 Implementation
```python
from lib.parametric_cad import PartAssembly

asm = PartAssembly("multi_color_sign")
asm.add_part("background", bg_mesh)    # Print in white
asm.add_part("letters", text_mesh)      # Print in black
asm.add_part("border", border_mesh)     # Print in red
```

## Technique 5: Ironing with Different Colors
- Print base layer normally
- Swap filament
- Use ironing pass (G-code) on top surface only
- Thin color layer on top

## Comparison Table

| Technique | Colors | Effort | Quality | Ender 3 Compatible |
|-----------|--------|--------|---------|-------------------|
| M600 filament change | 2-5 | Medium | Good | ✅ Yes (stock) |
| Filament splicing | 2 (gradient) | High | Good | ✅ Yes |
| Multi-part assembly | Unlimited | Medium | Excellent | ✅ Yes |
| Paint between layers | 2-3 | High | Variable | ✅ Yes |
| Top-surface ironing | 2 | Low | Good | ✅ Yes |
| MMU/ERCF upgrade | 4-8 | Low (after setup) | Good | ⚠️ Mod needed |

## Recommended Workflow for Ender 3 V2
1. **Simple 2-color:** M600 at the right Z height
2. **Complex multi-color:** Split into parts, print separately, assemble
3. **Artistic:** Paint + clear coat post-processing
4. **Future upgrade:** Add ERCF (Enraged Rabbit Carrot Feeder) for 4+ colors

## Firmware Notes
- Marlin M600 is enabled by default on most Ender 3 V2 firmware
- If M600 doesn't work: enable `ADVANCED_PAUSE_FEATURE` in Marlin config
- Alternative: Use `M0` (unconditional stop) — requires button press to resume
