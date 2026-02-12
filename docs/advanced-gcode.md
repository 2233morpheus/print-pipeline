# Advanced G-Code: Marlin Features & Custom Macros

_Generated: 2026-02-11 03:45 UTC | Learning Session_

## Overview
RepRap/Marlin G-code extends standard ISO 6983 with custom M-codes for 3D printing. This doc covers macros, conditional patterns, and Ender 3 V2-specific features.

---

## Part 1: Core Marlin Commands (Beyond Basics)

### M104/M109 vs M140/M190 (Temperature)
| Command | Use Case | Blocking? |
|---------|----------|-----------|
| M104 S200 | Set nozzle temp, continue | No (fire and forget) |
| M109 S200 | Set nozzle, WAIT for temp | **Yes** (blocks) |
| M140 S60 | Set bed temp, continue | No |
| M190 S60 | Set bed, WAIT for temp | **Yes** (blocks) |

**Best Practice:**
```gcode
; Start sequence
G28           ; Home all axes
M140 S60      ; Start bed heating (async)
M104 S200     ; Start nozzle heating (async)
M190 S60      ; Wait for bed
M109 S200     ; Wait for nozzle
; Now both are ready
```
Parallelizing heats saves ~30-60s per print.

---

### M600: Filament Change Pause
Used for multi-color printing or manual filament swaps mid-print.

```gcode
; At layer 15 (mid-print):
M600 X0 Y220 Z50
; Printer:
; 1. Retracts current filament
; 2. Moves to park position (X0 Y220)
; 3. Lifts Z by 50mm
; 4. Waits for user input (button press on LCD)
; 5. Resumes from saved position
```

**Parameters:**
- `X Y Z` - Park position (optional; defaults to firmware setting)
- `E` - Retraction distance (optional)

**Use:** Khaled can insert M600 at specific layers for multi-color prints.

---

### M400: Synchronize Axes
Waits for all motion commands to complete before proceeding. Useful before critical operations.

```gcode
G1 X100 Y100 Z5 F3000
M400               ; Wait for move to finish
M104 S0             ; Now safe to cool nozzle
```

---

### M402/M401: Filament Load/Unload (Firmware 2.0.x)
Automatic filament feeding for compatible extruders.

```gcode
M401    ; Load filament (extrude ~10mm by default)
M402    ; Unload filament (retract ~10mm)
```

Not available on stock Ender 3 V2 Marlin. Skip unless Khaled upgrades firmware.

---

## Part 2: Custom Macros & Conditional Patterns

### Limitation: RepRap doesn't support native if/then
Unlike modern CNC, G-code has **NO conditional logic**. Workaround: Pre-compute in slicer/code.

### Pattern 1: Variable Temperature by Layer Height
Slicer generates different temp per profile, slicer embeds M104 in G-code.

```python
# Python pseudo-code (in slicer)
for layer in layers:
    if layer.height < 0.15:  # Fine detail
        gcode += "M104 S205\n"
    elif layer.height > 0.3:  # Fast
        gcode += "M104 S195\n"
```

### Pattern 2: Macro-like Subroutines (Call with M98/M99)
Marlin 2.x supports G-code subroutines via firmware scripts (RepRapFirmware style, NOT standard Marlin).

**Stock Marlin 1.1.x (Ender 3 V2):** Doesn't support M98 subroutine calls. Skip this.

### Pattern 3: Conditional Bed Leveling (Stock Marlin)
Modern firmware supports bed leveling conditionals:

```gcode
; Probe and level ONLY if X/Y is within range
M109 S200              ; Wait for nozzle
G28                    ; Home all axes
G29 P1 S                ; Probe and auto-level (if G29 enabled)
```

G29 behavior depends on Marlin config at compile time. Stock Ender 3 V2 doesn't have ABL (Auto Bed Leveling), so G29 won't do anything.

---

## Part 3: Advanced Print Control

### M900: Linear Advance / Pressure Advance
Compensates for nozzle pressure dynamics. Reduces blobs and over-extrusion at corners.

```gcode
M900 K0.18    ; Linear Advance factor (Marlin)
; or
M572 D0 S0.18 ; RepRapFirmware syntax
```

**Effect:** Adjusts extrusion rate during moves to maintain consistent pressure. Requires firmware support.

**Stock Ender 3 V2:** Likely disabled (CONFIG disabled). Would need recompile.

### M220/M221: Speed & Flow Override
Adjust speed/extrusion mid-print via LCD or G-code.

```gcode
M220 S90      ; Set speed to 90% (slow down)
M221 S110     ; Set flow to 110% (extrude more)
```

**Real use:**
```gcode
; Layer 10: running slow?
M220 S120     ; Speed up to 120%
; Layer 20: extrusion starving?
M221 S105     ; Extrusion +5%
```

These CAN be embedded in G-code, but usually adjusted via LCD during print.

---

## Part 4: Marlin-Specific Optimization

### M82 vs M83: Extruder Positioning Mode
| Command | Mode | Behavior |
|---------|------|----------|
| M82 | Absolute | E values are absolute positions (standard) |
| M83 | Relative | E values are incremental deltas |

**Best Practice:** Use M82 (absolute). Most slicers default to this.

```gcode
M82         ; Absolute extrusion
G1 X10 E5   ; Move to X10, extrude 5mm total
G1 X20 E10  ; Move to X20, extrude 10mm total (not +5)
```

### M73: Set Progress
For OctoPrint/Klipper integration.

```gcode
M73 P50     ; Print 50% complete
```

Not used by stock Marlin UI, but useful for remote monitoring.

---

## Part 5: Custom Macro Examples for Ender 3 V2

### Pre-Print Warmup (Optimized Start Sequence)
```gcode
; Optimized start macro
M104 S{nozzle_temp}    ; Start nozzle heat (async)
M140 S{bed_temp}       ; Start bed heat (async)
G28                    ; Home while heating
M109 S{nozzle_temp}    ; Wait for nozzle
M190 S{bed_temp}       ; Wait for bed
G92 E0                 ; Reset extruder
G1 Z2.0 F3000          ; Move Z up
G1 X0.1 Y20 Z0.28 F5000.0
G1 X0.1 Y200.0 Z0.28 F1500.0 E15   ; Purge line
G92 E0
```

### Mid-Print Nozzle Check (Pause & Inspect)
```gcode
; At layer 10, pause for nozzle inspection
M0        ; Pause (unconditional wait for user input)
; User checks nozzle, presses button
; Print resumes from exactly where it paused
```

**M0 vs M1:**
- M0 = Pause (requires button press to resume)
- M1 = Stop (thermal shutdown, requires restart)

Use M0 for inspections.

### Two-Color Print (M600)
```gcode
; Print first color (layers 0-15)
G1 X100 Y100 Z0.2 F3000 E50
; [... more layers ...]
; At layer 16, pause for color change
M600 X0 Y220 Z50
; [... rest of print with new color ...]
```

---

## Part 6: Ender 3 V2 Firmware Limitations & Workarounds

| Feature | Stock Marlin 1.1.x | Workaround |
|---------|-------------------|-----------|
| Linear Advance (M900) | Disabled | Recompile firmware |
| ABL / G29 | No probe | Manual leveling only |
| Conditional G-code | No | Pre-compute in slicer |
| M98 Subroutines | No | Embed full sequences |
| M600 Filament Change | **Yes** | Use M600 directly |
| Pressure Advance | No | Marlin 2.0 firmware upgrade |

---

## Part 7: Best Practices for G1

1. **Always start with temperature async, then home:**
   ```gcode
   M104 S200    ; Start nozzle
   M140 S60     ; Start bed
   G28          ; Home while heating
   M109 S200    ; Wait for nozzle
   M190 S60     ; Wait for bed
   ```

2. **Use M0 (Pause) for quality checkpoints:**
   ```gcode
   M0           ; Pause for inspection
   ```

3. **Embed M600 in multi-color sequences** that Khaled designs.

4. **Use M220/M221 for on-the-fly tuning** via G-code (not just LCD):
   ```gcode
   M220 S100    ; Normal speed
   ; [detailed layer]
   M220 S70     ; Slow for detail
   ; [back to normal]
   M220 S100
   ```

5. **Never rely on conditional logic** — pre-compute in Python/slicer code.

---

## References
- Marlin Docs: https://marlinfw.org/docs/gcode/
- RepRap G-code Wiki: https://reprap.org/wiki/G-code
- Stock Ender 3 V2 firmware: Creality Marlin 1.1.x (no frills)

---

_Updated: 2026-02-11 | Session: Mid-Sleep Learning_
