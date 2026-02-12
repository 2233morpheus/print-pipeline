# 3D Print Troubleshooting Quick Reference

Use this to diagnose and fix common printing issues.

## Pre-Print Checklist

- [ ] Bed is clean and level (paper test or BLTouch)
- [ ] Nozzle is clean (no old plastic clogging)
- [ ] Bed adhesion surface is in good condition
- [ ] Filament is dry (PLA/PETG can be hygroscopic)
- [ ] Nozzle temp correct for material (200°C PLA, 230°C PETG)
- [ ] Bed temp correct (60°C PLA, 80°C PETG)
- [ ] Slicing settings sensible (layer height, infill %)
- [ ] Print fits on bed with margin
- [ ] No old debris in nozzle path

---

## Common Issues & Fixes

### Issue: First Layer Won't Stick

**Symptom:** Plastic doesn't adhere to bed, curls up, nozzle rams into it

**Check (in order):**
1. Bed is LEVEL - use paper test or BLTouch calibration
   - Fix: Relevel bed, adjust Z-offset
2. Nozzle is clean - residue blocks flow
   - Fix: Heat nozzle to 200°C, wipe with brass brush
3. Bed is dirty - dust, old plastic, grease
   - Fix: Clean with isopropyl alcohol (90%+), dry completely
4. First layer temp too low
   - Fix: Increase bed temp (try +5°C)
5. Print speed too fast
   - Fix: Reduce first layer speed to 20 mm/s (vs 50+ for higher layers)
6. Nozzle diameter mismatch in slicer
   - Fix: Verify 0.4mm nozzle setting in Cura/PrusaSlicer

**If still fails:**
- Try textured print bed surface (PEI sheet, BuildTak)
- Apply bed adhesive: hairspray, glue stick, or Magigoo

---

### Issue: Rough, Stringing Between Parts

**Symptom:** Thin strings of plastic between separate parts, rough surface

**Causes:**
- Retraction not working (nozzle too hot, retraction speed wrong)
- Print temp too high (plastic too runny)
- Travel speed too slow

**Fixes (in order):**
1. Check retraction settings (should retract 6mm at 25-30 mm/s for Bowden):
   ```
   Retraction distance: 6mm
   Retraction speed: 25 mm/s
   Z-hop: 0.2mm (lift nozzle slightly on retract)
   ```
2. Lower print temp by 5°C
3. Increase travel speed (150 mm/s is good, max 200 mm/s)
4. Enable "Wipe" (nozzle wipes against wall before travel)

**If still bad:**
- Increase retraction distance to 7-8mm
- Check nozzle isn't clogged (residue causes resistance)

---

### Issue: Parts Delaminating (Layers Separating)

**Symptom:** Layers peel apart, print is weak, pieces flake off

**Causes:**
- Bed temp too low (layers don't bond well)
- Nozzle too hot (plastic too thin, weak layer)
- Print speed too fast (no time for layers to fuse)

**Fixes:**
1. Increase bed temp: +5°C for PLA (try 65°C), +10°C for PETG (try 90°C)
2. Lower nozzle temp: -5°C at a time (200°C → 195°C)
3. Reduce print speed: 40 mm/s instead of 60 mm/s
4. Check Z-axis binding or unstable gantry (mechanical issue)

**If still fails:**
- Verify Z-offset is correct (nozzle should squish slightly on first layer)
- Check for vibration (loose belts, bearings)

---

### Issue: Warping/Curling Corners (Especially Large Prints)

**Symptom:** Print edges curl up during print, loses adhesion

**Causes:**
- Bed temp too low (plastic cools, contracts)
- Cooling fan on too early/high
- Large prints with thin walls

**Fixes:**
1. Increase bed temp (+10°C)
2. Turn OFF cooling fan for first 5-10 layers
3. Print slower (30-40 mm/s)
4. Add brim or raft (sacrificial edge for adhesion)
5. Enclose printer (reduce drafts, maintain warmth)

**If still warps:**
- Design with thicker walls (≥1.2mm minimum)
- Add corner braces in CAD
- Print multiple objects at once (distribute heat)

---

### Issue: Nozzle Jams / Clogs

**Symptom:** No extrusion or very weak extrusion, clicking sound from extruder

**Fixes (emergency):**
1. Heat nozzle to 200°C
2. Loosen hot end (if possible without disturbing calibration)
3. Remove filament (pull hard)
4. Clean nozzle tip with brass brush or tiny needle
5. Insert needle/wire into nozzle tip to clear pathway
6. Reload filament, test extrusion

**Prevention:**
- Don't leave nozzle hot for >30 minutes idle (plastic degrades, carbonizes)
- Keep nozzle clean (daily swipe with brush)
- Use dry filament (moisture + heat = clogging)
- Don't exceed temp for material (200°C max for PLA)

---

### Issue: Elephant's Foot (Bottom Layers Too Wide)

**Symptom:** First few layers bulge out, wider than designed

**Causes:**
- Bed level too close (squishing plastic)
- First layer extrusion multiplier too high
- Bed temp too hot

**Fixes:**
1. Re-level bed (paper test, ensure consistent spacing)
2. Adjust Z-offset (move nozzle up 0.1-0.2mm)
3. Reduce first layer extrusion: in Cura, "First Layer Line Width" = 100-110% (not 120%+)
4. Lower bed temp slightly

---

### Issue: Weak Infill, Parts Break Under Load

**Symptom:** Print looks OK but breaks easily, hollow sound

**Causes:**
- Infill % too low (15% is weak for load-bearing)
- Infill type wrong (grid weaker than gyroid)
- Wall count too low

**Fixes:**
1. Increase infill %: Use 20-30% for average, 40%+ for strong parts
2. Change infill pattern: Gyroid > Grid > Lines (stronger to weaker)
3. Add more walls: 3-4 walls minimum, 5-6 for structural parts
4. Verify print completed (didn't run out of filament mid-print)

---

### Issue: Supports Hard to Remove / Damage Model

**Symptom:** Supports leave deep scars or won't come off

**Causes:**
- Support settings wrong (too much contact area)
- Filament different than model (different adhesion)

**Fixes:**
1. In slicer, set "Support Angle" to 50°+ (overhangs only)
2. Use "Support Interface": separate weaker layer between support and model
3. Try support breakaway or water-soluble filament (HIPS, PVA)
4. Print supports slightly lower density (40-50%)

**Removal:**
- Twisting motion (not pulling straight)
- Needle/pick to pry open gaps
- Hot water on breakaway supports
- Sand any scars smooth after removal

---

### Issue: Layer Lines Too Visible

**Symptom:** Ridged, stepped appearance, ugly for cosmetic prints

**Causes:**
- Layer height too large (0.3mm+ shows lines)
- Insufficient surface smoothing

**Fixes:**
1. Reduce layer height: 0.1mm or 0.15mm instead of 0.2mm (slower print)
2. Post-process: Sand with 120→220→400 grit
3. Prime and paint for smoothest finish
4. Use thinner nozzle (0.2mm nozzle can do 0.1mm layers)

---

### Issue: Filament Runout Mid-Print

**Symptom:** Print stops mid-job, last part is missing

**Causes:**
- Didn't check filament length before starting
- Filament tangled/stuck

**Fixes (prevention):**
1. Check remaining filament (weigh, or visual check)
2. Keep spare filament loaded (weighed and ready)
3. Use M600 filament change gcode command (pause print for reload)

**If happened:**
- Print is ruined if critical part missing
- Can sometimes resume if you know exact layer it stopped
- For future: use smaller filament spool or add filament runout sensor

---

## Print Quality Grading Scale

**A+ (Excellent)**
- No stringing, smooth surface, perfect dimensions
- Ready to use, minimal post-processing

**A (Good)**
- Some minor stringing, slight layer lines
- Functional, light sanding recommended

**B (Acceptable)**
- Visible stringing, moderate layer lines, size within ±0.5mm
- Works but needs post-processing for cosmetics

**C (Poor)**
- Heavy stringing, delaminating, dimensional errors
- Needs significant repair or reprint

**F (Failed)**
- Incomplete print, severe defects, unusable
- Reprint required

---

## Quick Diagnosis Flowchart

```
Print failed to stick?
├─ YES → Relevel bed + clean nozzle + increase bed temp
└─ NO → Continue

Lots of stringing?
├─ YES → Fix retraction (6mm @ 25mm/s) + lower temp
└─ NO → Continue

Layers separating / weak?
├─ YES → Increase bed temp + lower nozzle temp + slower speed
└─ NO → Continue

Parts too rough?
├─ YES → Sand post-print (120→220→400 grit)
└─ NO → Done! ✓
```

---

## Maintenance Schedule

**After every print:**
- [ ] Wipe nozzle with damp cloth
- [ ] Remove supports carefully
- [ ] Inspect bed for old plastic, remove debris

**Weekly:**
- [ ] Clean nozzle thoroughly (heat to 200°C, brush, soak in acetone)
- [ ] Check bed surface (PEI/textured coating degrading?)
- [ ] Level bed (touch test)

**Monthly:**
- [ ] Deep clean extruder + heat block
- [ ] Inspect belts for wear/stretching
- [ ] Grease Z-axis lead screw lightly
- [ ] Check nozzle for wear (might need replacement if flattened)

**Quarterly:**
- [ ] Inspect gantry alignment (measure corners of prints)
- [ ] Replace nozzle if worn (signs: elephant's foot, rough extrusion)
- [ ] Check fans for dust (compress air clean)

---

## When to Reprint vs Repair

**Reprint if:**
- Critical dimensions wrong (won't fit)
- Major structural damage
- Missing pieces mid-print
- Safety-critical application

**Repair if:**
- Surface cosmetics poor (sand + paint)
- Minor dimensional errors (<±1mm)
- Small cracks or supports damage
- Supports stuck (just dig them out)

