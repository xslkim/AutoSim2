#!/usr/bin/env python3
"""
Step 2 Basis & FBX Export Calibration (Blender side).

Run with:
  blender.exe --background --python tools/blender_pilot/calibrate_blender.py

Creates in Metric 1.0 (X=East, Y=North, Z=Up):
  1. `SM_CalibCube1m`: 1m x 1m x 1m cube centered at local pivot (0, 0, 0),
     spanning [-0.5, +0.5] m on X, Y, Z, with a 6-tile directional atlas texture
     (`T_CalibAtlas_BC.png`) showing distinct colors & asymmetric letters:
       +X (East) : Red    'E>'
       -X (West) : Cyan   'W>'
       +Y (North): Green  'N^'
       -Y (South): Yellow 'S_'
       +Z (Up)   : Blue   'U+'
       -Z (Down) : Gray   'D-'
  2. `SM_CalibAsymProbe`: Asymmetric L-triad starting at pivot (0, 0, 0) with:
       - Base block [0..0.3, 0..0.3, 0..0.3] m
       - East arm   extending to +X = +1.00 m ([0..1.00, 0..0.20, 0..0.20])
       - North arm  extending to +Y = +2.00 m ([0..0.20, 0..2.00, 0..0.20])
       - Up spire   extending to +Z = +1.50 m ([0..0.16, 0..0.16, 0..1.50])
     Distinct lengths (1.0m East, 2.0m North, 1.5m Up) make any axis swap, sign flip,
     or handedness reflection immediately measurable from imported UE bounding boxes.

Places basis probe instances in `calibration.blend` and `calibration_instances.json`:
  - `calib_origin_cube`   at ENU (0, 0, 0)       -> target UE (0, 0, 0) cm
  - `calib_east_marker`   at ENU (2, 0, 0)       -> target UE (200, 0, 0) cm
  - `calib_north_marker`  at ENU (0, 3, 0)       -> target UE (0, -300, 0) cm
  - `calib_up_marker`     at ENU (0, 0, 1)       -> target UE (0, 0, 100) cm
  - `calib_asym_unrot`    at ENU (0, 0, 1.6)     -> local +X=1m East, +Y=2m North, +Z=1.5m Up
  - `calib_asym_rot90ccw` at ENU (2, 3, 0), rotated +90 deg CCW around ENU Z:
       local +X (1.0m) -> points North (+Y_ENU) -> tip at ENU (2, 4, 0) -> UE (200, -400, 0) cm
       local +Y (2.0m) -> points West  (-X_ENU) -> tip at ENU (0, 3, 0) -> UE (0, -300, 0) cm
       local +Z (1.5m) -> points Up    (+Z_ENU) -> tip at ENU (2, 3, 1.5) -> UE (200, -300, 150) cm
"""

from __future__ import annotations

import json
import math
import struct
import zlib
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector


# 5x7 bitmap font for clear asymmetric orientation glyphs (no external font dependency)
GLYPHS_5X7 = {
    "E": [
        "11111",
        "10000",
        "10000",
        "11110",
        "10000",
        "10000",
        "11111",
    ],
    "W": [
        "10001",
        "10001",
        "10001",
        "10101",
        "10101",
        "11011",
        "10001",
    ],
    "N": [
        "10001",
        "11001",
        "10101",
        "10011",
        "10001",
        "10001",
        "10001",
    ],
    "S": [
        "01111",
        "10000",
        "10000",
        "01110",
        "00001",
        "00001",
        "11110",
    ],
    "U": [
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "01110",
    ],
    "D": [
        "11110",
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "11110",
    ],
    "R": [
        "11110",
        "10001",
        "10001",
        "11110",
        "10100",
        "10010",
        "10001",
    ],
    ">": [
        "00000",
        "01000",
        "00100",
        "00010",
        "00100",
        "01000",
        "00000",
    ],
    "^": [
        "00100",
        "01010",
        "10001",
        "00000",
        "00000",
        "00000",
        "00000",
    ],
}


def write_png_rgba(path: Path, img: np.ndarray) -> None:
    """Write uint8 HxWx4 RGBA numpy array (row 0 = top) to PNG."""
    h, w, c = img.shape
    assert c == 4
    raw_rows = b"".join(b"\x00" + img[y].tobytes() for y in range(h))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw_rows, 6)) + chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)


def draw_glyph(canvas: np.ndarray, x0: int, y0: int, ch: str, scale: int, fg: tuple[int, int, int, int]) -> None:
    rows = GLYPHS_5X7.get(ch, GLYPHS_5X7["R"])
    for r, row in enumerate(rows):
        for col, bit in enumerate(row):
            if bit == "1":
                y1 = y0 + r * scale
                x1 = x0 + col * scale
                canvas[y1 : y1 + scale, x1 : x1 + scale] = fg


def generate_calib_atlas(path: Path) -> None:
    """Create a 3x2 tile atlas (768x512, each tile 256x256) with asymmetric letters."""
    tile = 256
    img = np.zeros((tile * 2, tile * 3, 4), dtype=np.uint8)
    tiles = [
        # (col, row_from_top, bg_rgba, label1, label2)
        (0, 0, (215, 55, 50, 255), "E", ">"),   # Tile (0, top): +X East
        (1, 0, (45, 175, 195, 255), "W", "R"),  # Tile (1, top): -X West
        (2, 0, (55, 175, 70, 255), "N", "^"),   # Tile (2, top): +Y North
        (0, 1, (220, 185, 45, 255), "S", "R"),  # Tile (0, bot): -Y South
        (1, 1, (55, 95, 215, 255), "U", "^"),   # Tile (1, bot): +Z Up
        (2, 1, (110, 110, 120, 255), "D", "R"), # Tile (2, bot): -Z Down
    ]
    for tc, tr, bg, c1, c2 in tiles:
        x0, y0 = tc * tile, tr * tile
        img[y0 : y0 + tile, x0 : x0 + tile] = bg
        # Border frame
        b = 10
        border_col = (245, 245, 245, 255)
        img[y0 : y0 + b, x0 : x0 + tile] = border_col
        img[y0 + tile - b : y0 + tile, x0 : x0 + tile] = border_col
        img[y0 : y0 + tile, x0 : x0 + b] = border_col
        img[y0 : y0 + tile, x0 + tile - b : x0 + tile] = border_col
        # Asymmetric top-left corner notch so orientation is unambiguous
        img[y0 + b : y0 + 42, x0 + b : x0 + 42] = (20, 20, 20, 255)
        draw_glyph(img, x0 + 42, y0 + 72, c1, 16, (255, 255, 255, 255))
        draw_glyph(img, x0 + 142, y0 + 72, c2, 16, (25, 25, 25, 255))
    write_png_rgba(path, img)


def reset_scene_metric() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.unit_settings.length_unit = "METERS"


def make_calib_material(tex_path: Path) -> bpy.types.Material:
    mat = bpy.data.materials.new(name="MI_CalibAtlas")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.55
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(tex_path))
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def add_oriented_quad(
    bm: bmesh.types.BMesh,
    uv_layer: bmesh.types.BMLayerItem,
    corners: list[tuple[float, float, float]],
    tile_col: int,
    tile_row_from_top: int,
) -> None:
    """
    `corners` given in CCW order when viewed from outside:
      [bottom_left, bottom_right, top_right, top_left].
    Blender UV origin (0,0) is bottom-left of image; row_from_top=0 -> v in [0.5, 1.0].
    """
    verts = [bm.verts.new(c) for c in corners]
    face = bm.faces.new(verts)
    u0 = (tile_col + 0.02) / 3.0
    u1 = (tile_col + 0.98) / 3.0
    if tile_row_from_top == 0:
        v0, v1 = 0.51, 0.99
    else:
        v0, v1 = 0.01, 0.49
    uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for loop, uv in zip(face.loops, uvs):
        loop[uv_layer].uv = uv


def add_axis_box_to_bmesh(
    bm: bmesh.types.BMesh,
    uv_layer: bmesh.types.BMLayerItem,
    xmin: float,
    xmax: float,
    ymin: float,
    ymax: float,
    zmin: float,
    zmax: float,
    override_tile: tuple[int, int] | None = None,
) -> None:
    # +X (East): viewed from +X, right is +Y (North), up is +Z
    t_px = override_tile or (0, 0)
    add_oriented_quad(
        bm,
        uv_layer,
        [(xmax, ymin, zmin), (xmax, ymax, zmin), (xmax, ymax, zmax), (xmax, ymin, zmax)],
        *t_px,
    )
    # -X (West): viewed from -X, right is -Y (South), up is +Z
    t_nx = override_tile or (1, 0)
    add_oriented_quad(
        bm,
        uv_layer,
        [(xmin, ymax, zmin), (xmin, ymin, zmin), (xmin, ymin, zmax), (xmin, ymax, zmax)],
        *t_nx,
    )
    # +Y (North): viewed from +Y, right is -X (West), up is +Z
    t_py = override_tile or (2, 0)
    add_oriented_quad(
        bm,
        uv_layer,
        [(xmax, ymax, zmin), (xmin, ymax, zmin), (xmin, ymax, zmax), (xmax, ymax, zmax)],
        *t_py,
    )
    # -Y (South): viewed from -Y, right is +X (East), up is +Z
    t_ny = override_tile or (0, 1)
    add_oriented_quad(
        bm,
        uv_layer,
        [(xmin, ymin, zmin), (xmax, ymin, zmin), (xmax, ymin, zmax), (xmin, ymin, zmax)],
        *t_ny,
    )
    # +Z (Up): viewed from +Z looking down, right=+X (East), top=+Y (North)
    t_pz = override_tile or (1, 1)
    add_oriented_quad(
        bm,
        uv_layer,
        [(xmin, ymin, zmax), (xmax, ymin, zmax), (xmax, ymax, zmax), (xmin, ymax, zmax)],
        *t_pz,
    )
    # -Z (Down): viewed from -Z looking up, right=+X (East), top=-Y (South)
    t_nz = override_tile or (2, 1)
    add_oriented_quad(
        bm,
        uv_layer,
        [(xmin, ymax, zmin), (xmax, ymax, zmin), (xmax, ymin, zmin), (xmin, ymin, zmin)],
        *t_nz,
    )


def build_calib_cube_mesh(mat: bpy.types.Material) -> bpy.types.Mesh:
    mesh = bpy.data.meshes.new("SM_CalibCube1m")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    add_axis_box_to_bmesh(bm, uv_layer, -0.5, 0.5, -0.5, 0.5, -0.5, 0.5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    return mesh


def build_calib_asym_mesh(mat: bpy.types.Material) -> bpy.types.Mesh:
    mesh = bpy.data.meshes.new("SM_CalibAsymProbe")
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    # Origin block [0..0.28]^3
    add_axis_box_to_bmesh(bm, uv_layer, 0.0, 0.28, 0.0, 0.28, 0.0, 0.28)
    # East (+X) arm to X = 1.00 m (Red E tile)
    add_axis_box_to_bmesh(bm, uv_layer, 0.28, 1.00, 0.0, 0.20, 0.0, 0.20, override_tile=(0, 0))
    # North (+Y) arm to Y = 2.00 m (Green N tile)
    add_axis_box_to_bmesh(bm, uv_layer, 0.0, 0.20, 0.28, 2.00, 0.0, 0.20, override_tile=(2, 0))
    # Up (+Z) spire to Z = 1.50 m (Blue U tile)
    add_axis_box_to_bmesh(bm, uv_layer, 0.0, 0.16, 0.0, 0.16, 0.28, 1.50, override_tile=(1, 1))
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    return mesh


def export_single_mesh_fbx(mesh: bpy.types.Mesh, fbx_path: Path, axis_forward: str = "-Y", axis_up: str = "Z") -> None:
    """Export a single mesh centered at world origin (0,0,0) with identity transform."""
    bpy.ops.object.select_all(action="DESELECT")
    temp_obj = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.collection.objects.link(temp_obj)
    temp_obj.location = (0.0, 0.0, 0.0)
    temp_obj.rotation_euler = (0.0, 0.0, 0.0)
    temp_obj.scale = (1.0, 1.0, 1.0)
    temp_obj.select_set(True)
    bpy.context.view_layer.objects.active = temp_obj

    fbx_path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=str(fbx_path),
        use_selection=True,
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_NONE",
        use_space_transform=True,
        bake_space_transform=False,
        object_types={"MESH"},
        use_mesh_modifiers=True,
        mesh_smooth_type="FACE",
        use_tspace=True,
        use_triangles=True,
        add_leaf_bones=False,
        axis_forward=axis_forward,
        axis_up=axis_up,
        path_mode="RELATIVE",
    )

    bpy.data.objects.remove(temp_obj, do_unlink=True)


def matrix_to_rows(mat: Matrix) -> list[list[float]]:
    return [[round(float(mat[r][c]), 8) for c in range(4)] for r in range(4)]


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    export_calib_dir = repo_root / "outputs" / "parallel" / "bl" / "export" / "calibration"
    source_dir = repo_root / "outputs" / "parallel" / "bl" / "source"
    preview_dir = repo_root / "outputs" / "parallel" / "bl" / "preview"
    for d in (export_calib_dir, source_dir, preview_dir):
        d.mkdir(parents=True, exist_ok=True)

    reset_scene_metric()

    tex_path = export_calib_dir / "T_CalibAtlas_BC.png"
    generate_calib_atlas(tex_path)
    mat = make_calib_material(tex_path)

    cube_mesh = build_calib_cube_mesh(mat)
    asym_mesh = build_calib_asym_mesh(mat)

    # Export FBX with Blender's native Z-up, -Y forward convention (X=East=+Right, Y=North=-Forward, Z=Up)
    axis_forward = "-Y"
    axis_up = "Z"
    cube_fbx = export_calib_dir / "SM_CalibCube1m.fbx"
    asym_fbx = export_calib_dir / "SM_CalibAsymProbe.fbx"
    export_single_mesh_fbx(cube_mesh, cube_fbx, axis_forward=axis_forward, axis_up=axis_up)
    export_single_mesh_fbx(asym_mesh, asym_fbx, axis_forward=axis_forward, axis_up=axis_up)

    # Place calibration instances in Blender ENU scene
    placements = [
        ("calib_origin_cube", cube_mesh, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0)),
        ("calib_east_marker", cube_mesh, (2.0, 0.0, 0.0), (0.0, 0.0, 0.0)),
        ("calib_north_marker", cube_mesh, (0.0, 3.0, 0.0), (0.0, 0.0, 0.0)),
        ("calib_up_marker", cube_mesh, (0.0, 0.0, 1.0), (0.0, 0.0, 0.0)),
        ("calib_asym_unrot", asym_mesh, (0.0, 0.0, 1.6), (0.0, 0.0, 0.0)),
        ("calib_asym_rot90ccw", asym_mesh, (2.0, 3.0, 0.0), (0.0, 0.0, 90.0)),
    ]

    instances_data = []
    for inst_id, mesh, loc, rot_deg in placements:
        obj = bpy.data.objects.new(inst_id, mesh)
        bpy.context.collection.objects.link(obj)
        obj.location = Vector(loc)
        obj.rotation_mode = "XYZ"
        obj.rotation_euler = Euler([math.radians(a) for a in rot_deg], "XYZ")
        bpy.context.view_layer.update()
        instances_data.append(
            {
                "instance_id": inst_id,
                "mesh_id": mesh.name,
                "fbx_relpath": f"calibration/{mesh.name}.fbx",
                "parent_layer": "calibration",
                "pivot_local_m": [0.0, 0.0, 0.0],
                "material_overrides": {},
                "transform_local_to_enu_m": matrix_to_rows(obj.matrix_world),
                "expected_pivot_ue_cm": [
                    round(100.0 * loc[0], 4),
                    round(-100.0 * loc[1], 4),
                    round(100.0 * loc[2], 4),
                ],
            }
        )

    # Add camera & sun for Blender preview of calibration probes
    sun_data = bpy.data.lights.new("CalibSun", type="SUN")
    sun_data.energy = 4.0
    sun_obj = bpy.data.objects.new("CalibSun", sun_data)
    bpy.context.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = Euler((math.radians(40.0), 0.0, math.radians(-35.0)), "XYZ")

    cam_data = bpy.data.cameras.new("CalibCam")
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.angle = math.radians(65.0)
    cam_obj = bpy.data.objects.new("CalibCam", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = Vector((4.8, -4.2, 3.8))
    direction = (Vector((1.0, 1.4, 0.9)) - cam_obj.location).normalized()
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler("XYZ")
    bpy.context.scene.camera = cam_obj

    # World sky gray-blue so all 6 face colors read cleanly
    world = bpy.data.worlds.new("CalibWorld")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = (0.55, 0.65, 0.78, 1.0)
        bg.inputs[1].default_value = 1.0
    bpy.context.scene.world = world

    # Render quick Cycles calibration image
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    scene.render.filepath = str(preview_dir / "calib_blender.png")
    bpy.ops.render.render(write_still=True)

    # Save calibration .blend and JSON manifest
    blend_path = source_dir / "calibration.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    calib_manifest = {
        "schema": "citygen.bl.calibration.v1",
        "blender_version": bpy.app.version_string,
        "blender_unit_system": "METRIC",
        "blender_scale_length": 1.0,
        "fbx_export_options": {
            "global_scale": 1.0,
            "apply_unit_scale": True,
            "apply_scale_options": "FBX_SCALE_NONE",
            "use_space_transform": True,
            "bake_space_transform": False,
            "axis_forward": axis_forward,
            "axis_up": axis_up,
            "use_triangles": True,
            "use_tspace": True,
        },
        "texture": "calibration/T_CalibAtlas_BC.png",
        "instances": instances_data,
        "rotated_asym_expected_tips_ue_cm": {
            "pivot_cm": [200.0, -300.0, 0.0],
            "local_plus_x_1m_now_north_tip_cm": [200.0, -400.0, 0.0],
            "local_plus_y_2m_now_west_tip_cm": [0.0, -300.0, 0.0],
            "local_plus_z_1p5m_now_up_tip_cm": [200.0, -300.0, 150.0],
            "expected_world_aabb_min_cm": [0.0, -400.0, 0.0],
            "expected_world_aabb_max_cm": [200.0, -300.0, 150.0],
        },
    }
    (export_calib_dir / "calibration_instances.json").write_text(
        json.dumps(calib_manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(f"[calibrate_blender] Exported FBX + manifest to {export_calib_dir}")


if __name__ == "__main__":
    main()
