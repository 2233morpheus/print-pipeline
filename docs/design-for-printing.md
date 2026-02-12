# Design for 3D Printing (DFM)

> G1 Knowledge Base | Last updated: 2026-02-11

---

## Table of Contents
1. [Minimum Wall Thickness](#minimum-wall-thickness)
2. [Overhang Rules](#overhang-rules)
3. [Hole Sizing & Compensation](#hole-sizing--compensation)
4. [Snap Fits & Living Hinges](#snap-fits--living-hinges)
5. [Thread Design](#thread-design)
6. [Tolerance & Fit Guide](#tolerance--fit-guide)
7. [Designing for Assembly](#designing-for-assembly)
8. [Reducing Print Time & Material](#reducing-print-time--material)
9. [Strengthening Prints](#strengthening-prints)

---

## Minimum Wall Thickness

### By Technology

| Technology | Minimum Wall | Recommended Wall | Notes |
|-----------|-------------|-----------------|-------|
| **FDM (0.4mm nozzle)** | 0.4mm (1 line) | 0.8–1.2mm (2–3 lines) | Single wall is fragile |
| **FDM (0.6mm nozzle)** | 0.6mm | 1.2–1.8mm | Faster prints, less detail |
| **SLA/DLP** | 0.3mm | 0.5–1.0mm | Can do thinner but fragile |
| **SLS** | 0.7mm | 1.0–1.5mm | Below 0.7mm = too fragile to clean |
| **MJF** | 0.5mm | 0.8–1.2mm | Similar to SLS |

### FDM Wall Thickness Rules
- **Wall thickness should be a multiple of nozzle diameter**
  - 0.4mm nozzle → 0.4, 0.8, 1.2, 1.6mm walls
  - Non-multiples create gaps or overlaps
- **Minimum for structural:** 2 walls (0.8mm with 0.4mm nozzle)
- **Recommended for functional:** 3–4 walls (1.2–1.6mm)
- **Enclosures/housings:** 2–3mm for rigidity

---

## Overhang Rules

### The 45° Rule
FDM printers can print overhangs up to approximately **45° from vertical** without supports. Each layer is offset from the previous by up to ~50% of the line width.

```
     ____
    /    |  ← 45° overhang (OK, no support)
   /     |
  /      |
 /       |
|________|

     ____
    /    |  ← 30° from vertical (steeper = better quality)
   |     |
   |     |
   |     |
   |_____|
```

### Overhang Quality by Angle
| Angle from Vertical | Quality | Support Needed? |
|---------------------|---------|----------------|
| 0° (vertical wall) | Perfect | No |
| 15° | Excellent | No |
| 30° | Very good | No |
| 45° | Good (slight roughness) | No |
| 60° | Poor (sagging visible) | Yes |
| 75° | Very poor | Yes |
| 90° (horizontal) | Bridging required | Yes (unless bridge <50mm) |

### Bridging Limits
| Material | Max Bridge (good quality) | Max Bridge (acceptable) |
|----------|--------------------------|------------------------|
| PLA | 60mm | 100mm |
| PETG | 40mm | 70mm |
| ABS | 30mm | 60mm |
| TPU | 20mm | 40mm |

### Design Tips to Avoid Supports
- Use **chamfers** (45°) instead of fillets on bottom edges
- Use **teardrop holes** for horizontal holes (flat top at 45°)
- Split models at the overhang and glue together
- Add **self-supporting arches** instead of flat bridges
- Orient part to minimize overhangs

---

## Hole Sizing & Compensation

### The Problem
Holes in FDM prints are always **smaller than designed** because:
- The nozzle traces the inside of the circle, but filament expands inward
- Circular holes are approximated by polygon segments
- First-layer squish can shrink bottom holes

### Compensation Table (0.4mm Nozzle, PLA)

| Desired Hole Ø | Design Ø (vertical) | Design Ø (horizontal) |
|----------------|---------------------|----------------------|
| 3mm (M3 bolt) | 3.3mm | 3.5mm |
| 4mm (M4 bolt) | 4.3mm | 4.5mm |
| 5mm (M5 bolt) | 5.4mm | 5.6mm |
| 6mm | 6.4mm | 6.6mm |
| 8mm | 8.4mm | 8.6mm |
| 10mm | 10.5mm | 10.7mm |

### Vertical vs Horizontal Holes
- **Vertical holes** (axis parallel to Z): Better roundness, only need ~0.3mm compensation
- **Horizontal holes** (axis perpendicular to Z): Flattened on top due to overhang/bridging. Need more compensation (~0.5mm) or use **teardrop shape**

### Teardrop Holes
For horizontal holes, design with a teardrop (flat top at 45°):
```
    /\
   /  \
  |    |
  |    |
   \  /
    \/
```
The pointed top self-supports. Post-process with a drill if round hole needed.

---

## Snap Fits & Living Hinges

### Snap Fit Design

#### Cantilever Snap Fit (Most Common)
```
  ┌──┐
  │  │← Deflecting arm
  │  ├──┐
  │  │  │← Hook/catch
  │  ├──┘
  │  │
──┴──┴── base
```

**FDM Design Rules:**
| Parameter | PLA | PETG | Nylon |
|-----------|-----|------|-------|
| Max strain | 1–2% | 3–4% | 5–8% |
| Min arm length | 10mm | 8mm | 6mm |
| Arm thickness | 1–2mm | 1–2mm | 0.8–1.5mm |
| Hook depth | 0.5–1mm | 0.5–1mm | 0.5–1.5mm |
| Draft angle | 30–45° | 30–45° | 30–45° |

**Critical:** Print orientation so layers run ALONG the arm length, not across it. If layers cross the arm, it snaps on first flex.

### Living Hinges
- A thin flexible section connecting two rigid bodies
- **Material matters enormously:**
  - PLA: ❌ Breaks on 1st–3rd flex cycle
  - PETG: ⚠️ Works for 10–50 cycles, then cracks
  - TPU: ✅ Effectively infinite cycles
  - Nylon: ✅ Excellent, 10,000+ cycles (classic living hinge material)
  - PP: ✅ Best (but hard to print)

**Design:**
- Thickness: 0.3–0.6mm (1–2 layers)
- Width: as wide as possible for strength
- Radius: add a small radius at hinge root to reduce stress concentration
- Print flat, hinge line perpendicular to layers

---

## Thread Design

### Printed Threads
FDM can print threads, but resolution limits them:
- **Minimum practical thread size:** M6 (0.4mm nozzle)
- **Comfortable size:** M8 and above
- **Best layer height:** 0.1–0.15mm for threads
- **Clearance:** Add 0.2mm to major diameter (bolt) and minor diameter (nut)

### Thread Types
| Type | Pitch | FDM Printable? | Notes |
|------|-------|---------------|-------|
| Metric (M6+) | Standard | Yes, M8+ best | Fine pitch prints better |
| Metric (<M6) | Standard | Difficult | Too small for 0.4mm nozzle |
| ACME/Trapezoidal | Coarse | Yes | Good for lead screws |
| Buttress | Coarse | Yes | Good for clamps |
| BSP/NPT | Varies | Difficult | Tapered, sealing is hard |

### Better Alternatives to Printed Threads
1. **Heat-set inserts** — best option for M2–M6 (see Assembly section)
2. **Self-tapping screws** — design pilot hole, screw cuts its own threads
3. **Nut traps** — design hex pocket, press-fit a real nut
4. **Threaded rod** — design a through-hole, use metal threaded rod

---

## Tolerance & Fit Guide

### FDM Dimensional Accuracy
- **Typical:** ±0.2mm on any dimension
- **Well-tuned printer:** ±0.1mm
- **First layer (Z):** Often ±0.05mm due to squish
- **XY vs Z:** XY is usually more accurate than Z

### Fit Types

| Fit Type | Gap Per Side | Total Clearance | Use Case |
|----------|-------------|----------------|----------|
| **Interference (Press)** | -0.1 to 0mm | Negative | Permanent assembly, bearings |
| **Transition** | 0 to 0.1mm | 0–0.2mm | Snug fit, removable with force |
| **Sliding** | 0.1–0.2mm | 0.2–0.4mm | Parts slide together, lid on box |
| **Clearance** | 0.2–0.3mm | 0.4–0.6mm | Easy assembly, moving parts |
| **Loose** | 0.3–0.5mm | 0.6–1.0mm | Parts that need to rotate/pivot freely |

### Rules of Thumb
- **Default gap: 0.2mm per side** (0.4mm total) for parts that should fit together
- **Sliding fit: 0.15mm per side** (0.3mm total)
- **Press fit: 0mm or -0.05mm per side** (print, test, adjust)
- **Always test with a calibration print first** before committing to a full print
- **Direction matters:** XY gaps are more predictable than Z gaps

### Calibration Cube
Print a 20×20×20mm cube and measure with calipers:
- If it measures 20.1mm in X → you have 0.1mm over-extrusion, adjust flow or dimensions
- If it measures 19.8mm → 0.2mm under-extrusion
- Use the measured error to compensate in your designs

---

## Designing for Assembly

### Heat-Set Inserts (Recommended!)
Brass threaded inserts melted into plastic with a soldering iron. **The best way to add threads to FDM prints.**

| Insert Size | Hole Diameter | Hole Depth | Boss OD (min) |
|------------|--------------|-----------|---------------|
| M2 | 3.2mm | 4mm | 5.5mm |
| M2.5 | 3.5mm | 5mm | 6.5mm |
| M3 | 4.0mm | 5mm | 7.0mm |
| M4 | 5.6mm | 6mm | 9.0mm |
| M5 | 6.4mm | 7mm | 10.0mm |

**Tips:**
- Use a soldering iron at 200–230°C (for PLA/PETG)
- Push straight in, slowly
- Design a small chamfer at top of hole to guide insert
- Tapered inserts (CNC Kitchen style) are best — they grip and align
- Install from the TOP of the print (insert goes in along Z axis) for best results

### Self-Tapping Screws
- Design pilot hole 80–85% of screw OD
- Works well in PLA, PETG — can strip in nylon
- Good for: quick assembly, parts that don't need frequent disassembly

### Nut Traps
- Design a hex pocket matching nut dimensions + 0.2mm clearance per side
- Drop nut in, bolt from other side
- Add a thin bridge over the pocket (0.3mm) to hold nut during assembly
- M3 hex: 5.7mm across flats → design pocket 6.0mm, 2.6mm deep

### Press Fits
- Pin in hole: design hole 0.1mm smaller than pin diameter
- Test on your specific printer — every printer is slightly different
- Works well for: dowel alignment, bearing press-fits, axle mounting

### Gluing
| Material | Best Adhesive | Notes |
|----------|--------------|-------|
| PLA | CA (super glue) | Fast, strong |
| PETG | CA, epoxy | CA works, epoxy stronger |
| ABS | Acetone (solvent weld!) | Chemically fuses parts — strongest |
| Nylon | Epoxy | CA doesn't work well on nylon |
| TPU | Contact cement, flexible CA | Regular CA is too brittle |

---

## Reducing Print Time & Material

### Quick Wins
1. **Increase layer height:** 0.2mm → 0.28mm saves ~30% time (at quality cost)
2. **Reduce infill:** 20% → 10% if strength isn't critical
3. **Use Lightning infill:** For decorative parts, saves 50–70% infill material
4. **Fewer walls:** 3 → 2 walls (but impacts strength significantly)
5. **Increase speed:** If your printer handles it (after tuning)
6. **Reduce supports:** Orient part to minimize, use tree supports
7. **Smaller brim:** 5mm → 3mm if adhesion is fine

### Design Changes
- **Hollow out** large solid sections — shell with walls + infill
- **Add internal ribs** instead of solid walls for stiffness
- **Use chamfers** instead of fillets on bottom edges (no supports)
- **Split large parts** into pieces that print faster individually (flat on bed)
- **Reduce height** — tall prints take longest dimension of time

### Material Estimation
- 1kg spool of PLA = ~330m of 1.75mm filament
- Typical print uses 10–50g per hour at normal settings
- Slicer gives accurate estimates — always check before printing

---

## Strengthening Prints

### Walls vs Infill: What Matters More?

**Walls win almost every time.** Studies show:
- Going from 2 walls to 4 walls: **+40–60% tensile strength**
- Going from 20% to 100% infill: **+15–25% tensile strength**
- Walls are solid, continuous loops — much stronger than infill patterns

### Strength Hierarchy (Most to Least Impact)
1. **Print orientation** (load along layers vs across) — 2–5× difference
2. **Wall count** — biggest knob for strength
3. **Material choice** — Nylon > PC > PETG > PLA for toughness
4. **Layer height** — thinner layers = better layer adhesion
5. **Print temperature** — hotter = better layer bond (within reason)
6. **Infill percentage** — matters less than you'd think
7. **Infill pattern** — gyroid > cubic > grid for isotropic strength

### Specific Techniques
| Technique | Strength Gain | Trade-off |
|-----------|--------------|-----------|
| Orient load along X/Y | 2–5× | May need supports |
| 4 walls instead of 2 | +50% | +20% time/material |
| 0.12mm layers vs 0.2mm | +10–15% | +40% time |
| Higher nozzle temp (+10°C) | +5–10% | Risk of stringing |
| Slower print speed | +5–10% | Longer print time |
| 100% infill vs 20% | +15–25% | +60% material |
| Gyroid vs grid infill | +10% isotropic | Slightly slower |
| Annealing (PLA) | +20% and heat resistance | Dimensional change |

### When to Give Up on FDM
If your part needs:
- Isotropic strength in all directions → SLS/MJF
- Impact resistance beyond FDM capability → Injection molding
- Precision beyond ±0.1mm → SLA or machining
- >10,000 identical parts → Injection molding
- Constant load at >100°C → Metal printing or machining
