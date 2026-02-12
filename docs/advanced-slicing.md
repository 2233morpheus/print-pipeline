# Advanced Slicing & Print Settings

> G1 Knowledge Base | Last updated: 2026-02-11

---

## Table of Contents
1. [Variable Layer Height](#variable-layer-height)
2. [Ironing](#ironing)
3. [Fuzzy Skin](#fuzzy-skin)
4. [Tree Supports vs Normal Supports](#tree-supports-vs-normal-supports)
5. [Infill Patterns Deep Dive](#infill-patterns)
6. [Seam Placement Strategies](#seam-placement)
7. [Coasting and Wiping](#coasting-and-wiping)
8. [Pressure Advance / Linear Advance](#pressure-advance--linear-advance)
9. [Print Orientation for Strength](#print-orientation-for-strength)
10. [Bridging](#bridging)
11. [Multi-Material Printing](#multi-material-printing)
12. [Klipper vs Marlin](#klipper-vs-marlin)

---

## Variable Layer Height

### What It Is
Instead of using a uniform layer height (e.g., 0.2mm) for the entire print, variable layer height adjusts per section:
- **Thin layers** (0.08–0.12mm) on curved/sloped surfaces for smooth appearance
- **Thick layers** (0.2–0.3mm) on straight vertical walls where detail doesn't matter

### Benefits
- 30–50% time savings on organic/curved models without sacrificing quality
- Best of both worlds: detail where needed, speed where not

### How to Use
- **Cura:** "Adaptive Layers" — set maximum variation, threshold angle, step size
  - Threshold: angle at which layers start getting thinner (default 0.2mm ± 0.04mm)
- **PrusaSlicer/OrcaSlicer:** Manual variable layer height painting — click on preview to paint thin/thick zones
  - More control than Cura's automatic approach
  - Can also use "Adaptive" automatic mode

### Best For
- Miniatures and figurines (smooth faces, fast flat bases)
- Parts with both curved and flat features
- Reducing print time while maintaining quality on visible surfaces

---

## Ironing

### What It Is
After finishing a top layer, the nozzle makes an additional pass over the surface with minimal extrusion (5–15% flow), smoothing the top surface by remelting and flattening it.

### Settings
| Parameter | Typical Value | Notes |
|-----------|--------------|-------|
| Flow | 10% | Too high = over-extrusion bumps |
| Speed | 15–20mm/s | Slow for best results |
| Line spacing | 0.1mm | Tighter = smoother but slower |
| Pattern | Zigzag | Most common |
| Only highest layer | Yes/No | Yes = only top, No = all top surfaces |

### Best For
- Flat top surfaces that need to be smooth (lids, labels, text)
- Parts that mate with other flat surfaces
- Display pieces where top quality matters

### Limitations
- Only works on top surfaces (not sides or bottoms)
- Adds 10–30% print time
- Can cause artifacts on complex top geometry
- Doesn't help with curved surfaces (use lower layer height instead)

---

## Fuzzy Skin

### What It Is
Intentionally randomizes the outer wall path by tiny amounts, creating a rough/textured matte surface finish that hides layer lines completely.

### Settings
| Parameter | Typical Value | Effect |
|-----------|--------------|--------|
| Thickness | 0.3mm | How far the nozzle deviates outward |
| Density/Point Distance | 0.8mm | How frequently it deviates. Lower = more fuzzy |

### Best For
- Organic/natural looking prints (rocks, tree bark, planters)
- Hiding layer lines without post-processing
- Grip surfaces (tool handles, knobs)
- Decorative pieces with matte/textured aesthetic

### Limitations
- Slightly reduces dimensional accuracy (don't use on mating surfaces)
- Reduces structural strength slightly (irregular walls)
- Can't be applied selectively in Cura (all outside walls). PrusaSlicer allows per-region modifier
- Increases print time slightly

---

## Tree Supports vs Normal Supports

### Normal (Linear) Supports
- Straight vertical columns with a contact interface
- Generated everywhere an overhang exceeds threshold (usually 45°)
- **Pros:** Predictable, work everywhere, good for flat overhangs
- **Cons:** Use lots of material, hard to remove, leave marks on large contact areas

### Tree Supports
- Organic branching structures that grow from the build plate (or nearby surfaces) and reach under overhangs with minimal contact
- **Pros:**
  - Much less material usage (30–50% less)
  - Smaller contact points = easier removal, fewer marks
  - Better for organic/complex shapes
  - Can reach under overhangs that normal supports can't
- **Cons:**
  - Slower to generate (slicing takes longer)
  - Can fail on very large flat overhangs
  - Less predictable

### When to Use Each
| Scenario | Recommendation |
|----------|---------------|
| Organic model (figurine, sculpture) | Tree supports |
| Mechanical part with flat overhangs | Normal supports |
| Minimizing post-processing | Tree supports |
| Large flat ceiling surfaces | Normal supports |
| Complex multi-part model | Tree supports |
| Reliable/predictable support | Normal supports |

### Support Interface Settings
- **Interface layers:** 2–4 dense layers between support body and part
- **Interface density:** 80–100% for smooth underside
- **Z distance:** 0.1–0.2mm gap for easy removal (material dependent)
- **XY distance:** 0.4–0.8mm gap from walls

---

## Infill Patterns

### Pattern Comparison

| Pattern | Strength | Speed | Material | Best For |
|---------|----------|-------|----------|----------|
| **Grid** | Medium (XY only) | Fast | Medium | General purpose |
| **Lines** | Weak | Fastest | Low | Visual models, low stress |
| **Triangles** | Good (all XY) | Medium | Medium | Moderate strength |
| **Cubic** | Good (3D) | Medium | Medium | 3D strength, general |
| **Gyroid** | Excellent (3D) | Slow | Medium | Best overall strength |
| **Lightning** | Minimal | Fastest | Lowest | Top surface support only |
| **Concentric** | Good (specific) | Medium | Medium | Flexible parts (TPU) |
| **Honeycomb** | Good | Slow | Medium | Stiffness, classic look |

### When to Use Each

#### Lightning Infill ⚡
- **Purpose:** Only creates infill where needed to support top surfaces
- **Material savings:** Up to 70% less material than grid at same %
- **Strength:** Almost none — purely for supporting top layers
- **Use when:** Visual/decorative prints, minimal strength needed, want to save material/time

#### Gyroid Infill 🌊
- **Purpose:** Continuous 3D wave pattern with no sharp corners
- **Strength:** Best strength-to-weight ratio. Equal in all directions (isotropic)
- **Use when:** Maximum strength needed, functional parts, any direction might see load
- **Bonus:** Allows fluid flow through the pattern (good for casting molds)

#### Cubic Infill 🔲
- **Purpose:** 3D cubic pattern tilted 45° — provides strength in all 3 axes
- **Strength:** Good 3D strength, slightly less than gyroid but faster to print
- **Use when:** Good all-around choice for functional parts

### Infill Percentage Guide
| Percentage | Use Case |
|-----------|----------|
| 0–5% | Display models, minimal strength |
| 10–15% | Light-duty parts, prototypes |
| 20–25% | General purpose, good balance |
| 30–50% | Functional parts, moderate loads |
| 50–75% | High-stress parts |
| 100% | Maximum strength (but diminishing returns past 50%) |

**Pro tip:** Increasing wall count from 2 to 4 adds more strength than increasing infill from 20% to 50%. Walls > Infill for strength.

---

## Seam Placement

### What Is the Seam?
Every layer starts and stops somewhere. This creates a visible mark (zit or scar) on the outer wall — the **Z-seam**.

### Placement Options

| Strategy | Description | Visual Effect | Best For |
|----------|-------------|---------------|----------|
| **Aligned (Back)** | All seams on one line, user-chosen position | Visible vertical line, but predictable | Flat-backed parts, hide seam on back |
| **Sharpest Corner** | Places seam at sharpest corner/edge | Hidden in geometry | Parts with sharp corners |
| **Random** | Each layer's seam in different position | No line, but scattered tiny dots everywhere | Cylindrical/organic parts with no good corner |
| **User Specified** | Manual X/Y coordinate for seam | Line at exact position | When you know exactly where to hide it |
| **Nearest** | Starts each layer nearest to last stop | Scattered, slightly more uniform than random | Speed optimization |

### Tips
- For **cylindrical parts** (vases, cups): use Random — no good corner to hide it
- For **boxy parts**: use Sharpest Corner — seam disappears into edges
- For **display pieces**: align seam on the back where nobody sees it
- Combine with **coasting** to reduce seam blob

---

## Coasting and Wiping

### Coasting
- Stops extruding slightly before the end of a perimeter
- Residual pressure in the nozzle finishes the line
- **Reduces blob** at seam/endpoint
- Typical value: 0.03–0.06mm³ of coast volume
- Too much = gap at seam; too little = still blobby

### Wiping
- After finishing a perimeter, nozzle travels back along the just-printed path for a short distance (without extruding)
- Wipes off any ooze onto an existing path instead of creating a blob
- Wipe distance: 2–5mm typical
- Helps with seam quality

### When to Use
- Both help reduce Z-seam visibility
- Coasting works best with materials that ooze (PETG, TPU)
- If seams are still visible, combine coasting + wiping + aligned seam placement

---

## Pressure Advance / Linear Advance

### The Problem
When the extruder motor pushes filament, there's a delay before material flows from the nozzle (due to compressing melted plastic). Similarly, when the motor stops, material keeps oozing (decompression). This causes:
- **Bulging at corners** (too much pressure at deceleration)
- **Gaps at start of lines** (not enough pressure yet)
- **Blobbing and stringing**

### The Solution
**Pressure Advance** (Klipper) / **Linear Advance** (Marlin) compensates by:
- Pushing filament harder just before the nozzle needs to start a line
- Retracting slightly as the nozzle approaches a corner/stop
- Result: consistent extrusion width at all speeds

### Calibration
- Print a calibration pattern (K-factor test)
- Adjust K value: too low = bulging corners, too high = gaps at corners
- Typical values: K = 0.04–0.1 (direct drive), K = 0.4–1.0 (Bowden)
- **Bowden tubes need higher K** due to more flex/compression in the tube

### Marlin Linear Advance
- M900 K[value] in G-code
- Requires Marlin with `LIN_ADVANCE` enabled
- ⚠️ Ender 3 V2 stock Marlin may not have it enabled — may need custom firmware
- Incompatible with TMC2208 drivers in StealthChop mode (common on Ender 3 V2!) — need to switch to SpreadCycle

### Klipper Pressure Advance
- `pressure_advance: 0.06` in printer.cfg
- Works natively, no driver issues
- Easier to tune (TUNING_TOWER command)
- One of the biggest reasons to switch to Klipper

---

## Print Orientation for Strength

### The Rules
1. **Layers are weakest in Z** — orient so the primary load doesn't pull layers apart
2. **Think of layers like wood grain** — strong along the grain, weak across it
3. **Functional surfaces should face up or down** — not be built sideways with visible layers

### Examples
| Part | Orientation | Why |
|------|------------|-----|
| Hook/bracket | Hook opening faces UP | Load pulls along layers, not between them |
| Beam under bending | Flat on bed, load along length | Layers stack perpendicular to bending plane |
| Cylinder under axial load | Standing up (vertical) | Load compresses along layers (good!) |
| Cylinder under bending | Laying on side | Layers run along length for bending strength |
| Gear | Flat on bed | Tooth loads are radial (in XY plane, strong) |
| Enclosure/box | Opening facing up | Walls built in Z, loads mostly in XY |

### Trade-offs
Optimal orientation for strength may conflict with:
- **Support requirements** — sometimes the strong orientation needs more supports
- **Surface finish** — top/bottom surfaces are smoothest, sides show layer lines
- **Print time** — taller orientations take longer
- **Bed adhesion** — small footprint = more likely to fail

---

## Bridging

### What It Is
Printing horizontal (or near-horizontal) spans between two supported points with nothing below. The printer stretches filament across the gap like a bridge.

### Capabilities
- Most printers bridge **up to 50–80mm** with good settings
- Some can reach 100mm+ with optimal tuning
- Beyond bridging distance, you need supports

### Bridge Settings
| Parameter | Recommended | Why |
|-----------|------------|-----|
| Speed | 15–25mm/s | Slow enough for cooling, fast enough to maintain tension |
| Fan | 100% | Maximum cooling freezes filament before it sags |
| Flow | 90–100% | Slightly less avoids drooping from weight |
| Bridge wall speed | Same as bridge speed | Consistent cooling |

### Tips
- First layer of a bridge is always worst — subsequent layers self-correct
- PLA bridges best (freezes quickly with fan)
- PETG/ABS bridge poorly (slower to cool)
- Consider splitting model to eliminate long bridges
- Circular holes > 10mm in horizontal orientation bridge poorly — consider teardrop shape

---

## Multi-Material Printing

### Methods
1. **Manual filament change** (M600 pause) — simplest, swap filament at a layer
2. **Dual extruder** — two hotends, two materials simultaneously
3. **IDEX** — Independent Dual Extruders, each on separate carriage
4. **MMU/AMS** — Multi-Material Unit (Prusa MMU, Bambu AMS) — single hotend, multiple filaments, automated swapping
5. **Tool changer** — Multiple complete toolheads, robot-swapped

### Prusa MMU / Bambu AMS Approach
- Single hotend prints one material at a time
- System retracts current filament, loads new one, primes, continues
- **Purge tower** required — wastes 2–5g per change (significant on color prints!)
- Works well for 2–4 colors, gets wasteful with many changes
- Reliability varies — MMU2 is notoriously finicky, AMS is better

### Soluble Supports
- Print supports in PVA (water-soluble) or HIPS (limonene-soluble)
- Part printed in PLA/PETG, supports in PVA
- Dissolve supports in water — perfect surface finish
- Requires dual extruder setup
- PVA is very hygroscopic — needs dry storage

---

## Klipper vs Marlin

### Marlin
- **What:** Open-source firmware that runs ON the printer's mainboard (typically 32-bit STM32 or 8-bit ATmega)
- **Configuration:** Edit `Configuration.h` and `Configuration_adv.h` → compile → flash to board
- **Ender 3 V2:** Ships with Marlin

### Klipper
- **What:** Firmware that runs on a separate host computer (Raspberry Pi), with a thin MCU firmware on the printer board that just handles GPIO/stepper timing
- **Configuration:** Plain text `printer.cfg` file — no recompiling! Edit and restart
- **Web interface:** Mainsail or Fluidpad — control printer from browser
- **Camera:** Easy webcam integration for remote monitoring

### Comparison

| Feature | Marlin | Klipper |
|---------|--------|---------|
| **Configuration** | Compile + flash (annoying) | Edit text file + restart (easy) |
| **Processing** | On printer MCU | On Pi (much faster) |
| **Input Shaper** | Not available | Built-in (reduces ringing/ghosting) |
| **Pressure Advance** | Available but driver-dependent | Works natively, easy to tune |
| **Print Speed** | Limited by MCU processing | Much faster (200mm/s+ possible) |
| **Remote Access** | OctoPrint addon | Built-in web UI (Mainsail/Fluidpad) |
| **Macros** | Limited G-code macros | Powerful Jinja2 templated macros |
| **Multi-MCU** | No | Yes (run multiple boards as one printer) |
| **Resonance Compensation** | No | Input shaper eliminates ringing |
| **Community** | Huge, mature | Growing rapidly, very active |
| **Setup Difficulty** | Easier initial setup | Needs Pi + more initial config |
| **Sensor Support** | Good | Excellent (ADXL345 accelerometer for auto-tuning) |

### Why Switch to Klipper?
1. **Input Shaper** — eliminates ringing/ghosting, allows much higher speeds
2. **Pressure Advance** — works properly on all drivers
3. **Easy configuration** — no recompiling
4. **Speed** — Ender 3 V2 can go from 50mm/s to 150mm/s+ with proper tuning
5. **Web interface** — monitor and control from any device
6. **Macros** — automate everything (filament change routines, bed leveling sequences, etc.)

### Klipper on Ender 3 V2
- Need: Raspberry Pi 3B+ or 4 (or similar SBC)
- Flash Klipper MCU firmware to Ender 3 V2 mainboard
- Install Klipper + Moonraker + Mainsail on Pi
- Connect Pi to printer via USB
- Configure `printer.cfg` with Ender 3 V2 specs
- Run input shaper calibration with ADXL345 accelerometer
- Tune Pressure Advance
- Gradually increase speed with test prints
