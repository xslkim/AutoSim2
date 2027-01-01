"""UE 5.9 High-Efficiency Mesh Exporter & Material Deduplicator.

Key rendering optimizations implemented at export time:
1. Opaque vs. Translucent Glass Mesh Separation:
   Splits opaque triangles (`nanite=True`) from architectural glass (`nanite=False`,
   `cast_shadow=False`). Prevents mixed glass slots from forcing 180k-triangle
   building batches out of Nanite and eliminates Non-Nanite VSM page overflow!
2. Baked Static Traffic Separation:
   Separates baked `_T_` street vehicles into a toggleable `baked_traffic` sub-part
   so UE projects can hide or keep static baked cars independently of configurable traffic.
3. Quantized Material Pool Signatures:
   Assigns canonical `pool_key` IDs so UE shares pooled `MaterialInstanceConstant`
   assets across the entire level instead of allocating thousands of per-slot MIDs.
4. Distance-Based Foliage Culling & Layer Culling Metadata:
   Applies profile-driven draw distances, shadow flags, and Distance Field flags.
"""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
from typing import Any, Dict, List, Sequence, Tuple

import mapbox_earcut as earcut
import numpy as np

_MAX_TRIS_OPAQUE = 220_000
_MAX_TRIS_GLASS = 90_000
_MAX_SLOTS = 56
_BLOCK = 90_000
_LEAF_RE = re.compile(r"twig|pine\d|leaf|leaves|foliage|shrub|forsythia|hedge\d|needle|crown", re.I)
_PBR_TEX_DIR = Path(__file__).resolve().parents[2] / "outputs" / "wangjing_polish" / "pbr_textures"


def _checked_tex(key: str, tile_m: float) -> Tuple[str, float]:
    if (_PBR_TEX_DIR / f"{key}_albedo.png").is_file() or (_PBR_TEX_DIR / f"{key}_normal.png").is_file():
        return key, tile_m
    return "", 1.0


def _infer_pbr_tex(mat: Dict[str, Any], glass: bool, road: bool, emit: float) -> Tuple[str, float]:
    """Return `(tex_key, default_tile_m)` when procedural PBR texture maps exist on disk."""
    if emit > 0.01 or not _PBR_TEX_DIR.is_dir():
        return "", 1.0
    explicit = str(mat.get("tex_key", "") or "").strip()
    if explicit:
        return _checked_tex(explicit, float(mat.get("tile_m", 2.4) or 2.4))
    if glass:
        return _checked_tex("glass_ripple", 4.5)
    name = str(mat.get("name", "")).lower()
    kind = str(mat.get("kind", "plain")).lower()
    if _LEAF_RE.search(name) or any(
        k in name
        for k in (
            "bark", "trunk", "line", "zebra", "arrow", "sign", "haz", "wheel_stop", "rabbit",
            "paint_white", "paint_yellow", "树叶", "针叶", "树皮", "白线", "黄线", "蓝牌", "绿牌", "白字", "盲道", "黑漆",
        )
    ):
        return "", 1.0
    if road or kind in ("asphalt", "asphalt_damaged", "worn_asphalt") or "asphalt" in name or "沥青" in name:
        return _checked_tex("asphalt", 2.8)
    if kind in ("square_pavers", "granite_02", "court") or any(
        k in name for k in ("paver", "sidewalk", "promenade", "plaza", "curb", "granite_step", "step_stone", "步道", "广场", "路缘", "地表")
    ):
        return _checked_tex("paver", 1.8)
    if kind == "brick" or "brick" in name or ("砖" in name and "盲道" not in name and "步道" not in name):
        return _checked_tex("brick", 1.35)
    if any(k in name for k in ("hoard", "corrug", "围挡")):
        return _checked_tex("corrugated", 1.25)
    if kind in ("concrete", "cast", "roof") or any(
        k in name
        for k in (
            "viaduct", "girder", "pier", "conc", "cement", "retaining", "mortar", "apron", "median_wall",
            "混凝土", "箱梁", "桥墩", "桥底", "甲板", "挡墙", "压顶", "屋面",
        )
    ):
        return _checked_tex("concrete", 3.4)
    if kind in ("stone", "plaster") or any(
        k in name
        for k in (
            "stone", "travertine", "plinth", "terracotta", "tan_", "sand_office", "warm_wall",
            "花岗岩", "洞石", "石材", "砂岩", "莱姆石", "大理石", "涂料",
        )
    ):
        return _checked_tex("stone", 2.4)
    if kind == "metal" or any(
        k in name
        for k in ("alu", "posco", "hc_charcoal", "hc_trim", "ikea_blue", "cassette", "soffit", "coping", "铝", "钢", "不锈钢", "金属", "钛", "铜")
    ):
        return _checked_tex("metal_panel", 2.6)
    return "", 1.0


def is_translucent_glass(mat: Dict[str, Any]) -> bool:
    name = str(mat.get("name", "")).lower()
    kind = str(mat.get("kind", "")).lower()
    if kind in ("glass", "facade_glass", "curtain_glass", "clear_glass", "storefront_glass"):
        return not any(tok in name for tok in ("traffic", "auto", "bus", "windowcar", "_t_"))
    return False


def is_baked_traffic_mat(mat: Dict[str, Any]) -> bool:
    name = str(mat.get("name", ""))
    return "_T_" in name


def canonical_material_spec(mat: Dict[str, Any]) -> Dict[str, Any]:
    """Quantize material properties so identical appearance shares a single UE MaterialInstance."""
    name = str(mat.get("name", "")).lower()
    kind = str(mat.get("kind", "plain")).lower()
    glass = is_translucent_glass(mat)
    road = (
        kind in ("asphalt", "asphalt_damaged", "worn_asphalt")
        and any(k in name for k in ("asphalt", "bitumen", "road", "hwy", "avenue", "沥青", "主路", "次路"))
        and "彩铺" not in name
        and "bike" not in name
    )
    col = [round(min(1.0, max(0.0, float(c))), 3) for c in mat.get("color", [0.6, 0.6, 0.6])[:3]]
    rough = round(float(mat.get("rough", 0.7)), 2)
    metal = round(float(mat.get("metal", 0.0)), 2)
    emit = round(float(mat.get("emit", 0.0) or 0.0), 2)

    if road:
        family = "road"
    elif glass:
        family = "glass"
    elif emit > 0.01:
        family = "emissive"
    else:
        family = "opaque"

    shop_clear = glass and (
        kind in ("clear_glass", "storefront_glass")
        or name.endswith(("detail_clear", "detailclear"))
        or "crystal" in name
        or "glass_clear" in name
        or "清玻" in name
        or "橱窗" in name
    )
    mirror_glass = glass and (kind == "curtain_glass" or "mirror" in name or "sky_glass" in name or "幕墙" in name)
    windshield = glass and "windshield" in name
    tex_key, default_tile_m = _infer_pbr_tex(mat, glass, road, emit)
    key_raw = f"{family}|{col[0]:.2f}_{col[1]:.2f}_{col[2]:.2f}|r{rough:.2f}|m{metal:.2f}|e{emit:.2f}|s{int(shop_clear)}|mr{int(mirror_glass)}|w{int(windshield)}|tx:{tex_key}"
    prefix_mi = "MI_V2_" if tex_key else "MI_"
    pool_id = prefix_mi + family.capitalize() + "_" + sha256(key_raw.encode("ascii")).hexdigest()[:10]
    if shop_clear:
        op_base, op_edge = 0.22, 0.75
    elif windshield:
        op_base, op_edge = 0.46, 0.86
    elif mirror_glass:
        op_base, op_edge = 0.38, 0.89
    elif glass:
        op_base, op_edge = 0.35, 0.88
    else:
        op_base, op_edge = 1.0, 1.0
    return {
        "pool_id": pool_id,
        "family": family,
        "name": mat.get("name", pool_id),
        "kind": kind,
        "color": col,
        "rough": rough,
        "metal": metal,
        "emit": emit,
        "tex_key": tex_key,
        "default_tile_m": default_tile_m,
        "opacity": op_base,
        "edge_opacity": op_edge,
    }


def _triangulate(verts: np.ndarray, loops: np.ndarray, starts: np.ndarray, sizes: np.ndarray, slots: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    tris, mids = [], []
    for n in np.unique(sizes):
        rows = np.flatnonzero(sizes == n)
        if n < 3:
            continue
        ids = loops[starts[rows, None] + np.arange(n)]
        if n == 3:
            tris.append(ids)
            mids.append(slots[rows])
            continue
        pts = verts[ids]
        edges = pts - pts[:, :1]
        fan = np.cross(edges[:, 1:-1], edges[:, 2:])
        normal = fan.sum(axis=1)
        good = (np.einsum("ntc,nc->nt", fan, normal) >= -1e-14).all(axis=1)
        if good.any():
            v = ids[good]
            a = np.broadcast_to(v[:, :1], v[:, 1:-1].shape)
            tris.append(np.stack((a, v[:, 1:-1], v[:, 2:]), axis=2).reshape(-1, 3))
            mids.append(np.repeat(slots[rows[good]], n - 2))
        ring = np.array([n], dtype=np.uint32)
        for k in np.flatnonzero(~good):
            axis = int(np.argmax(np.abs(normal[k])))
            xy = np.ascontiguousarray(edges[k][:, [(axis + 1) % 3, (axis + 2) % 3]])
            tri = earcut.triangulate_float64(xy, ring).reshape(-1, 3)
            if normal[k, axis] < 0:
                tri = tri[:, ::-1]
            tris.append(ids[k, tri])
            mids.append(np.full(len(tri), slots[rows[k]], dtype=np.int32))
    if not tris:
        return np.empty((0, 3), dtype=np.int32), np.empty(0, dtype=np.int32)
    return np.concatenate(tris), np.concatenate(mids)


def _cull_foliage(
    verts: np.ndarray,
    loops: np.ndarray,
    starts: np.ndarray,
    mids: np.ndarray,
    materials: List[Dict[str, Any]],
    eyes: List[np.ndarray],
    radius_m: float,
) -> Any:
    if not eyes or radius_m <= 0:
        return slice(None)
    is_leaf = np.asarray([bool(_LEAF_RE.search(str(m.get("name", "")))) for m in materials])[mids]
    if not is_leaf.any():
        return slice(None)
    pos = verts[loops[starts[is_leaf]], :2]
    near = np.zeros(len(pos), dtype=bool)
    r2 = radius_m * radius_m
    for eye in eyes:
        d = pos - eye[:2]
        near |= np.einsum("ij,ij->i", d, d) < r2
    keep = ~is_leaf
    keep[is_leaf] = near
    return keep


def _write_lines(out: Any, rows: np.ndarray, pattern: bytes) -> None:
    for i in range(0, len(rows), 16384):
        data = rows[i : i + 16384].tolist()
        out.write(b"".join(pattern % tuple(r) for r in data))


def _write_obj_chunk(
    dest: Path,
    name: str,
    verts: np.ndarray,
    triangles: np.ndarray,
    slots: np.ndarray,
    materials: List[Dict[str, Any]],
    canon_mats: List[Dict[str, Any]],
) -> Dict[str, Any] | None:
    points = verts[triangles]
    norm = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
    length = np.linalg.norm(norm, axis=1)
    ok = length > 1e-9
    if not ok.any():
        return None
    if not ok.all():
        points, triangles, slots, norm, length = (arr[ok] for arr in (points, triangles, slots, norm, length))
    norm /= length[:, None]

    axis = np.argmax(np.abs(norm), axis=1)
    uv = points[:, :, :2].copy()
    uv[axis == 0, :, 0] = points[axis == 0, :, 1]
    uv[axis != 2, :, 1] = points[axis != 2, :, 2]
    tile = np.array(
        [
            max(float(m.get("tile_m") or cm.get("default_tile_m", 1.0) or 1.0), 0.05)
            for m, cm in zip(materials, canon_mats)
        ]
    )
    uv /= tile[slots, None, None]
    uv -= np.floor(uv[:, :1, :])

    idx = np.unique(triangles)
    remap = np.empty(len(verts), dtype=np.int32)
    remap[idx] = np.arange(1, len(idx) + 1)
    faces = np.empty((len(triangles), 3, 3), dtype=np.int32)
    faces[:, :, 0] = remap[triangles]
    faces[:, :, 1] = np.arange(1, len(triangles) * 3 + 1).reshape(-1, 3)
    faces[:, :, 2] = np.arange(1, len(triangles) + 1)[:, None]

    path = dest / (name + ".obj")
    palette: Dict[str, Dict[str, Any]] = {}
    bounds = np.r_[0, np.flatnonzero(np.diff(slots)) + 1, len(slots)]
    with path.open("wb", buffering=1 << 20) as out:
        out.write(f"o {name}\n".encode("ascii"))
        _write_lines(out, verts[idx] * 100.0, b"v %.4f %.4f %.4f\n")
        _write_lines(out, uv.reshape(-1, 2), b"vt %.5f %.5f\n")
        _write_lines(out, norm, b"vn %.5f %.5f %.5f\n")
        for s_i, e_i in zip(bounds[:-1], bounds[1:]):
            mid = int(slots[s_i])
            slot_name = f"m{mid:03d}"
            palette[slot_name] = canon_mats[mid]
            out.write(f"usemtl {slot_name}\n".encode("ascii"))
            _write_lines(out, faces[s_i:e_i].reshape(-1, 9), b"f %d/%d/%d %d/%d/%d %d/%d/%d\n")

    return {
        "id": name,
        "obj_path": str(path),
        "triangles": int(len(triangles)),
        "materials": palette,
    }


def export_section_optimized(
    section_dir: Path,
    cache_dir: Path,
    prefix: str,
    origin_enu_m: Sequence[float],
    cameras: Sequence[Dict[str, Any]],
    layer_role: str,
    opt_profile: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Export a DistrictIR section into Nanite-Opaque + NonNanite-Glass OBJ caches."""
    section_dir = Path(section_dir)
    cache_dir = Path(cache_dir).resolve()
    cache_dir.mkdir(parents=True, exist_ok=True)
    clean_prefix = re.sub(r"[^A-Za-z0-9_]", "_", prefix)

    sec_bytes = (section_dir / "section.json").read_bytes()
    meta = json.loads(sec_bytes)
    pbr_rev = "pbr_v4" if _PBR_TEX_DIR.is_dir() else "pbr_v0"
    h = sha256(sec_bytes + json.dumps([list(origin_enu_m), layer_role, opt_profile.get("foliage_lod_radius_m", 380), pbr_rev]).encode())
    for b in meta["batches"]:
        p = section_dir / b["file"]
        st = p.stat()
        h.update(f"{b['file']}:{st.st_size}:{st.st_mtime_ns}".encode())
    tag = f"{clean_prefix}_{h.hexdigest()[:10]}"
    manifest_file = cache_dir / f"{tag}.json"
    if manifest_file.exists():
        cached = json.loads(manifest_file.read_bytes())
        if all(Path(m["obj_path"]).exists() for m in cached):
            return cached

    materials = meta["materials"]
    canon_mats = [canonical_material_spec(m) for m in materials]
    glass_mask_by_mat = np.array([m["family"] == "glass" for m in canon_mats], dtype=bool)
    traffic_mask_by_mat = np.array([is_baked_traffic_mat(m) for m in materials], dtype=bool)

    origin = np.asarray(origin_enu_m, dtype=np.float64)
    eyes = [np.asarray(c["eye"], dtype=np.float64) - origin for c in (cameras or ())]
    foliage_r = float(opt_profile.get("foliage_lod_radius_m", 380.0)) if layer_role in ("core", "context") else 0.0

    # Layer-level rendering efficiency rules
    if layer_role == "core":
        cull_m, cast_sh, gen_df = 0.0, True, True
    elif layer_role == "landmark":
        cull_m, cast_sh, gen_df = 45000.0, True, True
    elif layer_role == "context":
        cull_m = float(opt_profile.get("context_cull_m", 2800.0))
        cast_sh, gen_df = True, False
    elif layer_role == "surround":
        cull_m = float(opt_profile.get("surround_cull_m", 7000.0))
        cast_sh = False
        gen_df = bool(opt_profile.get("generate_distance_fields_on_surround", False))
    elif layer_role == "panorama-inner-fabric":
        cull_m, cast_sh, gen_df = 24000.0, True, False
    else:  # panorama-arterials, panorama-outer-fabric
        cull_m, cast_sh, gen_df = 50000.0, False, False

    results: List[Dict[str, Any]] = []
    for batch_info in meta["batches"]:
        with np.load(section_dir / batch_info["file"], allow_pickle=False) as npz:
            verts = npz["verts"].reshape(-1, 3).astype(np.float64) - origin
            loops = npz["loops"]
            starts, sizes, mids = npz["loop_starts"], npz["loop_totals"], npz["mat_indices"]
        if not len(starts):
            continue
        keep = _cull_foliage(verts, loops, starts, mids, materials, eyes, foliage_r)
        starts, sizes, mids = starts[keep], sizes[keep], mids[keep]
        if not len(starts):
            continue

        pieces = [
            _triangulate(verts, loops, starts[i : i + _BLOCK], sizes[i : i + _BLOCK], mids[i : i + _BLOCK])
            for i in range(0, len(starts), _BLOCK)
        ]
        tri, slots = [np.concatenate(arr) for arr in zip(*pieces)]
        del pieces
        if not len(slots):
            continue

        # Partition triangles into 3 clean streams:
        #   1) Core/Scene Opaque  -> Nanite=True
        #   2) Architectural Glass -> Nanite=False, CastShadow=False
        #   3) Baked Static Traffic (_T_) -> Nanite=True, toggleable role "baked_traffic"
        is_t = traffic_mask_by_mat[slots]
        is_g = glass_mask_by_mat[slots] & (~is_t)
        is_o = (~is_g) & (~is_t)

        streams = [
            ("Opq", is_o, True, cast_sh, gen_df, layer_role, _MAX_TRIS_OPAQUE),
            ("Gls", is_g, False, False, False, layer_role + "_glass", min(cull_m or 950.0, 950.0) and _MAX_TRIS_GLASS),
            ("Trf", is_t, True, True, False, "baked_traffic", _MAX_TRIS_OPAQUE),
        ]
        for suffix, mask, use_nanite, sh_flag, df_flag, sub_role, max_tris in streams:
            if not mask.any():
                continue
            s_tri = tri[mask]
            s_slots = slots[mask]
            order = np.argsort(s_slots, kind="stable")
            s_tri, s_slots = s_tri[order], s_slots[order]
            groups = np.flatnonzero(np.r_[True, np.diff(s_slots) != 0])

            cursor = 0
            while cursor < len(s_slots):
                stop = min(cursor + int(max_tris), len(s_slots))
                limit = np.searchsorted(groups, cursor, side="right") + _MAX_SLOTS - 1
                if limit < len(groups):
                    stop = min(stop, int(groups[limit]))
                chunk_name = f"{tag}_{suffix}_{len(results):03d}"
                rec = _write_obj_chunk(cache_dir, chunk_name, verts, s_tri[cursor:stop], s_slots[cursor:stop], materials, canon_mats)
                if rec is not None:
                    draw_dist = cull_m
                    if suffix == "Gls" and (draw_dist == 0.0 or draw_dist > 6500.0):
                        draw_dist = 6500.0 if layer_role != "landmark" else 8000.0
                    if suffix == "Trf":
                        draw_dist = float(opt_profile.get("traffic_cull_m", 650.0))
                    rec.update(
                        {
                            "role": sub_role,
                            "nanite": bool(use_nanite),
                            "translucent": suffix == "Gls",
                            "cast_shadow": bool(sh_flag),
                            "affect_df": bool(df_flag),
                            "max_draw_distance_cm": round(draw_dist * 100.0, 1),
                        }
                    )
                    results.append(rec)
                cursor = stop

    manifest_file.write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    return results
