"""
Parametric CAD System for G1 - Part Families, Copies, Efficient Design
Works with trimesh + manifold3d (no libGL dependency)
"""

import trimesh
import numpy as np
import math
from typing import List, Dict, Tuple, Optional
import json
import os

class CylinderParams:
    """Parametric hollow cylinder"""
    def __init__(self, od, id, height, name="cylinder"):
        self.od = od  # outer diameter
        self.id = id  # inner diameter
        self.height = height
        self.name = name
    
    def to_dict(self):
        return {"od": self.od, "id": self.id, "height": self.height, "name": self.name}

class BoxParams:
    """Parametric box"""
    def __init__(self, length, width, height, wall_thickness=0, name="box"):
        self.length = length
        self.width = width
        self.height = height
        self.wall_thickness = wall_thickness
        self.name = name
    
    def to_dict(self):
        return {"length": self.length, "width": self.width, "height": self.height, 
                "wall_thickness": self.wall_thickness, "name": self.name}

class ParametricPart:
    """Part generator"""
    
    @staticmethod
    def hollow_cylinder(od, id, height):
        """Generate hollow cylinder"""
        outer_r = od / 2
        inner_r = id / 2
        outer = trimesh.creation.cylinder(radius=outer_r, height=height, sections=128)
        inner = trimesh.creation.cylinder(radius=inner_r, height=height + 2, sections=128)
        result = outer.difference(inner)
        result.fix_normals()
        return result
    
    @staticmethod
    def box(length, width, height, wall_thickness=0):
        """Generate box"""
        outer = trimesh.creation.box(extents=[length, width, height])
        if wall_thickness > 0:
            inner_l = max(0.1, length - 2*wall_thickness)
            inner_w = max(0.1, width - 2*wall_thickness)
            inner_h = max(0.1, height - 2*wall_thickness)
            inner = trimesh.creation.box(extents=[inner_l, inner_w, inner_h])
            result = outer.difference(inner)
        else:
            result = outer
        result.fix_normals()
        return result

class PartFamily:
    """Design family with variants"""
    
    def __init__(self, name="family"):
        self.name = name
        self.variants = {}
    
    def add_variant(self, var_name, params):
        """Add variant"""
        self.variants[var_name] = params
    
    def generate_all(self, output_dir="output/stl"):
        """Generate STLs for all variants"""
        os.makedirs(output_dir, exist_ok=True)
        for var_name, params in self.variants.items():
            mesh = self._generate_mesh(params)
            if mesh:
                filepath = os.path.join(output_dir, f"{self.name}_{var_name}.stl")
                mesh.export(filepath)
                print(f"  ✓ {var_name}: {filepath}")
    
    def _generate_mesh(self, params):
        """Generate mesh"""
        if isinstance(params, CylinderParams):
            return ParametricPart.hollow_cylinder(params.od, params.id, params.height)
        elif isinstance(params, BoxParams):
            return ParametricPart.box(params.length, params.width, params.height, params.wall_thickness)
        return None
    
    def save_table(self, json_path):
        """Save design table"""
        data = {
            "family": self.name,
            "variants": {name: params.to_dict() for name, params in self.variants.items()}
        }
        with open(json_path, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"Saved: {json_path}")

class PartArray:
    """Array/copy operations"""
    
    @staticmethod
    def linear_array(mesh, count, direction, spacing):
        """Linear array"""
        direction = np.array(direction) / np.linalg.norm(direction)
        copies = []
        for i in range(count):
            offset = direction * spacing * i
            copy = mesh.copy()
            copy.apply_translation(offset)
            copies.append(copy)
        return copies
    
    @staticmethod
    def circular_array(mesh, count, radius, axis="z"):
        """Circular array"""
        copies = []
        angle_step = 2 * math.pi / count
        for i in range(count):
            angle = angle_step * i
            if axis == "z":
                x, y = radius * math.cos(angle), radius * math.sin(angle)
                pos = [x, y, 0]
            else:
                pos = [0, 0, 0]
            copy = mesh.copy()
            copy.apply_translation(pos)
            copies.append(copy)
        return copies

if __name__ == "__main__":
    print("=== Parametric CAD System ===\n")
    print("Creating cylinder family (5 variants)...")
    
    family = PartFamily("cylinders")
    family.add_variant("small", CylinderParams(30, 15, 40))
    family.add_variant("medium", CylinderParams(40, 20, 50))
    family.add_variant("large", CylinderParams(50, 25, 60))
    family.add_variant("tall", CylinderParams(40, 20, 80))
    family.add_variant("thick", CylinderParams(50, 30, 50))
    
    family.generate_all()
    family.save_table("output/cylinder_family.json")
    
    print("\n✅ Parametric CAD system ready!")

class PartAssembly:
    """Multi-part assembly management"""
    
    def __init__(self, name="assembly"):
        self.name = name
        self.parts = []  # List of (part_name, mesh, position, rotation)
    
    def add_part(self, name, mesh, position=(0,0,0), rotation=None):
        """Add part to assembly"""
        part_copy = mesh.copy()
        part_copy.apply_translation(position)
        if rotation is not None:
            part_copy.apply_transform(rotation)
        self.parts.append((name, part_copy))
        print(f"  ✓ {name} added at {position}")
    
    def export_combined(self, filepath):
        """Export as single merged STL"""
        if not self.parts:
            print("Assembly is empty!")
            return
        meshes = [mesh for _, mesh in self.parts]
        combined = trimesh.util.concatenate(meshes)
        combined.export(filepath)
        print(f"Combined assembly: {filepath}")
    
    def export_parts(self, output_dir="output/stl"):
        """Export each part separately"""
        import os
        os.makedirs(output_dir, exist_ok=True)
        for name, mesh in self.parts:
            filepath = os.path.join(output_dir, f"{self.name}_{name}.stl")
            mesh.export(filepath)
            print(f"  ✓ {name}: {filepath}")
