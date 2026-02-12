# G1 Quick Reference Card - Print It Out!

## Ender 3 V2 Standard Settings

| Setting | PLA | PETG | ABS |
|---------|-----|------|-----|
| Nozzle Temp | 200°C | 230°C | 240°C |
| Bed Temp | 60°C | 80°C | 100°C |
| Layer Height | 0.2mm | 0.2mm | 0.2mm |
| Print Speed | 50 mm/s | 45 mm/s | 40 mm/s |
| Infill | 20% | 20% | 20% |
| Fan | On (layer 2+) | 50% | Off |
| Retraction | 6mm @ 25mm/s | 5mm @ 25mm/s | 5mm @ 20mm/s |

## Pre-Print Checklist

- [ ] Bed is level (paper test)
- [ ] Nozzle is clean (brass brush)
- [ ] Bed is clean (isopropyl alcohol)
- [ ] Filament is dry (if wet, heat 60°C for 4 hours)
- [ ] Model fits on bed
- [ ] Supports enabled if needed (>45° angles)
- [ ] Slicing profile correct

## Top 5 Most Common Issues

### 1. Won't Stick to Bed
- Relevel bed precisely (paper test)
- Increase bed temp +5°C
- Clean nozzle (brass brush)
- Slow first layer speed to 20 mm/s

### 2. Stringing Between Parts
- Check retraction: 6mm @ 25 mm/s ✓
- Lower nozzle temp -5°C
- Increase travel speed (150 mm/s)
- Enable Z-hop (0.2mm)

### 3. Delaminating (Layers Separate)
- Increase bed temp +5°C
- Lower nozzle temp -5°C
- Slow down (40 mm/s)
- Check Z-axis isn't loose

### 4. Warping Corners (Curling Edges)
- Increase bed temp +10°C
- Turn OFF fan for first 10 layers
- Add brim (adhesion border)
- Use 40 mm/s speed

### 5. Nozzle Jam (No Extrusion)
- Heat to 200°C, remove filament
- Clean nozzle with needle/brass brush
- Reload filament, test extrusion
- Don't leave nozzle hot >30 min unused

## Post-Print Checklist

- [ ] Supports removed
- [ ] Part cooled to room temp
- [ ] Sand rough edges (120 grit if needed)
- [ ] Inspect for defects
- [ ] Measure critical dimensions

## Quick Fixes (Before Reprinting)

| Problem | Quick Fix |
|---------|-----------|
| Rough layer lines | Sand 120→220→400 grit |
| Missing piece | Reprint just that section + glue |
| Stringing | Trim with knife, light sand |
| Support damage | Sand smooth, might need filler |
| Warped part | Heat & press flat, cool under weight |

## When to Reprint

- Critical dimension off >1mm
- Major structural crack
- Print incomplete mid-job
- Safety-critical application

## Material Properties Quick Guide

| Material | Strength | Flexibility | Temp | Ease | Cost |
|----------|----------|-------------|------|------|------|
| **PLA** | Low | Brittle | 60°C | ★★★★★ | ★★★★★ |
| **PETG** | Med | OK | 80°C | ★★★★ | ★★★★ |
| **ABS** | High | Flexible | 100°C | ★★★ | ★★★ |
| **Nylon** | V.High | Very Flex | 120°C | ★★ | ★★ |
| **TPU** | Med | V.Flex | 80°C | ★★ | ★★ |

*★ = Easy/Cheap, ☆ = Hard/Expensive*

## Design Rules for Ender 3 V2

- Max XY size: 220 x 220 mm
- Max Z height: 250 mm
- Min wall thickness: 1mm (but 1.2mm safer)
- Min feature size: 0.8mm diameter
- Holes: H7 tolerance (±0.025mm for 10mm)
- Overhangs: Supports needed >45°
- Snap fits: Beam thickness 1-2mm, length 10-20mm

## Print Time Estimate

**~10 mm³/minute** at 20% infill
- 100mm × 100mm × 10mm (100 cm³) = ~1000 min = **16 hours**
- 50mm × 50mm × 50mm (125 cm³) = ~1250 min = **21 hours**
- 20mm cylinder, 50mm tall = ~3 cm³ = **18 minutes**

## Filament Estimate

**1.24 g/cm³** density for PLA
- 50 g roll = 40 cm³ (~400 mm³)
- 250 g roll = 200 cm³ (~2000 mm³)
- 1 kg roll = 800 cm³ (~8000 mm³)

## Emergency Contacts (Troubleshooting)

**Nozzle jam?** → Heat 200°C, pull filament hard, clean with needle
**Bed won't level?** → Relevel all 4 corners, use paper test
**Extruder skipping (clicking)?** → Clean nozzle, check filament path
**Hotend overheating?** → Check cooling fan runs at >50% on layer 2+
**No extrusion?** → Prime nozzle: manually extrude 50mm filament first

## Pro Tip of the Day

**Layer adhesion is the #1 failure mode.** A perfectly printed model that delaminates is worse than a rough surface finish. If in doubt, increase bed temp and slow down.

---

**Print this card and keep it at your printer! Updates monthly.**
