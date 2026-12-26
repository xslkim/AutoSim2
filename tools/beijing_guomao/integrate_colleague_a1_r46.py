"""
Clean-Room 3D Spatial & Asset Integrator for Colleague R46 Beijing Yizhuang Rongjingdongjie Exit A1
(`integrate_colleague_a1_r46.py` — AutoSim2 v7.0 Unified Beijing City World).

Spatially transforms and stitches our colleagues' procedural R46 Yizhuang CityIR
(`outputs/a1/build/city_ir/beijing/yizhuang_ronghua_01/scene.json`, `origin_wgs84 = 39.79245°N, 116.50573°E`,
`594` custom OBJ meshes, `1,118` placed actors, Poly Haven M1/M2 2K surfaces, `A1-cycle-v01`, `A1-tree-v01`,
`A1-head-v01`, `a1_r46_walkbridge` pedestrian footbridge, and Han's Plaza / Dazu Plaza) directly into our
unified Beijing Guomao ENU frame (`ORIGIN_WGS84 = 39.9105°N, 116.4565°E`, `1 unit = 1.0 m`) at exact
geodetic offset `(+4,204.047 m, -13,107.682 m, 0.000 m)`.
"""

from __future__ import annotations

import hashlib
import json
import math
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image
from shapely.geometry import box

from ir_model import DistrictIR, OUT_ROOT, REPO_ROOT

# Unified Beijing Guomao ENU origin (`configs/cities/beijing_chaoyang_guomao.yaml`)
GUOMAO_ORIGIN_LAT = 39.9105
GUOMAO_ORIGIN_LON = 116.4565
ENU_KX = 111319.49 * math.cos(math.radians(GUOMAO_ORIGIN_LAT))
ENU_KY = 111035.0

# Colleague R46 Yizhuang origin (`39.79245°N, 116.50573°E`) -> exact ENU offset in meters
R46_ORIGIN_LAT = 39.79245
R46_ORIGIN_LON = 116.50573
R46_DX = (R46_ORIGIN_LON - GUOMAO_ORIGIN_LON) * ENU_KX   # +4204.0471 m
R46_DY = (R46_ORIGIN_LAT - GUOMAO_ORIGIN_LAT) * ENU_KY   # -13107.6818 m

# Seamless 1.18 km x 1.18 km cut box inside `beijing_roads` (`[-570..630] x [-580..620]` local m):
# Generic SitePlan roads/sidewalks/buildings/auto-props are clipped outside this box so R46 owns 100% of ground & streets!
R46_CUT_MINX = round(R46_DX - 558.0, 2)  # 3646.05
R46_CUT_MINY = round(R46_DY - 568.0, 2)  # -13675.68
R46_CUT_MAXX = round(R46_DX + 618.0, 2)  # 4822.05
R46_CUT_MAXY = round(R46_DY + 608.0, 2)  # -12499.68
R46_CUT_BOX = box(R46_CUT_MINX, R46_CUT_MINY, R46_CUT_MAXX, R46_CUT_MAXY)

R46_SCENE_DIR = REPO_ROOT / "outputs" / "a1" / "build" / "city_ir" / "beijing" / "yizhuang_ronghua_01"
R46_SCENE_JSON = R46_SCENE_DIR / "scene.json"
R46_TEX_CACHE_DIR = OUT_ROOT / "art" / "colleague_r46_tex"
R46_GEOM_CACHE_DIR = OUT_ROOT / "art" / "colleague_r46_cache"

MAX_FACES_PER_BATCH = 420000


def r46_local_to_guomao_enu(x_m: float, y_m: float, z_m: float = 0.0) -> Tuple[float, float, float]:
    return (R46_DX + float(x_m), R46_DY + float(y_m), float(z_m))


def ensure_colleague_r46_built() -> Path:
    """Guarantees colleague R46 CityIR exists on disk; auto-runs `a1_setup.py` + `tools/beijing.py build` if missing."""
    if R46_SCENE_JSON.is_file():
        return R46_SCENE_JSON
    print("[R46 Integrator] scene.json not found; running colleague `a1_setup.py` + `tools/beijing.py build`...", flush=True)
    subprocess.run([sys.executable, "-B", str(REPO_ROOT / "tools" / "v3" / "a1_setup.py")], cwd=str(REPO_ROOT), check=True)
    subprocess.run([sys.executable, "-B", str(REPO_ROOT / "tools" / "beijing.py"), "build"], cwd=str(REPO_ROOT), check=True)
    if not R46_SCENE_JSON.is_file():
        raise FileNotFoundError(f"Expected colleague R46 scene.json at {R46_SCENE_JSON}")
    return R46_SCENE_JSON


def _ue_rotator_enu_matrix(bearing_deg: float, pitch_deg: float, roll_deg: float, sx: float, sy: float, sz: float) -> Tuple[np.ndarray, np.ndarray]:
    """
    Exact 3x3 linear transform mapping R46 `.obj` meter coordinates `(vx, vy, vz)` -> unified ENU `(dE, dN, dU)`,
    matching UE 5.9's native OBJ right-to-left import `(x, -y, z)` + `FRotator(pitch, bearing - 90, roll)` + `enu_to_ue_vec`!
    Returns `(M_pos_3x3, M_nrm_3x3)` such that `v_enu = v_obj @ M_pos.T + pos_enu` and `n_enu = normalize(n_obj @ M_nrm.T)`.
    """
    yaw_rad = math.radians(float(bearing_deg) - 90.0)
    pitch_rad = math.radians(float(pitch_deg))
    roll_rad = math.radians(float(roll_deg))

    cy, sy_a = math.cos(yaw_rad), math.sin(yaw_rad)
    cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)
    cr, sr = math.cos(roll_rad), math.sin(roll_rad)

    # UE FRotationMatrix::Make(FRotator(Pitch, Yaw, Roll)) basis rows in UE world (X_ue, Y_ue, Z_ue):
    ax_x = np.array([cp * cy, cp * sy_a, sp], dtype=np.float64)
    ax_y = np.array([sr * sp * cy - cr * sy_a, sr * sp * sy_a + cr * cy, -sr * cp], dtype=np.float64)
    ax_z = np.array([-(cr * sp * cy + sr * sy_a), cy * sr - cr * sp * sy_a, cr * cp], dtype=np.float64)

    # Local OBJ `(vx, vy, vz)` -> UE local `(sx*vx, -sy*vy, sz*vz)` -> UE world -> ENU `(X_ue, -Y_ue, Z_ue)`
    col_x = sx * ax_x
    col_y = -sy * ax_y
    col_z = sz * ax_z
    m_ue = np.column_stack([col_x, col_y, col_z])  # shape (3, 3)
    flip_y = np.diag([1.0, -1.0, 1.0])
    m_pos = (flip_y @ m_ue).astype(np.float32)

    # Normal transform (inverse-transpose for non-uniform scale)
    ncol_x = (1.0 / max(abs(sx), 1e-6)) * ax_x
    ncol_y = -(1.0 / max(abs(sy), 1e-6)) * ax_y
    ncol_z = (1.0 / max(abs(sz), 1e-6)) * ax_z
    m_nrm = (flip_y @ np.column_stack([ncol_x, ncol_y, ncol_z])).astype(np.float32)
    return m_pos, m_nrm


def _is_hero_sign_or_paving(tex_id: str) -> bool:
    t = tex_id.lower()
    return any(
        k in t
        for k in (
            "sign",
            "station_name",
            "totem",
            "gantry",
            "notice",
            "map",
            "foyer",
            "a1_court",
            "walk_brick",
            "herringbone",
            "station_louver",
            "leaf",
            "tree",
        )
    )


def _prepare_r46_texture_map(
    tex_lookup: Dict[str, Path],
    bc_id: Optional[str],
    nor_id: Optional[str],
    rough_id: Optional[str],
    metallic_val: float,
    rough_scalar: float,
    is_masked: bool,
) -> Dict[str, str]:
    """Converts & caches R46 textures into compact 8-bit OpenGL-normal + packed ORM PNGs."""
    R46_TEX_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    out: Dict[str, str] = {}

    if bc_id and bc_id in tex_lookup:
        src = tex_lookup[bc_id]
        max_dim = 1024 if _is_hero_sign_or_paving(bc_id) else 512
        dst_bc = R46_TEX_CACHE_DIR / f"r46_{bc_id}_bc.png"
        dst_op = R46_TEX_CACHE_DIR / f"r46_{bc_id}_op.png"
        if not dst_bc.is_file() or (is_masked and not dst_op.is_file()):
            with Image.open(src) as im:
                w, h = im.size
                if max(w, h) > max_dim:
                    scale = max_dim / float(max(w, h))
                    nw, nh = max(4, int(round(w * scale))), max(4, int(round(h * scale)))
                    im = im.resize((nw, nh), Image.Resampling.BILINEAR)
                if is_masked:
                    rgba = im.convert("RGBA")
                    rgba.save(dst_bc, optimize=False)
                    rgba.getchannel("A").save(dst_op, optimize=False)
                else:
                    im.convert("RGB").save(dst_bc, optimize=False)
        out["bc_path"] = str(dst_bc)
        if is_masked and dst_op.is_file():
            out["op_path"] = str(dst_op)

    if nor_id and nor_id in tex_lookup:
        src_n = tex_lookup[nor_id]
        max_dim = 1024 if _is_hero_sign_or_paving(nor_id) else 512
        dst_n = R46_TEX_CACHE_DIR / f"r46_{nor_id}_ogl_n.png"
        if not dst_n.is_file():
            with Image.open(src_n) as im_n:
                im_rgb = im_n.convert("RGB")
                w, h = im_rgb.size
                if max(w, h) > max_dim:
                    scale = max_dim / float(max(w, h))
                    nw, nh = max(4, int(round(w * scale))), max(4, int(round(h * scale)))
                    im_rgb = im_rgb.resize((nw, nh), Image.Resampling.BILINEAR)
                arr = np.array(im_rgb, dtype=np.uint8, copy=True)
                # R46 uses DirectX (-Y) normal maps (`nor_dx` & `generate_normal_from_height`);
                # invert G once to OpenGL (+Y) so both Cycles and `route_b_ue_assemble` (flip_green=True) match 1:1!
                arr[:, :, 1] = 255 - arr[:, :, 1]
                Image.fromarray(arr, mode="RGB").save(dst_n, optimize=False)
        out["nor_path"] = str(dst_n)

    if rough_id and rough_id in tex_lookup and not is_masked:
        src_r = tex_lookup[rough_id]
        max_dim = 1024 if _is_hero_sign_or_paving(rough_id) else 512
        met_q = int(round(max(0.0, min(1.0, metallic_val)) * 255.0))
        dst_orm = R46_TEX_CACHE_DIR / f"r46_{rough_id}_m{met_q:03d}_orm.png"
        if not dst_orm.is_file():
            with Image.open(src_r) as im_r:
                im_l = im_r.convert("L")
                w, h = im_l.size
                if max(w, h) > max_dim:
                    scale = max_dim / float(max(w, h))
                    nw, nh = max(4, int(round(w * scale))), max(4, int(round(h * scale)))
                    im_l = im_l.resize((nw, nh), Image.Resampling.BILINEAR)
                r_arr = np.asarray(im_l, dtype=np.uint8)
                ao_arr = np.full_like(r_arr, 255)
                m_arr = np.full_like(r_arr, met_q)
                Image.fromarray(np.stack([ao_arr, r_arr, m_arr], axis=-1), mode="RGB").save(dst_orm, optimize=False)
        out["orm_path"] = str(dst_orm)

    return out


def _parse_obj_fast(obj_path: Path) -> Dict[str, Any]:
    """
    Fast multi-material `.obj` parser returning meter-scaled local vertices, vertex normals,
    per-face loops, loop UVs, and per-face `usemtl` slot names.
    """
    verts: List[float] = []
    uvs_raw: List[float] = []
    nrms_raw: List[float] = []

    # Per-corner deduplicated `(v_idx, vn_idx)` so custom split normals stay vertex-bound in `MeshBuffer`!
    v_vn_map: Dict[Tuple[int, int], int] = {}
    out_verts: List[Tuple[float, float, float]] = []
    out_nrms: List[Tuple[float, float, float]] = []

    faces_by_slot: Dict[str, List[Tuple[List[int], List[Tuple[float, float]]]]] = defaultdict(list)
    cur_slot = "default"

    with obj_path.open("r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if not line or line[0] == "#":
                continue
            c0 = line[0]
            if c0 == "v":
                if line.startswith("v "):
                    parts = line.split()
                    verts.extend((float(parts[1]) * 0.01, float(parts[2]) * 0.01, float(parts[3]) * 0.01))
                elif line.startswith("vt "):
                    parts = line.split()
                    uvs_raw.extend((float(parts[1]), float(parts[2])))
                elif line.startswith("vn "):
                    parts = line.split()
                    nrms_raw.extend((float(parts[1]), float(parts[2]), float(parts[3])))
            elif c0 == "u" and line.startswith("usemtl "):
                cur_slot = line.split(None, 1)[1].strip()
            elif c0 == "f" and line.startswith("f "):
                tokens = line.split()[1:]
                if len(tokens) < 3:
                    continue
                f_vidxs: List[int] = []
                f_uvs: List[Tuple[float, float]] = []
                n_v = len(verts) // 3
                n_vt = len(uvs_raw) // 2
                n_vn = len(nrms_raw) // 3
                for tok in tokens:
                    sp = tok.split("/")
                    vi = int(sp[0])
                    vi = (vi - 1) if vi > 0 else (n_v + vi)
                    ti = int(sp[1]) if (len(sp) > 1 and sp[1]) else -1
                    if ti != -1:
                        ti = (ti - 1) if ti > 0 else (n_vt + ti)
                    ni = int(sp[2]) if (len(sp) > 2 and sp[2]) else -1
                    if ni != -1:
                        ni = (ni - 1) if ni > 0 else (n_vn + ni)

                    key = (vi, ni)
                    out_vi = v_vn_map.get(key)
                    if out_vi is None:
                        out_vi = len(out_verts)
                        v_vn_map[key] = out_vi
                        v3 = vi * 3
                        out_verts.append((verts[v3], verts[v3 + 1], verts[v3 + 2]))
                        if 0 <= ni < n_vn:
                            n3 = ni * 3
                            out_nrms.append((nrms_raw[n3], nrms_raw[n3 + 1], nrms_raw[n3 + 2]))
                        else:
                            out_nrms.append((0.0, 0.0, 1.0))
                    f_vidxs.append(out_vi)
                    if 0 <= ti < n_vt:
                        t2 = ti * 2
                        f_uvs.append((uvs_raw[t2], uvs_raw[t2 + 1]))
                    else:
                        f_uvs.append((0.0, 0.0))
                faces_by_slot[cur_slot].append((f_vidxs, f_uvs))

    return {
        "verts": np.asarray(out_verts, dtype=np.float32).reshape(-1, 3),
        "nrms": np.asarray(out_nrms, dtype=np.float32).reshape(-1, 3),
        "slots": faces_by_slot,
    }


def _register_r46_material_in_ir(
    ir: DistrictIR,
    mat_id: str,
    spec: Dict[str, Any],
    tex_lookup: Dict[str, Path],
    ir_mat_cache: Dict[str, Tuple[int, Tuple[float, float]]],
) -> Tuple[int, Tuple[float, float]]:
    """
    Maps a colleague CityIR material spec into our `DistrictIR` shader system,
    returning `(ir_mat_index, (uv_scale_u, uv_scale_v))`.
    UV scaling is baked directly into loop UVs so anisotropic `[su, sv]` works in both Cycles & UE 5.8.3
    AND materials differing only in `uv_scale` collapse into one shared material!
    """
    uv_sc = spec.get("uv_scale") or [1.0, 1.0]
    uv_pair = (float(uv_sc[0]), float(uv_sc[1]))
    if mat_id in ir_mat_cache:
        return ir_mat_cache[mat_id][0], uv_pair

    tex_id = spec.get("texture_id")
    has_tex = bool(tex_id) and (tex_id in tex_lookup)
    is_masked = bool(spec.get("masked", False))
    is_glass = bool(spec.get("translucent_glass", False))
    is_foliage = is_masked and (mat_id == "r09_leaf" or bool(spec.get("r25_foliage")) or "leaf" in mat_id.lower() or "tree" in str(tex_id).lower())
    rough = round(float(spec.get("roughness", 0.65)), 2)
    metal = round(float(spec.get("metallic", 0.0)), 2)
    em_str = round(float(spec.get("emissive_strength", 0.0)), 2)
    em_col = spec.get("emissive_color") or [0.0, 0.0, 0.0]

    if is_glass:
        op = float(spec.get("opacity", 0.36))
        rgb = [round(float(c), 2) for c in (spec.get("base_color") or [0.78, 0.86, 0.90])]
        if op <= 0.50:
            midx = ir.mat("同事R46·透明橱窗车窗玻璃", rgb, kind="storefront_glass", rough=0.03, metal=0.0)
        else:
            midx = ir.mat(f"同事R46·建筑幕墙玻璃_{rgb[0]:.2f}_{rgb[1]:.2f}_{rgb[2]:.2f}", rgb, kind="curtain_glass", rough=max(0.04, min(0.22, rough)), metal=max(0.45, metal))
        ir_mat_cache[mat_id] = (midx, uv_pair)
        return midx, uv_pair

    if has_tex:
        tpaths = _prepare_r46_texture_map(
            tex_lookup=tex_lookup,
            bc_id=tex_id,
            nor_id=spec.get("normal_texture_id"),
            rough_id=spec.get("roughness_texture_id"),
            metallic_val=metal,
            rough_scalar=rough,
            is_masked=is_masked,
        )
        tint_lin = [round(float(c), 2) for c in (spec.get("texture_tint_linear") or [1.0, 1.0, 1.0])]
        extra_kw: Dict[str, Any] = {"authored_uv": True, **tpaths}
        if tint_lin != [1.0, 1.0, 1.0]:
            extra_kw["tint_linear"] = tint_lin

        if is_foliage:
            midx = ir.mat(
                f"同事R46·国槐叶片_{tex_id}",
                "#ffffff",
                kind="authored_foliage",
                rough=max(0.38, rough),
                metal=0.0,
                alpha_cutoff=0.35,
                sss_rgb=[0.40, 0.56, 0.16],
                **extra_kw,
            )
        elif is_masked:
            midx = ir.mat(
                f"同事R46·镂空构件_{tex_id}",
                "#ffffff",
                kind="authored_masked",
                rough=rough,
                metal=metal,
                alpha_cutoff=0.35,
                **extra_kw,
            )
        elif bool(spec.get("emissive_textured")) or em_str > 0.08:
            midx = ir.mat(
                f"同事R46·发光导视牌_{tex_id}",
                "#ffffff",
                kind="authored_emissive",
                rough=0.18,
                metal=0.0,
                emit=max(1.15, em_str if em_str > 0.08 else 1.35),
                **extra_kw,
            )
        else:
            midx = ir.mat(
                f"同事R46·PBR贴图_{tex_id}_{tint_lin[0]:.2f}_{tint_lin[1]:.2f}_{tint_lin[2]:.2f}",
                "#ffffff",
                kind="authored_pbr",
                rough=1.0 if "orm_path" in tpaths else rough,
                metal=1.0 if "orm_path" in tpaths else metal,
                **extra_kw,
            )
        ir_mat_cache[mat_id] = (midx, uv_pair)
        return midx, uv_pair

    # Solid PBR / Emissive material (quantized to 2 decimals for clean deduplication)
    if em_str > 0.08 and max(em_col) > 0.02:
        rgb_e = [round(float(c), 2) for c in em_col]
        midx = ir.mat(
            f"同事R46·发光体_{rgb_e[0]:.2f}_{rgb_e[1]:.2f}_{rgb_e[2]:.2f}",
            rgb_e,
            kind="signal",
            rough=0.22,
            metal=0.0,
            emit=min(4.5, max(0.8, em_str)),
        )
    else:
        rgb = [round(float(c), 2) for c in (spec.get("base_color") or [0.60, 0.60, 0.60])]
        is_car = ("car" in mat_id.lower() or "paint" in mat_id.lower() or "taxi" in mat_id.lower()) and rough <= 0.30
        knd = "car_paint" if is_car else ("metal" if metal >= 0.45 else "plain")
        midx = ir.mat(
            f"同事R46·纯色_{knd}_{rgb[0]:.2f}_{rgb[1]:.2f}_{rgb[2]:.2f}_r{rough:.2f}_m{metal:.2f}",
            rgb,
            kind=knd,
            rough=rough,
            metal=metal,
        )
    ir_mat_cache[mat_id] = (midx, uv_pair)
    return midx, uv_pair


def _classify_r46_actor(cat: str, actor: Dict[str, Any]) -> Tuple[str, str]:
    """Returns `(target_section, batch_group_name)` for an R46 placed actor."""
    aid = str(actor.get("id", ""))
    mid = str(actor.get("mesh_id", ""))
    low = (aid + " " + mid).lower()

    if cat == "roads" or "road" in low:
        return ("streets", "同事R46整合_亦庄荣京东街道路与M2人行铺装_R46_Roads")
    if cat == "landmarks" or "station" in low or "viaduct" in low or "a1crown" in low:
        return ("landmarks", "同事R46整合_亦庄线高架与荣京东街站A1口_R46_StationViaduct")
    if "overpass" in low or "walkbridge" in low or "bridge" in low:
        return ("landmarks", "同事R46整合_荣京东街过街天桥_R46_Walkbridge")
    if cat == "buildings" or any(k in low for k in ("hans", "skyline", "horizon", "citywall", "etown", "hongda", "podium", "stores", "cornerblock", "works", "eastreturn")):
        return ("landmarks", "同事R46整合_大族广场与亦庄建筑群_R46_Buildings")
    if cat == "vegetation" or any(k in low for k in ("tree", "foliage", "avenue", "garden", "grove")):
        return ("streets", "同事R46整合_亦庄国槐行道树与街头绿地_R46_Trees")
    if any(k in low for k in ("figure", "walk_", "wait", "head", "commuter", "companion", "reader", "wool", "shell", "steps_", "bench_", "north_", "cross", "eye", "coat", "hair", "glasses", "spectacle")):
        return ("streets", "同事R46整合_亦庄A1口通勤行人与候车乘客_R46_Commuters")
    if any(k in low for k in ("car_", "rim_", "cycle", "bike", "shuttle", "sweeper", "delivery", "rider", "trike", "scooter", "bay_")):
        return ("streets", "同事R46整合_清扫车接驳公交与共享单车车流_R46_VehiclesBikes")
    return ("streets", "同事R46整合_交通龙门架护栏与公交站亭_R46_StreetFurniture")


class _ColleagueR46Loader:
    """Singleton per-compile loader so `landmarks` and `streets_and_bridges` share one OBJ parse pass."""

    def __init__(self) -> None:
        scene_path = ensure_colleague_r46_built()
        self.scene = json.loads(scene_path.read_text(encoding="utf-8"))
        self.base_dir = scene_path.parent
        self.tex_lookup: Dict[str, Path] = {}
        for t in self.scene.get("textures", []):
            p = self.base_dir / t["path"]
            if p.is_file():
                self.tex_lookup[str(t["id"])] = p

        self.mesh_paths: Dict[str, Path] = {}
        for m in self.scene.get("custom_meshes", []):
            mid = str(m["id"])
            p = self.base_dir / m["obj_path"]
            if p.is_file():
                self.mesh_paths[mid] = p

        self._parsed_objs: Dict[str, Dict[str, Any]] = {}

    def get_obj(self, mesh_id: str) -> Optional[Dict[str, Any]]:
        # Automatically substitute LOD1 for A1_Cycle_LOD0 in the 2,862 km² city world (4.5k vs 25.5k faces per bike!)
        actual_id = "A1_Cycle_LOD1" if (mesh_id == "A1_Cycle_LOD0" and "A1_Cycle_LOD1" in self.mesh_paths) else mesh_id
        if actual_id in self._parsed_objs:
            return self._parsed_objs[actual_id]
        p = self.mesh_paths.get(actual_id)
        if p is None:
            return None
        parsed = _parse_obj_fast(p)
        self._parsed_objs[actual_id] = parsed
        return parsed


_LOADER_SINGLETON: Optional[_ColleagueR46Loader] = None


def _get_loader() -> _ColleagueR46Loader:
    global _LOADER_SINGLETON
    if _LOADER_SINGLETON is None:
        _LOADER_SINGLETON = _ColleagueR46Loader()
    return _LOADER_SINGLETON


def _append_actor_to_scope(
    scope: Any,
    ir: DistrictIR,
    loader: _ColleagueR46Loader,
    actor: Dict[str, Any],
    ir_mat_cache: Dict[str, Tuple[int, Tuple[float, float]]],
    local_identity: bool = False,
) -> int:
    """Transforms and appends an R46 actor's multi-material OBJ geometry into `scope`. Returns face count added."""
    obj_data = loader.get_obj(str(actor["mesh_id"]))
    if obj_data is None or len(obj_data["verts"]) == 0:
        return 0

    if local_identity:
        w_verts = obj_data["verts"]
        w_nrms = obj_data["nrms"]
    else:
        pos_m = list(actor.get("position_en_m", [0.0, 0.0, 0.0]))
        if len(pos_m) < 3:
            pos_m.append(0.0)
        sz = [float(v) for v in actor.get("size_m", [1.0, 1.0, 1.0])]
        bearing = float(actor.get("bearing_deg", 90.0))
        pitch = float(actor.get("pitch_deg", 0.0))
        roll = float(actor.get("roll_deg", 0.0))

        m_pos, m_nrm = _ue_rotator_enu_matrix(bearing, pitch, roll, sz[0], sz[1], sz[2])
        offset = np.array([R46_DX + float(pos_m[0]), R46_DY + float(pos_m[1]), float(pos_m[2])], dtype=np.float32)
        w_verts = obj_data["verts"] @ m_pos.T + offset
        raw_n = obj_data["nrms"] @ m_nrm.T
        n_len = np.linalg.norm(raw_n, axis=1, keepdims=True)
        w_nrms = np.where(n_len > 1e-7, raw_n / np.maximum(n_len, 1e-7), np.array([[0.0, 0.0, 1.0]], dtype=np.float32))

    overrides = actor.get("material_overrides") or {}
    default_mat_id = str(actor.get("material", "concrete_light"))
    mats_dict = loader.scene.get("materials", {})

    # Remap only the vertices actually used by each material slot or add all slots cleanly:
    # Even faster: add all vertices ONCE to `scope.buf` and emit all faces across all slots in ONE `add_mesh` call!
    all_faces: List[List[int]] = []
    all_mat_ids: List[int] = []
    all_loop_uvs: List[Tuple[float, float]] = []

    for slot_name, slot_faces in obj_data["slots"].items():
        target_mat_id = str(overrides.get(slot_name, slot_name))
        mspec = mats_dict.get(target_mat_id) or mats_dict.get(default_mat_id) or {"base_color": [0.62, 0.62, 0.62], "roughness": 0.7}
        eff_id = target_mat_id if target_mat_id in mats_dict else default_mat_id
        ir_midx, (su, sv) = _register_r46_material_in_ir(ir, eff_id, mspec, loader.tex_lookup, ir_mat_cache)

        for f_vidxs, f_uvs in slot_faces:
            all_faces.append(f_vidxs)
            all_mat_ids.append(ir_midx)
            if su == 1.0 and sv == 1.0:
                all_loop_uvs.extend(f_uvs)
            else:
                all_loop_uvs.extend((u * su, v * sv) for u, v in f_uvs)

    if not all_faces:
        return 0

    scope.mesh(
        w_verts,
        all_faces,
        all_mat_ids,
        smooth=True,
        seed_val=0.5,
        loop_uvs=np.asarray(all_loop_uvs, dtype=np.float32),
        vert_normals=w_nrms,
    )
    return len(all_faces)


def build_colleague_r46_landmarks(ir_hd: DistrictIR) -> Dict[str, Any]:
    """
    Stage 1A (`landmarks` section):
    Integrates Colleague R46 Yizhuang Line Viaduct, Rongjingdongjie Station Exit A1,
    R46 Pedestrian Footbridge (`过街天桥`), Han's Plaza (`大族广场`), and e-Town campus buildings,
    and registers the `1.18 km x 1.18 km` `R46_CUT_BOX` footprint exclusion!
    """
    t0 = time.monotonic()
    loader = _get_loader()
    ir_mat_cache: Dict[str, Tuple[int, Tuple[float, float]]] = {}

    # Exclude generic OSM buildings inside R46's 1.18km x 1.18km active scene footprint
    ir_hd.exclude_footprint(
        [
            (R46_CUT_MINX, R46_CUT_MINY),
            (R46_CUT_MAXX, R46_CUT_MINY),
            (R46_CUT_MAXX, R46_CUT_MAXY),
            (R46_CUT_MINX, R46_CUT_MAXY),
        ],
        pad_m=0.0,
    )

    scopes: Dict[str, Tuple[Any, int, int]] = {}  # group_name -> (scope, cur_faces, part_idx)
    total_actors = 0
    total_faces = 0

    for cat in ("roads", "waterways", "landmarks", "buildings", "props", "vegetation"):
        for actor in loader.scene.get(cat, []):
            if actor.get("kind", "mesh") != "mesh":
                continue
            sec, grp = _classify_r46_actor(cat, actor)
            if sec != "landmarks":
                continue
            obj_data = loader.get_obj(str(actor["mesh_id"]))
            if obj_data is None:
                continue
            est_f = sum(len(v) for v in obj_data["slots"].values())
            if grp not in scopes or (scopes[grp][1] > 0 and scopes[grp][1] + est_f > MAX_FACES_PER_BATCH):
                part = (scopes[grp][2] + 1) if grp in scopes else 1
                bname = grp if part == 1 else f"{grp}_P{part}"
                scopes[grp] = (ir_hd.batch(bname), 0, part)
            sc, cur_f, part = scopes[grp]
            added = _append_actor_to_scope(sc, ir_hd, loader, actor, ir_mat_cache, local_identity=False)
            scopes[grp] = (sc, cur_f + added, part)
            total_actors += 1
            total_faces += added

    stats = {"r46_landmark_actors": total_actors, "r46_landmark_faces": total_faces, "elapsed_s": round(time.monotonic() - t0, 2)}
    print(f"      [Colleague R46 -> Landmarks] Integrated {total_actors} actors ({total_faces:,} faces) at (+{R46_DX:.1f}m, {R46_DY:.1f}m) in {stats['elapsed_s']}s", flush=True)
    return stats


def build_colleague_r46_streets_and_assets(ir_st: DistrictIR) -> Dict[str, Any]:
    """
    Stage 1B (`streets_and_bridges` section):
    Integrates Colleague R46 Roads, M2 Herringbone Forecourt, Guardrails, Gantries, Bus Shelter,
    `A1-tree-v01` Scholar Trees (`国槐`), `A1-cycle-v01` Shared Bikes (GPU-instanced + exported as
    reusable `"r46_colleague_a1_cycle"` prototype!), Street Sweeper, Shuttle Bus, Cars, and Commuters!
    """
    t0 = time.monotonic()
    loader = _get_loader()
    ir_mat_cache: Dict[str, Tuple[int, Tuple[float, float]]] = {}

    street_actors: List[Tuple[str, Dict[str, Any]]] = []
    proto_counts: Counter = Counter()

    for cat in ("roads", "waterways", "landmarks", "buildings", "props", "vegetation"):
        for actor in loader.scene.get(cat, []):
            if actor.get("kind", "mesh") != "mesh":
                continue
            sec, grp = _classify_r46_actor(cat, actor)
            if sec != "streets":
                continue
            street_actors.append((grp, actor))
            pitch = abs(float(actor.get("pitch_deg", 0.0)))
            roll = abs(float(actor.get("roll_deg", 0.0)))
            if pitch < 1.5 and roll < 1.5:
                ov_key = tuple(sorted((actor.get("material_overrides") or {}).items()))
                mid_eff = "A1_Cycle_LOD1" if actor["mesh_id"] == "A1_Cycle_LOD0" else str(actor["mesh_id"])
                proto_counts[(mid_eff, str(actor.get("material", "")), ov_key)] += 1

    # Register reusable `r46_colleague_a1_cycle` prototype from colleagues' `A1_Cycle_LOD1` asset!
    if "A1_Cycle_LOD1" in loader.mesh_paths:
        cyc_scope = ir_st.batch("同事资产_A1共享单车原型_ColleagueA1Cycle", proto_id="r46_colleague_a1_cycle", category="08_Street_Props")
        _append_actor_to_scope(
            cyc_scope,
            ir_st,
            loader,
            {"mesh_id": "A1_Cycle_LOD1", "material": "cycle_charcoal", "material_overrides": {}},
            ir_mat_cache,
            local_identity=True,
        )

    registered_protos: Dict[Tuple[str, str, Tuple[Tuple[str, str], ...]], str] = {}
    scopes: Dict[str, Tuple[Any, int, int]] = {}
    baked_actors = 0
    instanced_actors = 0
    baked_faces = 0

    for grp, actor in street_actors:
        pitch = abs(float(actor.get("pitch_deg", 0.0)))
        roll = abs(float(actor.get("roll_deg", 0.0)))
        ov_key = tuple(sorted((actor.get("material_overrides") or {}).items()))
        mid_eff = "A1_Cycle_LOD1" if actor["mesh_id"] == "A1_Cycle_LOD0" else str(actor["mesh_id"])
        pkey = (mid_eff, str(actor.get("material", "")), ov_key)

        # GPU-instance repeated flat-placed props (cars, rims, shared bikes, riders, figures >= 2 copies)!
        if pitch < 1.5 and roll < 1.5 and proto_counts[pkey] >= 2:
            if pkey not in registered_protos:
                h = hashlib.md5(repr(pkey).encode("utf-8")).hexdigest()[:6]
                pid = f"r46p_{mid_eff}_{h}"
                pscope = ir_st.batch(f"同事R46原型_{mid_eff}_{h}", proto_id=pid, category="08_Street_Props")
                _append_actor_to_scope(pscope, ir_st, loader, actor, ir_mat_cache, local_identity=True)
                registered_protos[pkey] = pid

            pos_m = list(actor.get("position_en_m", [0.0, 0.0, 0.0]))
            if len(pos_m) < 3:
                pos_m.append(0.0)
            sz = [float(v) for v in actor.get("size_m", [1.0, 1.0, 1.0])]
            yaw_enu = math.radians(90.0 - float(actor.get("bearing_deg", 90.0)))
            ir_st.add_instance(
                registered_protos[pkey],
                (R46_DX + float(pos_m[0]), R46_DY + float(pos_m[1]), float(pos_m[2])),
                yaw=yaw_enu,
                scale=sz,
                category="08_Street_Props",
                tag="r46_colleague_prop",
            )
            instanced_actors += 1
            continue

        obj_data = loader.get_obj(str(actor["mesh_id"]))
        if obj_data is None:
            continue
        est_f = sum(len(v) for v in obj_data["slots"].values())
        if grp not in scopes or (scopes[grp][1] > 0 and scopes[grp][1] + est_f > MAX_FACES_PER_BATCH):
            part = (scopes[grp][2] + 1) if grp in scopes else 1
            bname = grp if part == 1 else f"{grp}_P{part}"
            cat_name = "01_Ground_And_Streets" if "R46_Roads" in grp else "07_First15m_Streetscape"
            scopes[grp] = (ir_st.batch(bname, category=cat_name), 0, part)
        sc, cur_f, part = scopes[grp]
        added = _append_actor_to_scope(sc, ir_st, loader, actor, ir_mat_cache, local_identity=False)
        scopes[grp] = (sc, cur_f + added, part)
        baked_actors += 1
        baked_faces += added

    stats = {
        "r46_street_baked_actors": baked_actors,
        "r46_street_instanced_actors": instanced_actors,
        "r46_street_prototypes": len(registered_protos) + 1,
        "r46_street_baked_faces": baked_faces,
        "elapsed_s": round(time.monotonic() - t0, 2),
    }
    print(
        f"      [Colleague R46 -> Streets] Integrated {baked_actors} baked + {instanced_actors} HISM-instanced actors "
        f"({len(registered_protos) + 1} prototypes, {baked_faces:,} unique baked faces) in {stats['elapsed_s']}s",
        flush=True,
    )
    return stats


if __name__ == "__main__":
    ir_test_hd = DistrictIR("test_landmarks")
    s1 = build_colleague_r46_landmarks(ir_test_hd)
    ir_test_st = DistrictIR("test_streets")
    s2 = build_colleague_r46_streets_and_assets(ir_test_st)
    print("Standalone R46 Integration Test OK:", {"hd_mats": len(ir_test_hd.materials), "st_mats": len(ir_test_st.materials), **s1, **s2})
