"""Shared Procedural Architectural, Traditional Chinese Roof, 3D Signage, Street Furniture,
and Camera-Clearance Safety Helpers for `BeijingHepingli` (`hepingli-master` & `taiyanggong-master`, `rev_03_polish`).
"""

from __future__ import annotations

from functools import lru_cache
import json
import math
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
CAMERAS_JSON = REPO_ROOT / "outputs" / "hepingli_polish" / "cameras.json"


@lru_cache(maxsize=1)
def load_street_camera_eyes() -> List[Tuple[str, float, float, float]]:
    """Return `(view_id, x, y, z)` for all 32 street-level cameras in `cameras.json`."""
    if not CAMERAS_JSON.is_file():
        return []
    spec = json.loads(CAMERAS_JSON.read_text(encoding="utf-8"))
    out: List[Tuple[str, float, float, float]] = []
    for p in spec.get("parcels", []):
        if p.get("group") == "bev":
            continue
        for v in p.get("views", []):
            e = v.get("eye", [0.0, 0.0, 0.0])
            if float(e[2]) < 25.0:
                out.append((str(v["id"]), float(e[0]), float(e[1]), float(e[2])))
    return out


def min_cam_dist_xy(x: float, y: float) -> float:
    eyes = load_street_camera_eyes()
    if not eyes:
        return 9999.0
    return min(math.hypot(x - cx, y - cy) for _, cx, cy, _ in eyes)


def is_cam_clear_xy(x: float, y: float, min_r: float = 4.95) -> bool:
    return min_cam_dist_xy(x, y) >= min_r


def clip_segment_against_cameras(
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    min_r: float = 4.95,
) -> List[Tuple[Tuple[float, float], Tuple[float, float]]]:
    """Subtract all 2D disks of radius `min_r` around the 32 street cameras from line segment `p0 -> p1`."""
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    L2 = dx * dx + dy * dy
    if L2 < 1e-6:
        return []
    L = math.sqrt(L2)
    intervals: List[Tuple[float, float]] = [(0.0, 1.0)]
    for _, cx, cy, _ in load_street_camera_eyes():
        # Solve |(p0 + t*(p1-p0)) - c|^2 < min_r^2
        fx = p0[0] - cx
        fy = p0[1] - cy
        b_coef = 2.0 * (fx * dx + fy * dy)
        c_coef = fx * fx + fy * fy - min_r * min_r
        disc = b_coef * b_coef - 4.0 * L2 * c_coef
        if disc <= 0.0:
            continue
        sq = math.sqrt(disc)
        t_lo = max(0.0, (-b_coef - sq) / (2.0 * L2))
        t_hi = min(1.0, (-b_coef + sq) / (2.0 * L2))
        if t_hi <= t_lo + 1e-6:
            continue
        next_iv: List[Tuple[float, float]] = []
        for a, b_end in intervals:
            if t_hi <= a or t_lo >= b_end:
                next_iv.append((a, b_end))
            else:
                if t_lo > a + 1e-5:
                    next_iv.append((a, t_lo))
                if t_hi < b_end - 1e-5:
                    next_iv.append((t_hi, b_end))
        intervals = next_iv
        if not intervals:
            return []

    out: List[Tuple[Tuple[float, float], Tuple[float, float]]] = []
    for a, b_end in intervals:
        if (b_end - a) * L >= 0.45:
            out.append(((p0[0] + dx * a, p0[1] + dy * a), (p0[0] + dx * b_end, p0[1] + dy * b_end)))
    return out


def wall_text_yaw(nx: float, ny: float) -> float:
    """Compute `TransformScope.text_3d` yaw so front normal points along `(nx, ny)` and text reads L-to-R."""
    return math.atan2(nx, -ny)


def oriented_box(
    b: Any,
    center: Tuple[float, float, float],
    normal_xy: Tuple[float, float],
    width: float,
    depth: float,
    height: float,
    mat: int,
) -> None:
    """Box whose width spans left-to-right across the wall and whose depth extrudes along `normal_xy`."""
    nx, ny = normal_xy
    nlen = max(1e-6, math.hypot(nx, ny))
    nx, ny = nx / nlen, ny / nlen
    yaw = wall_text_yaw(nx, ny)
    b.box(center, (width, depth, height), mat, local_yaw=yaw)


def signboard_3d(
    b: Any,
    center: Tuple[float, float, float],
    normal_xy: Tuple[float, float],
    width: float,
    height: float,
    bg_mat: int,
    frame_mat: int,
    text: str,
    text_mat: int,
    subtext: str | None = None,
    sub_mat: int | None = None,
    depth: float = 0.16,
    frame_t: float = 0.10,
) -> None:
    """Framed 3D architectural signboard / lightbox with real 3D extruded CJK/Latin typography."""
    nx, ny = normal_xy
    nlen = max(1e-6, math.hypot(nx, ny))
    nx, ny = nx / nlen, ny / nlen
    ux, uy = -ny, nx  # viewer left-to-right
    cx, cy, cz = center
    if not is_cam_clear_xy(cx, cy, 4.85):
        return
    yaw = wall_text_yaw(nx, ny)

    # Outer frame backing & 4 perimeter frame bars
    b.box((cx + nx * (0.45 * depth), cy + ny * (0.45 * depth), cz), (width, depth * 0.9, height), frame_mat, local_yaw=yaw)
    inner_w = max(0.25, width - 2.0 * frame_t)
    inner_h = max(0.20, height - 2.0 * frame_t)
    b.box((cx + nx * (0.58 * depth), cy + ny * (0.58 * depth), cz), (inner_w, depth * 0.86, inner_h), bg_mat, local_yaw=yaw)

    txt_front_x = cx + nx * (depth + 0.015)
    txt_front_y = cy + ny * (depth + 0.015)
    if subtext:
        main_h = min(inner_h * 0.48, max(0.22, inner_w / max(2.2, len(text) * 0.92)))
        b.text_3d(
            text,
            (txt_front_x, txt_front_y, cz + inner_h * 0.16),
            main_h,
            text_mat,
            local_yaw=yaw,
            max_width=inner_w * 0.88,
            bold=True,
            depth=0.045,
        )
        sub_h = min(inner_h * 0.25, main_h * 0.62)
        b.text_3d(
            subtext,
            (txt_front_x, txt_front_y, cz - inner_h * 0.24),
            sub_h,
            sub_mat if sub_mat is not None else text_mat,
            local_yaw=yaw,
            max_width=inner_w * 0.86,
            bold=True,
            depth=0.035,
        )
    else:
        main_h = min(inner_h * 0.62, max(0.22, inner_w / max(1.8, len(text) * 0.92)))
        b.text_3d(
            text,
            (txt_front_x, txt_front_y, cz),
            main_h,
            text_mat,
            local_yaw=yaw,
            max_width=inner_w * 0.88,
            bold=True,
            depth=0.045,
        )


def pitched_chinese_roof(
    b: Any,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    z_eave: float,
    rise: float,
    overhang: float,
    tile_mat: int,
    ridge_mat: int,
    beam_mat: int | None = None,
    bracket_mat: int | None = None,
    upturned: bool = True,
) -> None:
    """Traditional Chinese hip-and-gable (`歇山/庑殿`) glazed-tile roof with painted architrave, ridge & upturned eaves."""
    if beam_mat is not None:
        b.box(
            (0.5 * (x0 + x1), 0.5 * (y0 + y1), z_eave - 0.32),
            (max(0.2, x1 - x0 + 0.16), max(0.2, y1 - y0 + 0.16), 0.56),
            beam_mat,
        )
    if bracket_mat is not None:
        # Simplified Dougong bracket frieze band right under eave soffit
        b.box(
            (0.5 * (x0 + x1), 0.5 * (y0 + y1), z_eave - 0.08),
            (max(0.2, x1 - x0 + overhang * 0.7), max(0.2, y1 - y0 + overhang * 0.7), 0.20),
            bracket_mat,
        )

    ex0, ey0 = x0 - overhang, y0 - overhang
    ex1, ey1 = x1 + overhang, y1 + overhang
    dx = ex1 - ex0
    dy = ey1 - ey0
    z_tip = z_eave + (0.24 if upturned else 0.0)
    z_mid_eave = z_eave
    z_top = z_eave + rise

    if dx >= dy:
        inset = min(0.36 * dx, 0.55 * dy)
        rx0, rx1 = ex0 + inset, ex1 - inset
        ry = 0.5 * (ey0 + ey1)
        # 8 perimeter eave pts (4 upturned corners + 4 midpoints for curved eave sag!) + 2 ridge pts
        xm = 0.5 * (ex0 + ex1)
        v = [
            (ex0, ey0, z_tip),       # 0 SW corner
            (xm, ey0, z_mid_eave),   # 1 S mid
            (ex1, ey0, z_tip),       # 2 SE corner
            (ex1, ry, z_mid_eave),   # 3 E mid
            (ex1, ey1, z_tip),       # 4 NE corner
            (xm, ey1, z_mid_eave),   # 5 N mid
            (ex0, ey1, z_tip),       # 6 NW corner
            (ex0, ry, z_mid_eave),   # 7 W mid
            (rx0, ry, z_top),        # 8 W ridge
            (rx1, ry, z_top),        # 9 E ridge
        ]
        faces = [
            (0, 1, 8), (1, 9, 8), (1, 2, 9),  # South slope
            (2, 3, 9), (3, 4, 9),              # East hip
            (4, 5, 9), (5, 8, 9), (5, 6, 8),  # North slope
            (6, 7, 8), (7, 0, 8),              # West hip
        ]
        b.mesh(v, faces, tile_mat)
        # Soffit underside
        b.quad((ex0, ey1, z_mid_eave), (ex1, ey1, z_mid_eave), (ex1, ey0, z_mid_eave), (ex0, ey0, z_mid_eave), ridge_mat)
        # Main ridge beam + Chiwen end finials
        b.box((0.5 * (rx0 + rx1), ry, z_top + 0.14), (max(0.3, rx1 - rx0 + 0.35), 0.24, 0.28), ridge_mat)
        b.box((rx0 - 0.05, ry, z_top + 0.32), (0.28, 0.26, 0.42), ridge_mat)
        b.box((rx1 + 0.05, ry, z_top + 0.32), (0.28, 0.26, 0.42), ridge_mat)
    else:
        inset = min(0.36 * dy, 0.55 * dx)
        ry0, ry1 = ey0 + inset, ey1 - inset
        rx = 0.5 * (ex0 + ex1)
        ym = 0.5 * (ey0 + ey1)
        v = [
            (ex0, ey0, z_tip),       # 0 SW
            (rx, ey0, z_mid_eave),   # 1 S mid
            (ex1, ey0, z_tip),       # 2 SE
            (ex1, ym, z_mid_eave),   # 3 E mid
            (ex1, ey1, z_tip),       # 4 NE
            (rx, ey1, z_mid_eave),   # 5 N mid
            (ex0, ey1, z_tip),       # 6 NW
            (ex0, ym, z_mid_eave),   # 7 W mid
            (rx, ry0, z_top),        # 8 S ridge
            (rx, ry1, z_top),        # 9 N ridge
        ]
        faces = [
            (0, 1, 8), (1, 2, 8),              # South hip
            (2, 3, 8), (3, 9, 8), (3, 4, 9),  # East slope
            (4, 5, 9), (5, 6, 9),              # North hip
            (6, 7, 9), (7, 8, 9), (7, 0, 8),  # West slope
        ]
        b.mesh(v, faces, tile_mat)
        b.quad((ex0, ey1, z_mid_eave), (ex1, ey1, z_mid_eave), (ex1, ey0, z_mid_eave), (ex0, ey0, z_mid_eave), ridge_mat)
        b.box((rx, 0.5 * (ry0 + ry1), z_top + 0.14), (0.24, max(0.3, ry1 - ry0 + 0.35), 0.28), ridge_mat)
        b.box((rx, ry0 - 0.05, z_top + 0.32), (0.26, 0.28, 0.42), ridge_mat)
        b.box((rx, ry1 + 0.05, z_top + 0.32), (0.26, 0.28, 0.42), ridge_mat)


def add_red_lantern(b: Any, cx: float, cy: float, z_top: float, red_mat: int, gold_mat: int, scale: float = 1.0) -> None:
    """Traditional Chinese red palace lantern hung from `z_top`."""
    if not is_cam_clear_xy(cx, cy, 4.85):
        return
    r = 0.28 * scale
    h = 0.46 * scale
    b.cylinder((cx, cy, z_top), (cx, cy, z_top - 0.22 * scale), 0.02 * scale, gold_mat, segments=5)
    zc = z_top - 0.22 * scale - 0.5 * h
    b.box((cx, cy, zc + 0.5 * h + 0.03 * scale), (0.24 * scale, 0.24 * scale, 0.06 * scale), gold_mat)
    b.cylinder((cx, cy, zc - 0.38 * h), (cx, cy, zc + 0.38 * h), r, red_mat, segments=8)
    b.box((cx, cy, zc - 0.5 * h - 0.03 * scale), (0.22 * scale, 0.22 * scale, 0.06 * scale), gold_mat)
    b.cylinder((cx, cy, zc - 0.5 * h - 0.24 * scale), (cx, cy, zc - 0.5 * h - 0.05 * scale), 0.04 * scale, red_mat, segments=5)


def add_ac_unit(b: Any, cx: float, cy: float, cz: float, normal_xy: Tuple[float, float], body_mat: int, grille_mat: int) -> None:
    """1990s/2000s Beijing residential wall-mounted split AC outdoor unit (`0.84 x 0.34 x 0.56 m`)."""
    nx, ny = normal_xy
    nlen = max(1e-6, math.hypot(nx, ny))
    nx, ny = nx / nlen, ny / nlen
    ux, uy = -ny, nx
    if not is_cam_clear_xy(cx, cy, 4.85):
        return
    yaw = wall_text_yaw(nx, ny)
    px = cx + nx * 0.19
    py = cy + ny * 0.19
    b.box((px, py, cz), (0.84, 0.34, 0.56), body_mat, local_yaw=yaw)
    # Dark circular fan grille shifted slightly left on front face
    fx = px + nx * 0.18 - ux * 0.12
    fy = py + ny * 0.18 - uy * 0.12
    b.box((fx, fy, cz), (0.40, 0.03, 0.40), grille_mat, local_yaw=yaw)


def add_shared_bikes_row(
    b: Any,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    frame_mats: Sequence[int],
    dark_mat: int,
    silver_mat: int,
    z_ground: float = 0.08,
    spacing: float = 0.78,
) -> None:
    """Row of parked Beijing shared bicycles (`美团黄 / 哈啰蓝 / 青桔绿`) oriented perpendicular to curb `p0->p1`."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 0.8 or not frame_mats:
        return
    ux, uy = dx / L, dy / L
    # Bike axis perpendicular to curb line
    bx_dir, by_dir = -uy, ux
    bike_yaw = math.atan2(by_dir, bx_dir)
    n_bikes = max(1, int(L // spacing))
    for i in range(n_bikes):
        s_d = (i + 0.5) * spacing
        cx = p0[0] + ux * s_d
        cy = p0[1] + uy * s_d
        if not is_cam_clear_xy(cx, cy, 4.95):
            continue
        fm = frame_mats[i % len(frame_mats)]
        sc = b.child((cx, cy, z_ground), bike_yaw)
        # Rear & front wheels (upright discs in XZ plane -> thin cylinder along local Y)
        sc.cylinder((-0.52, -0.03, 0.31), (-0.52, 0.03, 0.31), 0.30, dark_mat, segments=8)
        sc.cylinder((0.52, -0.03, 0.31), (0.52, 0.03, 0.31), 0.30, dark_mat, segments=8)
        # Tubular step-through shared-bike frame + basket
        sc.beam((-0.52, 0.0, 0.31), (-0.05, 0.0, 0.30), 0.04, 0.04, fm)
        sc.beam((-0.05, 0.0, 0.30), (-0.22, 0.0, 0.76), 0.045, 0.045, fm)
        sc.beam((-0.05, 0.0, 0.30), (0.40, 0.0, 0.68), 0.055, 0.055, fm)
        sc.beam((0.52, 0.0, 0.31), (0.36, 0.0, 0.94), 0.04, 0.04, silver_mat)
        # Handlebars, front basket, black saddle
        sc.box((0.35, 0.0, 0.96), (0.06, 0.50, 0.05), silver_mat)
        sc.box((0.47, 0.0, 0.78), (0.22, 0.28, 0.18), fm)
        sc.box((-0.24, 0.0, 0.80), (0.22, 0.14, 0.06), dark_mat)


def add_beijing_arch_guardrail(
    b: Any,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    rail_mat: int,
    foot_mat: int,
    sign_mat: int | None = None,
    pole_mat: int | None = None,
    nose_sign_end: bool = False,
    detailed: bool = True,
    height: float = 0.98,
) -> None:
    """Authentic Beijing white U-top street guardrail (`白色京式护栏`), automatically camera-cleared >= 4.95m."""
    for seg_a, seg_b in clip_segment_against_cameras(p0, p1, min_r=4.95):
        ax, ay = seg_a
        bx, by = seg_b
        L = math.hypot(bx - ax, by - ay)
        if L < 1.2:
            continue
        ux, uy = (bx - ax) / L, (by - ay) / L
        yaw = math.atan2(uy, ux)
        # Top & bottom horizontal white rails
        b.beam((ax, ay, height - 0.05), (bx, by, height - 0.05), 0.055, 0.055, rail_mat)
        b.beam((ax, ay, 0.22), (bx, by, 0.22), 0.05, 0.045, rail_mat)
        # Main posts every 2.7m with dark cast-iron rubber base blocks
        n_spans = max(1, int(round(L / 2.7)))
        span_len = L / n_spans
        for k in range(n_spans + 1):
            px, py = ax + ux * (k * span_len), ay + uy * (k * span_len)
            b.box((px, py, 0.055), (0.22, 0.34, 0.11), foot_mat, local_yaw=yaw)
            b.box((px, py, 0.5 * (height + 0.08)), (0.085, 0.085, height + 0.04), rail_mat, local_yaw=yaw)
        # Vertical U-arch pickets on detailed corridor spans
        if detailed:
            picket_step = 0.34
            n_pk = int(L // picket_step)
            for j in range(1, n_pk):
                s_d = j * picket_step
                # Skip right on top of main post
                rem = s_d % span_len
                if rem < 0.14 or (span_len - rem) < 0.14:
                    continue
                qx, qy = ax + ux * s_d, ay + uy * s_d
                b.box((qx, qy, 0.5 * (height + 0.18)), (0.032, 0.032, height - 0.22), rail_mat, local_yaw=yaw)

    if nose_sign_end and sign_mat is not None and pole_mat is not None and is_cam_clear_xy(p1[0], p1[1], 4.95):
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L0 = max(1e-5, math.hypot(dx, dy))
        nx, ny = dx / L0, dy / L0  # outward facing away from guardrail end
        b.cylinder((p1[0], p1[1], 0.0), (p1[0], p1[1], 1.35), 0.045, pole_mat, segments=6)
        oriented_box(b, (p1[0], p1[1], 1.58), (nx, ny), 0.64, 0.08, 0.72, sign_mat)
        # Crisp white keep-right arrow / border bar
        oriented_box(b, (p1[0] + nx * 0.045, p1[1] + ny * 0.045, 1.58), (nx, ny), 0.42, 0.02, 0.12, rail_mat)


def add_wrought_iron_compound_wall(
    b: Any,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    plinth_mat: int,
    pier_mat: int,
    iron_mat: int,
    height: float = 2.05,
) -> None:
    """Authentic Beijing brick-plinth + brick-pier + slender wrought-iron spear compound fence."""
    for seg_a, seg_b in clip_segment_against_cameras(p0, p1, min_r=4.95):
        ax, ay = seg_a
        bx, by = seg_b
        L = math.hypot(bx - ax, by - ay)
        if L < 1.5:
            continue
        ux, uy = (bx - ax) / L, (by - ay) / L
        yaw = math.atan2(uy, ux)
        cx, cy = 0.5 * (ax + bx), 0.5 * (ay + by)
        # Low brick plinth wall (0..0.58m)
        b.box((cx, cy, 0.29), (L, 0.34, 0.58), plinth_mat, local_yaw=yaw)
        # Top & upper-mid wrought-iron rails
        b.beam((ax, ay, height - 0.16), (bx, by, height - 0.16), 0.045, 0.045, iron_mat)
        b.beam((ax, ay, 0.72), (bx, by, 0.72), 0.045, 0.045, iron_mat)
        # Masonry piers every 4.2m
        n_bays = max(1, int(round(L / 4.2)))
        bay_l = L / n_bays
        for k in range(n_bays + 1):
            px, py = ax + ux * (k * bay_l), ay + uy * (k * bay_l)
            b.box((px, py, 0.5 * height), (0.42, 0.44, height), pier_mat, local_yaw=yaw)
            b.box((px, py, height + 0.05), (0.50, 0.52, 0.10), plinth_mat, local_yaw=yaw)
        # Slender vertical wrought-iron pickets every 0.26m
        n_pk = int(L // 0.26)
        for j in range(1, n_pk):
            s_d = j * 0.26
            rem = s_d % bay_l
            if rem < 0.26 or (bay_l - rem) < 0.26:
                continue
            qx, qy = ax + ux * s_d, ay + uy * s_d
            b.box((qx, qy, 0.5 * (0.58 + height)), (0.028, 0.028, height - 0.58), iron_mat, local_yaw=yaw)


def add_grey_tile_white_wall(
    b: Any,
    p0: Tuple[float, float],
    p1: Tuple[float, float],
    wall_mat: int,
    tile_mat: int,
    plinth_mat: int,
    height: float = 2.55,
) -> None:
    """Traditional Beijing white-plaster compound wall with dark-grey pitched Chinese tile coping (`灰瓦压顶白院墙`)."""
    for seg_a, seg_b in clip_segment_against_cameras(p0, p1, min_r=4.95):
        ax, ay = seg_a
        bx, by = seg_b
        L = math.hypot(bx - ax, by - ay)
        if L < 1.5:
            continue
        ux, uy = (bx - ax) / L, (by - ay) / L
        nx, ny = -uy, ux
        yaw = math.atan2(uy, ux)
        cx, cy = 0.5 * (ax + bx), 0.5 * (ay + by)
        b.box((cx, cy, 0.24), (L, 0.42, 0.48), plinth_mat, local_yaw=yaw)
        b.box((cx, cy, 0.48 + 0.5 * (height - 0.48)), (L, 0.36, height - 0.48), wall_mat, local_yaw=yaw)
        # Pitched grey-tile coping ridge along top of wall
        w_eave = 0.31
        v = [
            (ax - nx * w_eave, ay - ny * w_eave, height - 0.04),
            (bx - nx * w_eave, by - ny * w_eave, height - 0.04),
            (bx + nx * w_eave, by + ny * w_eave, height - 0.04),
            (ax + nx * w_eave, ay + ny * w_eave, height - 0.04),
            (ax, ay, height + 0.24),
            (bx, by, height + 0.24),
        ]
        b.mesh(v, [(0, 1, 5, 4), (2, 3, 4, 5), (3, 0, 4), (1, 2, 5)], tile_mat)
        # Pilasters every 5.0m
        n_p = max(1, int(round(L / 5.0)))
        step = L / n_p
        for k in range(n_p + 1):
            px, py = ax + ux * (k * step), ay + uy * (k * step)
            b.box((px, py, 0.5 * height), (0.44, 0.46, height), wall_mat, local_yaw=yaw)
