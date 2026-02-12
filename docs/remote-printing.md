# Remote 3D Printer Control

> G1 Knowledge Base | Last updated: 2026-02-11
> Goal: G1 sends G-code directly to Ender 3 V2 from WhatsApp chat — no SD card needed.

---

## Table of Contents
1. [Overview & Options](#overview)
2. [OctoPrint](#octoprint)
3. [Klipper + Moonraker](#klipper--moonraker)
4. [Creality WiFi / Cloud](#creality-wifi--cloud)
5. [Repetier Server](#repetier-server)
6. [Direct Serial Control](#direct-serial-control-pyserial)
7. [OctoPrint API Examples](#octoprint-api-examples)
8. [What Khaled Needs to Set Up](#what-khaled-needs-to-set-up)
9. [How G1 Integrates](#how-g1-integrates)

---

## Overview

| Solution | Cost | Difficulty | API Quality | Speed Boost | Recommendation |
|----------|------|-----------|-------------|-------------|---------------|
| **OctoPrint** | ~$50 (Pi) | Easy | ★★★★★ | None | **Best for us** |
| **Klipper + Moonraker** | ~$50 (Pi) | Medium | ★★★★★ | Yes (2-3×) | Best long-term |
| **Creality Cloud** | $20-40 (WiFi box) | Easy | ★★☆☆☆ | None | Not recommended (closed) |
| **Repetier Server** | ~$50 (Pi) | Easy | ★★★★☆ | None | Good alternative |
| **Direct Serial** | $0 (USB cable) | Hard | DIY | None | Fragile, last resort |

**Recommendation:** Start with **OctoPrint** (easiest, best API, huge plugin ecosystem). Migrate to **Klipper + Moonraker** later for speed benefits while keeping full API access.

---

## OctoPrint

### What It Is
Open-source web interface and print server for 3D printers. Runs on a Raspberry Pi connected to the printer via USB. Provides a REST API, webcam streaming, plugin system, and full printer control from any browser.

### Architecture
```
[G1 Agent] --HTTP/REST--> [OctoPrint on Raspberry Pi] --USB Serial--> [Ender 3 V2]
                                    |
                              [Webcam stream]
                                    |
                          [Khaled's phone/browser]
```

### Key Features
- Upload G-code files via API or drag-and-drop
- Start/pause/cancel prints remotely
- Real-time temperature monitoring and control
- Webcam live view + timelapse recording
- G-code viewer and layer preview
- Terminal for sending raw G-code commands
- Plugin ecosystem (600+ plugins): Telegram notifications, filament manager, bed leveling visualizer, Spaghetti Detective (AI failure detection)

### REST API Overview
Base URL: `http://<pi-ip>:5000/api/`
Auth: `X-Api-Key: <your-api-key>` header on every request

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/version` | GET | Server version info |
| `/api/connection` | GET | Printer connection status |
| `/api/connection` | POST | Connect/disconnect printer |
| `/api/printer` | GET | Printer state, temps, flags |
| `/api/printer/command` | POST | Send raw G-code commands |
| `/api/printer/bed` | POST | Set bed temperature |
| `/api/printer/tool` | POST | Set nozzle temperature |
| `/api/job` | GET | Current job info (file, progress, time) |
| `/api/job` | POST | Start, cancel, pause, resume print |
| `/api/files/local` | GET | List uploaded files |
| `/api/files/local` | POST | Upload G-code file |
| `/api/files/local/<filename>` | POST | Select/print a file |
| `/api/files/local/<filename>` | DELETE | Delete a file |
| `/api/settings` | GET | OctoPrint settings |
| `/plugin/webcam/snapshot` | GET | Webcam snapshot (JPEG) |

### Setup on Raspberry Pi

#### Hardware Needed
- Raspberry Pi 3B+ or 4 (2GB+ RAM) — **Pi 4 4GB recommended**
- microSD card 16GB+ (32GB preferred)
- USB-A to micro-USB cable (Ender 3 V2 port)
- 5V 3A power supply for Pi
- **Optional:** Pi Camera Module v2 or USB webcam (for monitoring)
- **Optional:** Case with fan for Pi

#### Software Install (OctoPi)
```bash
# 1. Download OctoPi image (Raspberry Pi OS + OctoPrint pre-installed)
#    https://octoprint.org/download/

# 2. Flash to microSD with Raspberry Pi Imager
#    - Select "Other specific-purpose OS" → OctoPi
#    - Configure WiFi credentials in imager settings
#    - Set hostname: octopi.local
#    - Enable SSH, set password

# 3. Insert SD into Pi, power on, wait 2-3 minutes

# 4. Access OctoPrint
#    Browse to: http://octopi.local or http://<pi-ip>
#    Run the setup wizard:
#    - Create admin account
#    - Set printer profile (Ender 3 V2: 220×220×250mm, 0.4mm nozzle)
#    - Configure webcam (if attached)
#    - Get API key from Settings → API → Global API Key

# 5. Connect Pi to printer
#    - USB cable from Pi to Ender 3 V2
#    - In OctoPrint: Connection → Serial Port: /dev/ttyUSB0, Baudrate: 115200
#    - Click Connect
```

#### Network Configuration for Remote Access
For G1 to reach OctoPrint from the internet:

**Option A: Tailscale (Recommended — easiest, most secure)**
```bash
# On the Raspberry Pi:
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
# Note the Tailscale IP (e.g., 100.x.y.z)
# G1 accesses: http://100.x.y.z:5000/api/
```

**Option B: Port forwarding (less secure)**
- Router: forward external port (e.g., 5001) → Pi's IP:5000
- Use HTTPS with a reverse proxy (nginx) for security
- ⚠️ Exposes OctoPrint to internet — use strong API key + auth

**Option C: OctoEverywhere / Obico plugin**
- Cloud relay service, no port forwarding needed
- Free tier available, OctoEverywhere has generous limits
- Adds cloud URL that tunnels to local OctoPrint
- Some API limitations through the relay

---

## Klipper + Moonraker

### What It Is
**Klipper** replaces Marlin firmware. Runs on Raspberry Pi (heavy computation) + thin MCU firmware on printer board (just GPIO/stepper timing). **Moonraker** is the API server that sits between the web frontend and Klipper, exposing a REST API + WebSocket.

### Architecture
```
[G1 Agent] --HTTP/WS--> [Moonraker API] --IPC--> [Klipper on Pi] --Serial--> [MCU on Ender 3 V2]
                              |
                        [Mainsail/Fluidd Web UI]
                              |
                        [Webcam via crowsnest]
```

### Why Klipper Over OctoPrint?
| Feature | OctoPrint | Klipper + Moonraker |
|---------|-----------|-------------------|
| Print speed | Stock (50mm/s) | 150-300mm/s with input shaping |
| Input shaper | No | Yes (eliminates ringing) |
| Pressure advance | Marlin LA (driver issues) | Native, easy tune |
| API | REST only | REST + WebSocket (real-time) |
| Config changes | Some via API | Edit text file, restart |
| Macros | Limited | Powerful Jinja2 templates |
| Multi-MCU | No | Yes |

### Moonraker API
Base URL: `http://<pi-ip>:7125/`
Auth: API key or trusted client (IP-based)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/printer/info` | GET | Klipper state and info |
| `/printer/objects/query?heater_bed&extruder` | GET | Temperatures |
| `/printer/objects/query?print_stats` | GET | Print progress |
| `/printer/print/start` | POST | Start print |
| `/printer/print/pause` | POST | Pause |
| `/printer/print/resume` | POST | Resume |
| `/printer/print/cancel` | POST | Cancel |
| `/printer/gcode/script` | POST | Send G-code command |
| `/server/files/upload` | POST | Upload G-code file |
| `/server/files/list` | GET | List files |
| `/server/files/gcodes/<file>` | DELETE | Delete file |
| `/webcam/snapshot` | GET | Camera snapshot |
| `/machine/system_info` | GET | System info |

### WebSocket (Real-Time)
```
ws://<pi-ip>:7125/websocket
```
- Subscribe to printer status updates
- Real-time temperature, position, progress
- G-code responses
- More efficient than polling REST endpoints

### Setup
```bash
# Use KIAUH (Klipper Installation And Update Helper)
# On a fresh Raspberry Pi OS:

sudo apt update && sudo apt upgrade -y
cd ~ && git clone https://github.com/dw-0/kiauh.git
./kiauh/kiauh.sh

# In KIAUH menu, install:
# 1. Klipper
# 2. Moonraker
# 3. Mainsail (or Fluidd) — web frontend
# 4. Crowsnest — webcam streaming

# Flash Klipper MCU firmware to Ender 3 V2:
# - In KIAUH: Advanced → Build + Flash firmware
# - Select STM32F103 for Ender 3 V2 (4.2.2 board)
# - Flash via SD card method

# Configure printer.cfg with Ender 3 V2 settings
# Many configs available: https://github.com/Klipper3d/klipper/tree/master/config
```

---

## Creality WiFi / Cloud

### Creality WiFi Box
- Small $20-40 device that plugs into Ender 3 V2 USB port
- Connects to WiFi, uploads to Creality Cloud
- Control via Creality Cloud app on phone

### Why Not Recommended
- **Closed ecosystem** — limited/no public API
- **Cloud dependency** — prints route through Creality's servers (privacy, latency, outages)
- **Limited features** — no plugin system, basic monitoring
- **Poor reliability** — frequent disconnects reported by community
- **No programmatic access** — can't integrate with G1

### Only Use If
- Khaled wants phone-only control with zero setup effort
- No Raspberry Pi available
- Don't need API integration

---

## Repetier Server

### What It Is
Commercial print server software (free for 1 printer, paid for multi). Runs on Pi or any Linux/Windows/Mac. Good API, supports multiple printers.

### API
Base URL: `http://<host>:3344/`
Auth: API key parameter `&apikey=<key>`

Similar capabilities to OctoPrint:
- Upload, print, pause, cancel
- Temperature control
- Webcam access
- G-code terminal

### When to Choose Over OctoPrint
- Managing multiple printers from one server
- Want commercial support
- Otherwise, OctoPrint or Klipper+Moonraker are better choices

---

## Direct Serial Control (pyserial)

### How It Works
Connect computer directly to printer via USB cable. Send G-code commands line by line over serial. The simplest approach but also the most fragile.

### Python Example
```python
"""
Direct serial G-code sender for Ender 3 V2.
Requires: pip install pyserial
Connect: USB cable from computer to printer
"""

import serial
import time

class PrinterSerial:
    def __init__(self, port='/dev/ttyUSB0', baudrate=115200):
        self.ser = serial.Serial(port, baudrate, timeout=5)
        time.sleep(2)  # Wait for printer to initialize
        self._flush_startup()

    def _flush_startup(self):
        """Read and discard startup messages."""
        while self.ser.in_waiting:
            self.ser.readline()

    def send_command(self, cmd: str) -> str:
        """Send a G-code command and wait for 'ok' response."""
        cmd = cmd.strip()
        if not cmd or cmd.startswith(';'):
            return ''  # Skip empty lines and comments

        self.ser.write(f"{cmd}\n".encode())
        
        # Wait for 'ok' response
        response_lines = []
        while True:
            line = self.ser.readline().decode().strip()
            if not line:
                continue
            response_lines.append(line)
            if line.startswith('ok'):
                break
            if 'error' in line.lower():
                raise RuntimeError(f"Printer error: {line}")
        
        return '\n'.join(response_lines)

    def get_temperatures(self) -> dict:
        """Query current temperatures."""
        resp = self.send_command('M105')
        # Parse: ok T:200.0 /200.0 B:60.0 /60.0
        temps = {}
        for part in resp.split():
            if part.startswith('T:'):
                temps['nozzle'] = float(part[2:])
            elif part.startswith('B:'):
                temps['bed'] = float(part[2:])
        return temps

    def home(self):
        """Home all axes."""
        self.send_command('G28')

    def set_temp(self, nozzle=None, bed=None):
        """Set temperatures (non-blocking)."""
        if nozzle is not None:
            self.send_command(f'M104 S{nozzle}')
        if bed is not None:
            self.send_command(f'M140 S{bed}')

    def print_file(self, gcode_path: str, progress_callback=None):
        """Send a G-code file line by line."""
        with open(gcode_path) as f:
            lines = [l.strip() for l in f if l.strip() and not l.startswith(';')]
        
        total = len(lines)
        for i, line in enumerate(lines):
            # Strip inline comments
            if ';' in line:
                line = line[:line.index(';')].strip()
            if not line:
                continue
            
            self.send_command(line)
            
            if progress_callback and i % 100 == 0:
                progress_callback(i / total * 100)

    def emergency_stop(self):
        """Emergency stop — kills heaters and motors immediately."""
        self.ser.write(b'M112\n')

    def close(self):
        self.ser.close()


# Usage example:
if __name__ == '__main__':
    printer = PrinterSerial('/dev/ttyUSB0')
    
    # Check temps
    temps = printer.get_temperatures()
    print(f"Nozzle: {temps['nozzle']}°C, Bed: {temps['bed']}°C")
    
    # Home
    printer.home()
    
    # Print a file
    def on_progress(pct):
        print(f"Progress: {pct:.1f}%")
    
    printer.print_file('output/gcode/my_part.gcode', on_progress)
    printer.close()
```

### Limitations
- **Fragile:** USB disconnect = failed print (no recovery)
- **No monitoring:** No webcam, no web UI
- **Blocking:** Computer must stay connected entire print
- **No buffering:** If serial hiccup, printer pauses/stutters
- **No resume:** Power loss = start over

**Verdict:** Only useful for testing. Use OctoPrint or Moonraker for real printing.

---

## OctoPrint API Examples

### Full Python Client

```python
"""
OctoPrint API client for G1 integration.
Upload G-code, start prints, monitor progress, get webcam snapshots.
"""

import requests
import time
from pathlib import Path


class OctoPrintClient:
    def __init__(self, host: str, api_key: str):
        """
        Args:
            host: OctoPrint URL (e.g., 'http://100.64.1.5:5000' or 'http://octopi.local')
            api_key: API key from OctoPrint Settings → API
        """
        self.base = host.rstrip('/')
        self.headers = {'X-Api-Key': api_key}

    def _get(self, path: str) -> dict:
        r = requests.get(f"{self.base}{path}", headers=self.headers, timeout=10)
        r.raise_for_status()
        return r.json()

    def _post(self, path: str, json=None, files=None) -> requests.Response:
        r = requests.post(f"{self.base}{path}", headers=self.headers,
                         json=json, files=files, timeout=30)
        r.raise_for_status()
        return r

    # ── Connection ──

    def get_connection(self) -> dict:
        """Get printer connection status."""
        return self._get('/api/connection')

    def connect(self, port='/dev/ttyUSB0', baudrate=115200):
        """Connect to printer."""
        self._post('/api/connection', json={
            'command': 'connect',
            'port': port,
            'baudrate': baudrate
        })

    def disconnect(self):
        """Disconnect from printer."""
        self._post('/api/connection', json={'command': 'disconnect'})

    # ── Printer State ──

    def get_printer_state(self) -> dict:
        """Get printer state (temps, flags, state text)."""
        return self._get('/api/printer')

    def get_temperatures(self) -> dict:
        """Get current temperatures.
        Returns: {'bed': {'actual': 60.0, 'target': 60.0},
                  'tool0': {'actual': 200.0, 'target': 200.0}}
        """
        state = self.get_printer_state()
        return state.get('temperature', {})

    def is_printing(self) -> bool:
        """Check if printer is currently printing."""
        state = self.get_printer_state()
        return state.get('state', {}).get('flags', {}).get('printing', False)

    def is_ready(self) -> bool:
        """Check if printer is connected and ready."""
        state = self.get_printer_state()
        flags = state.get('state', {}).get('flags', {})
        return flags.get('ready', False) and flags.get('operational', False)

    # ── Temperature Control ──

    def set_bed_temp(self, temp: int):
        """Set bed temperature."""
        self._post('/api/printer/bed', json={'command': 'target', 'target': temp})

    def set_nozzle_temp(self, temp: int):
        """Set nozzle temperature."""
        self._post('/api/printer/tool', json={'command': 'target', 'targets': {'tool0': temp}})

    # ── File Management ──

    def upload_gcode(self, file_path: str, select: bool = True, print_: bool = False) -> dict:
        """Upload a G-code file to OctoPrint.
        
        Args:
            file_path: Local path to .gcode file
            select: Auto-select file after upload
            print_: Auto-start printing after upload
        
        Returns: Upload response with file info
        """
        path = Path(file_path)
        with open(path, 'rb') as f:
            r = self._post('/api/files/local', files={
                'file': (path.name, f, 'application/octet-stream'),
                'select': (None, str(select).lower()),
                'print': (None, str(print_).lower()),
            })
        return r.json()

    def list_files(self) -> list:
        """List all uploaded G-code files."""
        data = self._get('/api/files/local')
        return data.get('files', [])

    def delete_file(self, filename: str):
        """Delete a file from OctoPrint."""
        r = requests.delete(f"{self.base}/api/files/local/{filename}",
                          headers=self.headers, timeout=10)
        r.raise_for_status()

    # ── Print Control ──

    def start_print(self, filename: str = None):
        """Start printing. If filename given, select it first."""
        if filename:
            self._post(f'/api/files/local/{filename}', json={
                'command': 'select', 'print': True
            })
        else:
            self._post('/api/job', json={'command': 'start'})

    def pause_print(self):
        """Pause current print."""
        self._post('/api/job', json={'command': 'pause', 'action': 'pause'})

    def resume_print(self):
        """Resume paused print."""
        self._post('/api/job', json={'command': 'pause', 'action': 'resume'})

    def cancel_print(self):
        """Cancel current print."""
        self._post('/api/job', json={'command': 'cancel'})

    def get_job(self) -> dict:
        """Get current print job info.
        Returns: {
            'job': {'file': {'name': '...', 'size': ...}, 'estimatedPrintTime': ...},
            'progress': {'completion': 45.2, 'printTime': 3600, 'printTimeLeft': 4400},
            'state': 'Printing'
        }
        """
        return self._get('/api/job')

    # ── G-code Commands ──

    def send_gcode(self, *commands: str):
        """Send raw G-code commands.
        Example: send_gcode('G28', 'M104 S200')
        """
        self._post('/api/printer/command', json={'commands': list(commands)})

    # ── Webcam ──

    def get_snapshot(self, save_path: str = None) -> bytes:
        """Get webcam snapshot as JPEG bytes.
        
        Args:
            save_path: Optional path to save the image
        Returns: JPEG image bytes
        """
        # Default OctoPrint webcam snapshot URL
        r = requests.get(f"{self.base}/webcam/?action=snapshot",
                        headers=self.headers, timeout=10)
        r.raise_for_status()
        
        if save_path:
            with open(save_path, 'wb') as f:
                f.write(r.content)
        
        return r.content

    # ── Convenience ──

    def upload_and_print(self, gcode_path: str) -> dict:
        """One-call: upload G-code and start printing immediately."""
        return self.upload_gcode(gcode_path, select=True, print_=True)

    def get_status_summary(self) -> str:
        """Human-readable status string for WhatsApp messages."""
        try:
            job = self.get_job()
            temps = self.get_temperatures()
        except Exception as e:
            return f"❌ Can't reach printer: {e}"

        state = job.get('state', 'Unknown')
        
        nozzle = temps.get('tool0', {})
        bed = temps.get('bed', {})
        temp_str = (f"🌡 Nozzle: {nozzle.get('actual', '?')}°C/{nozzle.get('target', '?')}°C | "
                   f"Bed: {bed.get('actual', '?')}°C/{bed.get('target', '?')}°C")

        if state == 'Printing':
            progress = job.get('progress', {})
            pct = progress.get('completion', 0) or 0
            time_left = progress.get('printTimeLeft', 0) or 0
            filename = job.get('job', {}).get('file', {}).get('name', '?')
            
            hours = int(time_left // 3600)
            mins = int((time_left % 3600) // 60)
            
            return (f"🖨 **Printing:** {filename}\n"
                   f"📊 Progress: {pct:.1f}%\n"
                   f"⏱ Time left: {hours}h {mins}m\n"
                   f"{temp_str}")
        else:
            return f"🖨 State: {state}\n{temp_str}"

    def wait_for_completion(self, poll_interval: int = 30, callback=None):
        """Block until print completes. Optional callback(status_dict) each poll."""
        while True:
            job = self.get_job()
            state = job.get('state', '')
            
            if callback:
                callback(job)
            
            if state in ('Operational', 'Ready'):
                return True  # Print finished
            elif state in ('Error', 'Offline', 'Closed'):
                return False  # Something went wrong
            
            time.sleep(poll_interval)


# ── Usage Examples ──

if __name__ == '__main__':
    # Connect
    op = OctoPrintClient('http://octopi.local', 'YOUR_API_KEY_HERE')

    # Check status
    print(op.get_status_summary())

    # Upload and print
    op.upload_and_print('output/gcode/my_part.gcode')

    # Monitor until done
    def on_update(job):
        pct = job.get('progress', {}).get('completion', 0)
        print(f"  {pct:.1f}%...")

    success = op.wait_for_completion(poll_interval=60, callback=on_update)
    print("✅ Print complete!" if success else "❌ Print failed!")

    # Get a snapshot
    op.get_snapshot('snapshot.jpg')
```

### Using web_fetch (from G1 agent without requests library)

G1 can use the `web_fetch` tool to hit OctoPrint API endpoints if the OctoPrint instance is accessible:

```
# Check printer status
web_fetch: http://octopi.local:5000/api/job
  (with X-Api-Key header — may need to use requests via exec instead)

# Alternative: Python script via exec
exec: python3 -c "
import urllib.request, json
req = urllib.request.Request('http://PRINTER_IP:5000/api/job')
req.add_header('X-Api-Key', 'API_KEY')
resp = urllib.request.urlopen(req)
print(json.loads(resp.read()))
"
```

---

## What Khaled Needs to Set Up

### Shopping List

| Item | Price (approx) | Notes |
|------|----------------|-------|
| Raspberry Pi 4 (4GB) | €40-55 | 2GB works but 4GB is comfortable |
| microSD 32GB | €8-10 | Class 10 / A1 rated |
| USB-C power supply 5V/3A | €10-12 | Official Pi PSU recommended |
| USB-A to micro-USB cable | €5 | For Pi → Ender 3 V2 connection |
| Pi Camera Module v3 | €25-30 | Or any USB webcam (~€15) |
| Pi case with fan | €10-15 | Optional but keeps Pi cool |
| **Total** | **~€100-120** | One-time cost |

### Step-by-Step Setup

#### 1. Flash OctoPi
```
1. Download Raspberry Pi Imager: https://www.raspberrypi.com/software/
2. Insert microSD into computer
3. In Imager:
   - Choose OS → Other specific-purpose OS → OctoPi → OctoPi (stable)
   - Choose Storage → your microSD
   - Click gear icon ⚙️:
     - Set hostname: octopi
     - Enable SSH: password authentication
     - Set username: pi, password: <choose something>
     - Configure WiFi: your home SSID + password
     - Set locale: Europe/Berlin, DE keyboard
   - Write
4. Insert microSD into Pi, power on
5. Wait 3-5 minutes for first boot
```

#### 2. Access OctoPrint
```
1. Open browser: http://octopi.local
   (if that doesn't work, check router for Pi's IP address)
2. Follow setup wizard:
   - Create admin account
   - Printer profile: "Ender 3 V2"
     - Build volume: 220 × 220 × 250 mm
     - Origin: Lower Left
     - Heated bed: Yes
     - Nozzle: 0.4mm
   - Skip connectivity check
3. Settings → API → copy Global API Key
4. Send API key to G1 (WhatsApp message, I'll store it securely)
```

#### 3. Connect Printer
```
1. USB cable from Pi to Ender 3 V2 (micro-USB port on printer)
2. Turn on printer
3. In OctoPrint: Connection panel →
   - Serial Port: /dev/ttyUSB0 (auto-detect)
   - Baudrate: 115200
   - Click Connect
4. Should show "Operational" — you're connected!
```

#### 4. Set Up Webcam
```
# Pi Camera:
1. Connect ribbon cable to Pi's camera port
2. SSH into Pi: ssh pi@octopi.local
3. Edit config: sudo nano /boot/octopi.txt
4. Uncomment camera_raspi_options line
5. Reboot: sudo reboot

# USB Webcam:
1. Just plug it in — OctoPi auto-detects most USB webcams
2. Check: http://octopi.local/webcam/?action=stream
```

#### 5. Set Up Remote Access (Tailscale)
```
1. SSH into Pi: ssh pi@octopi.local
2. Install Tailscale:
   curl -fsSL https://tailscale.com/install.sh | sh
   sudo tailscale up
3. Authenticate in browser when prompted
4. Note the Tailscale IP (100.x.y.z)
5. Install Tailscale on phone too (same account)
6. Now access OctoPrint from anywhere: http://100.x.y.z:5000
7. Send me the Tailscale IP + API key — I can reach the printer!
```

---

## How G1 Integrates

### The Vision
```
Khaled (WhatsApp): "Print me a phone stand"
     ↓
G1: Designs model → generates STL → slices to G-code
     ↓
G1: Uploads G-code to OctoPrint via API
     ↓
G1: "🖨 Uploading phone_stand.gcode... ✅ uploaded!
     Ready to print. Estimated time: 1h 45m.
     Should I start printing?"
     ↓
Khaled: "Yes"
     ↓
G1: Starts print via API, monitors progress
     ↓
G1: Sends webcam snapshot every 30 min
G1: "📊 45% complete, ~58 min remaining 🌡 200°C/60°C"
     ↓
G1: "✅ Print complete! Come grab it 😊"
```

### Implementation Plan

#### Phase 1: Basic Integration (exec + urllib)
G1 already has shell access. Use Python's built-in `urllib` to call OctoPrint API:

```python
# Save as lib/octoprint_client.py in workspace
# G1 calls via exec: python3 lib/octoprint_client.py upload output/gcode/part.gcode

import urllib.request
import json
import sys

OCTOPRINT_URL = "http://100.x.y.z:5000"  # Tailscale IP
API_KEY = "stored-securely"  # from config file

def api_call(method, path, data=None):
    url = f"{OCTOPRINT_URL}{path}"
    headers = {'X-Api-Key': API_KEY, 'Content-Type': 'application/json'}
    
    if data:
        req = urllib.request.Request(url, json.dumps(data).encode(), headers, method=method)
    else:
        req = urllib.request.Request(url, headers=headers, method=method)
    
    with urllib.request.urlopen(req, timeout=15) as resp:
        if resp.status == 204:
            return {}
        return json.loads(resp.read())

def upload_and_print(gcode_path):
    """Upload G-code file and optionally start print."""
    import mimetypes
    from pathlib import Path
    
    path = Path(gcode_path)
    boundary = '----G1Boundary'
    
    body = (
        f'--{boundary}\r\n'
        f'Content-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
        f'Content-Type: application/octet-stream\r\n\r\n'
    ).encode()
    
    with open(path, 'rb') as f:
        body += f.read()
    
    body += f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="select"\r\n\r\ntrue'.encode()
    body += f'\r\n--{boundary}--\r\n'.encode()
    
    req = urllib.request.Request(
        f'{OCTOPRINT_URL}/api/files/local',
        body,
        {'X-Api-Key': API_KEY, 'Content-Type': f'multipart/form-data; boundary={boundary}'}
    )
    
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read())

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'status':
        print(json.dumps(api_call('GET', '/api/job'), indent=2))
    elif cmd == 'upload':
        result = upload_and_print(sys.argv[2])
        print(f"Uploaded: {result}")
    elif cmd == 'start':
        api_call('POST', '/api/job', {'command': 'start'})
        print("Print started!")
    elif cmd == 'cancel':
        api_call('POST', '/api/job', {'command': 'cancel'})
        print("Print cancelled!")
```

#### Phase 2: Monitoring Loop
Set up a cron job or background process that polls printer status and sends WhatsApp updates:

```python
# Runs every N minutes via cron
# Checks print progress, sends update if significant change

def check_and_notify():
    job = api_call('GET', '/api/job')
    state = job.get('state', '')
    progress = job.get('progress', {}).get('completion', 0) or 0
    
    # Load last known progress
    last = load_last_progress()  # from a state file
    
    # Notify at 25%, 50%, 75%, 100% milestones
    milestones = [25, 50, 75, 100]
    for m in milestones:
        if last < m <= progress:
            send_whatsapp_update(f"🖨 Print progress: {progress:.0f}%")
    
    if state == 'Operational' and last > 0:
        send_whatsapp_update("✅ Print complete!")
    
    save_last_progress(progress)
```

#### Phase 3: Full WhatsApp Commands
Khaled could send commands via WhatsApp that G1 interprets:
- "printer status" → G1 queries API, returns status + snapshot
- "start print" → G1 starts currently selected file
- "cancel print" → G1 cancels with confirmation
- "preheat PLA" → G1 sends temp commands (200°C nozzle, 60°C bed)
- "cooldown" → G1 sends M104 S0, M140 S0

### Security Considerations
- Store API key in a config file (not hardcoded)
- Use Tailscale for encrypted tunnel (don't expose port to internet)
- G1 should always ask confirmation before starting/cancelling prints
- Emergency stop (M112) available but should require explicit command
- Never auto-start prints without Khaled's confirmation (safety: is bed clear? right filament loaded?)
