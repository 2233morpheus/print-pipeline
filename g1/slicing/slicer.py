"""
G1 Custom Slicer for Ender 3 V2
Robust G-code generation using trimesh.section properly.
"""

import numpy as np
import trimesh
import os
from typing import Tuple, Dict
from dataclasses import dataclass


@dataclass
class PrintProfile:
    name: str
    nozzle_temp: int
    bed_temp: int
    layer_height: float
    first_layer_height: float
    speed_perimeter: float
    speed_infill: float
    speed_travel: float
    line_width: float
    wall_count: int
    infill_percent: int
    retract_distance: float
    retract_speed: float
    bed_x: float = 220
    bed_y: float = 220


ENDER3_PLA = PrintProfile(
    name="Ender 3 V2 - PLA",
    nozzle_temp=200, bed_temp=60, layer_height=0.2, first_layer_height=0.28,
    speed_perimeter=50, speed_infill=80, speed_travel=150, line_width=0.4,
    wall_count=4, infill_percent=20, retract_distance=6, retract_speed=25,
)

ENDER3_PETG = PrintProfile(
    name="Ender 3 V2 - PETG",
    nozzle_temp=235, bed_temp=80, layer_height=0.2, first_layer_height=0.28,
    speed_perimeter=45, speed_infill=60, speed_travel=150, line_width=0.4,
    wall_count=4, infill_percent=20, retract_distance=5, retract_speed=25,
)


def _start_gcode(profile: PrintProfile) -> str:
    """Generate start G-code with async temperature."""
    gcode = f"; G1 Slicer - {profile.name}\n"
    gcode += f"G28\n"
    gcode += f"M140 S{profile.bed_temp}\n"
    gcode += f"M104 S{profile.nozzle_temp}\n"
    gcode += f"M190 S{profile.bed_temp}\n"
    gcode += f"M109 S{profile.nozzle_temp}\n"
    gcode += f"G92 E0\n"
    gcode += f"G1 Z2 F3000\n"
    return gcode


def _end_gcode() -> str:
    """Generate end G-code."""
    return "G91\nG1 E-2 F2700\nG1 Z10 F3000\nG90\nG1 X0 Y220 F3000\nM104 S0\nM140 S0\nM84\n"


def slice_mesh(mesh: trimesh.Trimesh, profile: PrintProfile = None, output_path: str = None) -> Tuple[str, float, int]:
    """
    Slice mesh to G-code.
    
    Returns: (gcode_string, total_distance_mm, n_layers)
    """
    if profile is None:
        profile = ENDER3_PLA
    
    mesh = mesh.copy()
    mesh.vertices[:, 2] -= mesh.vertices[:, 2].min()
    centroid = mesh.centroid[:2]
    mesh.vertices[:, 0] = mesh.vertices[:, 0] - centroid[0] + profile.bed_x / 2
    mesh.vertices[:, 1] = mesh.vertices[:, 1] - centroid[1] + profile.bed_y / 2
    
    z_max = mesh.vertices[:, 2].max()
    
    # Generate layer heights
    heights = []
    z = profile.first_layer_height
    while z <= z_max + 0.001:
        heights.append(z)
        z += profile.layer_height
    
    if not heights:
        heights = [profile.first_layer_height]
    
    # Build G-code
    gcode_lines = _start_gcode(profile).split('\n')
    total_distance = 0.0
    e_pos = 0.0
    current_pos = np.array([profile.bed_x / 2, profile.bed_y / 2])
    retracted = False
    
    # Extrusion per mm
    filament_rad = 1.75 / 2
    e_per_mm = (profile.line_width * profile.layer_height) / (np.pi * filament_rad ** 2)
    
    # Slice and generate G-code
    for layer_idx, z in enumerate(heights):
        try:
            section = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
            
            if section is None or len(section.entities) == 0:
                continue
            
            # Extract polylines using section.vertices and entity.points
            polylines = []
            for entity in section.entities:
                if hasattr(entity, 'points'):
                    indices = entity.points  # Array of indices into section.vertices
                    if len(indices) >= 2:
                        vertices = section.vertices[indices]  # Get actual 3D coords
                        polylines.append(vertices[:, :2])  # Use X, Y only
            
            if not polylines:
                continue
            
            # Print each polyline
            for polyline in polylines:
                if len(polyline) < 2:
                    continue
                
                # Travel to start
                start = polyline[0]
                dist = np.linalg.norm(start - current_pos)
                
                if dist > 0.5:
                    gcode_lines.append(f"G0 X{start[0]:.2f} Y{start[1]:.2f} F{profile.speed_travel * 60:.0f}")
                    retracted = False
                
                # Print polyline
                for pt in polyline[1:]:
                    dist = np.linalg.norm(pt - current_pos)
                    e_pos += dist * e_per_mm
                    gcode_lines.append(f"G1 X{pt[0]:.2f} Y{pt[1]:.2f} Z{z:.2f} E{e_pos:.3f} F{profile.speed_perimeter * 60:.0f}")
                    current_pos = pt
                    total_distance += dist
        
        except Exception:
            pass
    
    # End
    gcode_lines.append(_end_gcode())
    gcode_str = '\n'.join(gcode_lines)
    
    # Save
    if output_path:
        os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
        with open(output_path, 'w') as f:
            f.write(gcode_str)
    
    return gcode_str, total_distance, len(heights)


def estimate_print_time(gcode: str) -> Dict:
    """Estimate print time from G-code."""
    z_heights = set()
    time_seconds = 180  # Preheat
    
    for line in gcode.split('\n'):
        if 'Z' in line and ('G1' in line or 'G0' in line):
            try:
                z = float(line.split('Z')[1].split()[0])
                z_heights.add(z)
            except:
                pass
        
        # Rough time: 0.5 sec per move
        if 'G1' in line or 'G0' in line:
            time_seconds += 0.5
    
    return {
        'layers': len(z_heights),
        'distance': 0,
        'time_minutes': time_seconds / 60.0,
    }
