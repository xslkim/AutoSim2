"""
Route B (Step 1 · v2.1 GTA Street-Level Realism) — Bake/Pack CC0 Scan & Authored-UV PBR Textures
(including Botanical Leaf Opacity Masks, CC0 Vehicle Clear-Coat Triplets & Poly Haven Prop Maps),
Export Modular `SM_GM_*.fbx` Static Meshes with Custom Split Normals & ASCII Slot IDs,
and Write `materials.json` + `instances.json` for Unreal Engine 5.8 (`GuomaoCBD`).
"""

from __future__ import annotations

import json
import math
import re
import shutil
import time
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List

import bpy
import numpy as np
import yaml
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "beijing_guomao"
COMPILED_DIR = OUT_ROOT / "compiled"
SCAN_DIR = OUT_ROOT / "art" / "textures"
EXPORT_DIR = OUT_ROOT / "route_b" / "export"
TEX_OUT_DIR = EXPORT_DIR / "textures"
MESH_OUT_DIR = EXPORT_DIR / "meshes"
CFG_PATH = REPO_ROOT / "configs" / "cities" / "beijing_chaoyang_guomao.yaml"

SURFACE_SCAN_MAP = {
    "asphalt": "asphalt_04",
    "asphalt_damaged": "road_damaged_clean",
    "worn_asphalt": "worn_asphalt",
    "oldroad": "asphalt_02",
    "sidewalk": "concrete_pavement",
    "square_pavers": "square_concrete_pavers",
    "stone": "granite_tile",
    "granite_02": "granite_tile_02",
    "cast": "concrete_pavers_02",
    "concrete": "concrete_layers_02",
    "court": "concrete_floor_worn_001",
    "roof": "concrete_floor_worn_001",
    "plaster": "grey_plaster_02",
    "brick": "red_brick_03",
    "grass": "forrest_ground_01",
    "soil": "forrest_ground_01",
    "leaf_soil": "forest_leaves_02",
    "bark": "bark_willow_02",
    "bark_platanus": "bark_platanus",
    "bark_hackberry": "chinese_hackberry_bark",
    "bark_zelkova": "japanese_zelkova_bark",
}


def slugify_ascii(text: str, fallback: str) -> str:
    ascii_part = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    return ascii_part if len(ascii_part) >= 3 else fallback


def prepare_scan_pbr_triplets(ph_meta: Dict[str, Any]) -> Dict[str, Dict[str, str]]:
    """Builds 1024x1024 UE-ready (_BC, _N, _ORM, _OP) PNG texture packs for physical scans + flat defaults."""
    TEX_OUT_DIR.mkdir(parents=True, exist_ok=True)
    result: Dict[str, Dict[str, str]] = {}

    flat_bc = TEX_OUT_DIR / "T_GM_Flat_BC.png"
    flat_n = TEX_OUT_DIR / "T_GM_Flat_N.png"
    flat_orm = TEX_OUT_DIR / "T_GM_Flat_ORM.png"
    flat_op = TEX_OUT_DIR / "T_GM_Flat_OP.png"
    if not (flat_bc.exists() and flat_n.exists() and flat_orm.exists() and flat_op.exists()):
        Image.fromarray(np.full((64, 64, 3), 255, dtype=np.uint8)).save(flat_bc)
        n_arr = np.zeros((64, 64, 3), dtype=np.uint8)
        n_arr[:, :] = [128, 128, 255]
        Image.fromarray(n_arr).save(flat_n)
        orm_arr = np.zeros((64, 64, 3), dtype=np.uint8)
        orm_arr[:, :] = [255, 255, 255]
        Image.fromarray(orm_arr).save(flat_orm)
        Image.fromarray(np.full((64, 64), 255, dtype=np.uint8), mode="L").save(flat_op)

    result["flat"] = {
        "base_color": "textures/T_GM_Flat_BC.png",
        "normal": "textures/T_GM_Flat_N.png",
        "orm": "textures/T_GM_Flat_ORM.png",
        "opacity": "textures/T_GM_Flat_OP.png",
    }

    for _kind, scan_id in SURFACE_SCAN_MAP.items():
        if scan_id in result:
            continue
        maps = ph_meta.get(scan_id, {}).get("maps", {})
        bc_out = TEX_OUT_DIR / f"T_GM_{scan_id}_BC.png"
        n_out = TEX_OUT_DIR / f"T_GM_{scan_id}_N.png"
        orm_out = TEX_OUT_DIR / f"T_GM_{scan_id}_ORM.png"
        if not (bc_out.exists() and n_out.exists() and orm_out.exists()):
            diff_file = SCAN_DIR / maps.get("Diffuse", "")
            nor_file = SCAN_DIR / maps.get("nor_gl", "")
            ro_file = SCAN_DIR / maps.get("Rough", "")
            sz = (1024, 1024)

            if diff_file.is_file():
                d_img = Image.open(diff_file).convert("RGB").resize(sz, Image.Resampling.BILINEAR)
                d_np = np.asarray(d_img, dtype=np.float32)
                lum = 0.299 * d_np[:, :, 0] + 0.587 * d_np[:, :, 1] + 0.114 * d_np[:, :, 2]
                mean_l = max(25.0, float(lum.mean()))
                norm_l = np.clip((lum / mean_l) * 212.0, 55.0, 255.0).astype(np.uint8)
                Image.fromarray(np.stack([norm_l, norm_l, norm_l], axis=-1)).save(bc_out)
            else:
                Image.fromarray(np.full((64, 64, 3), 220, dtype=np.uint8)).save(bc_out)

            if nor_file.is_file():
                Image.open(nor_file).convert("RGB").resize(sz, Image.Resampling.BILINEAR).save(n_out)
            else:
                shutil.copy2(flat_n, n_out)

            if ro_file.is_file():
                r_np = np.asarray(Image.open(ro_file).convert("L").resize(sz, Image.Resampling.BILINEAR), dtype=np.uint8)
            else:
                r_np = np.full(sz, 190, dtype=np.uint8)
            ao_np = np.full_like(r_np, 255)
            met_np = np.full_like(r_np, 255)
            Image.fromarray(np.stack([ao_np, r_np, met_np], axis=-1)).save(orm_out)

        result[scan_id] = {
            "base_color": f"textures/T_GM_{scan_id}_BC.png",
            "normal": f"textures/T_GM_{scan_id}_N.png",
            "orm": f"textures/T_GM_{scan_id}_ORM.png",
            "opacity": "textures/T_GM_Flat_OP.png",
        }
    return result


def lin_to_srgb(c: float) -> float:
    c = max(0.0, min(1.0, float(c)))
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1.0 / 2.4)) - 0.055


_AUTHORED_FILE_CACHE: Dict[str, str] = {}
_AUTHORED_ALPHA_CACHE: Dict[str, str] = {}


def prepare_authored_pbr_pack(idx: int, spec: Dict[str, Any], flat_pack: Dict[str, str]) -> Dict[str, str]:
    """Prepares deduplicated full-color _BC, _N, _ORM, and _OP textures for authored-UV vehicles, foliage, R46 & props."""
    extra = spec.get("extra", {})
    bc_src = Path(extra.get("bc_path", "")) if extra.get("bc_path") else None
    op_src = Path(extra.get("op_path", "")) if extra.get("op_path") else None
    nor_src = Path(extra.get("nor_path", "")) if extra.get("nor_path") else None
    orm_src = Path(extra.get("orm_path", "")) if extra.get("orm_path") else None

    src_hint = bc_src.stem if bc_src else spec["name"]
    tag = f"T_GM_Auth_{idx:04d}_{slugify_ascii(src_hint, 'asset')[:26]}"
    out: Dict[str, str] = dict(flat_pack)

    if bc_src and bc_src.is_file():
        bkey = f"bc:{bc_src.resolve()}"
        if bkey in _AUTHORED_FILE_CACHE:
            out["base_color"] = _AUTHORED_FILE_CACHE[bkey]
            if (op_src is None or not op_src.is_file()) and bkey in _AUTHORED_ALPHA_CACHE:
                out["opacity"] = _AUTHORED_ALPHA_CACHE[bkey]
        else:
            bc_dst = TEX_OUT_DIR / f"{tag}_BC.png"
            with Image.open(bc_src) as im:
                im.convert("RGB").save(bc_dst)
                _AUTHORED_FILE_CACHE[bkey] = f"textures/{bc_dst.name}"
                out["base_color"] = _AUTHORED_FILE_CACHE[bkey]
                if (op_src is None or not op_src.is_file()) and im.mode == "RGBA":
                    op_dst = TEX_OUT_DIR / f"{tag}_OP.png"
                    im.getchannel("A").save(op_dst)
                    _AUTHORED_ALPHA_CACHE[bkey] = f"textures/{op_dst.name}"
                    out["opacity"] = _AUTHORED_ALPHA_CACHE[bkey]

    if op_src and op_src.is_file():
        okey = f"op:{op_src.resolve()}"
        if okey not in _AUTHORED_FILE_CACHE:
            op_dst = TEX_OUT_DIR / f"{tag}_OP.png"
            with Image.open(op_src) as im_op:
                im_op.convert("L").save(op_dst)
            _AUTHORED_FILE_CACHE[okey] = f"textures/{op_dst.name}"
        out["opacity"] = _AUTHORED_FILE_CACHE[okey]

    if nor_src and nor_src.is_file():
        nkey = f"n:{nor_src.resolve()}"
        if nkey not in _AUTHORED_FILE_CACHE:
            n_dst = TEX_OUT_DIR / f"{tag}_N.png"
            with Image.open(nor_src) as im_n:
                im_n.convert("RGB").save(n_dst)
            _AUTHORED_FILE_CACHE[nkey] = f"textures/{n_dst.name}"
        out["normal"] = _AUTHORED_FILE_CACHE[nkey]

    if orm_src and orm_src.is_file():
        mkey = f"orm:{orm_src.resolve()}"
        if mkey not in _AUTHORED_FILE_CACHE:
            orm_dst = TEX_OUT_DIR / f"{tag}_ORM.png"
            with Image.open(orm_src) as im_m:
                im_m.convert("RGB").save(orm_dst)
            _AUTHORED_FILE_CACHE[mkey] = f"textures/{orm_dst.name}"
        out["orm"] = _AUTHORED_FILE_CACHE[mkey]

    return out


def enu_look_to_ue_camera(eye_enu: List[float], tgt_enu: List[float], focal_mm: float) -> Dict[str, Any]:
    loc_cm = [eye_enu[0] * 100.0, -eye_enu[1] * 100.0, eye_enu[2] * 100.0]
    dx = tgt_enu[0] - eye_enu[0]
    dy = tgt_enu[1] - eye_enu[1]
    dz = tgt_enu[2] - eye_enu[2]
    L = max(1e-6, math.sqrt(dx * dx + dy * dy + dz * dz))
    fx, fy, fz = dx / L, -dy / L, dz / L
    horiz = math.hypot(fx, fy)
    yaw_deg = math.degrees(math.atan2(fy, fx))
    pitch_deg = math.degrees(math.atan2(fz, horiz))
    hfov_deg = math.degrees(2.0 * math.atan(36.0 / (2.0 * float(focal_mm))))
    return {
        "ue_location_cm": [round(v, 3) for v in loc_cm],
        "ue_rotator_deg": {"pitch": round(pitch_deg, 4), "yaw": round(yaw_deg, 4), "roll": 0.0},
        "hfov_deg": round(hfov_deg, 4),
        "expected_forward_ue": [round(fx, 6), round(fy, 6), round(fz, 6)],
    }


def sun_az_el_to_ue_rotator(az_deg_cw_from_north: float, el_deg: float) -> Dict[str, Any]:
    az = math.radians(az_deg_cw_from_north)
    el = math.radians(el_deg)
    rx_enu = -math.sin(az) * math.cos(el)
    ry_enu = -math.cos(az) * math.cos(el)
    rz_enu = -math.sin(el)
    rx_ue, ry_ue, rz_ue = rx_enu, -ry_enu, rz_enu
    yaw_deg = math.degrees(math.atan2(ry_ue, rx_ue))
    pitch_deg = math.degrees(math.atan2(rz_ue, math.hypot(rx_ue, ry_ue)))
    return {
        "rotator_deg": {"pitch": round(pitch_deg, 4), "yaw": round(yaw_deg, 4), "roll": 0.0},
        "light_ray_dir_ue": [round(rx_ue, 6), round(ry_ue, 6), round(rz_ue, 6)],
    }


def main() -> None:
    import sys
    mats_only = "--materials-only" in sys.argv
    t0 = time.monotonic()
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    TEX_OUT_DIR.mkdir(parents=True, exist_ok=True)
    for stale_auth in TEX_OUT_DIR.glob("T_GM_Auth_*.png"):
        stale_auth.unlink()
    if not mats_only:
        if MESH_OUT_DIR.exists():
            shutil.rmtree(MESH_OUT_DIR)
        MESH_OUT_DIR.mkdir(parents=True, exist_ok=True)

    cfg = yaml.safe_load(CFG_PATH.read_text(encoding="utf-8"))
    ph_meta = json.loads((SCAN_DIR / "license.json").read_text(encoding="utf-8")) if (SCAN_DIR / "license.json").exists() else {}
    tex_packs = prepare_scan_pbr_triplets(ph_meta)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0

    global_mat_map: Dict[str, str] = {}
    materials_manifest: Dict[str, Any] = {}
    bl_mats: Dict[str, bpy.types.Material] = {}

    def register_ue_mat(spec: Dict[str, Any]) -> bpy.types.Material:
        key = json.dumps(spec, sort_keys=True, ensure_ascii=False)
        if key in global_mat_map:
            return bl_mats[global_mat_map[key]]
        idx = len(global_mat_map)
        kind = spec["kind"]
        extra = spec.get("extra", {})
        mi_id = f"MI_GM_{idx:04d}_{slugify_ascii(kind, 'mat')}"[:52]
        global_mat_map[key] = mi_id

        is_authored = bool(extra.get("authored_uv", False))
        if is_authored:
            tpack = prepare_authored_pbr_pack(idx, spec, tex_packs["flat"])
            uv_scale = round(1.0 / max(0.3, float(spec.get("tile_m", 3.0))), 5) if extra.get("world_uv_tile", False) else 1.0
            t_lin = extra.get("tint_linear")
            bc_srgb = [round(lin_to_srgb(c), 4) for c in t_lin] if (t_lin and t_lin != [1.0, 1.0, 1.0]) else [1.0, 1.0, 1.0]
            rough_val = 1.0 if extra.get("orm_path") else float(spec["rough"])
            metal_val = 1.0 if extra.get("orm_path") else float(spec["metal"])
        else:
            scan_key = SURFACE_SCAN_MAP.get(kind, "flat")
            tpack = tex_packs.get(scan_key, tex_packs["flat"])
            uv_scale = round(1.0 / max(0.3, float(spec.get("tile_m", 3.0))), 5)
            bc_srgb = spec["color"]
            rough_val = float(spec["rough"])
            metal_val = float(spec["metal"])

        if kind in ("authored_foliage", "foliage_3d"):
            shading = "foliage"
        elif kind in ("authored_car", "car_paint"):
            shading = "car_clearcoat"
        elif kind == "storefront_glass":
            shading = "storefront_glass"
        elif kind == "authored_masked":
            shading = "masked_prop"
        elif kind == "authored_emissive":
            shading = "emissive_tex"
        elif kind in ("curtain_glass", "clear_glass"):
            shading = "curtain_glass"
        elif kind == "water":
            shading = "reflective_water"
        elif kind in ("lantern_glow", "crown_glow", "streetlamp", "signal") or float(spec["emit"]) > 0.05:
            shading = "emissive"
        else:
            shading = "opaque"

        materials_manifest[mi_id] = {
            "label_zh": spec["name"],
            "kind": kind,
            "shading": shading,
            "authored_uv": is_authored,
            "base_color_srgb": bc_srgb,
            "sss_rgb": extra.get("sss_rgb", [0.42, 0.58, 0.16]),
            "roughness": rough_val,
            "metallic": metal_val,
            "emissive_strength": float(spec["emit"]),
            "uv_scale": uv_scale,
            "textures": tpack,
        }
        bmat = bpy.data.materials.new(name=mi_id)
        bl_mats[mi_id] = bmat
        return bmat

    mesh_records: List[Dict[str, Any]] = []
    static_instances: List[Dict[str, Any]] = []
    proto_mesh_id_map: Dict[str, str] = {}
    hism_buckets: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

    mesh_counter = 0
    for sec_name in ("landmarks", "streets_and_bridges", "urban_and_skyline"):
        sec_dir = COMPILED_DIR / sec_name
        sec_data = json.loads((sec_dir / "section.json").read_text(encoding="utf-8"))
        sec_bl_mats = [register_ue_mat(ms) for ms in sec_data["materials"]]

        for rec in sec_data["batches"]:
            if mats_only:
                continue
            npz_path = sec_dir / rec["file"]
            with np.load(npz_path) as data:
                verts = np.array(data["verts"], dtype=np.float32, copy=True)
                loops = np.ascontiguousarray(data["loops"], dtype=np.int32)
                starts = np.ascontiguousarray(data["loop_starts"], dtype=np.int32)
                totals = np.ascontiguousarray(data["loop_totals"], dtype=np.int32)
                mat_ids = np.ascontiguousarray(data["mat_indices"], dtype=np.int32)
                smooth = np.ascontiguousarray(data["smooth_flags"], dtype=np.bool_)
                uvs = np.ascontiguousarray(data["uvs"], dtype=np.float32)
                vnormals = np.ascontiguousarray(data["vert_normals"], dtype=np.float32) if "vert_normals" in data.files else None

            mesh_counter += 1
            slug = slugify_ascii(rec["proto_id"] or rec["name"], f"Batch{mesh_counter:04d}")
            mesh_id = f"SM_GM_{mesh_counter:04d}_{slug}"[:56]

            me = bpy.data.meshes.new(mesh_id)
            me.vertices.add(len(verts) // 3)
            me.loops.add(len(loops))
            me.polygons.add(len(starts))
            me.vertices.foreach_set("co", verts)
            me.loops.foreach_set("vertex_index", loops)
            me.polygons.foreach_set("loop_start", starts)
            me.polygons.foreach_set("loop_total", totals)

            unique_m, remapped = np.unique(mat_ids, return_inverse=True)
            slot_names = []
            for mid in unique_m:
                bm = sec_bl_mats[int(mid)]
                me.materials.append(bm)
                slot_names.append(bm.name)
            if len(unique_m) > 1:
                me.polygons.foreach_set("material_index", remapped.astype(np.int32))

            me.polygons.foreach_set("use_smooth", smooth)
            uv_layer = me.uv_layers.new(name="UVMap")
            if len(uvs) == len(loops) * 2:
                uv_layer.data.foreach_set("uv", uvs)
            me.update(calc_edges=True)
            me.validate(clean_customdata=False)

            has_custom_nrm = vnormals is not None and len(vnormals) == len(me.vertices) * 3
            if has_custom_nrm:
                me.normals_split_custom_set_from_vertices(vnormals.reshape(-1, 3).tolist())

            obj = bpy.data.objects.new(mesh_id, me)
            scene.collection.objects.link(obj)
            bpy.ops.object.select_all(action="DESELECT")
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj

            fbx_rel = f"meshes/{mesh_id}.fbx"
            fbx_abs = EXPORT_DIR / fbx_rel
            bpy.ops.export_scene.fbx(
                filepath=str(fbx_abs),
                use_selection=True,
                object_types={"MESH"},
                global_scale=1.0,
                apply_unit_scale=True,
                apply_scale_options="FBX_SCALE_NONE",
                use_space_transform=True,
                bake_space_transform=False,
                axis_forward="-Y",
                axis_up="Z",
                use_mesh_modifiers=False,
                mesh_smooth_type="OFF" if has_custom_nrm else "FACE",
                use_triangles=True,
                use_tspace=True,
                path_mode="AUTO",
            )

            mesh_records.append({
                "mesh_id": mesh_id,
                "label_zh": rec["name"],
                "category": rec["category"],
                "proto_id": rec["proto_id"],
                "fbx_relpath": fbx_rel,
                "num_faces": int(len(me.polygons)),
                "material_slots": slot_names,
            })

            if rec["proto_id"]:
                proto_mesh_id_map[rec["proto_id"]] = mesh_id
            else:
                static_instances.append({
                    "instance_id": f"static:{sec_name}:{mesh_id}",
                    "mesh_id": mesh_id,
                    "label_zh": rec["name"],
                    "category": rec["category"],
                    "pos_enu_m": [0.0, 0.0, 0.0],
                    "yaw_rad": 0.0,
                    "scale": [1.0, 1.0, 1.0],
                })

            scene.collection.objects.unlink(obj)
            bpy.data.objects.remove(obj)
            bpy.data.meshes.remove(me)

        for inst in sec_data["instances"]:
            hism_buckets[inst["proto_id"]].append(inst)

    hism_groups = []
    for pid, rows in sorted(hism_buckets.items()):
        mid = proto_mesh_id_map.get(pid)
        if not mid:
            continue
        hism_groups.append({
            "group_id": f"hism:{pid}",
            "proto_id": pid,
            "mesh_id": mid,
            "category": rows[0]["category"],
            "count": len(rows),
            "transforms_enu": [
                {"pos": r["pos"], "yaw": r["yaw"], "scale": r["scale"]}
                for r in rows
            ],
        })

    lt_day = cfg["lighting_presets"]["golden_afternoon"]
    lt_dusk = cfg["lighting_presets"]["dusk_twilight"]
    cameras_ue = {}
    for cspec in cfg["cameras"]:
        cid = cspec["id"]
        cameras_ue[cid] = {
            "name_zh": cspec["name"],
            "is_dusk": int(cspec.get("frame", 1)) >= 90,
            **enu_look_to_ue_camera(cspec["eye_en_m"], cspec["target_en_m"], float(cspec["focal_mm"])),
        }

    (EXPORT_DIR / "materials.json").write_text(
        json.dumps({"schema": "autosim2.guomao.materials.v2", "materials": materials_manifest}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    if mats_only:
        print(f"[Route B Export] Refreshed {len(materials_manifest)} materials & authored textures in {time.monotonic() - t0:.2f}s", flush=True)
        return
    (EXPORT_DIR / "instances.json").write_text(
        json.dumps({
            "schema": "autosim2.guomao.instances.v2",
            "origin_wgs84": cfg["origin_wgs84"],
            "lighting": {
                "day": {**lt_day, **sun_az_el_to_ue_rotator(lt_day["sun_azimuth_deg"], lt_day["sun_elevation_deg"])},
                "dusk": {**lt_dusk, **sun_az_el_to_ue_rotator(lt_dusk["sun_azimuth_deg"], lt_dusk["sun_elevation_deg"])},
            },
            "cameras": cameras_ue,
            "meshes": mesh_records,
            "static_instances": static_instances,
            "hism_groups": hism_groups,
        }, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(
        f"[Route B Export] Exported {len(mesh_records)} FBX meshes, {len(materials_manifest)} materials, "
        f"{len(static_instances)} static batches + {sum(g['count'] for g in hism_groups)} HISM instances in {time.monotonic() - t0:.2f}s",
        flush=True,
    )


if __name__ == "__main__":
    main()
