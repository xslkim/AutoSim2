"""Headless Blender 4.2 High-Craft Procedural Asset Sculptor (`rabbit_mascot.npz`).

Generates a smooth subdivision-surface Year-of-the-Rabbit festive mascot sculpture
for Wangjing Huacai Commercial Center (`Ref_WJ_03_facade` & `Est_C08_D`), replacing
the legacy cylinder stack ("traffic cone with two sticks") with an organic rounded
sculpture:
  - Material slots:
      0: `white_body`   (glossy white fiberglass rabbit body, plump cheeks, ears, paws)
      1: `festive_red`  (octagonal Chinese pedestal drum, auspicious collar, scroll/ribbon, ear inner)
      2: `festive_gold` (pedestal cornice moldings, gold ingot / blessing plaque, collar bell)
      3: `eye_dark`     (expressive dark eyes & nose tip)
  - Canonical bounds: centered at `(0, 0)` in XY, base at `Z = 0.0 m`, total height `Z = 4.65 m`,
    facing `+X` (so `local_yaw = pi` faces `-X` West toward Guangshun North St!).
"""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
ASSET_DIR = REPO_ROOT / "outputs" / "wangjing_polish" / "procedural_assets"

BLENDER_SCRIPT = r'''
import bpy, bmesh, math, sys
import numpy as np
from pathlib import Path

out_npz = Path(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)

# Material index helper
MAT_NAMES = ["white_body", "festive_red", "festive_gold", "eye_dark"]
mats = []
for nm in MAT_NAMES:
    m = bpy.data.materials.new(nm)
    mats.append(m)

parts = []

def add_part(obj, mat_idx, subdiv=1):
    if subdiv > 0:
        mod = obj.modifiers.new("Subd", "SUBSURF")
        mod.levels = subdiv
        mod.render_levels = subdiv
    obj.data.materials.clear()
    for m in mats:
        obj.data.materials.append(m)
    for poly in obj.data.polygons:
        poly.material_index = mat_idx
    parts.append(obj)
    return obj

# 1. Tiered Octagonal Festive Pedestal (Z = 0.00 .. 1.52 m)
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.36, depth=0.22, location=(0, 0, 0.11))
add_part(bpy.context.active_object, 2, subdiv=0)  # gold base plinth

bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=1.24, depth=1.10, location=(0, 0, 0.77))
add_part(bpy.context.active_object, 1, subdiv=0)  # red octagonal drum

for z_ring, rad in ((0.25, 1.30), (0.80, 1.27), (1.34, 1.32)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=rad, depth=0.10, location=(0, 0, z_ring))
    add_part(bpy.context.active_object, 2, subdiv=0)  # gold moldings

bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=1.08, depth=0.16, location=(0, 0, 1.44))
add_part(bpy.context.active_object, 1, subdiv=0)  # upper red stage pad

# Front festive gold plaque on pedestal (+X front)
bpy.ops.mesh.primitive_cube_add(size=1.0, location=(1.22, 0.0, 0.78))
plq = bpy.context.active_object
plq.scale = (0.10, 0.78, 0.56)
add_part(plq, 2, subdiv=0)

# 2. Plump Seated White Rabbit Body & Belly (Z = 1.48 .. 2.86 m)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.82, location=(-0.05, 0.0, 2.15))
body = bpy.context.active_object
body.scale = (0.92, 0.98, 1.05)
add_part(body, 0, subdiv=1)

# Cute round tail (-X back)
bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.24, location=(-0.82, 0.0, 1.82))
add_part(bpy.context.active_object, 0, subdiv=1)

# Seated haunches & front feet pads (left/right Y)
for sy in (-1.0, 1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.38, location=(0.06, sy * 0.56, 1.76))
    hn = bpy.context.active_object
    hn.scale = (1.15, 0.78, 0.86)
    add_part(hn, 0, subdiv=1)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.24, location=(0.52, sy * 0.44, 1.60))
    ft = bpy.context.active_object
    ft.scale = (1.35, 0.92, 0.55)
    add_part(ft, 0, subdiv=1)

# Festive red cape/collar & gold bell around neck (Z = 2.68 m)
bpy.ops.mesh.primitive_torus_add(major_radius=0.58, minor_radius=0.13, major_segments=24, minor_segments=12, location=(0.04, 0.0, 2.68))
col = bpy.context.active_object
col.rotation_euler = (0.0, math.radians(8.0), 0.0)
add_part(col, 1, subdiv=1)

bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.16, location=(0.64, 0.0, 2.58))
add_part(bpy.context.active_object, 2, subdiv=1)

# Raised front arms + paws holding festive red-and-gold blessing scroll/ingot (+X front)
for sy in (-1.0, 1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.25, location=(0.46, sy * 0.50, 2.34))
    arm = bpy.context.active_object
    arm.scale = (1.35, 0.78, 0.78)
    arm.rotation_euler = (0.0, math.radians(18.0), sy * math.radians(-24.0))
    add_part(arm, 0, subdiv=1)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.76, 0.0, 2.26))
scr = bpy.context.active_object
scr.scale = (0.20, 0.76, 0.36)
add_part(scr, 1, subdiv=1)

bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.22, location=(0.85, 0.0, 2.30))
ing = bpy.context.active_object
ing.scale = (0.55, 1.35, 0.65)
add_part(ing, 2, subdiv=1)

# 3. Large Chubby Rabbit Head, Cheeks & Snout (Z = 2.72 .. 3.78 m)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.72, location=(0.06, 0.0, 3.24))
hd = bpy.context.active_object
hd.scale = (0.94, 1.08, 0.94)
add_part(hd, 0, subdiv=1)

for sy in (-1.0, 1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.38, location=(0.34, sy * 0.42, 3.06))
    chk = bpy.context.active_object
    chk.scale = (0.88, 0.96, 0.78)
    add_part(chk, 0, subdiv=1)

bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.24, location=(0.64, 0.0, 3.12))
snt = bpy.context.active_object
snt.scale = (0.75, 1.10, 0.72)
add_part(snt, 0, subdiv=1)

# Expressive eyes & pink/red nose + gold crown ornament
for sy in (-1.0, 1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=10, radius=0.105, location=(0.66, sy * 0.28, 3.34))
    eye = bpy.context.active_object
    eye.scale = (0.55, 0.85, 1.15)
    add_part(eye, 3, subdiv=0)

bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.075, location=(0.81, 0.0, 3.18))
add_part(bpy.context.active_object, 1, subdiv=0)

# 4. Sculpted Curved Rabbit Ears with Inner Festive Red Hollow (Z = 3.65 .. 4.65 m)
for sy in (-1.0, 1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=14, radius=0.24, location=(0.02, sy * 0.32, 4.14))
    ear = bpy.context.active_object
    ear.scale = (0.56, 0.82, 2.25)
    ear.rotation_euler = (sy * math.radians(-11.0), math.radians(-8.0), sy * math.radians(-6.0))
    add_part(ear, 0, subdiv=1)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.15, location=(0.11, sy * 0.33, 4.13))
    inr = bpy.context.active_object
    inr.scale = (0.32, 0.56, 1.78)
    inr.rotation_euler = (sy * math.radians(-11.0), math.radians(-8.0), sy * math.radians(-6.0))
    add_part(inr, 1, subdiv=1)

# Evaluate modifiers & merge into clean triangle/quad arrays
depsgraph = bpy.context.evaluated_depsgraph_get()
all_verts = []
all_tris = []
all_mids = []
v_offset = 0

for obj in parts:
    eval_obj = obj.evaluated_get(depsgraph)
    mesh = eval_obj.to_mesh()
    mesh.calc_loop_triangles()
    mw = obj.matrix_world
    verts = np.array([tuple(mw @ v.co) for v in mesh.vertices], dtype=np.float32)
    tris = np.array([tuple(lt.vertices) for lt in mesh.loop_triangles], dtype=np.int32) + v_offset
    mids = np.array([mesh.polygons[lt.polygon_index].material_index for lt in mesh.loop_triangles], dtype=np.int32)
    all_verts.append(verts)
    all_tris.append(tris)
    all_mids.append(mids)
    v_offset += len(verts)
    eval_obj.to_mesh_clear()

V = np.concatenate(all_verts, axis=0)
T = np.concatenate(all_tris, axis=0)
M = np.concatenate(all_mids, axis=0)
out_npz.parent.mkdir(parents=True, exist_ok=True)
np.savez_compressed(out_npz, verts=V, tris=T, mat_ids=M)
print(f"[BLENDER OK] Saved {out_npz} ({len(V)} verts, {len(T)} tris)")
'''


def main() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    blender_exe = Path(os.getenv("BLENDER_EXE", r"C:\Program Files\Blender Foundation\Blender 4.2\blender.exe"))
    if not blender_exe.is_file():
        raise FileNotFoundError(f"Blender 4.2 not found at {blender_exe}")
    script_file = ASSET_DIR / "_gen_rabbit.py"
    out_npz = ASSET_DIR / "rabbit_mascot.npz"
    script_file.write_text(BLENDER_SCRIPT, encoding="utf-8")

    res = subprocess.run(
        [str(blender_exe), "-b", "--factory-startup", "-P", str(script_file), "--", str(out_npz)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if res.returncode != 0 or not out_npz.is_file():
        raise RuntimeError(f"Blender asset generation failed:\n{res.stdout}\n{res.stderr}")
    for line in res.stdout.splitlines():
        if "[BLENDER OK]" in line:
            print(line)


if __name__ == "__main__":
    main()
