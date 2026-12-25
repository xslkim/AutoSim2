"""
CC0 Scanned/Modeled 3D Vehicle Fleet, Beijing Two-Tone Taxi, Curved Double-Decker & Single-Deck
Beijing Public Buses (`9路` & `1路`), 22-Spoke Shared Bicycles, and Delivery E-Mopeds (`vehicles_cc0.py`).

Every vehicle sits cleanly with tyres tangent to `z = 0.000 m` and forward direction along `+X`.
"""

from __future__ import annotations

import io
import json
import math
import random
import struct
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
from PIL import Image

from ir_model import DistrictIR, OUT_ROOT, TransformScope

VEH_DIR = OUT_ROOT / "art" / "vehicles"
CUSTOM_TEX_DIR = OUT_ROOT / "art" / "custom_pbr"

# (glb_stem, length_m, width_with_mirrors_m, height_m, proto_id, plate_text, is_nev_green)
CC0_CAR_SPECS: List[Tuple[str, float, float, float, str, str, bool]] = [
    ("black-sedan-car", 4.77, 2.010, 1.490, "car_cc0_black_sedan", "京A·82916", False),
    ("navy-blue-luxury-sedan", 4.97, 2.064, 1.486, "car_cc0_navy_luxury", "京A·50188", False),
    ("white-suv", 4.43, 2.072, 1.763, "car_cc0_white_suv", "京A·D61820", True),
    ("silver-sedan-car", 4.58, 2.015, 1.464, "car_cc0_silver_sedan", "京N·73509", False),
    ("realistic-modern-car", 4.62, 2.057, 1.470, "car_cc0_modern_sedan", "京A·F29031", True),
    ("red-crossover-suv", 4.25, 2.071, 1.689, "car_cc0_red_suv", "京Q·91825", False),
    ("blue-electric-hatchback", 3.82, 1.905, 1.460, "car_cc0_blue_ev", "京A·D30942", True),
    ("electric-minivan", 4.56, 2.080, 1.925, "car_cc0_minivan", "京A·D88412", True),
    ("compact-suv", 4.37, 2.046, 1.740, "car_cc0_compact_suv", "京P·64210", False),
    ("blue-sedan-car", 4.66, 2.013, 1.450, "car_cc0_blue_sedan", "京K·38176", False),
    ("electric-station-wagon", 4.72, 2.056, 1.507, "car_cc0_wagon_ev", "京A·F77205", True),
]


def _unpack_cc0_car_glb(stem: str, L: float, W: float, H: float) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, List[bytes]]:
    glb_bytes = (VEH_DIR / f"{stem}.glb").read_bytes()
    if glb_bytes[:4] != b"glTF":
        raise ValueError(f"Invalid GLB header in {stem}.glb")
    j_len, = struct.unpack_from("<I", glb_bytes, 12)
    gjson = json.loads(glb_bytes[20 : 20 + j_len].decode("utf-8"))
    bin_mv = memoryview(glb_bytes)[28 + j_len :]
    prim = gjson["meshes"][0]["primitives"][0]

    def _arr(acc_idx: int) -> np.ndarray:
        acc = gjson["accessors"][acc_idx]
        bv = gjson["bufferViews"][acc["bufferView"]]
        off = int(bv.get("byteOffset", 0)) + int(acc.get("byteOffset", 0))
        dt = {5126: "<f4", 5123: "<u2", 5125: "<u4"}[acc["componentType"]]
        nc = {"VEC2": 2, "VEC3": 3, "SCALAR": 1}[acc["type"]]
        return np.frombuffer(bin_mv, dtype=dt, count=int(acc["count"]) * nc, offset=off).reshape(-1, nc)

    pos = _arr(prim["attributes"]["POSITION"])
    nrm = _arr(prim["attributes"]["NORMAL"])
    uv = _arr(prim["attributes"]["TEXCOORD_0"])
    tris = _arr(prim["indices"]).reshape(-1, 3).astype(np.int32)

    # Cyclic axis permutation (z, x, y) -> (+X forward, +Y left, +Z up) preserving CCW winding!
    vs = pos[:, [2, 0, 1]].astype(np.float32).copy()
    vs -= vs.min(axis=0)
    scale = np.array([L, W, H], dtype=np.float32) / np.maximum(vs.max(axis=0), 1e-5)
    vs *= scale
    vs -= np.array([L * 0.5, W * 0.5, 0.0], dtype=np.float32)

    ns = nrm[:, [2, 0, 1]].astype(np.float32) / scale
    nl = np.linalg.norm(ns, axis=1, keepdims=True)
    ns = np.where(nl > 1e-5, ns / np.maximum(nl, 1e-5), np.array([0.0, 0.0, 1.0], dtype=np.float32))

    loop_uv = uv[tris.ravel()].astype(np.float32).copy()
    loop_uv[:, 1] = 1.0 - loop_uv[:, 1]

    imgs: List[bytes] = []
    for ti in range(3):
        im_meta = gjson["images"][gjson["textures"][ti]["source"]]
        bv = gjson["bufferViews"][im_meta["bufferView"]]
        off = int(bv.get("byteOffset", 0))
        imgs.append(bytes(bin_mv[off : off + int(bv["byteLength"])]))

    return vs, tris, ns, loop_uv, imgs


def _smooth_clearcoat_normals(vs: np.ndarray, tris: np.ndarray, ns: np.ndarray) -> np.ndarray:
    """Welds coincident scan vertices for normal denoising under clear-coat paint while preserving sharp creases."""
    uniq_p, inv = np.unique(np.round(vs, 4), axis=0, return_inverse=True)
    inv = inv.ravel()
    n_u = len(uniq_p)

    def _norm(arr: np.ndarray) -> np.ndarray:
        l = np.linalg.norm(arr, axis=1, keepdims=True)
        return np.where(l > 1e-8, arr / np.maximum(l, 1e-8), np.array([0.0, 0.0, 1.0], dtype=np.float32))

    def _accum(idx_arr: np.ndarray, vecs: np.ndarray) -> np.ndarray:
        return np.column_stack([np.bincount(idx_arr, weights=vecs[:, c], minlength=n_u) for c in range(3)]).astype(np.float32)

    base = _norm(_accum(inv, ns))
    src = inv[tris].ravel()
    dst = inv[tris[:, [1, 2, 0]]].ravel()
    dot = np.sum(base[src] * base[dst], axis=1)
    w = (np.clip((dot - 0.87) * 8.0, 0.0, 1.0) ** 0.76)
    edge_d = np.linalg.norm(uniq_p[src] - uniq_p[dst], axis=1)
    w *= np.clip(1.3 - edge_d * 3.0, 0.05, 1.0)
    w *= np.clip(3.0 * (uniq_p[src, 2] - 0.26), 0.42, 1.0)
    w = w[:, None].astype(np.float32)
    orig = base.copy()
    for _ in range(4):
        base = _norm(_accum(src, base[dst] * w) + 1.35 * base + 0.42 * orig)
    valid = np.clip((np.sum(ns * base[inv], axis=1) - 0.80) * 7.0, 0.0, 1.0)[:, None].astype(np.float32)
    return _norm(ns * (1.0 - valid) + base[inv] * valid)


def _add_spoked_alloy_rims_and_plates(
    scope: TransformScope,
    vs: np.ndarray,
    L: float,
    W: float,
    H: float,
    plate_text: str,
    is_nev_green: bool,
    m_rim: int,
    m_disc: int,
    m_plate_bg: int,
    m_plate_txt: int,
    m_frame: int,
) -> None:
    """Adds 3D 5-twin-spoke alloy rims + brake rotors and bumper-flush Beijing 3D license plates."""
    # Estimate wheel-arch X positions & outer Y face from lower-body vertices (z in 0.08..0.38 m)
    low_front = vs[(vs[:, 0] > L * 0.16) & (vs[:, 0] < L * 0.42) & (vs[:, 2] < 0.22)]
    low_rear = vs[(vs[:, 0] < -L * 0.16) & (vs[:, 0] > -L * 0.42) & (vs[:, 2] < 0.22)]
    xf = float(np.median(low_front[:, 0])) if len(low_front) > 8 else L * 0.305
    xr = float(np.median(low_rear[:, 0])) if len(low_rear) > 8 else -L * 0.305
    r_wheel = 0.335 if H > 1.62 else 0.315
    y_body = float(np.percentile(np.abs(vs[(np.abs(vs[:, 0]) < L * 0.38) & (vs[:, 2] < 0.45), 1]), 92)) if len(vs) > 20 else W * 0.455

    for wx in (xr, xf):
        for sgn in (-1.0, 1.0):
            wy = sgn * (y_body - 0.015)
            # Inner brake disc + hub + 5 twin-spokes proud by 6mm so alloy wheels gleam in sunlight
            scope.cylinder((wx, wy - sgn * 0.03, r_wheel), (wx, wy - sgn * 0.015, r_wheel), r_wheel * 0.56, m_disc, segments=14)
            scope.cylinder((wx, wy - sgn * 0.01, r_wheel), (wx, wy + sgn * 0.012, r_wheel), r_wheel * 0.18, m_rim, segments=10)
            for sp_k in range(5):
                base_a = 2.0 * math.pi * sp_k / 5.0
                for sub_a in (-0.11, 0.11):
                    ang = base_a + sub_a
                    p0 = (wx + math.cos(ang) * r_wheel * 0.15, wy + sgn * 0.008, r_wheel + math.sin(ang) * r_wheel * 0.15)
                    p1 = (wx + math.cos(ang) * r_wheel * 0.68, wy + sgn * 0.004, r_wheel + math.sin(ang) * r_wheel * 0.68)
                    scope.beam(p0, p1, 0.024, 0.022, m_rim)

    # Front (+X) and Rear (-X) flush bumper 3D Beijing license plates (0.44 x 0.14 m)
    center_band = vs[(np.abs(vs[:, 1]) < 0.24) & (vs[:, 2] > 0.28) & (vs[:, 2] < 0.64)]
    x_front = float(np.percentile(center_band[:, 0], 98)) if len(center_band) > 6 else L * 0.492
    x_rear = float(np.percentile(center_band[:, 0], 2)) if len(center_band) > 6 else -L * 0.492
    zp = 0.44 if H < 1.62 else 0.50

    for px, pyaw in ((x_front + 0.010, math.pi * 0.5), (x_rear - 0.010, -math.pi * 0.5)):
        # Local text_3d faces -Y; child rotated +pi/2 makes local -Y point toward +X (front); -pi/2 points toward -X (rear)!
        pl = scope.child((px, 0.0, zp), pyaw)
        pl.box((0.0, 0.0, 0.0), (0.455, 0.014, 0.152), m_frame)
        pl.box((0.0, -0.004, 0.0), (0.440, 0.014, 0.140), m_plate_bg)
        pl.text_3d(plate_text, (0.0, -0.012, 0.0), 0.078, m_plate_txt, max_width=0.40, depth=0.006)


def _bake_beijing_taxi_albedo(src_jpg: bytes, vs: np.ndarray, tris: np.ndarray, loop_uv: np.ndarray, out_path: Path) -> None:
    """Paints an authentic Beijing Two-Tone Taxi livery (bright golden-amber middle body + deep navy lower skirt & roof)."""
    if out_path.exists():
        return
    im = Image.open(io.BytesIO(src_jpg)).convert("RGB")
    arr = np.asarray(im, dtype=np.float32).copy()
    H_px, W_px, _ = arr.shape

    # Sample triangle height z in model space into UV bins to mask painted panels vs dark glass/tyres
    lum = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]) / 255.0
    # Neutral grey metallic body pixels in realistic-modern-car have high luminance (lum > 0.24) vs black tyres/windows (< 0.18)
    paint_mask = np.clip((lum - 0.20) * 6.5, 0.0, 1.0)

    # Rasterize approximate Z-height per UV pixel from triangles so lower bumper (<0.33m) & upper roof (>1.18m) get Beijing Taxi Navy Blue!
    z_grid = np.full((H_px, W_px), 0.72, dtype=np.float32)
    tri_v = vs[tris]
    tri_z = tri_v[:, :, 2].mean(axis=1)
    tri_uv = loop_uv.reshape(-1, 3, 2)
    for z_val, uvs3 in zip(tri_z, tri_uv):
        # Convert bottom-left UV (u, v) back to top-left image pixel row (1 - v)
        xs = np.clip((uvs3[:, 0] * (W_px - 1)).astype(np.int32), 0, W_px - 1)
        ys = np.clip(((1.0 - uvs3[:, 1]) * (H_px - 1)).astype(np.int32), 0, H_px - 1)
        x0, x1 = int(xs.min()), int(xs.max())
        y0, y1 = int(ys.min()), int(ys.max())
        if (x1 - x0) < 96 and (y1 - y0) < 96:
            z_grid[y0 : y1 + 1, x0 : x1 + 1] = z_val

    is_navy = (z_grid < 0.34) | (z_grid > 1.24)
    gold_rgb = np.array([232.0, 168.0, 28.0], dtype=np.float32)
    navy_rgb = np.array([22.0, 66.0, 126.0], dtype=np.float32)
    target_rgb = np.where(is_navy[:, :, None], navy_rgb, gold_rgb)
    # Multiply by normalized original shading to preserve baked door-seam lines & panel AO!
    shade = np.clip(lum / 0.56, 0.45, 1.22)[:, :, None]
    painted = arr * (1.0 - paint_mask[:, :, None]) + (target_rgb * shade) * paint_mask[:, :, None]
    Image.fromarray(np.clip(painted, 0, 255).astype(np.uint8), mode="RGB").save(out_path, quality=94)


def _build_curved_beijing_bus(
    ir: DistrictIR,
    proto_id: str,
    double_decker: bool,
    route_num: str,
    route_dest: str,
    plate_no: str,
    m_glass: int,
    m_tire: int,
    m_rim: int,
    m_dark: int,
    m_seat: int,
    m_pole_yellow: int,
    m_headlight: int,
    m_taillight: int,
    m_led_amber: int,
    m_plate_green: int,
    m_plate_black: int,
) -> None:
    """Constructs a sculpted curved-windshield Beijing Public Bus with 3D interior seats, handrails & LED boards.
    `double_decker=True` matches `st_04_dabeiyao.jpg` (`9路` Blue-White-Black Foton EV Double-Decker at Guomao Bridge!).
    """
    bus = ir.batch(f"北京公交_{proto_id}", proto_id=proto_id)
    L = 12.20 if double_decker else 11.90
    W = 2.54
    H = 4.16 if double_decker else 3.18
    hl = L * 0.5
    hw = W * 0.5

    m_body_white = ir.mat("公交·珠光白车身", "#eceee9", kind="car_paint", rough=0.16, metal=0.18)
    m_body_sky = ir.mat("公交·北京电车天蓝", "#1d8ce0", kind="car_paint", rough=0.18, metal=0.28)
    m_body_crimson = ir.mat("公交·北京红涂装", "#a81f23", kind="car_paint", rough=0.18, metal=0.24)
    m_body_glossblk = ir.mat("公交·亮黑窗框带", "#14171c", kind="car_paint", rough=0.12, metal=0.35)
    m_floor_int = ir.mat("公交·车厢防滑地板", "#5a5e63", kind="plain", rough=0.72)
    m_ceil_led = ir.mat("公交·车厢顶灯带", "#fff5e4", kind="streetlamp", rough=0.2, emit=4.2)

    # 1. Sculpted Aerodynamic Curved Front & Rear Shell (7-station lofted cross-section with rounded roof cant & curved nose!)
    # Cross-section stations along Y? Let's sweep rounded YZ transverse rings along X so nose & roof corners are smoothly curved!
    def _rounded_rect_yz(y_half: float, z_bot: float, z_top: float, r_corner: float) -> List[Tuple[float, float]]:
        pts_yz: List[Tuple[float, float]] = []
        rc = min(r_corner, y_half * 0.35, (z_top - z_bot) * 0.25)
        # Bottom-right -> top-right rounded -> top-left rounded -> bottom-left
        pts_yz.append((-y_half, z_bot + 0.08))
        pts_yz.append((-y_half, z_top - rc))
        for k in range(5):
            a = math.pi * 0.5 * (k / 4.0)
            pts_yz.append((-y_half + rc * (1.0 - math.cos(a)), z_top - rc + rc * math.sin(a)))
        for k in range(5):
            a = math.pi * 0.5 * (k / 4.0)
            pts_yz.append((y_half - rc + rc * math.sin(a), z_top - rc + rc * math.cos(a)))
        pts_yz.append((y_half, z_bot + 0.08))
        return pts_yz

    # Lower painted apron & side skirts + roof crown (leaving real transparent window bands open to 3D interior!)
    m_lower = m_body_sky if double_decker else m_body_crimson
    m_mid = m_body_white

    # Chassis floor & lower body skirt (z = 0.30 .. 1.06 m) with curved front bumper nose (+X)
    nose_stations = [
        (-hl, 0.96, 0.32, 1.06),
        (-hl + 0.18, 1.00, 0.30, 1.08),
        (hl - 0.55, 1.00, 0.30, 1.08),
        (hl - 0.16, 0.97, 0.31, 1.05),
        (hl, 0.90, 0.34, 0.98),
    ]
    rings = []
    for xs, wf, zb, zt in nose_stations:
        rings.append([(xs, y, z) for y, z in _rounded_rect_yz(hw * wf, zb, zt, 0.14)])
    k_pts = len(rings[0])
    v_sk = [p for r in rings for p in r]
    f_sk = []
    for i in range(len(rings) - 1):
        b0, b1 = i * k_pts, (i + 1) * k_pts
        for j in range(k_pts - 1):
            f_sk.append((b0 + j, b1 + j, b1 + j + 1, b0 + j + 1))
    # Front & rear end caps of lower bumper
    f_sk.append(tuple(range(k_pts)))
    f_sk.append(tuple(reversed(range((len(rings) - 1) * k_pts, len(rings) * k_pts))))
    bus.mesh(v_sk, f_sk, m_lower, smooth=True)

    # Interior floor slab + ceiling light strips + passenger seats + yellow grab stanchions!
    bus.box((0.0, 0.0, 0.36), (L - 0.55, W - 0.18, 0.08), m_floor_int)
    levels_z = (0.40, 2.34) if double_decker else (0.40,)
    if double_decker:
        # Mid-deck white band (z = 2.08 .. 2.52 m, where GREE white ad band sits in st_04_dabeiyao.jpg!)
        bus.box((-0.15, 0.0, 2.30), (L - 0.42, W + 0.01, 0.46), m_mid)
        bus.box((0.0, 0.0, 2.22), (L - 0.80, W - 0.22, 0.06), m_floor_int)

    for z_fl in levels_z:
        # Ceiling warm LED light strip inside cabin
        z_cl = (z_fl + 1.72) if double_decker else (H - 0.16)
        bus.box((0.0, 0.0, z_cl), (L - 1.4, 0.45, 0.04), m_ceil_led)
        # Rows of blue transit seats visible through clear windows!
        for sx in np.arange(-hl + 1.1, hl - 1.8, 0.86):
            for sgn in (-1.0, 1.0):
                sy = sgn * (hw - 0.42)
                bus.box((sx, sy, z_fl + 0.38), (0.44, 0.62, 0.10), m_seat)
                bus.box((sx - 0.17, sy, z_fl + 0.68), (0.10, 0.60, 0.54), m_seat)
        # Vertical yellow passenger handrail poles
        for px in np.arange(-hl + 2.0, hl - 2.0, 1.85):
            for py in (-0.48, 0.48):
                bus.cylinder((px, py, z_fl + 0.02), (px, py, z_cl), 0.022, m_pole_yellow, segments=6)

    # Rounded Roof Cap + Gloss-Black Window Pillars + Clear Tinted Cabin Glass (so interior seats show through!)
    roof_col = m_body_glossblk if double_decker else m_body_crimson
    roof_rings = []
    for xs, wf, dz in ((-hl, 0.95, -0.05), (-hl + 0.24, 0.99, 0.0), (hl - 0.42, 0.99, 0.0), (hl - 0.08, 0.93, -0.08)):
        roof_rings.append([(xs, y, z) for y, z in _rounded_rect_yz(hw * wf, H - 0.32 + dz, H + dz, 0.24)])
    kr = len(roof_rings[0])
    vr = [p for r in roof_rings for p in r]
    fr = []
    for i in range(len(roof_rings) - 1):
        b0, b1 = i * kr, (i + 1) * kr
        for j in range(kr - 1):
            fr.append((b0 + j, b1 + j, b1 + j + 1, b0 + j + 1))
    fr.append(tuple(range(kr)))
    fr.append(tuple(reversed(range((len(roof_rings) - 1) * kr, len(roof_rings) * kr))))
    bus.mesh(vr, fr, roof_col, smooth=True)

    if not double_decker:
        # Rooftop white EV battery / AC pod
        bus.box((-0.4, 0.0, H + 0.12), (5.2, 1.72, 0.24), m_mid)

    # Side window pillars & clear cabin glass panes
    win_bands = [(1.08, 2.08), (2.52, H - 0.28)] if double_decker else [(1.08, H - 0.30)]
    for zb, zt in win_bands:
        zh = zt - zb
        zc = 0.5 * (zb + zt)
        for sgn in (-1.0, 1.0):
            bus.quad((-hl + 0.35, sgn * (hw - 0.02), zb), (hl - 0.38, sgn * (hw - 0.02), zb), (hl - 0.38, sgn * (hw - 0.02), zt), (-hl + 0.35, sgn * (hw - 0.02), zt), m_glass)
            for px in np.linspace(-hl + 0.35, hl - 0.38, 9):
                bus.box((px, sgn * (hw - 0.01), zc), (0.11, 0.04, zh), m_body_glossblk)
        # Panoramic curved front windshield (+X) & rear window (-X)
        bus.quad((hl - 0.14, -hw * 0.88, zb), (hl - 0.14, hw * 0.88, zb), (hl - 0.24, hw * 0.86, zt), (hl - 0.24, -hw * 0.86, zt), m_glass)
        bus.quad((-hl + 0.08, hw * 0.88, zb), (-hl + 0.08, -hw * 0.88, zb), (-hl + 0.12, -hw * 0.86, zt), (-hl + 0.12, hw * 0.86, zt), m_glass)
        for sgn in (-1.0, 1.0):
            bus.beam((hl - 0.12, sgn * hw * 0.91, zb), (hl - 0.22, sgn * hw * 0.89, zt), 0.14, 0.14, m_body_glossblk)

    # Glowing Amber LED Route Display Matrix (matching st_04_dabeiyao.jpg `9 金台路口西 — 金家村桥东`!)
    z_led = 2.32 if double_decker else (H - 0.42)
    f_led = bus.child((hl - 0.15, 0.0, z_led), math.pi * 0.5)
    f_led.box((0.0, 0.0, 0.0), (1.76, 0.08, 0.30), m_body_glossblk)
    f_led.text_3d(f"{route_num}  {route_dest}", (0.0, -0.05, 0.0), 0.15, m_led_amber, max_width=1.62, depth=0.015)

    # Dual Cantilevered "Rabbit-Ear" Bus Side Mirrors & Dual Windshield Wipers
    for sgn in (-1.0, 1.0):
        arm_z = 2.15 if double_decker else 2.05
        bus.beam((hl - 0.15, sgn * (hw - 0.08), arm_z), (hl + 0.24, sgn * (hw + 0.22), arm_z - 0.06), 0.05, 0.05, m_body_glossblk)
        bus.box((hl + 0.24, sgn * (hw + 0.24), arm_z - 0.28), (0.12, 0.18, 0.42), m_body_glossblk)
        bus.beam((hl - 0.11, sgn * 0.35, 1.08), (hl - 0.13, sgn * 0.35 + 0.42, 1.38), 0.025, 0.025, m_body_glossblk)
        # Sculpted angular LED headlights & rear taillight clusters
        bus.box((hl - 0.04, sgn * (hw * 0.72), 0.68), (0.10, 0.46, 0.18), m_headlight)
        bus.box((-hl + 0.03, sgn * (hw * 0.78), 0.88), (0.09, 0.32, 0.44), m_taillight)

    # Yellow-Green Large NEV License Plate (`京A·33091F` in st_04_dabeiyao.jpg!)
    for px, pyaw in ((hl - 0.01, math.pi * 0.5), (-hl + 0.01, -math.pi * 0.5)):
        pl = bus.child((px, 0.0, 0.50), pyaw)
        pl.box((0.0, 0.0, 0.0), (0.46, 0.016, 0.15), m_plate_green)
        pl.text_3d(plate_no, (0.0, -0.012, 0.0), 0.078, m_plate_black, max_width=0.41, depth=0.006)

    # Wheels (3 axles on 12.2m Double-Decker just like st_04_dabeiyao.jpg; 2 axles on Single-Decker!) touching z = 0.000
    axles_x = (-3.85, -2.48, 3.55) if double_decker else (-3.45, 3.48)
    r_w = 0.50
    for wx in axles_x:
        for sgn in (-1.0, 1.0):
            # Dark wheel-well recess shadow + heavy-duty tyre + bolted steel/alloy hub
            bus.cylinder((wx, sgn * (hw - 0.32), r_w), (wx, sgn * (hw - 0.01), r_w), r_w + 0.05, m_dark, segments=18)
            bus.cylinder((wx, sgn * (hw - 0.28), r_w), (wx, sgn * (hw - 0.02), r_w), r_w, m_tire, segments=20)
            bus.cylinder((wx, sgn * (hw - 0.03), r_w), (wx, sgn * (hw - 0.012), r_w), r_w * 0.58, m_rim, segments=16)


def _build_spoked_shared_bikes_and_emopeds(
    ir: DistrictIR,
    m_tire: int,
    m_rim: int,
    m_dark: int,
    m_yellow: int,
    m_blue: int,
    m_cyan: int,
    m_white: int,
    m_headlight: int,
    m_taillight: int,
) -> List[str]:
    """Builds 22-spoke detailed Beijing shared bicycles (Meituan/Hello/Qingju) + parked delivery e-mopeds."""
    bike_ids: List[str] = []
    for pid, fmat in (("bike_yellow", m_yellow), ("bike_blue", m_blue), ("bike_cyan", m_cyan)):
        bk = ir.batch(f"高精辐条共享单车_{pid}", proto_id=pid)
        rw = 0.315
        for wx in (-0.53, 0.53):
            # Rubber tyre torus-like ring (18-segment rim + 22 thin steel spokes!)
            n_seg = 18
            for k in range(n_seg):
                a0 = 2.0 * math.pi * k / n_seg
                a1 = 2.0 * math.pi * (k + 1) / n_seg
                p0 = (wx + math.cos(a0) * rw, 0.0, rw + math.sin(a0) * rw)
                p1 = (wx + math.cos(a1) * rw, 0.0, rw + math.sin(a1) * rw)
                bk.cylinder(p0, p1, 0.022, m_tire, segments=6, caps=False)
                q0 = (wx + math.cos(a0) * (rw - 0.026), 0.0, rw + math.sin(a0) * (rw - 0.026))
                q1 = (wx + math.cos(a1) * (rw - 0.026), 0.0, rw + math.sin(a1) * (rw - 0.026))
                bk.cylinder(q0, q1, 0.011, m_rim, segments=5, caps=False)
            # Hub & 22 wire spokes
            bk.cylinder((wx, -0.04, rw), (wx, 0.04, rw), 0.028, m_rim, segments=8)
            for sp in range(22):
                sa = 2.0 * math.pi * sp / 22.0
                hy = 0.032 if sp % 2 == 0 else -0.032
                bk.cylinder(
                    (wx, hy, rw),
                    (wx + math.cos(sa) * (rw - 0.028), 0.0, rw + math.sin(sa) * (rw - 0.028)),
                    0.0028, m_rim, segments=4, caps=False,
                )
            # Mudguard fender arc
            for k in range(3, 10):
                a0 = math.pi * k / 11.0
                a1 = math.pi * (k + 1) / 11.0
                bk.beam(
                    (wx + math.cos(a0) * (rw + 0.028), 0.0, rw + math.sin(a0) * (rw + 0.028)),
                    (wx + math.cos(a1) * (rw + 0.028), 0.0, rw + math.sin(a1) * (rw + 0.028)),
                    0.046, 0.010, fmat,
                )

        # Step-through aluminum frame, crankset, pedals, seatpost, saddle, handlebars & wire front basket!
        bk.cylinder((-0.53, -0.045, rw), (-0.06, -0.045, 0.28), 0.014, fmat, segments=6)
        bk.cylinder((-0.53, 0.045, rw), (-0.06, 0.045, 0.28), 0.014, fmat, segments=6)
        bk.cylinder((-0.06, 0.0, 0.28), (-0.18, 0.0, 0.72), 0.019, fmat, segments=8)
        bk.cylinder((-0.06, 0.0, 0.28), (0.38, 0.0, 0.68), 0.024, fmat, segments=8)
        bk.cylinder((-0.14, 0.0, 0.50), (0.38, 0.0, 0.68), 0.018, m_white if pid == "bike_blue" else fmat, segments=8)
        # Front fork & handlebar stem
        bk.cylinder((0.53, -0.045, rw), (0.42, 0.0, 0.66), 0.014, fmat, segments=6)
        bk.cylinder((0.53, 0.045, rw), (0.42, 0.0, 0.66), 0.014, fmat, segments=6)
        bk.cylinder((0.42, 0.0, 0.66), (0.36, 0.0, 0.96), 0.016, m_rim, segments=8)
        bk.cylinder((0.36, -0.27, 0.96), (0.36, 0.27, 0.96), 0.013, m_rim, segments=8)
        for sgn in (-1.0, 1.0):
            bk.cylinder((0.36, sgn * 0.19, 0.96), (0.36, sgn * 0.28, 0.96), 0.018, m_dark, segments=8)
        # Ergonomic saddle & kickstand touching z=0
        bk.cylinder((-0.18, 0.0, 0.72), (-0.20, 0.0, 0.82), 0.014, m_rim, segments=8)
        bk.box((-0.21, 0.0, 0.84), (0.24, 0.15, 0.055), m_dark)
        bk.cylinder((-0.12, 0.04, 0.26), (-0.18, 0.16, 0.0), 0.008, m_dark, segments=5)
        # Wire mesh front basket + solar panel floor
        bx, bz = 0.49, 0.78
        bk.box((bx, 0.0, bz - 0.09), (0.22, 0.30, 0.015), m_dark)
        for dz, sc in ((-0.08, 0.92), (0.0, 0.96), (0.08, 1.0)):
            hw_b, hl_b = 0.155 * sc, 0.115 * sc
            pts_b = [(bx - hl_b, -hw_b, bz + dz), (bx + hl_b, -hw_b, bz + dz), (bx + hl_b, hw_b, bz + dz), (bx - hl_b, hw_b, bz + dz)]
            for i in range(4):
                bk.cylinder(pts_b[i], pts_b[(i + 1) % 4], 0.005, m_rim if pid != "bike_yellow" else fmat, segments=5)
        bike_ids.append(pid)

    # Beijing Delivery & Commuter Electric Mopeds (外卖/通勤电动踏板车 + 保温箱!)
    for pid, body_m, box_m in (
        ("emoped_meituan", m_dark, m_yellow),
        ("emoped_eleme", m_white, m_blue),
    ):
        mp = ir.batch(f"北京外卖电动车_{pid}", proto_id=pid)
        rw = 0.24
        for wx in (-0.62, 0.62):
            mp.cylinder((wx, -0.055, rw), (wx, 0.055, rw), rw, m_tire, segments=16)
            mp.cylinder((wx, -0.06, rw), (wx, 0.06, rw), rw * 0.58, m_rim, segments=12)
        # Step-through footboard, front leg shield apron, seat, mirrors, headlight & insulated delivery trunk
        mp.box((-0.05, 0.0, 0.26), (0.96, 0.42, 0.10), m_dark)
        mp.beam((0.36, 0.0, 0.28), (0.48, 0.0, 0.92), 0.38, 0.14, body_m)
        mp.box((-0.26, 0.0, 0.52), (0.56, 0.34, 0.34), body_m)
        mp.box((-0.22, 0.0, 0.72), (0.54, 0.30, 0.09), m_dark)
        mp.cylinder((0.46, -0.32, 1.02), (0.46, 0.32, 1.02), 0.016, m_dark, segments=8)
        for sgn in (-1.0, 1.0):
            mp.cylinder((0.46, sgn * 0.22, 1.02), (0.44, sgn * 0.34, 1.18), 0.007, m_rim, segments=5)
            mp.box((0.44, sgn * 0.35, 1.20), (0.04, 0.11, 0.08), m_dark)
        mp.box((0.53, 0.0, 0.82), (0.06, 0.18, 0.12), m_headlight)
        mp.box((-0.68, 0.0, 0.58), (0.05, 0.18, 0.08), m_taillight)
        # Iconic Rear Delivery Thermal Box (`美团黄 / 饿了么蓝` 保温餐箱)
        mp.box((-0.56, 0.0, 0.96), (0.46, 0.46, 0.42), box_m)
        mp.box((-0.56, 0.0, 1.18), (0.48, 0.48, 0.04), m_dark)
        bike_ids.append(pid)

    return bike_ids


def register_cc0_vehicle_fleet(ir: DistrictIR) -> Dict[str, List[str]]:
    """Registers all 11 CC0 3D cars, Beijing two-tone taxi, 2 curved Beijing buses, 3 spoked bikes & 2 e-mopeds."""
    ir.category = "04_Prototypes"
    CUSTOM_TEX_DIR.mkdir(parents=True, exist_ok=True)

    m_rim = ir.mat("车辆·亮银双五辐轮毂", "#d4d8dc", kind="metal", rough=0.22, metal=0.88)
    m_disc = ir.mat("车辆·通风刹车盘", "#686c70", kind="metal", rough=0.40, metal=0.78)
    m_plate_blue = ir.mat("车辆·京牌蓝底", "#10469c", kind="paint", rough=0.34)
    m_plate_green = ir.mat("车辆·新能源绿牌底", "#4fd078", kind="paint", rough=0.34)
    m_plate_white = ir.mat("车辆·京牌白字", "#f8f8f5", kind="paint", rough=0.32)
    m_plate_black = ir.mat("车辆·新能源黑字", "#16181a", kind="paint", rough=0.38)
    m_frame = ir.mat("车辆·牌照黑框", "#1e2024", kind="plain", rough=0.60)
    m_taxi_sign = ir.mat("车辆·北京出租TAXI顶灯", "#fff4cf", kind="streetlamp", rough=0.18, emit=8.5)

    m_bus_glass = ir.mat("公交·车厢通透清玻", "#849ca8", kind="storefront_glass", rough=0.05, metal=0.06)
    m_tire = ir.mat("车辆·高精橡胶轮胎", "#1f2022", kind="plain", rough=0.84)
    m_dark = ir.mat("车辆·底盘哑光黑", "#181a1d", kind="plain", rough=0.72)
    m_seat_blue = ir.mat("公交·客舱蓝座椅", "#1e5aa8", kind="paint", rough=0.52)
    m_pole_yellow = ir.mat("公交·明黄扶手杆", "#f0b818", kind="paint", rough=0.28, metal=0.2)
    m_headlight = ir.mat("车辆·LED日行前大灯", "#fff8ea", kind="streetlamp", rough=0.10, emit=20.0)
    m_taillight = ir.mat("车辆·贯穿LED红尾灯", "#ff1c14", kind="streetlamp", rough=0.14, emit=14.0)
    m_led_amber = ir.mat("公交·琥珀LED线路屏", "#ff9e18", kind="streetlamp", rough=0.16, emit=11.0)
    m_bike_yellow = ir.mat("单车·美团亮黄", "#f6be1e", kind="car_paint", rough=0.26, metal=0.18)
    m_bike_blue = ir.mat("单车·哈啰亮蓝", "#197af5", kind="car_paint", rough=0.26, metal=0.18)
    m_bike_cyan = ir.mat("单车·青桔翠青", "#14b897", kind="car_paint", rough=0.26, metal=0.18)

    car_protos: List[str] = []
    for stem, L, W, H, pid, plate_no, is_nev in CC0_CAR_SPECS:
        glb_file = VEH_DIR / f"{stem}.glb"
        if not glb_file.exists():
            continue
        vs, tris, ns, loop_uv, imgs = _unpack_cc0_car_glb(stem, L, W, H)
        smooth_ns = _smooth_clearcoat_normals(vs, tris, ns)

        bc_p = CUSTOM_TEX_DIR / f"T_GM_veh_{stem}_BC.jpg"
        orm_p = CUSTOM_TEX_DIR / f"T_GM_veh_{stem}_ORM.jpg"
        nor_p = CUSTOM_TEX_DIR / f"T_GM_veh_{stem}_N.jpg"
        if not bc_p.exists():
            bc_p.write_bytes(imgs[0])
        if not orm_p.exists():
            orm_p.write_bytes(imgs[1])
        if not nor_p.exists():
            nor_p.write_bytes(imgs[2])

        m_car = ir.mat(
            f"CC0车身_{stem}",
            "#ffffff",
            kind="authored_car",
            rough=0.18,
            metal=0.35,
            tile_m=1.0,
            authored_uv=True,
            bc_path=str(bc_p),
            orm_path=str(orm_p),
            nor_path=str(nor_p),
        )
        cb = ir.batch(f"CC0扫描汽车_{pid}", proto_id=pid)
        cb.mesh(vs.tolist(), tris.tolist(), m_car, smooth=True, loop_uvs=loop_uv, vert_normals=smooth_ns)
        _add_spoked_alloy_rims_and_plates(
            cb, vs, L, W, H, plate_no, is_nev,
            m_rim, m_disc,
            m_plate_green if is_nev else m_plate_blue,
            m_plate_black if is_nev else m_plate_white,
            m_frame,
        )
        car_protos.append(pid)

        # Also create the iconic Beijing Gold-and-Blue Two-Tone Taxi (`car_cc0_beijing_taxi`) from `realistic-modern-car`!
        if stem == "realistic-modern-car":
            taxi_bc_p = CUSTOM_TEX_DIR / "T_GM_veh_beijing_taxi_BC.jpg"
            _bake_beijing_taxi_albedo(imgs[0], vs, tris, loop_uv, taxi_bc_p)
            m_taxi = ir.mat(
                "CC0车身_北京双色出租车",
                "#ffffff",
                kind="authored_car",
                rough=0.18,
                metal=0.32,
                tile_m=1.0,
                authored_uv=True,
                bc_path=str(taxi_bc_p),
                orm_path=str(orm_p),
                nor_path=str(nor_p),
            )
            tx = ir.batch("CC0北京出租车_car_cc0_beijing_taxi", proto_id="car_cc0_beijing_taxi")
            tx.mesh(vs.tolist(), tris.tolist(), m_taxi, smooth=True, loop_uvs=loop_uv, vert_normals=smooth_ns)
            _add_spoked_alloy_rims_and_plates(
                tx, vs, L, W, H, "京B·T6829", False,
                m_rim, m_disc, m_plate_blue, m_plate_white, m_frame,
            )
            # Glowing Beijing Taxi Roof Lightbox (`TAXI`)
            tx.box((-0.08, 0.0, H + 0.015), (0.30, 0.82, 0.04), m_frame)
            tx.box((-0.08, 0.0, H + 0.085), (0.24, 0.74, 0.11), m_taxi_sign)
            for sgn, yaw_s in ((1.0, math.pi * 0.5), (-1.0, -math.pi * 0.5)):
                tx.child((-0.08 + sgn * 0.125, 0.0, H + 0.085), yaw_s).text_3d("TAXI", (0, -0.008, 0), 0.068, m_plate_blue, depth=0.005)
            car_protos.append("car_cc0_beijing_taxi")

    # 2 Curved Beijing Public Buses (`9路` Blue-White-Black Double-Decker EV + `1路` Crimson-White Low-Floor)
    _build_curved_beijing_bus(
        ir, "bus_bj_double_ev", True, "9", "金台路口西—金家村桥东", "京A·33091F",
        m_bus_glass, m_tire, m_rim, m_dark, m_seat_blue, m_pole_yellow,
        m_headlight, m_taillight, m_led_amber, m_plate_green, m_plate_black,
    )
    _build_curved_beijing_bus(
        ir, "bus_bj_crimson", False, "1路", "四惠枢纽站—老山", "京A·08621D",
        m_bus_glass, m_tire, m_rim, m_dark, m_seat_blue, m_pole_yellow,
        m_headlight, m_taillight, m_led_amber, m_plate_green, m_plate_black,
    )

    two_wheelers = _build_spoked_shared_bikes_and_emopeds(
        ir, m_tire, m_rim, m_dark, m_bike_yellow, m_bike_blue, m_bike_cyan, m_plate_white, m_headlight, m_taillight,
    )

    return {
        "cars": car_protos,
        "buses": ["bus_bj_double_ev", "bus_bj_crimson"],
        "bikes": [b for b in two_wheelers if b.startswith("bike_")],
        "emopeds": [b for b in two_wheelers if b.startswith("emoped_")],
    }
