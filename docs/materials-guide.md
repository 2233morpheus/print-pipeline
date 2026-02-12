# 3D Printing Materials Encyclopedia

> G1 Knowledge Base | Last updated: 2026-02-11

---

## Table of Contents
1. [PLA](#pla--polylactic-acid)
2. [PETG](#petg--polyethylene-terephthalate-glycol)
3. [ABS](#abs--acrylonitrile-butadiene-styrene)
4. [TPU](#tpu--thermoplastic-polyurethane)
5. [Nylon/PA](#nylonpa--polyamide)
6. [ASA](#asa--acrylonitrile-styrene-acrylate)
7. [PC (Polycarbonate)](#pc--polycarbonate)
8. [Resin Types](#resin-types-sladlp)
9. [Composites](#composite-filaments)
10. [Material Selection Guide](#material-selection-guide)
11. [Ender 3 V2 Compatibility](#ender-3-v2-material-compatibility)

---

## PLA — Polylactic Acid

### Overview
The most popular FDM material. Made from renewable resources (corn starch/sugarcane). Biodegradable under industrial composting conditions (not your backyard compost). The "default" filament for beginners.

### Properties
| Property | Value |
|----------|-------|
| Print Temp | 190–220°C |
| Bed Temp | 50–60°C (or no heat on PEI) |
| Glass Transition (Tg) | ~60°C |
| Tensile Strength | 37–65 MPa |
| Elongation at Break | 3–6% |
| Density | 1.24 g/cm³ |
| Hygroscopic | Mildly |
| Shrinkage | Very low (~0.3%) |

### Strengths
- Easiest to print — minimal warping, good bed adhesion, wide temp tolerance
- Low odor (slight sweet smell)
- Good surface finish, sharp details
- Available in huge color range and specialty finishes
- Stiff and strong for non-structural applications
- Low cost ($15–25/kg)
- Biodegradable (industrial conditions)

### Weaknesses
- **Low heat resistance** — deforms above ~55–60°C (car dashboard = melted part)
- Brittle — shatters rather than flexing under impact
- Poor outdoor durability — degrades in UV/moisture over months
- Not food-safe long-term (layer lines harbor bacteria)
- Difficult to post-process chemically (no solvent smoothing like ABS)

### Best Uses
- Prototyping and concept models
- Decorative items, figurines, cosplay props
- Educational models
- Low-stress functional parts (cable clips, organizers, brackets)
- Anything that stays indoors and under 50°C

### Variants
| Variant | What's Different | When to Use |
|---------|-----------------|-------------|
| **PLA+** (eSun, etc.) | Modified for less brittleness, slightly higher impact resistance | General upgrade from basic PLA |
| **Silk PLA** | Metallic/shiny finish, slightly weaker | Visual/decorative prints |
| **Matte PLA** | Non-glossy finish, hides layer lines | Display pieces |
| **PLA-CF** | Carbon fiber filled, stiffer | Structural parts needing stiffness |
| **High-Temp PLA** | Annealable to increase Tg to ~85–110°C | Parts that need moderate heat resistance |
| **Tough PLA** | Higher impact resistance, less brittle | Functional parts |

### Annealing PLA
Heating printed PLA to ~80°C for 1–2 hours crystallizes it, increasing Tg to 85–110°C. **But:** part shrinks/warps 1–5%, dimensions change. Design with compensation or use a mold.

---

## PETG — Polyethylene Terephthalate Glycol

### Overview
The "practical" filament. Combines ease of printing (like PLA) with better mechanical properties (approaching ABS). The "G" (glycol-modified) prevents crystallization, keeping it amorphous and clear.

### Properties
| Property | Value |
|----------|-------|
| Print Temp | 230–250°C |
| Bed Temp | 70–85°C |
| Glass Transition (Tg) | ~80°C |
| Tensile Strength | 50–55 MPa |
| Elongation at Break | 15–25% |
| Density | 1.27 g/cm³ |
| Hygroscopic | Moderate |
| Shrinkage | Low (~0.4%) |

### Strengths
- Much better impact resistance than PLA (bends instead of shattering)
- Higher heat resistance than PLA (usable to ~75°C)
- Good chemical resistance
- Easy to print (almost as easy as PLA)
- Good layer adhesion
- Semi-transparent options available
- UV resistant (decent outdoor performance)

### Weaknesses
- **Stringing** — PETG is stringy. Needs careful retraction tuning (5mm @ 25mm/s on Bowden)
- Hygroscopic — absorbs moisture, causing popping/stringing. Dry before printing if stored long
- Soft surface — scratches easier than PLA
- Tends to stick to nozzle (use coated nozzle or slightly higher Z offset)
- Slightly poorer detail than PLA (stringing, blobbing)
- Can bond too well to certain build surfaces (use glue stick as release agent on glass)

### Food Safety
- PETG itself is food-safe (same family as water bottles)
- **However:** FDM layer lines harbor bacteria. For food contact, either:
  - Apply food-safe epoxy coating
  - Use as a mold to cast food-safe silicone
  - Single-use only, wash thoroughly

### Best Uses
- Functional mechanical parts
- Outdoor items (planters, garden tools, signage)
- Transparent/translucent parts (light diffusers, windows)
- Water-resistant containers
- Parts that need some flexibility/impact resistance
- Replacement for ABS when you don't have an enclosure

---

## ABS — Acrylonitrile Butadiene Styrene

### Overview
Classic engineering plastic. Same material as LEGO bricks. Strong, heat-resistant, but requires an **enclosed printer** and good ventilation due to warping and fumes.

### Properties
| Property | Value |
|----------|-------|
| Print Temp | 230–260°C |
| Bed Temp | 95–110°C |
| Glass Transition (Tg) | ~105°C |
| Tensile Strength | 40–50 MPa |
| Elongation at Break | 10–20% |
| Density | 1.04 g/cm³ |
| Hygroscopic | Low |
| Shrinkage | High (~0.7–0.8%) |

### Strengths
- High heat resistance (safe to ~95°C)
- Good impact resistance and toughness
- Can be smoothed with **acetone vapor** for beautiful finish
- Drillable, tappable, sandable, paintable
- Lower density than PLA/PETG (lighter parts)
- Well-understood material (decades of use)

### Weaknesses
- **Warping** — high shrinkage causes corners to lift. MUST use:
  - Heated bed at 100°C+
  - Enclosed printer (chamber temp ~40–60°C)
  - Brim/raft for adhesion
- **Fumes** — emits styrene (potential carcinogen). Print in ventilated area or with air filter
- **Cracking** — large parts can crack from thermal stress during printing
- Bed adhesion can be tricky (ABS slurry or glue stick helps)

### Acetone Smoothing
1. Place prints in sealed container with small dish of acetone
2. Acetone vapor dissolves surface, smoothing layer lines
3. 15–30 minutes for light smoothing, longer for more effect
4. Creates near-injection-mold surface finish
5. ⚠️ Acetone is flammable — no heat sources!

### Best Uses
- Automotive parts (under-hood components)
- Electronic enclosures
- Parts requiring post-processing (drilling, tapping, painting)
- Functional parts in warm environments
- Parts needing acetone-smooth finish

---

## TPU — Thermoplastic Polyurethane

### Overview
Flexible/rubber-like filament. Measured on the **Shore hardness scale** — lower = softer. Most TPU filaments are 85A–95A (similar to a shoe sole or rubber band).

### Shore Hardness Scale
| Shore | Feel Like | Example Products |
|-------|----------|-----------------|
| 30A | Very soft gel | Gel insoles |
| 60A | Soft rubber | Rubber bands |
| 85A | Firm rubber | Shoe soles |
| 95A | Hard rubber | Shopping cart wheels |
| 45D+ | Semi-rigid | Hard phone cases |

### Properties
| Property | Value |
|----------|-------|
| Print Temp | 220–240°C |
| Bed Temp | 40–60°C (or none) |
| Print Speed | 15–30mm/s (slow!) |
| Tensile Strength | 30–60 MPa |
| Elongation at Break | 300–600%+ |
| Shore Hardness | 85A–95A typical |

### Printing Challenges
- **Bowden tube printers (like Ender 3 V2):** Very difficult with soft TPU (<95A). The flexible filament buckles and jams in the long Bowden tube. 95A works with very slow speeds (15–20mm/s) and careful retraction settings (minimal or 0 retraction)
- **Direct drive printers:** Much easier. Shorter path = less buckling
- Must print SLOW (15–30mm/s)
- Retraction often disabled or minimal (0.5–2mm) to prevent jams
- Stringing is common — accept it or use travel moves wisely

### Ender 3 V2 TPU Tips
- Use only 95A Shore hardness TPU (softer will jam)
- Speed: 20mm/s max
- Retraction: 2–3mm at 25mm/s (or disable)
- Disable combing to reduce travel in print area
- Direct drive mod makes this MUCH easier

### Best Uses
- Phone cases, protective covers
- Gaskets and seals
- Vibration dampening mounts
- Flexible hinges and joints
- Wearables, watch bands
- Wheels and tires for robots/RC cars
- Shoe insoles (custom)

---

## Nylon/PA — Polyamide

### Overview
Engineering-grade material with excellent strength, flexibility, and wear resistance. Used industrially for gears, bearings, and structural parts. Difficult to print on consumer FDM printers.

### Properties
| Property | Value |
|----------|-------|
| Print Temp | 240–280°C |
| Bed Temp | 70–100°C |
| Glass Transition (Tg) | ~70°C (PA6), ~180°C (PA6 dry) |
| Tensile Strength | 70–85 MPa |
| Elongation at Break | 30–100% |
| Density | 1.14 g/cm³ |
| Hygroscopic | **EXTREMELY** |
| Shrinkage | High (~1.5%) |

### Variants
| Type | Properties | Printability |
|------|-----------|-------------|
| **PA6** | Strongest, highest temp, most hygroscopic | Hardest to print |
| **PA6/66** | Blend, good all-around | Difficult |
| **PA12** | Easiest nylon to print, lower strength | Moderate |
| **PA-CF** | Carbon fiber filled, very stiff, low warp | Moderate (abrasive!) |
| **PA-GF** | Glass fiber filled, stiff | Moderate (abrasive!) |

### Critical: Moisture Management
Nylon absorbs 2–8% moisture by weight from ambient air. Wet nylon:
- Pops, crackles, and bubbles during printing
- Produces weak, ugly, stringy prints
- Must be dried before every print session

**Drying:** 70–80°C for 6–12 hours in filament dryer or oven. Store in sealed bag with desiccant.

### Printing Requirements
- **Enclosure required** (reduces warping, maintains chamber temp)
- **Hardened nozzle** for filled variants (CF/GF destroy brass nozzles in hours)
- **Dry filament** — print from a dry box if possible
- **Bed adhesion:** PVA glue stick or Magigoo PA on PEI
- **All-metal hotend** — PTFE-lined hotends degrade at 260°C+

### Best Uses
- Gears and bearings
- Hinges and living hinges (PA11/PA12 excellent for this)
- Structural brackets and mounts
- Wear-resistant parts (slides, guides)
- Industrial jigs and fixtures

---

## ASA — Acrylonitrile Styrene Acrylate

### Overview
"ABS for outdoors." Same properties as ABS but with excellent UV resistance. The go-to material for parts that live outside.

### Properties
| Property | Value |
|----------|-------|
| Print Temp | 240–260°C |
| Bed Temp | 95–110°C |
| Glass Transition (Tg) | ~100°C |
| Tensile Strength | 45–55 MPa |
| UV Resistance | Excellent |
| Shrinkage | High (~0.7%) |

### ASA vs ABS
- ASA has **much better UV resistance** — won't yellow or become brittle in sunlight
- Similar strength, heat resistance, and printability
- Same need for enclosure and heated bed
- Slightly more expensive than ABS
- Can also be acetone-smoothed

### Best Uses
- Outdoor enclosures and housings
- Garden/patio items
- Automotive exterior parts
- Signage
- Any part exposed to sunlight long-term

---

## PC — Polycarbonate

### Overview
One of the strongest and most heat-resistant FDM materials. The same material used in bulletproof glass, safety goggles, and phone cases.

### Properties
| Property | Value |
|----------|-------|
| Print Temp | 260–310°C |
| Bed Temp | 100–120°C |
| Glass Transition (Tg) | ~147°C |
| Tensile Strength | 55–75 MPa |
| Impact Strength | Exceptional |
| Density | 1.20 g/cm³ |
| Hygroscopic | Moderate |
| Shrinkage | High (~0.6–0.8%) |

### Printing Requirements
- **All-metal hotend required** (260°C+ kills PTFE liners)
- **Enclosure mandatory** (severe warping without)
- **Chamber temp:** 50–70°C recommended
- **Dry filament** — moisture causes bubbles and weak parts
- **Bed adhesion:** PEI + glue stick, or Garolite sheet
- ⚠️ **Beyond Ender 3 V2 stock capabilities** — needs hotend upgrade and enclosure

### Best Uses
- High-impact parts (guards, shields, housings)
- High-temperature applications (near engines, electronics)
- Transparent/translucent optical parts
- Structural engineering parts
- Medical device housings

---

## Resin Types (SLA/DLP)

### Standard Resin
- Basic UV-cure photopolymer
- Good detail, smooth surface
- Brittle — fractures under impact
- Best for: miniatures, display models, visual prototypes
- Cost: $25–40/L

### Tough/ABS-Like Resin
- Modified for impact resistance
- Bends before breaking
- Slightly lower detail than standard
- Best for: functional prototypes, snap fits
- Cost: $40–60/L

### Flexible Resin
- Rubber-like when cured
- Shore 50A–80A typical
- Best for: gaskets, stamps, soft-touch models
- Cost: $50–70/L

### Water-Washable Resin
- Cleans with water instead of IPA
- Convenience factor
- ⚠️ Don't pour wash water down drain (still toxic until fully cured)
- Slightly weaker than standard
- Best for: beginners, convenience
- Cost: $25–40/L

### Castable/Burnout Resin
- Burns out cleanly at 700–800°C with no ash
- Used for investment casting (lost wax process)
- Best for: jewelry making, custom metal parts
- Cost: $60–100/L

### Dental Resin
- Biocompatible (Class IIa medical device certified)
- Various types: model, surgical guide, denture base, crown
- Best for: dental labs, orthodontics
- Cost: $100–300/L

### Engineering Resin
- High temp (HDT 200°C+), high strength
- Approaches injection molding properties
- Best for: functional end-use parts, tooling
- Cost: $80–150/L

---

## Composite Filaments

### Carbon Fiber Filled
- **What:** Short carbon fibers (~15–20%) mixed into base polymer (PLA-CF, PETG-CF, PA-CF)
- **Effect:** Dramatically increases stiffness, reduces weight, reduces warping
- **Print tips:** ⚠️ Abrasive — use hardened steel or ruby nozzle. Brass nozzle will wear out in hours
- **Best for:** Stiff structural parts, drone frames, tool handles
- **Note:** Increases stiffness but NOT impact strength. Parts are stiffer but can be more brittle

### Glass Fiber Filled
- Similar to carbon fiber but cheaper, slightly heavier
- Less stiff than CF but still much stiffer than neat polymer
- Also abrasive — needs hardened nozzle
- Best for: budget composite parts

### Wood Fill
- PLA base with ~20–40% wood fiber/dust
- Prints with wood-like appearance and texture
- Can be stained and finished like real wood
- Temperature affects color: higher = darker (can create "grain" with variable temp)
- Best for: decorative items, crafts
- **Note:** Clogs easily — use 0.5mm+ nozzle

### Metal Fill
- PLA/PETG base with metal powder (bronze, copper, iron, stainless steel)
- Very heavy, prints with metallic look
- Can be polished, patinated, or rusted (iron fill)
- Best for: decorative items, props, jewelry prototypes
- **Note:** Heavy and abrasive, use larger nozzle

---

## Material Selection Guide

### "If You Need X, Use Y"

| Requirement | Recommended Material | Runner-Up |
|------------|---------------------|-----------|
| **Cheapest/easiest** | PLA | PETG |
| **Strongest (FDM)** | Nylon PA6-CF | PC |
| **Most flexible** | TPU 85A | TPU 95A |
| **Heat resistant** | PC (147°C Tg) | ABS/ASA (100°C) |
| **Outdoor/UV resistant** | ASA | PETG |
| **Impact resistant** | PC | Nylon |
| **Chemical resistant** | Nylon, PP | PETG |
| **Food contact** | PETG (coated) | PLA (single use) |
| **Best detail** | PLA | SLA resin |
| **Lightest weight** | ABS/ASA (1.04 g/cm³) | PLA-LW (foaming) |
| **Wear resistant** | Nylon | POM (if available) |
| **Water-tight** | PETG (100% infill + extra walls) | Resin |
| **Stiffest** | PA-CF or PLA-CF | PC-CF |
| **Cheapest functional** | PETG | PLA+ |

### Temperature Resistance Ranking
```
PLA     ████░░░░░░░░░░░  ~55°C
PETG    ████████░░░░░░░  ~75°C
ABS     ██████████░░░░░  ~95°C
ASA     ██████████░░░░░  ~100°C
Nylon   ██████████░░░░░  ~80–180°C (varies)
PC      █████████████░░  ~147°C
PEEK    ███████████████  ~250°C
```

---

## Ender 3 V2 Material Compatibility

### ✅ Can Print (Stock)
| Material | Difficulty | Notes |
|----------|-----------|-------|
| **PLA** | ⭐ Easy | Perfect match, no mods needed |
| **PLA+** | ⭐ Easy | Slightly higher temp than PLA |
| **Silk PLA** | ⭐ Easy | Slower speed for best finish |
| **PETG** | ⭐⭐ Easy-Medium | Tune retraction for stringing |
| **TPU 95A** | ⭐⭐⭐ Medium | Very slow (20mm/s), tricky with Bowden |
| **Wood PLA** | ⭐⭐ Easy-Medium | Use 0.5mm+ nozzle to prevent clogs |
| **PLA-CF** | ⭐⭐ Easy-Medium | Need hardened steel nozzle |

### ⚠️ Can Print (With Modifications)
| Material | Mods Needed |
|----------|------------|
| **ABS** | Enclosure (DIY box/tent), ventilation |
| **ASA** | Enclosure, ventilation |
| **PETG-CF** | Hardened nozzle + enclosure helps |

### ❌ Cannot Print (Stock)
| Material | Why Not |
|----------|---------|
| **Nylon** | Needs all-metal hotend (PTFE degrades >240°C), enclosure, dry box |
| **PC** | Needs 260°C+ (damages PTFE), enclosure, all-metal hotend |
| **PA-CF/GF** | All-metal hotend + hardened nozzle + enclosure + dry box |
| **PEEK/PEI** | Needs 380°C+ hotend, not feasible |
| **TPU <90A** | Too soft for Bowden, needs direct drive |

### Recommended Ender 3 V2 Upgrades for More Materials
1. **All-metal hotend** (Micro Swiss, Slice Mosquito) — unlocks 260°C+, enables nylon/ABS/PC
2. **Direct drive conversion** — enables flexible TPU
3. **Enclosure** (IKEA Lack table + plexiglass or cardboard box) — enables ABS/ASA/Nylon
4. **Hardened steel nozzle** — enables carbon fiber and glass fiber filaments
5. **Filament dry box** (Sunlu, eSun, or DIY with desiccant) — essential for nylon
