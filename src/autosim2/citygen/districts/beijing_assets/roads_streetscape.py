"""Photo-authentic Beijing Yizhuang roads, clipped forecourt, tactile blind-paths, arch-top white guardrails,
cantilever countdown signals, gooseneck lamps, pedestrian overpass, and alpha-masked branching street trees.
"""

from __future__ import annotations

import hashlib
import math
import random
from pathlib import Path
from typing import Any, Sequence

from autosim2.citygen.coords import bearing_right_en, bearing_unit_en
from autosim2.citygen.mesh_builder import MeshBuilder, Vec2, Vec3
from autosim2.citygen.schema import CustomMeshSpec

# Canonical Beijing Yizhuang avenue geometry (locked to OSM & camera calibration)
RJ_ORIGIN: Vec2 = (-43.9, -17.3)
RJ_BRG: float = 58.3
RJ_W: float = 28.0
RJ_SW_W: float = 5.28
RJ_CURB_W: float = 0.32
INT_RONGHUA_S: float = -128.0
INT_HONGDA_S: float = 169.0

RH_BRG: float = 148.0
RH_W: float = 30.0

HD_BRG: float = 147.8
HD_W: float = 20.0

ST_CENTER: Vec2 = (148.2, -46.4)
ST_BRG: float = 147.8


def _stable_seed(obj_id: str) -> int:
    """Deterministic 32-bit seed derived strictly from stable object ID (never traversal order)."""
    return int(hashlib.md5(obj_id.encode("utf-8")).hexdigest()[:8], 16)


def _line_point(origin: Vec2, bearing: float, s: float, offset_right: float = 0.0) -> Vec2:
    fwd = bearing_unit_en(bearing)
    right = bearing_right_en(bearing)
    return (
        origin[0] + fwd[0] * s + right[0] * offset_right,
        origin[1] + fwd[1] * s + right[1] * offset_right,
    )


def _st_point(u: float, r: float) -> Vec2:
    """Convert station-local (along_axis u, right_SW r) meters to ENU XY."""
    return _line_point(ST_CENTER, ST_BRG, u, r)


def _signed_right_offset(pt: Vec2, origin: Vec2, bearing: float) -> float:
    right = bearing_right_en(bearing)
    return (pt[0] - origin[0]) * right[0] + (pt[1] - origin[1]) * right[1]


def _along_s(pt: Vec2, origin: Vec2, bearing: float) -> float:
    fwd = bearing_unit_en(bearing)
    return (pt[0] - origin[0]) * fwd[0] + (pt[1] - origin[1]) * fwd[1]


def _clip_polygon_halfplane(
    poly: Sequence[Vec2],
    origin: Vec2,
    inward_unit: Vec2,
    min_proj: float,
) -> list[Vec2]:
    """Sutherland-Hodgman 2D polygon clip keeping `{p : dot(p - origin, inward_unit) >= min_proj}`."""
    pts = list(poly)
    if len(pts) < 3:
        return []

    def eval_val(p: Vec2) -> float:
        return (p[0] - origin[0]) * inward_unit[0] + (p[1] - origin[1]) * inward_unit[1] - min_proj

    out: list[Vec2] = []
    n = len(pts)
    for i in range(n):
        curr = pts[i]
        prev = pts[i - 1]
        vc = eval_val(curr)
        vp = eval_val(prev)
        if vc >= -1e-9:
            if vp < -1e-9:
                denom = vc - vp
                t = (-vp / denom) if abs(denom) > 1e-12 else 0.0
                t = max(0.0, min(1.0, t))
                out.append((prev[0] + (curr[0] - prev[0]) * t, prev[1] + (curr[1] - prev[1]) * t))
            out.append(curr)
        elif vp >= -1e-9:
            denom = vc - vp
            t = (-vp / denom) if abs(denom) > 1e-12 else 0.0
            t = max(0.0, min(1.0, t))
            out.append((prev[0] + (curr[0] - prev[0]) * t, prev[1] + (curr[1] - prev[1]) * t))
    return out


def _clip_to_se_sw_forecourt(
    poly: Sequence[Vec2],
    rj_min_right: float = 14.32,
    hd_min_right: float = 10.32,
    rh_min_ne: float = 15.32,
) -> list[Vec2]:
    """Strictly clip any 2D polygon to the station forecourt quadrant:
    - SE of Rongjing East St curb (`rj_right_off >= rj_min_right`, carriageway is `[-14, +14]`)
    - SW of Hongda Middle Rd curb (`hd_right_off >= hd_min_right`, carriageway is `[-10, +10]`)
    - NE of Ronghua Middle Rd curb (`-rh_right_off >= rh_min_ne`, carriageway is `[-15, +15]`)
    Guarantees zero overlap with any driving or bike lane, including `(145, -0.5)`.
    """
    hd_center = _line_point(RJ_ORIGIN, RJ_BRG, INT_HONGDA_S)
    rh_center = _line_point(RJ_ORIGIN, RJ_BRG, INT_RONGHUA_S)
    rj_right = bearing_right_en(RJ_BRG)
    hd_right = bearing_right_en(HD_BRG)
    rh_right = bearing_right_en(RH_BRG)
    rh_ne = (-rh_right[0], -rh_right[1])

    p = _clip_polygon_halfplane(poly, RJ_ORIGIN, rj_right, rj_min_right)
    p = _clip_polygon_halfplane(p, hd_center, hd_right, hd_min_right)
    p = _clip_polygon_halfplane(p, rh_center, rh_ne, rh_min_ne)
    return p


def _oriented_rect_poly(cx: float, cy: float, length: float, width: float, bearing_deg: float) -> list[Vec2]:
    fwd = bearing_unit_en(bearing_deg)
    right = bearing_right_en(bearing_deg)
    hl = length * 0.5
    hw = width * 0.5
    # CCW in ENU: back-right -> front-right -> front-left -> back-left
    return [
        (cx - fwd[0] * hl + right[0] * hw, cy - fwd[1] * hl + right[1] * hw),
        (cx + fwd[0] * hl + right[0] * hw, cy + fwd[1] * hl + right[1] * hw),
        (cx + fwd[0] * hl - right[0] * hw, cy + fwd[1] * hl - right[1] * hw),
        (cx - fwd[0] * hl - right[0] * hw, cy - fwd[1] * hl - right[1] * hw),
    ]


def _ribbon_quad_poly(pa: Vec2, pb: Vec2, width: float) -> list[Vec2]:
    dx, dy = pb[0] - pa[0], pb[1] - pa[1]
    L = math.hypot(dx, dy)
    if L < 1e-6:
        return []
    rx, ry = dy / L, -dx / L
    hw = width * 0.5
    return [
        (pa[0] + rx * hw, pa[1] + ry * hw),
        (pb[0] + rx * hw, pb[1] + ry * hw),
        (pb[0] - rx * hw, pb[1] - ry * hw),
        (pa[0] - rx * hw, pa[1] - ry * hw),
    ]


def _add_clipped_forecourt_poly(
    mb: MeshBuilder,
    poly: Sequence[Vec2],
    z0: float,
    z1: float,
    material: str,
    side_material: str | None = None,
    uv_scale_m: float = 2.0,
    rj_min_right: float = 14.32,
    hd_min_right: float = 10.32,
) -> None:
    clipped = _clip_to_se_sw_forecourt(poly, rj_min_right=rj_min_right, hd_min_right=hd_min_right)
    if len(clipped) >= 3:
        mb.add_extruded_polygon(
            clipped,
            z0,
            z1,
            material,
            top_material=material,
            side_material=side_material or material,
            uv_scale_m=uv_scale_m,
        )


def _add_zebra_crosswalk(
    mb: MeshBuilder,
    center_e: float,
    center_n: float,
    road_bearing: float,
    road_width: float,
    stripe_length: float = 4.4,
    stripe_w: float = 0.45,
    stripe_gap: float = 0.90,
) -> None:
    """Add crisp white GB-5768 pedestrian zebra crosswalk stripes across a roadway (`z <= 0.026m`)."""
    right = bearing_right_en(road_bearing)
    half = road_width * 0.5 - 1.1
    pos = -half
    while pos <= half + 1e-6:
        se = center_e + right[0] * pos
        sn = center_n + right[1] * pos
        mb.add_box(se, sn, 0.015, stripe_length, stripe_w, 0.010, "road_marking_white", bearing_deg=road_bearing)
        pos += stripe_gap


def _add_lane_arrow(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    bearing_deg: float,
    kind: str = "straight",
    z_top: float = 0.025,
) -> None:
    """Add elongated GB-5768 white pavement directional arrow (`↑`, `↰`, `↱`, `z <= 0.026m`)."""
    fwd = bearing_unit_en(bearing_deg)
    right = bearing_right_en(bearing_deg)

    def to_en(u_fwd: float, v_right: float) -> Vec2:
        return (cx + fwd[0] * u_fwd + right[0] * v_right, cy + fwd[1] * u_fwd + right[1] * v_right)

    z0 = z_top - 0.008
    if kind in ("straight", "straight_right"):
        poly_s = [
            to_en(-2.50, +0.09),
            to_en(+0.75, +0.09),
            to_en(+0.75, +0.32),
            to_en(+2.55, 0.00),
            to_en(+0.75, -0.32),
            to_en(+0.75, -0.09),
            to_en(-2.50, -0.09),
        ]
        mb.add_extruded_polygon(poly_s, z0, z_top, "road_marking_white", uv_scale_m=1.0)
        if kind == "straight_right":
            poly_r = [
                to_en(-0.90, +0.09),
                to_en(-0.20, +0.52),
                to_en(-0.42, +0.62),
                to_en(+0.48, +0.84),
                to_en(+0.18, +0.20),
                to_en(-0.02, +0.31),
                to_en(-0.45, +0.09),
            ]
            mb.add_extruded_polygon(poly_r, z0, z_top, "road_marking_white", uv_scale_m=1.0)
    elif kind == "left":
        poly_l = [
            to_en(-2.45, +0.11),
            to_en(+0.65, +0.11),
            to_en(+1.25, -0.28),
            to_en(+1.52, -0.14),
            to_en(+0.92, -0.82),
            to_en(+0.38, -0.52),
            to_en(+0.62, -0.38),
            to_en(+0.28, -0.09),
            to_en(-2.45, -0.09),
        ]
        mb.add_extruded_polygon(poly_l, z0, z_top, "road_marking_white", uv_scale_m=1.0)


def _add_intersection_corner_fillets(
    mb: MeshBuilder,
    int_center: Vec2,
    brg_a: float,
    hw_a: float,
    sw_a_end: float,
    brg_b: float,
    hw_b: float,
    sw_b_end: float,
    paver_mat_quadrants: dict[tuple[int, int], str] | None = None,
) -> None:
    """Fill the 4 sidewalk/curb corners at an intersection of Road A and Road B with smooth
    rounded granite curbs (`R = 5.0m`) that stay strictly outside `|off_a| < hw_a` and `|off_b| < hw_b`.
    """
    fwd_a = bearing_unit_en(brg_a)
    right_a = bearing_right_en(brg_a)
    fwd_b = bearing_unit_en(brg_b)
    right_b = bearing_right_en(brg_b)

    # Solve 2D point from signed normal offsets (off_a along right_a, off_b along right_b)
    det = right_a[0] * right_b[1] - right_a[1] * right_b[0]
    if abs(det) < 1e-5:
        return

    def from_offsets(oa: float, ob: float) -> Vec2:
        dx = (oa * right_b[1] - ob * right_a[1]) / det
        dy = (right_a[0] * ob - right_b[0] * oa) / det
        return (int_center[0] + dx, int_center[1] + dy)

    R = 5.0
    curb_w = RJ_CURB_W
    arc_steps = 8

    for sa in (-1, 1):
        for sb in (-1, 1):
            pmat = (paver_mat_quadrants or {}).get((sa, sb), "sidewalk_paver")
            # Outer boundary of corner block aligns with sidewalk outer edges / straight segment ends
            oa_outer = sa * sw_a_end
            ob_outer = sb * sw_b_end
            # Arc center in offset space sits at (sa*(hw_a + R), sb*(hw_b + R))
            ca = sa * (hw_a + R)
            cb = sb * (hw_b + R)

            inner_curb_arc: list[Vec2] = []
            outer_curb_arc: list[Vec2] = []
            for k in range(arc_steps + 1):
                ang = (0.5 * math.pi) * (k / arc_steps)
                # Goes from tangent on Road A curb (oa = sa*hw_a, ob = cb) to Road B curb (oa = ca, ob = sb*hw_b)
                oa_in = ca - sa * R * math.cos(ang)
                ob_in = cb - sb * R * math.sin(ang)
                oa_out = ca - sa * max(0.5, R - curb_w) * math.cos(ang)
                ob_out = cb - sb * max(0.5, R - curb_w) * math.sin(ang)
                inner_curb_arc.append(from_offsets(oa_in, ob_in))
                outer_curb_arc.append(from_offsets(oa_out, ob_out))

            # Asphalt corner turn-apron filling under the rounded curb cut (`z <= 0.015m`)
            apron_poly = [from_offsets(sa * hw_a, sb * hw_b)] + inner_curb_arc
            mb.add_extruded_polygon(apron_poly, -0.04, 0.015, "asphalt_road", uv_scale_m=4.0)

            # Curved granite curb segments (`z = 0.0 .. 0.180m`, strictly `|oa| >= hw_a` and `|ob| >= hw_b`)
            for k in range(arc_steps):
                q_curb = [inner_curb_arc[k], inner_curb_arc[k + 1], outer_curb_arc[k + 1], outer_curb_arc[k]]
                mb.add_extruded_polygon(q_curb, 0.0, 0.180, "curb_granite", uv_scale_m=1.5)

            # Corner sidewalk slab (`z = 0.0 .. 0.160m`) behind outer_curb_arc out to (oa_outer, ob_outer)
            sw_poly = (
                list(outer_curb_arc)
                + [
                    from_offsets(oa_outer, sb * (hw_b + curb_w)),
                    from_offsets(oa_outer, ob_outer),
                    from_offsets(sa * (hw_a + curb_w), ob_outer),
                ]
            )
            mb.add_extruded_polygon(sw_poly, 0.0, 0.160, pmat, side_material="curb_granite", uv_scale_m=1.8)

            # Tactile blind-path corner connection (`z = 0.160 .. 0.1655m`)
            ta = sa * (hw_a + 2.65)
            tb = sb * (hw_b + 2.40)
            p_corner = from_offsets(ta, tb)
            p_leg_a = from_offsets(ta, ob_outer)
            p_leg_b = from_offsets(oa_outer, tb)
            mb.add_ribbon_strip([p_leg_a, p_corner], 0.44, 0.160, 0.1655, material="tactile_paving_yellow", uv_scale_m=0.8)
            mb.add_ribbon_strip([p_corner, p_leg_b], 0.44, 0.160, 0.1655, material="tactile_paving_yellow", uv_scale_m=0.8)
    _ = (fwd_a, fwd_b)


def build_road_network_mesh(cfg: dict[str, Any], ir_dir: Path) -> CustomMeshSpec:
    """Build OSM-aligned Rongjing East St, Ronghua Middle Rd, Hongda Middle Rd, tactile blind-paths,
    and strictly curb-clipped herringbone station forecourt (`(145, -0.5)` guaranteed 100% clear asphalt!).
    """
    _ = cfg
    mb = MeshBuilder("beijing_roads")

    # Continuous urban ground base (1200 x 1200 m) below roadways so zero horizon void exists
    mb.add_box(30.0, 20.0, -0.32, 1200.0, 1200.0, 0.275, "ground_urban", bearing_deg=90.0, uv_scale_m=12.0)

    rj_s_min, rj_s_max = -260.0, 360.0
    rh_center = _line_point(RJ_ORIGIN, RJ_BRG, INT_RONGHUA_S)
    hd_center = _line_point(RJ_ORIGIN, RJ_BRG, INT_HONGDA_S)

    # =========================================================================
    # 1. RONGJING EAST ST (荣京东街) — 28.0m carriageway + 3+3 motor lanes + bike lanes
    # =========================================================================
    p_rj_a = _line_point(RJ_ORIGIN, RJ_BRG, rj_s_min)
    p_rj_b = _line_point(RJ_ORIGIN, RJ_BRG, rj_s_max)
    mb.add_ribbon_strip([p_rj_a, p_rj_b], RJ_W, -0.04, 0.018, material="asphalt_road", side_material="curb_granite", uv_scale_m=5.0)

    # Exact straight sidewalk segments stopping cleanly at cross-street curb + 5.0m corner fillet
    # At Ronghua (hw=15.0, fillet=5.0 -> gap +-20.2m); at Hongda (hw=10.0, fillet=5.0 -> gap +-15.2m)
    sw_segments = [
        (rj_s_min, INT_RONGHUA_S - 20.2),
        (INT_RONGHUA_S + 20.2, INT_HONGDA_S - 15.2),
        (INT_HONGDA_S + 15.2, rj_s_max),
    ]
    sw_off = RJ_W * 0.5 + RJ_CURB_W + RJ_SW_W * 0.5  # 14.0 + 0.32 + 2.64 = 16.96m
    curb_off = RJ_W * 0.5 + RJ_CURB_W * 0.5          # 14.16m

    for seg_idx, (sa, sb) in enumerate(sw_segments):
        pa = _line_point(RJ_ORIGIN, RJ_BRG, sa)
        pb = _line_point(RJ_ORIGIN, RJ_BRG, sb)
        for side in (-1.0, 1.0):
            # Station-block SE sidewalk uses authentic 2:1 grey herringbone brick (`bj_125656430.jpg`)
            sw_mat = "sidewalk_brick_herringbone" if (seg_idx == 1 and side > 0) else "sidewalk_paver"
            uv_s = 1.6 if sw_mat == "sidewalk_brick_herringbone" else 2.6
            mb.add_ribbon_strip(
                [pa, pb],
                RJ_SW_W,
                0.0,
                0.160,
                material=sw_mat,
                side_material="curb_granite",
                offset_right_m=side * sw_off,
                uv_scale_m=uv_s,
            )
            mb.add_ribbon_strip(
                [pa, pb],
                RJ_CURB_W,
                0.0,
                0.180,
                material="curb_granite",
                side_material="curb_granite",
                offset_right_m=side * curb_off,
                uv_scale_m=1.5,
            )
            # Continuous yellow tactile blind-path (`盲道`) along both sidewalks
            mb.add_ribbon_strip(
                [pa, pb],
                0.44,
                0.160,
                0.1655,
                material="tactile_paving_yellow",
                offset_right_m=side * (RJ_W * 0.5 + 2.65),
                uv_scale_m=0.8,
            )

        # Central landscaped median island (tapered back 11m before intersection crosswalks)
        med_a = _line_point(RJ_ORIGIN, RJ_BRG, sa + 9.0)
        med_b = _line_point(RJ_ORIGIN, RJ_BRG, sb - 9.0)
        mb.add_ribbon_strip([med_a, med_b], 3.2, 0.018, 0.20, material="curb_granite", side_material="curb_granite")
        if cfg.get("a1_street_r07") and seg_idx == 1:
            # The centre strip at the footbridge is paved. S03 and S05 show
            # protection islands along the outside lanes, not a central pier.
            cut=_line_point(RJ_ORIGIN,RJ_BRG,16.)
            mb.add_ribbon_strip([med_a,cut],2.6,.20,.26,material="median_grass",side_material="curb_granite")
            mb.add_ribbon_strip([med_a,cut],1.25,.26,.68,material="foliage_dark",side_material="foliage_green")
            mb.add_ribbon_strip([cut,med_b],2.94,.20,.209,material="sidewalk_paver",uv_scale_m=2.7)
            from .a1_r07_barriers import barrier
            barrier(mb,16.3,101.7,-1.18,.209,True)
        else:
            mb.add_ribbon_strip([med_a, med_b], 2.6, 0.20, 0.26, material="median_grass", side_material="curb_granite")
            mb.add_ribbon_strip([med_a, med_b], 1.25, 0.26, 0.68, material="foliage_dark", side_material="foliage_green")
        # Double yellow lines in the 9m median-nose transition approaching intersections
        for na, nb in ((sa + 0.5, sa + 9.0), (sb - 9.0, sb - 0.5)):
            # At the A1 end the chevron island replaces the double yellow infill.
            if cfg.get("a1_street_r20") and seg_idx==1 and na>sb-10.:
                continue
            pna = _line_point(RJ_ORIGIN, RJ_BRG, na)
            pnb = _line_point(RJ_ORIGIN, RJ_BRG, nb)
            for dy_off in (-0.20, +0.20):
                mb.add_ribbon_strip([pna, pnb], 0.14, 0.018, 0.025, material="road_marking_yellow", offset_right_m=dy_off)

        # Continuous inner yellow edge line & outer motor/non-motor white separator line
        la = _line_point(RJ_ORIGIN, RJ_BRG, sa + 0.5)
        lb = _line_point(RJ_ORIGIN, RJ_BRG, sb - 0.5)
        for side in (-1.0, 1.0):
            mb.add_ribbon_strip([la, lb], 0.15, 0.018, 0.025, material="road_marking_yellow", offset_right_m=side * 1.85)
            mb.add_ribbon_strip([la, lb], 0.18, 0.018, 0.025, material="road_marking_white", offset_right_m=side * 10.42)

        # 3 motor lanes per side (lane dividers at +-4.70m and +-7.55m):
        # Solid white 20m channelizing approach lines near stop lines + dashed white mid-block lines
        solid_len = 20.0
        for side in (-1.0, 1.0):
            # Approach end for EB (+1.0) is near `sb`; approach end for WB (-1.0) is near `sa`
            if side > 0 and seg_idx < 2:
                dash_a, dash_b = sa + 2.0, sb - solid_len
                sol_a, sol_b = max(sa + 2.0, sb - solid_len), sb - 0.8
            elif side < 0 and seg_idx > 0:
                sol_a, sol_b = sa + 0.8, min(sb - 2.0, sa + solid_len)
                dash_a, dash_b = sol_b, sb - 2.0
            else:
                dash_a, dash_b = sa + 2.0, sb - 2.0
                sol_a, sol_b = 0.0, -1.0

            if sol_b > sol_a:
                psa = _line_point(RJ_ORIGIN, RJ_BRG, sol_a)
                psb = _line_point(RJ_ORIGIN, RJ_BRG, sol_b)
                for lane_div in (4.70, 7.55):
                    mb.add_ribbon_strip([psa, psb], 0.15, 0.018, 0.025, material="road_marking_white", offset_right_m=side * lane_div)

            u = dash_a + 2.0
            while u < dash_b - 4.5:
                for lane_div in (4.70, 7.55):
                    pe, pn = _line_point(RJ_ORIGIN, RJ_BRG, u + 2.25, side * lane_div)
                    mb.add_box(pe, pn, 0.018, 4.5, 0.15, 0.007, "road_marking_white", bearing_deg=RJ_BRG)
                u += 10.5

    # Directional white lane arrows (`↑`, `↰`, `↱` as in `yizhuang_A_*`) on Rongjing East St
    # EB lanes (+right: 3.28, 6.13, 8.98) & WB lanes (-right: -3.28, -6.13, -8.98)
    eb_arrow_rows = [
        (INT_RONGHUA_S - 29.0, ("left", "straight", "straight_right")),
        (INT_RONGHUA_S - 46.0, ("left", "straight", "straight_right")),
        (-88.0, ("straight", "straight", "straight")),
        (-20.0, ("straight", "straight", "straight")),
        (+22.0, ("straight", "straight", "straight")),
        (+92.0, ("straight", "straight", "straight_right")),
        (INT_HONGDA_S - 25.0, ("left", "straight", "straight_right")),
        (INT_HONGDA_S - 42.0, ("left", "straight", "straight_right")),
    ]
    for s_arr, kinds in eb_arrow_rows:
        for off, knd in zip((3.28, 6.13, 8.98), kinds):
            ae, an = _line_point(RJ_ORIGIN, RJ_BRG, s_arr, +off)
            _add_lane_arrow(mb, ae, an, RJ_BRG, kind=knd, z_top=0.025)

    wb_brg = (RJ_BRG + 180.0) % 360.0
    wb_arrow_rows = [
        (INT_RONGHUA_S + 29.0, ("left", "straight", "straight_right")),
        (INT_RONGHUA_S + 46.0, ("left", "straight", "straight_right")),
        (+36.0, ("straight", "straight", "straight")),
        (INT_HONGDA_S + 25.0, ("left", "straight", "straight_right")),
    ]
    for s_arr, kinds in wb_arrow_rows:
        for off, knd in zip((-3.28, -6.13, -8.98), kinds):
            ae, an = _line_point(RJ_ORIGIN, RJ_BRG, s_arr, off)
            _add_lane_arrow(mb, ae, an, wb_brg, kind=knd, z_top=0.025)

    # Zebra crosswalks & stop lines on Rongjing East St at both intersections
    for int_s, half_span in ((INT_RONGHUA_S, 17.5), (INT_HONGDA_S, 12.6)):
        for d in (-half_span, half_span):
            ce, cn = _line_point(RJ_ORIGIN, RJ_BRG, int_s + d)
            _add_zebra_crosswalk(mb, ce, cn, RJ_BRG, RJ_W - 1.0)
        for side, d_stop in ((1.0, -half_span - 3.0), (-1.0, half_span + 3.0)):
            # Motor carriageway stop line (from 1.85m to 10.42m) + bike lane stop line (10.6m to 13.8m)
            ce, cn = _line_point(RJ_ORIGIN, RJ_BRG, int_s + d_stop, side * 6.14)
            mb.add_box(ce, cn, 0.018, 0.42, 8.55, 0.008, "road_marking_white", bearing_deg=RJ_BRG)
            bce, bcn = _line_point(RJ_ORIGIN, RJ_BRG, int_s + d_stop, side * 12.20)
            mb.add_box(bce, bcn, 0.018, 0.35, 3.20, 0.008, "road_marking_white", bearing_deg=RJ_BRG)

    # =========================================================================
    # 2. RONGHUA MIDDLE RD (荣华中路, w=30.0m, bearing 148.0°)
    # =========================================================================
    rh_pa = _line_point(rh_center, RH_BRG, -260.0)
    rh_pb = _line_point(rh_center, RH_BRG, 260.0)
    mb.add_ribbon_strip([rh_pa, rh_pb], RH_W, -0.045, 0.015, material="asphalt_road", side_material="curb_granite", uv_scale_m=5.0)
    # Stop straight sidewalks at +-19.2m (`14.0m` Rongjing half-width + `5.2m` corner fillet)
    for sa, sb in ((-260.0, -19.2), (19.2, 260.0)):
        pa = _line_point(rh_center, RH_BRG, sa)
        pb = _line_point(rh_center, RH_BRG, sb)
        med_a = _line_point(rh_center, RH_BRG, sa + (8.0 if sa > 0 else 2.0))
        med_b = _line_point(rh_center, RH_BRG, sb - (2.0 if sa > 0 else 8.0))
        mb.add_ribbon_strip([med_a, med_b], 3.6, 0.015, 0.20, material="curb_granite", side_material="curb_granite")
        mb.add_ribbon_strip([med_a, med_b], 3.0, 0.20, 0.26, material="median_grass", side_material="curb_granite")
        mb.add_ribbon_strip([med_a, med_b], 1.2, 0.26, 0.65, material="foliage_dark", side_material="foliage_green")
        for side in (-1.0, 1.0):
            mb.add_ribbon_strip([pa, pb], RJ_CURB_W, 0.0, 0.180, material="curb_granite", side_material="curb_granite", offset_right_m=side * (RH_W * 0.5 + 0.16))
            mb.add_ribbon_strip([pa, pb], 5.0, 0.0, 0.160, material="sidewalk_paver", side_material="curb_granite", offset_right_m=side * (RH_W * 0.5 + 0.32 + 2.50), uv_scale_m=2.6)
            mb.add_ribbon_strip([pa, pb], 0.44, 0.160, 0.1655, material="tactile_paving_yellow", offset_right_m=side * (RH_W * 0.5 + 2.50), uv_scale_m=0.8)
            mb.add_ribbon_strip([pa, pb], 0.15, 0.015, 0.023, material="road_marking_yellow", offset_right_m=side * 2.10)
            mb.add_ribbon_strip([pa, pb], 0.18, 0.015, 0.023, material="road_marking_white", offset_right_m=side * 11.40)
            u = sa + 4.0
            while u < sb - 5.0:
                for ld in (5.20, 8.30):
                    pe, pn = _line_point(rh_center, RH_BRG, u + 2.25, side * ld)
                    mb.add_box(pe, pn, 0.015, 4.5, 0.15, 0.008, "road_marking_white", bearing_deg=RH_BRG)
                u += 10.5
    for d in (-16.8, 16.8):
        ce, cn = _line_point(rh_center, RH_BRG, d)
        _add_zebra_crosswalk(mb, ce, cn, RH_BRG, RH_W - 1.4)

    # =========================================================================
    # 3. HONGDA MIDDLE / NORTH RD (宏达中路, w=20.0m, bearing 147.8°)
    #    Note: `(145.0, -0.5)` is at `hd_s = +84.97m, hd_right_off = +0.195m` right on this asphalt!
    # =========================================================================
    hd_pa = _line_point(hd_center, HD_BRG, -260.0)
    r10 = bool(cfg and cfg.get("a1_street_r10"))
    hd_pb = _line_point(hd_center, HD_BRG, 0. if r10 else 280.0)
    if r10:
        from .a1_r10_hongda import add_carriageway
        add_carriageway(mb)
    mb.add_ribbon_strip([hd_pa, hd_pb], HD_W, -0.045, 0.015, material="asphalt_road", side_material="curb_granite", uv_scale_m=5.0)
    for sa, sb in ((-260.0, -19.2), (19.2, 280.0)):
        if r10 and sa>0:
            continue
        pa = _line_point(hd_center, HD_BRG, sa)
        pb = _line_point(hd_center, HD_BRG, sb)
        # Central double-yellow line flanking central white Beijing median guardrail feet (`yizhuang_A_*` & `bj_92237742.jpg`)
        for dy_off in (-0.28, +0.28):
            mb.add_ribbon_strip([pa, pb], 0.14, 0.015, 0.0195, material="road_marking_yellow", offset_right_m=dy_off)
        for side in (-1.0, 1.0):
            sw_mat = "sidewalk_brick_herringbone" if (sa > 0 and side > 0) else "sidewalk_paver"
            mb.add_ribbon_strip([pa, pb], RJ_CURB_W, 0.0, 0.180, material="curb_granite", side_material="curb_granite", offset_right_m=side * (HD_W * 0.5 + 0.16))
            mb.add_ribbon_strip([pa, pb], 4.20, 0.0, 0.160, material=sw_mat, side_material="curb_granite", offset_right_m=side * (HD_W * 0.5 + 0.32 + 2.10), uv_scale_m=1.8)
            mb.add_ribbon_strip([pa, pb], 0.44, 0.160, 0.1655, material="tactile_paving_yellow", offset_right_m=side * (HD_W * 0.5 + 2.35), uv_scale_m=0.8)
            mb.add_ribbon_strip([pa, pb], 0.16, 0.015, 0.022, material="road_marking_white", offset_right_m=side * 7.20)
            u = sa + 4.0
            while u < sb - 5.0:
                pe, pn = _line_point(hd_center, HD_BRG, u + 2.25, side * 3.70)
                mb.add_box(pe, pn, 0.015, 4.5, 0.15, 0.007, "road_marking_white", bearing_deg=HD_BRG)
                u += 10.5
    for d in (-16.8, 16.8):
        ce, cn = _line_point(hd_center, HD_BRG, d)
        _add_zebra_crosswalk(mb, ce, cn, HD_BRG, HD_W - 1.4)
    for side, d_stop in ((1.0, -19.6), (-1.0, +19.6)):
        ce, cn = _line_point(hd_center, HD_BRG, d_stop, side * 3.70)
        mb.add_box(ce, cn, 0.015, 0.40, 6.80, 0.008, "road_marking_white", bearing_deg=HD_BRG)

    # 4-Corner Rounded Curb & Sidewalk Fillets at BOTH Intersections (`R = 5.0m`, zero roadway intrusion!)
    _add_intersection_corner_fillets(
        mb,
        rh_center,
        RJ_BRG,
        RJ_W * 0.5,
        RJ_W * 0.5 + RJ_CURB_W + RJ_SW_W,
        RH_BRG,
        RH_W * 0.5,
        RH_W * 0.5 + RJ_CURB_W + 5.0,
    )
    _add_intersection_corner_fillets(
        mb,
        hd_center,
        RJ_BRG,
        RJ_W * 0.5,
        RJ_W * 0.5 + RJ_CURB_W + RJ_SW_W,
        HD_BRG,
        HD_W * 0.5,
        HD_W * 0.5 + RJ_CURB_W + 4.20,
        paver_mat_quadrants={(1, 1): "sidewalk_brick_herringbone"},
    )

    # =========================================================================
    # 4. STRICTLY CURB-CLIPPED STATION FORECOURT PLAZA & EXIT A1 TACTILE BLIND-PATH
    #    Every polygon passes through `_clip_to_se_sw_forecourt` (`rj_right >= 14.32`, `hd_right >= 10.32`),
    #    joining flush with the SE & SW sidewalks (`z = 0.140m`) and `@beijing-builder`'s 5-step Exit A1 (`z=0.14m`).
    # =========================================================================
    # Main herringbone-brick station forecourt polygon spanning behind SE sidewalk (`rj_right >= 19.60m`)
    # and behind Hongda SW sidewalk (`hd_right >= 14.52m`) out to SW commercial podium edge
    raw_forecourt = [
        _line_point(RJ_ORIGIN, RJ_BRG, -95.0, 19.58),
        _line_point(RJ_ORIGIN, RJ_BRG, 165.0, 19.58),
        _line_point(hd_center, HD_BRG, 245.0, 14.50),
        _line_point(hd_center, HD_BRG, 245.0, 138.0),
        _line_point(RJ_ORIGIN, RJ_BRG, -95.0, 118.0),
    ]
    _add_clipped_forecourt_poly(
        mb,
        raw_forecourt,
        0.0,
        0.160,
        "sidewalk_brick_herringbone",
        side_material="curb_granite",
        uv_scale_m=1.25,
        rj_min_right=19.58,
        hd_min_right=14.50,
    )

    # Subtle 0.24m dark-granite expansion joints across the herringbone forecourt (kept clear of View C immediate foreground!)
    a1_cycle_paving = bool(cfg and cfg.get("a1_finish") and cfg.get("a1_cycle_preview"))
    for st_u in (-40.5, -27.0, -13.5, 0.0, 13.5, 27.0, 40.5, 54.0):
        if a1_cycle_paving and abs(st_u - (-40.5)) < 0.1:
            # Keep the Group A bicycle parking box (r = 21.82..23.78) on uninterrupted level herringbone brick
            for r_seg_a, r_seg_b in ((15.6, 20.65), (26.50, 72.0)):
                _add_clipped_forecourt_poly(
                    mb,
                    _ribbon_quad_poly(_st_point(st_u, r_seg_a), _st_point(st_u, r_seg_b), 0.24),
                    0.160,
                    0.1612,
                    "stone_paving_flagstone",
                    uv_scale_m=2.0,
                    rj_min_right=20.20,
                    hd_min_right=15.00,
                )
            continue
        p_b0 = _st_point(st_u, 15.6)
        p_b1 = _st_point(st_u, 72.0)
        _add_clipped_forecourt_poly(
            mb,
            _ribbon_quad_poly(p_b0, p_b1, 0.24),
            0.160,
            0.1612,
            "stone_paving_flagstone",
            uv_scale_m=2.0,
            rj_min_right=20.20,
            hd_min_right=15.00,
        )

    first_r_band = 20.65 if a1_cycle_paving else 22.80
    for r_band, bw in ((first_r_band, 0.48), (26.50, 0.34), (35.00, 0.48), (44.00, 0.34)):
        p_l0 = _st_point(-48.0 if (a1_cycle_paving and r_band < 27.0) else -46.0, r_band)
        p_l1 = _st_point(+64.0, r_band)
        _add_clipped_forecourt_poly(
            mb,
            _ribbon_quad_poly(p_l0, p_l1, bw),
            0.160,
            0.1616,
            "stone_paving_flagstone",
            uv_scale_m=2.0,
            rj_min_right=20.20,
            hd_min_right=15.00,
        )

    # Mid-right forecourt architectural paving border & 2 low granite-curbed linear hedge planters (`H = 0.56m`, `z_top = 0.72m`)
    # Enriches the wide pale mid-right plaza in `View A` (`rj_s = +20..+78m`) with zero occlusion of the red station!
    p_mr_a = _line_point(RJ_ORIGIN, RJ_BRG, 14.0, 23.2)
    p_mr_b = _line_point(RJ_ORIGIN, RJ_BRG, 86.0, 23.2)
    _add_clipped_forecourt_poly(
        mb,
        _ribbon_quad_poly(p_mr_a, p_mr_b, 0.58),
        0.160,
        0.1618,
        "stone_paving_flagstone",
        uv_scale_m=1.8,
        rj_min_right=21.50,
        hd_min_right=24.00,
    )
    for mr_s in (24.0, 48.0, 72.0):
        p_ca = _line_point(RJ_ORIGIN, RJ_BRG, mr_s, 20.4)
        p_cb = _line_point(RJ_ORIGIN, RJ_BRG, mr_s, 42.0)
        _add_clipped_forecourt_poly(
            mb,
            _ribbon_quad_poly(p_ca, p_cb, 0.44),
            0.160,
            0.1618,
            "stone_paving_flagstone",
            uv_scale_m=1.8,
            rj_min_right=20.20,
            hd_min_right=24.00,
        )
    for mr_s, mr_r, mr_l, mr_w in ((35.0, 29.0, 15.5, 2.8), (62.0, 31.0, 15.5, 2.8)):
        mcx, mcy = _line_point(RJ_ORIGIN, RJ_BRG, mr_s, mr_r)
        _add_clipped_forecourt_poly(
            mb,
            _oriented_rect_poly(mcx, mcy, mr_l + 0.9, mr_w + 0.9, RJ_BRG),
            0.160,
            0.162,
            "stone_paving_flagstone",
            uv_scale_m=1.8,
            rj_min_right=22.0,
            hd_min_right=26.0,
        )
        _add_clipped_forecourt_poly(
            mb,
            _oriented_rect_poly(mcx, mcy, mr_l, mr_w, RJ_BRG),
            0.155,
            0.42,
            "curb_granite",
            uv_scale_m=1.6,
            rj_min_right=22.5,
            hd_min_right=26.5,
        )
        _add_clipped_forecourt_poly(
            mb,
            _oriented_rect_poly(mcx, mcy, mr_l - 0.55, mr_w - 0.55, RJ_BRG),
            0.42,
            0.48,
            "median_grass",
            uv_scale_m=1.8,
            rj_min_right=22.8,
            hd_min_right=26.8,
        )
        _add_clipped_forecourt_poly(
            mb,
            _oriented_rect_poly(mcx, mcy, mr_l - 1.05, mr_w - 1.05, RJ_BRG),
            0.48,
            0.72,
            "foliage_dark",
            uv_scale_m=1.5,
            rj_min_right=23.0,
            hd_min_right=27.0,
        )

    # --- PHOTO-AUTHENTIC YELLOW TACTILE BLIND-PATH (`盲道`) AT STATION EXIT A1 & B1 STEP TOES ---
    # Exact alignment with `@beijing-builder` (#55):
    # - NW Exit A1 bottom step toe is at `ST(u) = -64.00m`, `ST(r) = -10.60 .. +14.20m` (`z = 0.140m`).
    # - Wrap-around SW entrance step toe is at `ST(r) = +14.20m`, `ST(u) = -64.00 .. -30.00m`.
    # - Yellow `盲道` runs parallel `0.48m` outside the step toes (`ST(u) = -64.48m` and `ST(r) = +14.68m`)
    #   with flush grey granite soldier borders (`bj_125656430.jpg` & `bj_125656556.jpg`)!
    a1_refine = bool(cfg and cfg.get("a1_refine"))
    if a1_refine:
        # =====================================================================
        # R02 Batch 3 (`03-stone`): Exit A1 Arrival Plaza Orthogonal M2 Herringbone
        # Pavers, 2.40m x 2.40m Light-Granite Divider Band Grid & Weathered Tactile Path!
        # =====================================================================
        st_fwd_v = bearing_unit_en(ST_BRG)
        st_right_v = bearing_right_en(ST_BRG)

        def _add_st_uv_forecourt_poly(
            poly_xy: Sequence[Vec2],
            z_lo: float,
            z_hi: float,
            mat: str,
            side_mat: str | None = None,
            uv_scale_m: float = 2.0,
            custom_uv_box: tuple[float, float, float, float] | None = None,
            rj_min_r: float = 19.62,
            hd_min_r: float = 14.54,
        ) -> None:
            from autosim2.citygen.mesh_builder import _polygon_signed_area, triangulate_polygon_2d

            clipped = _clip_to_se_sw_forecourt(poly_xy, rj_min_right=rj_min_r, hd_min_right=hd_min_r)
            if len(clipped) < 3:
                return
            pts = list(clipped)
            if _polygon_signed_area(pts) < 0:
                pts.reverse()
            ms = side_mat or mat
            n_p = len(pts)
            for idx_e in range(n_p):
                x0, y0 = pts[idx_e]
                x1, y1 = pts[(idx_e + 1) % n_p]
                mb.add_quad((x0, y0, z_lo), (x1, y1, z_lo), (x1, y1, z_hi), (x0, y0, z_hi), ms, uv_scale_m=uv_scale_m)

            def _pt_uv(p: Vec2) -> Vec2:
                du = (p[0] - ST_CENTER[0]) * st_fwd_v[0] + (p[1] - ST_CENTER[1]) * st_fwd_v[1]
                dr = (p[0] - ST_CENTER[0]) * st_right_v[0] + (p[1] - ST_CENTER[1]) * st_right_v[1]
                return (du / uv_scale_m, dr / uv_scale_m)

            if custom_uv_box is not None and len(pts) == 4:
                # Direct undistorted planar quad UV inside a grout-free M2 granite sub-tile (zero modulo wrap streaks!)
                u_a, u_b, v_a, v_b = custom_uv_box
                v_span = v_a + (v_b - v_a) * 0.48
                mb.add_quad(
                    (pts[0][0], pts[0][1], z_hi),
                    (pts[1][0], pts[1][1], z_hi),
                    (pts[2][0], pts[2][1], z_hi),
                    (pts[3][0], pts[3][1], z_hi),
                    mat,
                    uvs=((u_a, v_a), (u_b, v_a), (u_b, v_span), (u_a, v_span)),
                )
            elif custom_uv_box is not None:
                u_a, u_b, v_a, v_b = custom_uv_box
                p0_du = (pts[0][0] - ST_CENTER[0]) * st_fwd_v[0] + (pts[0][1] - ST_CENTER[1]) * st_fwd_v[1]
                p0_dr = (pts[0][0] - ST_CENTER[0]) * st_right_v[0] + (pts[0][1] - ST_CENTER[1]) * st_right_v[1]
                def _local_slab_uv(p: Vec2) -> Vec2:
                    llu = ((p[0] - ST_CENTER[0]) * st_fwd_v[0] + (p[1] - ST_CENTER[1]) * st_fwd_v[1]) - p0_du
                    llr = ((p[0] - ST_CENTER[0]) * st_right_v[0] + (p[1] - ST_CENTER[1]) * st_right_v[1]) - p0_dr
                    return (
                        u_a + max(0.0, min(1.0, 0.5 + llu * 0.45)) * (u_b - u_a),
                        v_a + max(0.0, min(1.0, 0.5 + llr * 0.45)) * (v_b - v_a),
                    )
                for ia, ib, ic in triangulate_polygon_2d(pts):
                    pa, pb, pc = pts[ia], pts[ib], pts[ic]
                    mb.add_triangle((pa[0], pa[1], z_hi), (pb[0], pb[1], z_hi), (pc[0], pc[1], z_hi), mat, uvs=(_local_slab_uv(pa), _local_slab_uv(pb), _local_slab_uv(pc)))
            else:
                for ia, ib, ic in triangulate_polygon_2d(pts):
                    pa, pb, pc = pts[ia], pts[ib], pts[ic]
                    mb.add_triangle((pa[0], pa[1], z_hi), (pb[0], pb[1], z_hi), (pc[0], pc[1], z_hi), mat, uvs=(_pt_uv(pa), _pt_uv(pb), _pt_uv(pc)))

        # 1) Station-axis aligned M2 orthogonal herringbone pavers across Exit A1 arrival forecourt (`hd_min_r=10.68` reaches cleanly to Hongda curb!)
        registration=cfg.get("a1_station_offset_m",0.)
        def toe(u,side):
            return _st_point(u+registration,side)
        a1_plaza_poly = [
            _st_point(-90.7 if registration else -86., -11.6),
            toe(-63.95, -11.6),
            toe(-63.95, +17.2),
            _st_point(-48.0, +17.2),
            _st_point(-48.0, +24.5),
            _st_point(-90.7 if registration else -86., +24.5),
        ]
        _add_st_uv_forecourt_poly(
            a1_plaza_poly,
            0.160,
            0.1620,
            "a1_forecourt_herringbone_m2",
            side_mat="curb_granite",
            uv_scale_m=2.0,
            rj_min_r=16.80,
            hd_min_r=10.68,
        )

        # Helper placing segmented light-granite divider bands (`0.38m` wide, `0.80m` granite slabs with 6mm dark mortar gaps!)
        def _add_segmented_granite_band(p_start: Vec2, p_end: Vec2, width_m: float, z_top_b: float, seed_base: int, rj_min_r: float = 16.85, hd_min_r: float = 10.72) -> None:
            dx, dy = p_end[0] - p_start[0], p_end[1] - p_start[1]
            tot_l = math.hypot(dx, dy)
            if tot_l < 0.15:
                return
            ux, uy = dx / tot_l, dy / tot_l
            # Dark mortar bed strip (`0.8mm` below slab top so 6mm slab gaps read as crisp dark mortar lines!)
            _add_clipped_forecourt_poly(
                mb,
                _ribbon_quad_poly(p_start, p_end, width_m),
                0.1618,
                z_top_b - 0.0008,
                "a1_step_joint_mortar",
                uv_scale_m=1.0,
                rj_min_right=rj_min_r,
                hd_min_right=hd_min_r,
            )
            slab_l = 0.80
            gap_l = 0.007
            cur_s = 0.0
            idx_s = 0
            while cur_s < tot_l - 0.04:
                nxt_s = min(tot_l, cur_s + slab_l - gap_l)
                q_a = (p_start[0] + ux * cur_s, p_start[1] + uy * cur_s)
                q_b = (p_start[0] + ux * nxt_s, p_start[1] + uy * nxt_s)
                t_seed = seed_base + idx_s * 5
                tc = t_seed % 3
                tr = (t_seed // 3) % 2
                uv_box = (tc / 3.0 + 0.045, (tc + 1) / 3.0 - 0.045, tr / 2.0 + 0.055, (tr + 1) / 2.0 - 0.055)
                _add_st_uv_forecourt_poly(
                    _ribbon_quad_poly(q_a, q_b, width_m),
                    0.1620,
                    z_top_b,
                    "a1_plaza_band_granite_m2",
                    side_mat="a1_step_joint_mortar",
                    custom_uv_box=uv_box,
                    rj_min_r=rj_min_r,
                    hd_min_r=hd_min_r,
                )
                cur_s += slab_l
                idx_s += 1

        # 2) `2.40m x 2.40m` Modular Light-Granite Plaza Divider Band Grid in front of Exit A1 (`04_steps_paving.png`!)
        paving_mode_r04 = str((cfg or {}).get("a1_paving_mode", "r03"))
        w_band_r = 0.30 if paving_mode_r04 == "p3_a1_brick_and_band" else 0.38
        w_band_u = 0.28 if paving_mode_r04 == "p3_a1_brick_and_band" else 0.36
        for idx_r, r_b in enumerate((-9.65, -7.25, -4.85, -2.45, -0.05, +2.35, +4.75, +7.15, +9.55, +11.95, +14.35)):
            _add_segmented_granite_band(
                toe(-64.88, r_b),
                _st_point(-89.9 if registration else -83.20, r_b),
                width_m=w_band_r,
                z_top_b=0.1636,
                seed_base=100 + idx_r * 13,
            )
        for idx_u, u_b in enumerate((-66.50, -68.90, -71.30, -73.70, -76.10, -78.50, -80.90)):
            if registration and u_b+registration < -89.:
                continue
            _add_segmented_granite_band(
                toe(u_b, -11.20),
                toe(u_b, +16.80),
                width_m=w_band_u,
                z_top_b=0.1637,
                seed_base=300 + idx_u * 17,
            )

        # 3) Flush Segmented Light-Granite Step-Toe & Outer Tactile Borders + Weathered Ochre Tactile Blind-Path at A1!
        _add_segmented_granite_band(toe(-64.13, -10.55), toe(-64.13, +14.85), width_m=0.26, z_top_b=0.1638, seed_base=501, rj_min_r=16.70, hd_min_r=11.00)
        _add_segmented_granite_band(toe(-64.81, -10.55), toe(-64.81, +14.85), width_m=0.26, z_top_b=0.1638, seed_base=547, rj_min_r=16.70, hd_min_r=11.00)
        if a1_cycle_paving:
            # Architectural M2 light-granite edging bands framing the A1 arrival-plaza / SW bike-sidewalk transition (u=-48.0, r=15.1..24.5)
            _add_segmented_granite_band(_st_point(-48.00, +15.10), _st_point(-48.00, +24.67), width_m=0.34, z_top_b=0.1628, seed_base=613, rj_min_r=16.85, hd_min_r=14.54)
            _add_segmented_granite_band(_st_point(-66.50, +17.20), _st_point(-48.00, +17.20), width_m=0.34, z_top_b=0.1628, seed_base=641, rj_min_r=16.85, hd_min_r=14.54)
            _add_segmented_granite_band(_st_point(-80.90, +24.50), _st_point(-48.00, +24.50), width_m=0.34, z_top_b=0.1628, seed_base=677, rj_min_r=16.85, hd_min_r=14.54)

        a1_tactile_runs: list[tuple[Vec2, Vec2]] = [
            (toe(-64.47, -10.50), toe(-64.47, +14.68)),
            (toe(-64.47, -10.50), toe(-64.47, -11.40)),
            (toe(-64.47, +14.68), _line_point(RJ_ORIGIN, RJ_BRG, 134.5, 16.95)),
        ]
        for ta, tb in a1_tactile_runs:
            _add_clipped_forecourt_poly(
                mb,
                _ribbon_quad_poly(ta, tb, 0.42),
                0.1620,
                0.1662,
                "a1_tactile_ochre_weathered",
                uv_scale_m=0.60,
                rj_min_right=16.70,
                hd_min_right=11.00,
            )
        other_tactile_runs: list[tuple[Vec2, Vec2]] = [
            (toe(-64.48, +14.68), toe(+64.48, +14.68)),
            (toe(+64.48, +14.68), toe(+64.48, -10.50)),
        ]
        for ta, tb in other_tactile_runs:
            _add_clipped_forecourt_poly(mb, _ribbon_quad_poly(ta, tb, 0.82), 0.160, 0.1632, "a1_plaza_band_granite_m2", uv_scale_m=1.2, rj_min_right=16.70, hd_min_right=11.00)
            _add_clipped_forecourt_poly(mb, _ribbon_quad_poly(ta, tb, 0.44), 0.1620, 0.1662, "a1_tactile_ochre_weathered", uv_scale_m=0.60, rj_min_right=16.70, hd_min_right=11.00)
    else:
        tactile_segments: list[tuple[Vec2, Vec2]] = [
            (toe(-64.48, -10.50), toe(-64.48, +14.68)),
            (toe(-64.48, -10.50), toe(-64.48, -11.40)),
            (toe(-64.48, +14.68), _line_point(RJ_ORIGIN, RJ_BRG, 134.5, 16.95)),
            (toe(-64.48, +14.68), toe(+64.48, +14.68)),
            (toe(+64.48, +14.68), toe(+64.48, -10.50)),
        ]
        for ta, tb in tactile_segments:
            _add_clipped_forecourt_poly(
                mb,
                _ribbon_quad_poly(ta, tb, 0.82),
                0.160,
                0.162,
                "plaza_granite_light",
                uv_scale_m=1.2,
                rj_min_right=16.70,
                hd_min_right=11.00,
            )
            _add_clipped_forecourt_poly(
                mb,
                _ribbon_quad_poly(ta, tb, 0.54),
                0.160,
                0.1655,
                "tactile_paving_yellow",
                uv_scale_m=0.60,
                rj_min_right=16.70,
                hd_min_right=11.00,
            )

    # Low sculpted granite planter beds ONLY along the far SW/rear edge of the forecourt (`ST(r) >= +46m`),
    # keeping the entire station promenade, View A, View A-near, View C & `shift` foreground clean and open!
    for st_u, st_r, pl, pw in (
        (-58.0, 48.0, 18.0, 4.2),
        (-30.0, 50.0, 20.0, 4.2),
        (0.0, 50.0, 20.0, 4.2),
        (30.0, 50.0, 20.0, 4.2),
    ):
        # The R28 commercial wing occupies the two central beds. Leave
        # space at each end for a service door and the canopy corner.
        if cfg.get("a1_street_r28"):
            if st_u in (-30.,0.):
                continue
            if st_u==30.:
                st_u,pl=36.,11.0
            if st_u==-58.:
                pl=15.
        pcx, pcy = _st_point(st_u, st_r)
        _add_clipped_forecourt_poly(
            mb,
            _oriented_rect_poly(pcx, pcy, pl, pw, ST_BRG),
            0.135,
            0.46,
            "curb_granite",
            uv_scale_m=1.8,
            rj_min_right=24.0,
            hd_min_right=24.0,
        )
        _add_clipped_forecourt_poly(
            mb,
            _oriented_rect_poly(pcx, pcy, pl - 0.65, pw - 0.65, ST_BRG),
            0.46,
            0.54,
            "median_grass",
            uv_scale_m=2.0,
            rj_min_right=24.4,
            hd_min_right=24.4,
        )
        _add_clipped_forecourt_poly(
            mb,
            _oriented_rect_poly(pcx, pcy, pl - 1.4, pw - 1.4, ST_BRG),
            0.54,
            0.82,
            "foliage_dark",
            uv_scale_m=1.6,
            rj_min_right=24.8,
            hd_min_right=24.8,
        )

    if cfg.get("a1_street_r06"):
        from .a1_r06_surfaces import add_road_details
        add_road_details(mb)
        if cfg.get("a1_street_r11"):
            from .a1_r11_pavement import add_wear
            add_wear(mb)
    obj_path = ir_dir / "meshes" / "beijing_roads.obj"
    mb.export_obj(obj_path)
    return CustomMeshSpec(
        id="beijing_roads",
        obj_path="meshes/beijing_roads.obj",
        category="road",
        source="osm/way/187903275",
        materials=mb.materials_used,
    )


def _add_beijing_guardrail_run(
    mb: MeshBuilder,
    origin: Vec2,
    bearing: float,
    s_start: float,
    s_end: float,
    offset_right: float,
    height: float = 0.94,
    paint: str = "guardrail_white",
) -> None:
    """Add authentic Beijing round-arch-top white guardrail (`圆拱顶白色护栏`, `yizhuang_A_*` & `bj_92237742.jpg`):
    - Heavy dark cast-iron trapezoidal base feet sitting directly on asphalt (`z = 0.015..0.11m`)
    - Square white steel main posts every `3.0m` with amber/yellow reflective marker strip
    - Upper & lower continuous horizontal white steel rails
    - 9 hairpin vertical picket loops per 3m bay topped with rounded semi-circular arch crowns (`∩∩∩`).
    """
    if s_end - s_start < 1.2:
        return
    pa = _line_point(origin, bearing, s_start, offset_right)
    pb = _line_point(origin, bearing, s_end, offset_right)

    z_rail_lo = 0.19
    z_rail_hi = height - 0.165

    # Continuous lower & upper white horizontal tie rails
    mb.add_ribbon_strip([pa, pb], 0.052, z_rail_lo, z_rail_lo + 0.046, material=paint, side_material=paint)
    mb.add_ribbon_strip([pa, pb], 0.052, z_rail_hi, z_rail_hi + 0.046, material=paint, side_material=paint)

    fwd = bearing_unit_en(bearing)
    right = bearing_right_en(bearing)

    def pt_s(s_val: float, r_off: float, z_val: float) -> Vec3:
        return (
            origin[0] + fwd[0] * s_val + right[0] * (offset_right + r_off),
            origin[1] + fwd[1] * s_val + right[1] * (offset_right + r_off),
            z_val,
        )

    bay_len = 3.0
    n_bays = max(1, int(round((s_end - s_start) / bay_len)))
    actual_bay = (s_end - s_start) / n_bays

    for b_idx in range(n_bays + 1):
        s_post = s_start + b_idx * actual_bay
        pe, pn = _line_point(origin, bearing, s_post, offset_right)
        # Distance from main camera corridor center (20, -15) for clean distant-horizon LOD (>165m away)
        dist_cam = math.hypot(pe - 20.0, pn - (-15.0))
        near_lod = dist_cam <= 175.0

        # 1. Heavy trapezoidal dark cast-iron base foot (`铸铁底座`, grounded at z=0.014m)
        r_bot = [
            pt_s(s_post - 0.18, +0.19, 0.014),
            pt_s(s_post + 0.18, +0.19, 0.014),
            pt_s(s_post + 0.18, -0.19, 0.014),
            pt_s(s_post - 0.18, -0.19, 0.014),
        ]
        r_top = [
            pt_s(s_post - 0.09, +0.10, 0.115),
            pt_s(s_post + 0.09, +0.10, 0.115),
            pt_s(s_post + 0.09, -0.10, 0.115),
            pt_s(s_post - 0.09, -0.10, 0.115),
        ]
        mb.add_loft([r_bot, r_top], "metal_dark", closed_v=True, cap_start=False, cap_end=True, uv_scale_m=0.5)

        # 2. Main square white steel post + rounded top cap + yellow reflector strip (`yizhuang_A_*`)
        mb.add_box(pe, pn, 0.11, 0.096, 0.096, height - 0.145, paint, bearing_deg=bearing)
        mb.add_box(pe, pn, height - 0.035, 0.112, 0.112, 0.030, paint, bearing_deg=bearing)
        mb.add_box(pe, pn, height - 0.30, 0.104, 0.104, 0.12, "road_marking_yellow", bearing_deg=bearing)

        if b_idx == n_bays:
            continue

        # 3. Continuous single-loft hairpin rounded-arch-top vertical pickets (`∩∩∩`) inside this bay
        n_loops = 8 if near_lod else 4
        usable = actual_bay - 0.20
        pitch = usable / n_loops
        half_loop = pitch * 0.34
        z_leg_top = height - 0.095
        z_crown = height
        hr = 0.017
        ht = 0.014

        for k in range(n_loops):
            sc = s_post + 0.10 + (k + 0.5) * pitch
            s_l = sc - half_loop
            s_r = sc + half_loop
            # Single continuous 6-station hairpin path (left foot -> left shoulder -> crown -> right shoulder -> right foot)
            if near_lod:
                path_sz = [
                    (s_l, z_rail_lo),
                    (s_l, z_leg_top),
                    (sc - half_loop * 0.55, z_crown - 0.022),
                    (sc + half_loop * 0.55, z_crown - 0.022),
                    (s_r, z_leg_top),
                    (s_r, z_rail_lo),
                ]
            else:
                path_sz = [
                    (s_l, z_rail_lo),
                    (s_l, z_leg_top),
                    (sc, z_crown),
                    (s_r, z_leg_top),
                    (s_r, z_rail_lo),
                ]

            hairpin_rings: list[list[Vec3]] = []
            for idx_p, (sv, zv) in enumerate(path_sz):
                if idx_p == 0:
                    ds, dz = path_sz[1][0] - sv, path_sz[1][1] - zv
                elif idx_p == len(path_sz) - 1:
                    ds, dz = sv - path_sz[idx_p - 1][0], zv - path_sz[idx_p - 1][1]
                else:
                    ds = path_sz[idx_p + 1][0] - path_sz[idx_p - 1][0]
                    dz = path_sz[idx_p + 1][1] - path_sz[idx_p - 1][1]
                tl = max(1e-5, math.hypot(ds, dz))
                ns, nz = -dz / tl, ds / tl
                hairpin_rings.append(
                    [
                        pt_s(sv - ns * ht, +hr, zv - nz * ht),
                        pt_s(sv + ns * ht, +hr, zv + nz * ht),
                        pt_s(sv + ns * ht, -hr, zv + nz * ht),
                        pt_s(sv - ns * ht, -hr, zv - nz * ht),
                    ]
                )
            mb.add_loft(hairpin_rings, paint, closed_v=True, uv_scale_m=0.5)


def _add_overhead_sign_gantry(
    mb: MeshBuilder,
    origin: Vec2,
    road_bearing: float,
    s_pos: float,
) -> None:
    """Add an authentic Beijing GB-5768 blue overhead directional sign gantry spanning the EB carriageway."""
    col_l_off = 1.55
    col_r_off = 14.70
    beam_z = 6.25
    beam_len = col_r_off - col_l_off + 0.6

    for off in (col_l_off, col_r_off):
        ce, cn = _line_point(origin, road_bearing, s_pos, off)
        mb.add_box(ce, cn, 0.12, 0.52, 0.52, 0.42, "concrete_medium", bearing_deg=road_bearing)
        mb.add_cylinder(ce, cn, 0.52, 0.21, 0.19, beam_z + 0.80, "metal_silver_clad", segments=12)

    me, mn = _line_point(origin, road_bearing, s_pos, (col_l_off + col_r_off) * 0.5)
    mb.add_box(me, mn, beam_z, 0.20, beam_len, 0.20, "metal_silver_clad", bearing_deg=road_bearing)
    mb.add_box(me, mn, beam_z + 0.85, 0.20, beam_len, 0.20, "metal_silver_clad", bearing_deg=road_bearing)
    for off in (3.0, 5.5, 8.0, 10.5, 13.0):
        se, sn = _line_point(origin, road_bearing, s_pos, off)
        mb.add_box(se, sn, beam_z + 0.18, 0.11, 0.11, 0.70, "metal_silver_clad", bearing_deg=road_bearing)

    face_bearing = (road_bearing + 180.0) % 360.0
    r_e, r_n = _line_point(origin, road_bearing, s_pos - 0.22, 10.1)
    mb.add_textured_panel(
        r_e,
        r_n,
        beam_z + 0.45,
        width=5.3,
        height=2.20,
        facing_bearing_deg=face_bearing,
        front_material="bj_sign_gantry_right",
        back_material="metal_silver_clad",
        thickness=0.10,
    )
    l_e, l_n = _line_point(origin, road_bearing, s_pos - 0.22, 4.5)
    mb.add_textured_panel(
        l_e,
        l_n,
        beam_z + 0.45,
        width=3.9,
        height=1.90,
        facing_bearing_deg=face_bearing,
        front_material="bj_sign_gantry_left",
        back_material="metal_silver_clad",
        thickness=0.10,
    )


def _add_cantilever_lane_sign(
    mb: MeshBuilder,
    origin: Vec2,
    road_bearing: float,
    s_pos: float,
) -> None:
    """Add an authentic Beijing F-shaped cantilever blue directional lane-arrow sign (`yizhuang_A_736555320350263.jpg`)
    mounted on the central median (`offset_right = +0.85m`) extending over EB lanes (`+1.6..+7.6m`),
    clearly visible ahead of the viaduct in View A while 100% clear of the red station & View A-near!
    """
    col_off = 0.85
    arm_reach = 6.60
    beam_z = 6.05
    ce, cn = _line_point(origin, road_bearing, s_pos, col_off)
    mb.add_box(ce, cn, 0.18, 0.48, 0.48, 0.36, "concrete_medium", bearing_deg=road_bearing)
    mb.add_cylinder(ce, cn, 0.50, 0.20, 0.17, beam_z + 0.90, "metal_silver_clad", segments=12)

    me, mn = _line_point(origin, road_bearing, s_pos, col_off + arm_reach * 0.5)
    mb.add_box(me, mn, beam_z, 0.18, arm_reach, 0.18, "metal_silver_clad", bearing_deg=road_bearing)
    mb.add_box(me, mn, beam_z + 0.78, 0.18, arm_reach, 0.18, "metal_silver_clad", bearing_deg=road_bearing)
    for off in (2.2, 3.8, 5.4, 7.0):
        se, sn = _line_point(origin, road_bearing, s_pos, off)
        mb.add_box(se, sn, beam_z + 0.16, 0.10, 0.10, 0.64, "metal_silver_clad", bearing_deg=road_bearing)

    face_bearing = (road_bearing + 180.0) % 360.0
    p_e, p_n = _line_point(origin, road_bearing, s_pos - 0.20, 4.65)
    mb.add_textured_panel(
        p_e,
        p_n,
        beam_z + 0.40,
        width=4.80,
        height=2.05,
        facing_bearing_deg=face_bearing,
        front_material="bj_sign_gantry_right",
        back_material="metal_silver_clad",
        thickness=0.10,
    )


def _add_street_name_sign(
    mb: MeshBuilder,
    e: float,
    n: float,
    facing_bearing: float,
    z_base: float = 0.14,
) -> None:
    """Add a grounded Beijing roadside blue-and-white street-name sign (`荣京东街`)."""
    pole_h = 3.05
    mb.add_cylinder(e, n, z_base - 0.04, 0.15, 0.11, 0.28, "metal_dark", segments=10)
    mb.add_cylinder(e, n, z_base + 0.20, 0.072, 0.056, pole_h - 0.20, "metal_silver_clad", segments=10)
    fwd = bearing_unit_en(facing_bearing)
    se = e + fwd[0] * 0.095
    sn = n + fwd[1] * 0.095
    mb.add_textured_panel(
        se,
        sn,
        z_base + 2.74,
        width=1.82,
        height=0.66,
        facing_bearing_deg=facing_bearing,
        front_material="bj_sign_street_rongjing",
        back_material="metal_silver_clad",
        thickness=0.06,
    )


def _add_street_lamp(
    mb: MeshBuilder,
    e: float,
    n: float,
    arm_bearing: float,
    double_arm: bool = True,
    z_base: float = 0.20,
    pole_height: float = 9.8,
) -> None:
    """Add an authentic Beijing Yizhuang gooseneck curved-arm streetlamp (`鹅颈弯臂路灯`, `yizhuang_A_*` & `bj_92237740.jpg`)."""
    # Grounded octagonal dark base collar (`z_base - 0.04` ensures zero floating gap!)
    mb.add_cylinder(e, n, z_base - 0.04, 0.21, 0.17, 0.46, "metal_dark", segments=8)
    shaft_h = pole_height - 1.45
    mb.add_cylinder(e, n, z_base + 0.38, 0.135, 0.078, shaft_h, "metal_silver_clad", segments=10)

    fwd = bearing_unit_en(arm_bearing)
    right = bearing_right_en(arm_bearing)
    sides = (-1.0, 1.0) if double_arm else (1.0,)
    z_bend0 = z_base + 0.38 + shaft_h - 0.12

    for s in sides:
        # Smooth 5-station curved gooseneck arm sweeping upward and outward to 2.45m reach
        curve_stations = [
            (0.00, 0.00, 0.070),
            (0.32, 0.52, 0.060),
            (0.88, 0.96, 0.052),
            (1.62, 1.26, 0.046),
            (2.38, 1.44, 0.040),
        ]
        rings: list[list[Vec3]] = []
        for idx, (reach, dz, rad) in enumerate(curve_stations):
            if idx == 0:
                dr, dzz = curve_stations[1][0] - reach, curve_stations[1][1] - dz
            else:
                dr, dzz = reach - curve_stations[idx - 1][0], dz - curve_stations[idx - 1][1]
            tl = max(1e-5, math.hypot(dr, dzz))
            # Normal to tangent in (s*fwd, z) vertical plane
            nr, nz = -dzz / tl, dr / tl
            cx = e + fwd[0] * (s * reach)
            cy = n + fwd[1] * (s * reach)
            cz = z_bend0 + dz
            ring: list[Vec3] = []
            for k in range(6):
                ang = 2.0 * math.pi * k / 6.0
                ca, sa = math.cos(ang), math.sin(ang)
                # Circle around tangent: ca along right, sa along (s*fwd*nr, nz)
                px = cx + right[0] * (rad * ca) + fwd[0] * (s * rad * sa * nr)
                py = cy + right[1] * (rad * ca) + fwd[1] * (s * rad * sa * nr)
                pz = cz + rad * sa * nz
                ring.append((px, py, pz))
            rings.append(ring)
        mb.add_loft(rings, "metal_silver_clad", closed_v=True, cap_end=True, uv_scale_m=1.0)

        # Sleek oval/cobrahead Beijing LED luminaire (`bj_92237740.jpg` upper-right)
        le = e + fwd[0] * (s * 2.58)
        ln = n + fwd[1] * (s * 2.58)
        lz = z_bend0 + 1.44
        arm_brg_s = arm_bearing if s > 0 else (arm_bearing + 180.0) % 360.0
        mb.add_box(le, ln, lz - 0.04, 0.84, 0.34, 0.11, "metal_silver_clad", bearing_deg=arm_brg_s, bottom=True)
        mb.add_box(le, ln, lz - 0.055, 0.62, 0.24, 0.025, "concrete_light", bearing_deg=arm_brg_s, bottom=True)


def _add_7seg_digit(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    cz: float,
    facing_bearing: float,
    digit: int,
    w: float = 0.14,
    h: float = 0.26,
) -> None:
    """Render a glowing green 7-segment LED digit (`0..9`) on a traffic signal countdown box (`yizhuang_B_*`)."""
    # Segments: a(top), b(top-right), c(bot-right), d(bot), e(bot-left), f(top-left), g(mid)
    seg_map: dict[int, str] = {
        0: "abcdef",
        1: "bc",
        2: "abged",
        3: "abgcd",
        4: "fgbc",
        5: "afgcd",
        6: "afedcg",
        7: "abc",
        8: "abcdefg",
        9: "abfgcd",
    }
    active = seg_map.get(digit % 10, "abcdef")
    fwd = bearing_unit_en(facing_bearing)
    # Viewer looking at front face (`-fwd`) sees `-left` = `+right` on their LEFT?
    # Check: facing South (180°): fwd=(0,-1), right=(-1,0)=West. Viewer looks North: viewer's LEFT is West (`+right`), viewer's RIGHT is East (`-right`)!
    right = bearing_right_en(facing_bearing)
    v_right = (-right[0], -right[1])  # left-to-right across face as read by viewer!

    th = 0.026
    hw = w * 0.5
    hh = h * 0.5

    def place_seg(rx_viewer: float, dz: float, sw: float, sh: float) -> None:
        pe = cx + fwd[0] * 0.015 + v_right[0] * rx_viewer
        pn = cy + fwd[1] * 0.015 + v_right[1] * rx_viewer
        mb.add_box(pe, pn, cz + dz - sh * 0.5, 0.022, sw, sh, "traffic_light_green", bearing_deg=facing_bearing)

    if "a" in active:
        place_seg(0.0, +hh, w, th)
    if "g" in active:
        place_seg(0.0, 0.0, w, th)
    if "d" in active:
        place_seg(0.0, -hh, w, th)
    if "f" in active:
        place_seg(-hw + th * 0.5, +hh * 0.5, th, hh)
    if "e" in active:
        place_seg(-hw + th * 0.5, -hh * 0.5, th, hh)
    if "b" in active:
        place_seg(+hw - th * 0.5, +hh * 0.5, th, hh)
    if "c" in active:
        place_seg(+hw - th * 0.5, -hh * 0.5, th, hh)


def _add_traffic_signal_pole(
    mb: MeshBuilder,
    e: float,
    n: float,
    arm_bearing: float,
    light_facing_bearing: float,
    green_on: bool = True,
    countdown_num: int = 29,
    dynamic: bool = False,
) -> None:
    """Add a photo-authentic Beijing cantilever traffic signal gantry (`yizhuang_B_320326829434033.jpg`):
    - Octagonal silver-grey mast + 9.0m cantilever arm + upper tie-strut
    - Three 3-aspect vertical hooded signal heads over the driving lanes
    - Digital green LED countdown box (`29` / `30`) mounted between 1st and 2nd signal heads
    - Cantilever-mounted blue street-name plate near the mast end (`bj_92237742.jpg`).
    """
    h = 6.45
    mb.add_box(e, n, 0.10, 0.48, 0.48, 0.40, "concrete_dark", bearing_deg=arm_bearing)
    mb.add_cylinder(e, n, 0.46, 0.19, 0.135, h - 0.25, "metal_silver_clad", segments=8)

    fwd = bearing_unit_en(arm_bearing)
    arm_len = 9.0
    z_arm = 0.14 + h - 0.30
    ae = e + fwd[0] * (arm_len * 0.5)
    an = n + fwd[1] * (arm_len * 0.5)
    mb.add_box(ae, an, z_arm, arm_len, 0.16, 0.18, "metal_silver_clad", bearing_deg=arm_bearing)
    # Upper parallel truss tie-rod over inner 3.8m of cantilever
    ae2 = e + fwd[0] * 1.9
    an2 = n + fwd[1] * 1.9
    mb.add_box(ae2, an2, z_arm + 0.36, 3.8, 0.07, 0.07, "metal_silver_clad", bearing_deg=arm_bearing)

    l_fwd = bearing_unit_en(light_facing_bearing)
    l_right = bearing_right_en(light_facing_bearing)

    # Traffic enforcement camera & strobe flash units on cantilever mast arm (`电子警察球机`, `yizhuang_B_*` — no duplicate street-name text!)
    cam_e = e + fwd[0] * 1.85 + l_fwd[0] * 0.14
    cam_n = n + fwd[1] * 1.85 + l_fwd[1] * 0.14
    mb.add_cylinder(cam_e, cam_n, z_arm - 0.26, 0.045, 0.045, 0.28, "metal_silver_clad", segments=8)
    mb.add_cylinder(cam_e, cam_n, z_arm - 0.40, 0.11, 0.12, 0.15, "guardrail_white", segments=10)
    mb.add_cylinder(cam_e, cam_n, z_arm - 0.47, 0.08, 0.095, 0.08, "window_dark_glass", segments=10)
    fl_e = e + fwd[0] * 7.05 + l_fwd[0] * 0.12
    fl_n = n + fwd[1] * 7.05 + l_fwd[1] * 0.12
    mb.add_box(fl_e, fl_n, z_arm + 0.16, 0.18, 0.26, 0.22, "guardrail_white", bearing_deg=light_facing_bearing, front_material="concrete_light")

    # Three 3-aspect vertical hooded signal heads across the driving lanes (`yizhuang_B_*`)
    for dist in (3.2, 5.8, 8.3):
        he = e + fwd[0] * dist
        hn = n + fwd[1] * dist
        z_bot = z_arm - 0.62
        mb.add_box(he, hn, z_arm - 0.10, 0.24, 0.24, 0.30, "metal_dark", bearing_deg=light_facing_bearing)
        be = he - l_fwd[0] * 0.05
        bn = hn - l_fwd[1] * 0.05
        mb.add_box(be, bn, z_bot - 0.04, 0.05, 0.46, 1.28, "guardrail_white", bearing_deg=light_facing_bearing)
        mb.add_box(he, hn, z_bot, 0.32, 0.38, 1.20, "metal_dark", bearing_deg=light_facing_bearing)

        aspects = [
            (z_bot + 0.90, "traffic_light_red" if not green_on else "traffic_light_red_off"),
            (z_bot + 0.55, "traffic_light_amber_off"),
            (z_bot + 0.20, "traffic_light_green" if green_on else "traffic_light_amber_off"),
        ]
        for z_lens, lmat in aspects:
            fe = he + l_fwd[0] * 0.17
            fn = hn + l_fwd[1] * 0.17
            mb.add_box(fe, fn, z_lens - 0.02, 0.04, 0.26, 0.26, "concrete_dark", bearing_deg=light_facing_bearing)
            le = he + l_fwd[0] * 0.195
            ln = hn + l_fwd[1] * 0.195
            if not dynamic:
                mb.add_box(le, ln, z_lens, 0.03, 0.21, 0.21, lmat, bearing_deg=light_facing_bearing)
            ve = he + l_fwd[0] * 0.28
            vn = hn + l_fwd[1] * 0.28
            mb.add_box(ve, vn, z_lens + 0.21, 0.26, 0.26, 0.032, "metal_dark", bearing_deg=light_facing_bearing)
            for sside in (-1.0, 1.0):
                se = ve + l_right[0] * (sside * 0.12)
                sn = vn + l_right[1] * (sside * 0.12)
                mb.add_box(se, sn, z_lens + 0.04, 0.22, 0.028, 0.18, "metal_dark", bearing_deg=light_facing_bearing)

    # Square Digital LED Countdown Box (`29` / `30`, `yizhuang_B_320326829434033.jpg`) at dist=4.50m!
    cde = e + fwd[0] * 4.50
    cdn = n + fwd[1] * 4.50
    z_cd = z_arm - 0.22
    mb.add_box(cde, cdn, z_cd, 0.24, 0.58, 0.52, "metal_dark", bearing_deg=light_facing_bearing)
    fce = cde + l_fwd[0] * 0.125
    fcn = cdn + l_fwd[1] * 0.125
    mb.add_box(fce, fcn, z_cd + 0.04, 0.02, 0.50, 0.44, "window_dark_glass", bearing_deg=light_facing_bearing)
    # Top sun-hood over countdown display
    mb.add_box(cde + l_fwd[0] * 0.22, cdn + l_fwd[1] * 0.22, z_cd + 0.50, 0.24, 0.58, 0.035, "metal_dark", bearing_deg=light_facing_bearing)

    if dynamic:
        return
    d_tens = (countdown_num // 10) % 10
    d_ones = countdown_num % 10
    v_right = (-l_right[0], -l_right[1])
    _add_7seg_digit(
        mb,
        fce + v_right[0] * (-0.115),
        fcn + v_right[1] * (-0.115),
        z_cd + 0.26,
        light_facing_bearing,
        d_tens,
    )
    _add_7seg_digit(
        mb,
        fce + v_right[0] * (+0.115),
        fcn + v_right[1] * (+0.115),
        z_cd + 0.26,
        light_facing_bearing,
        d_ones,
    )


def _add_pedestrian_crosswalk_signal(
    mb: MeshBuilder,
    e: float,
    n: float,
    facing_bearing: float,
    z_base: float = 0.14,
) -> None:
    """Add a Beijing 2-aspect pedestrian crosswalk signal post (`人行横道灯`, `bj_95589802.jpg` & `bj_92237741.jpg`)."""
    mb.add_cylinder(e, n, z_base - 0.03, 0.12, 0.10, 0.25, "metal_dark", segments=8)
    mb.add_cylinder(e, n, z_base + 0.20, 0.065, 0.058, 2.95, "metal_dark", segments=8)
    fwd = bearing_unit_en(facing_bearing)
    he = e + fwd[0] * 0.14
    hn = n + fwd[1] * 0.14
    z_box = z_base + 2.30
    mb.add_box(he, hn, z_box, 0.22, 0.30, 0.68, "metal_dark", bearing_deg=facing_bearing)
    # Red standing-man top (off), glowing green walking-man bottom (on)
    mb.add_box(he + fwd[0] * 0.115, hn + fwd[1] * 0.115, z_box + 0.38, 0.02, 0.20, 0.22, "traffic_light_red_off", bearing_deg=facing_bearing)
    mb.add_box(he + fwd[0] * 0.115, hn + fwd[1] * 0.115, z_box + 0.08, 0.02, 0.20, 0.22, "traffic_light_green", bearing_deg=facing_bearing)


def _add_flexible_warning_bollard(mb: MeshBuilder, e: float, n: float, z_base: float = 0.018) -> None:
    """Add an orange-red/white striped flexible traffic lane warning post (`防撞弹力柱`, `yizhuang_B_*`)."""
    mb.add_cylinder(e, n, z_base, 0.12, 0.10, 0.04, "metal_dark", segments=8)
    for k, mat in enumerate(("brick_red_panel", "guardrail_white", "brick_red_panel", "guardrail_white", "brick_red_panel")):
        mb.add_cylinder(e, n, z_base + 0.04 + k * 0.14, 0.052, 0.050, 0.14, mat, segments=8)


def _add_pedestrian_overpass_bridge(
    mb: MeshBuilder,
    origin: Vec2,
    road_bearing: float,
    s_pos: float,
) -> None:
    """Add the separate Beijing steel pedestrian overpass footbridge (`人行天桥`, `bj_92237741.jpg` & `yizhuang_A_*`),
    kept completely distinct from Rongjingdongjie Station entrances per `beijing.md` §2.
    """
    span_brg = (road_bearing + 90.0) % 360.0  # crosses perpendicular from NW (-right) to SE (+right)
    z_bot = 5.45
    z_deck = 6.15
    deck_w = 3.6
    half_span = 18.2

    p_nw = _line_point(origin, road_bearing, s_pos, -half_span)
    p_se = _line_point(origin, road_bearing, s_pos, +half_span)

    # Dark-grey painted steel box-girder deck spanning cleanly over full 28m carriageway
    mb.add_ribbon_strip([p_nw, p_se], deck_w, z_bot, z_deck, material="office_facade_dark", side_material="office_facade_dark", uv_scale_m=3.5)
    mb.add_ribbon_strip([p_nw, p_se], deck_w + 0.24, z_deck - 0.12, z_deck + 0.06, material="metal_silver_clad", uv_scale_m=3.0)

    # Translucent glass & silver-rail pedestrian parapets on both sides of deck (`bj_92237741.jpg` left)
    for side_d in (-1.0, 1.0):
        off_d = side_d * (deck_w * 0.5 - 0.08)
        mb.add_ribbon_strip([p_nw, p_se], 0.08, z_deck + 0.06, z_deck + 1.12, material="canopy_glass_sky", offset_right_m=off_d)
        mb.add_ribbon_strip([p_nw, p_se], 0.11, z_deck + 1.12, z_deck + 1.22, material="metal_silver_clad", offset_right_m=off_d)

    # Twin cylindrical piers on the sidewalk verge (`offset_right = +-15.4m`, strictly outside 14.0m roadway!)
    for side in (-1.0, 1.0):
        pe, pn = _line_point(origin, road_bearing, s_pos, side * 15.4)
        mb.add_box(pe, pn, 0.10, 1.3, 1.3, 0.40, "concrete_dark", bearing_deg=road_bearing)
        mb.add_cylinder(pe, pn, 0.48, 0.36, 0.34, z_bot - 0.46, "office_facade_dark", segments=12)

        # Vertical dark-glazed accessibility elevator tower at each bridgehead (`yizhuang_A_*` right of bridge)
        ee, en = _line_point(origin, road_bearing, s_pos + 2.4, side * 18.8)
        mb.add_box(ee, en, 0.10, 2.5, 2.5, 8.3, "window_dark_glass", bearing_deg=road_bearing)
        mb.add_box(ee, en, 7.6, 2.65, 2.65, 0.95, "office_facade_dark", bearing_deg=road_bearing, top_material="metal_silver_clad")

        # Stepped access staircase descending SW parallel to the sidewalk (`offset_right = +-18.6m`)
        st_start_e, st_start_n = _line_point(origin, road_bearing, s_pos - 14.5, side * 18.6)
        mb.add_staircase(
            st_start_e,
            st_start_n,
            0.16,
            12.8,
            2.1,
            z_deck - 0.16,
            bearing_deg=road_bearing,
            steps=24,
            step_material="concrete_medium",
            rail_material="metal_silver_clad",
            rail_height=1.10,
        )
    _ = span_brg


def _add_tree_pit(mb: MeshBuilder, cx: float, cy: float, z_surface: float, bearing_deg: float) -> None:
    """Add a grounded Beijing granite sidewalk tree pit (`树池`, `z_surface - 0.04m .. z_surface + 0.035m`)
    with dark recessed soil bed and 4 bevel-framed granite curb borders so trees are 100% grounded in `shift`!
    """
    # Recessed dark soil & cast-iron grate bed
    mb.add_box(cx, cy, z_surface - 0.04, 1.32, 1.32, 0.052, "tree_bark", bearing_deg=bearing_deg)
    # 4 granite perimeter frame stones (`1.56m x 1.56m` outer)
    fwd = bearing_unit_en(bearing_deg)
    right = bearing_right_en(bearing_deg)
    for u_off, r_off, bl, bw in (
        (+0.71, 0.0, 0.14, 1.56),
        (-0.71, 0.0, 0.14, 1.56),
        (0.0, +0.71, 1.28, 0.14),
        (0.0, -0.71, 1.28, 0.14),
    ):
        be = cx + fwd[0] * u_off + right[0] * r_off
        bn = cy + fwd[1] * u_off + right[1] * r_off
        mb.add_box(be, bn, z_surface - 0.04, bl, bw, 0.075, "curb_granite", bearing_deg=bearing_deg)


def _add_tapered_limb(
    mb: MeshBuilder,
    p0: Vec3,
    p1: Vec3,
    r0: float,
    r1: float,
    material: str = "tree_bark",
    sides: int = 6,
) -> None:
    """Loft a 3D angled bark branch cylinder from `p0` (radius `r0`) to `p1` (radius `r1`)."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    if L < 1e-4:
        return
    ux, uy, uz = dx / L, dy / L, dz / L
    # Orthonormal basis (ax, bx) perpendicular to limb axis u
    if abs(uz) < 0.92:
        ax, ay, az = -uy, ux, 0.0
    else:
        ax, ay, az = 1.0, 0.0, 0.0
    al = math.sqrt(ax * ax + ay * ay + az * az)
    ax, ay, az = ax / al, ay / al, az / al
    bx = uy * az - uz * ay
    by = uz * ax - ux * az
    bz = ux * ay - uy * ax

    def make_ring(pt: Vec3, rad: float) -> list[Vec3]:
        ring: list[Vec3] = []
        for k in range(sides):
            ang = 2.0 * math.pi * k / sides
            ca, sa = math.cos(ang), math.sin(ang)
            ring.append(
                (
                    pt[0] + rad * (ca * ax + sa * bx),
                    pt[1] + rad * (ca * ay + sa * by),
                    pt[2] + rad * (ca * az + sa * bz),
                )
            )
        return ring

    pmid = ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5, (p0[2] + p1[2]) * 0.52)
    rmid = (r0 + r1) * 0.52
    mb.add_loft([make_ring(p0, r0), make_ring(pmid, rmid), make_ring(p1, r1)], material, closed_v=True, cap_end=True, uv_scale_m=0.8)


def _add_leaf_sprig_card(
    mb: MeshBuilder,
    cx: float,
    cy: float,
    cz: float,
    yaw_rad: float,
    tilt_rad: float,
    card_w: float,
    card_l: float,
    fold_rad: float,
    material: str,
) -> None:
    """Add a gently V-folded / arched 2-quad alpha-masked broadleaf branchlet sprig (`[0..1]x[0..1]` UVs!)
    so `bj_leaf_masked_green` / `bj_leaf_masked_dark` (`BLEND_MASKED`, two-sided) never looks flat edge-on
    and casts authentic dappled leaf shadows in both `--look gray` and `--look final`.
    """
    # Forward direction of sprig (`yaw_rad` in XY, `tilt_rad` upward/downward)
    ct, st = math.cos(tilt_rad), math.sin(tilt_rad)
    cyw, syw = math.cos(yaw_rad), math.sin(yaw_rad)
    fx, fy, fz = cyw * ct, syw * ct, st
    # Horizontal side vector perpendicular to yaw
    sx, sy, sz = -syw, cyw, 0.0
    # Upward normal to sprig plane: n = s x f (wait: in right-handed, f x (-s) = +Z when tilt=0)
    nx = fy * sz - fz * sy
    ny = fz * sx - fx * sz
    nz = fx * sy - fy * sx

    hw = card_w * 0.5
    hl = card_l * 0.5
    drop = hw * math.sin(fold_rad)
    hw_proj = hw * math.cos(fold_rad)

    def pt_local(u_f: float, v_s: float, w_n: float) -> Vec3:
        return (
            cx + fx * u_f + sx * v_s + nx * w_n,
            cy + fy * u_f + sy * v_s + ny * w_n,
            cz + fz * u_f + sz * v_s + nz * w_n,
        )

    # Spine along center (`u = 0.5`) from base (`-hl`, `v=0`) to tip (`+hl`, `v=1`), wings folded slightly down
    m_bot = pt_local(-hl, 0.0, +drop * 0.35)
    m_top = pt_local(+hl, 0.0, +drop * 0.15)
    l_bot = pt_local(-hl, -hw_proj, -drop * 0.65)
    l_top = pt_local(+hl, -hw_proj, -drop * 0.85)
    r_bot = pt_local(-hl, +hw_proj, -drop * 0.65)
    r_top = pt_local(+hl, +hw_proj, -drop * 0.85)

    mb.add_quad(
        l_bot,
        m_bot,
        m_top,
        l_top,
        material,
        uvs=((0.0, 0.0), (0.5, 0.0), (0.5, 1.0), (0.0, 1.0)),
    )
    mb.add_quad(
        m_bot,
        r_bot,
        r_top,
        m_top,
        material,
        uvs=((0.5, 0.0), (1.0, 0.0), (1.0, 1.0), (0.5, 1.0)),
    )


def _add_branching_beijing_tree(
    mb: MeshBuilder,
    tree_id: str,
    cx: float,
    cy: float,
    z0: float,
    height: float = 8.4,
    canopy_radius: float = 2.6,
    style: str = "scholar",
    with_pit: bool = True,
    pit_bearing: float = 58.3,
) -> None:
    """Build a full, rounded, volumetric multi-branch & alpha-masked Beijing summer broadleaf street tree
    (`国槐` scholar tree or `白蜡/毛白杨` upright ash/poplar, `bj_92237742.jpg`, `bj_95589802.jpg`):
    - Grounded granite tree pit (`树池`) + flared root collar (`z0 - 0.02 .. z0 + 0.36m`)
    - Gently leaning tapered bark trunk (`tree_bark`)
    - 2 levels of forked bark limbs radiating into lower, mid, and upper-dome tiers
    - 3D volumetric star-rosettes of steeply crossed (`28°-76°` pitch + vertical-crossed) alpha-masked
      broadleaf cards (`bj_leaf_masked_green` / `bj_leaf_masked_dark`) forming a lush rounded summer dome!
    """
    seed = _stable_seed(tree_id)
    rng = random.Random(seed)

    if with_pit:
        _add_tree_pit(mb, cx, cy, z0, pit_bearing)

    is_upright = style == "poplar"
    crotch_z = z0 + height * (0.31 if is_upright else 0.34)
    trunk_r = max(0.115, min(0.24, height * 0.022))

    # 1. Grounded root flare collar embedded into soil bed (`z0 - 0.02m`)
    mb.add_cylinder(cx, cy, z0 - 0.02, trunk_r * 1.65, trunk_r * 1.08, 0.38, "tree_bark", segments=8)

    # 2. Gently leaning tapered main trunk up to primary crotch
    lean_ang = rng.uniform(0.0, 2.0 * math.pi)
    lean_mag = rng.uniform(0.06, 0.16)
    crotch_pt: Vec3 = (
        cx + math.cos(lean_ang) * lean_mag,
        cy + math.sin(lean_ang) * lean_mag,
        crotch_z,
    )
    _add_tapered_limb(mb, (cx, cy, z0 + 0.30), crotch_pt, trunk_r * 1.06, trunk_r * 0.74, "tree_bark", sides=8)

    # 3D ovoid crown envelope parameters (`crown_cz` center, `rx` horizontal radius, `rz` vertical half-height)
    crown_bot = z0 + height * (0.36 if is_upright else 0.40)
    crown_top = z0 + height * 0.98
    crown_cz = (crown_bot + crown_top) * 0.50
    crown_rz = (crown_top - crown_bot) * 0.50
    crown_rx = canopy_radius * (0.86 if is_upright else 1.02)

    leaf_nodes: list[tuple[Vec3, float, float]] = []  # (pos, outward_yaw, scale)

    # 3A. Lower-skirt & mid-equator primary boughs (`6` limbs) + forked Level-2 sub-branches
    n_boughs = 6
    for b in range(n_boughs):
        az1 = (2.0 * math.pi * b / n_boughs) + rng.uniform(-0.22, 0.22)
        # Alternate lower-spreading limbs and mid-ascending limbs for natural 3D volume
        is_low_bough = (b % 2 == 0)
        p_start1: Vec3 = (
            crotch_pt[0] * 0.88 + cx * 0.12,
            crotch_pt[1] * 0.88 + cy * 0.12,
            crotch_z - rng.uniform(0.0, 0.22),
        )
        r_mid1 = crown_rx * rng.uniform(0.42, 0.56)
        z_mid1 = crown_cz + crown_rz * (rng.uniform(-0.46, -0.22) if is_low_bough else rng.uniform(-0.18, +0.10))
        p_end1: Vec3 = (
            crotch_pt[0] + math.cos(az1) * r_mid1,
            crotch_pt[1] + math.sin(az1) * r_mid1,
            z_mid1,
        )
        r_b1_0 = trunk_r * rng.uniform(0.45, 0.56)
        r_b1_1 = trunk_r * rng.uniform(0.24, 0.32)
        _add_tapered_limb(mb, p_start1, p_end1, r_b1_0, r_b1_1, "tree_bark", sides=6)

        # Interior mid-crown volumetric foliage node (prevents hollow see-through gap!)
        leaf_nodes.append((p_end1, az1, rng.uniform(0.96, 1.15)))

        # Fork into 2 Level-2 sub-branches: one reaching outer equator/skirt, one rising into upper shoulder dome!
        for sb_idx, (r_frac, z_frac) in enumerate(
            (
                (rng.uniform(0.80, 0.96), rng.uniform(-0.42, -0.08) if is_low_bough else rng.uniform(-0.08, +0.26)),
                (rng.uniform(0.56, 0.76), rng.uniform(+0.18, +0.58)),
            )
        ):
            az2 = az1 + (sb_idx - 0.5) * rng.uniform(0.45, 0.70) + rng.uniform(-0.12, 0.12)
            # Ellipsoidal radial taper so crown silhouette is genuinely rounded!
            ellip_r = crown_rx * r_frac * math.sqrt(max(0.22, 1.0 - (z_frac * 0.75) ** 2))
            p_end2: Vec3 = (
                crotch_pt[0] + math.cos(az2) * ellip_r,
                crotch_pt[1] + math.sin(az2) * ellip_r,
                crown_cz + crown_rz * z_frac,
            )
            _add_tapered_limb(mb, p_end1, p_end2, r_b1_1 * 0.90, trunk_r * 0.11, "tree_bark", sides=5)
            leaf_nodes.append((p_end2, az2, rng.uniform(0.94, 1.18)))

    # 3B. Upper-dome ascending leader limbs (`3` limbs) rounding off the top of the summer canopy!
    for u_idx in range(3):
        az_u = (2.0 * math.pi * u_idx / 3.0) + rng.uniform(0.1, 0.8)
        r_u = crown_rx * rng.uniform(0.22, 0.42)
        z_u = crown_cz + crown_rz * rng.uniform(0.58, 0.86)
        p_top: Vec3 = (
            crotch_pt[0] + math.cos(az_u) * r_u,
            crotch_pt[1] + math.sin(az_u) * r_u,
            z_u,
        )
        _add_tapered_limb(mb, crotch_pt, p_top, trunk_r * 0.40, trunk_r * 0.12, "tree_bark", sides=5)
        leaf_nodes.append((p_top, az_u, rng.uniform(0.95, 1.12)))
        # Mid-leader core node
        leaf_nodes.append(
            (
                (
                    (crotch_pt[0] + p_top[0]) * 0.5,
                    (crotch_pt[1] + p_top[1]) * 0.5,
                    crown_cz + crown_rz * rng.uniform(0.12, 0.36),
                ),
                az_u + 1.1,
                1.06,
            )
        )

    # 4. At every node, build a 3D crossed volumetric star-cluster of 5 steeply pitched broadleaf cards!
    #    Steep tilts (`+-32° to +-74°`) guarantee zero flat bonsai pancakes from street-level eye height!
    base_card = max(1.08, min(1.72, canopy_radius * 0.56))
    tilt_choices = (
        (0.58, 1.15),    # steep upward-outward dome card (~33°..66°)
        (-1.12, -0.52),  # steep downward-draping skirt card (~-64°..-30°)
        (0.85, 1.32),    # near-vertical crossed card (~49°..76°)
        (-0.88, -0.38),  # oblique crossed outer spray (~-50°..-22°)
        (0.32, 0.78),    # arched shoulder spray (~18°..45°)
    )
    for n_idx, (npos, out_yaw, sc) in enumerate(leaf_nodes):
        height_frac = (npos[2] - crown_bot) / max(1.0, (crown_top - crown_bot))
        for c_idx in range(5):
            use_dark = (height_frac < 0.42 and c_idx % 2 == 0) or ((n_idx + c_idx) % 4 == 0)
            lmat = "bj_leaf_masked_dark" if use_dark else "bj_leaf_masked_green"
            yaw = out_yaw + (2.0 * math.pi * c_idx / 5.0) + rng.uniform(-0.30, 0.30)
            t_lo, t_hi = tilt_choices[c_idx]
            tilt = rng.uniform(t_lo, t_hi)
            cw = base_card * sc * rng.uniform(0.88, 1.16)
            cl = cw * rng.uniform(0.96, 1.20)
            fold = rng.uniform(0.24, 0.44)
            ox = rng.uniform(-0.22, 0.22)
            oy = rng.uniform(-0.22, 0.22)
            oz = rng.uniform(-0.24, 0.24)
            _add_leaf_sprig_card(
                mb,
                npos[0] + ox,
                npos[1] + oy,
                npos[2] + oz,
                yaw_rad=yaw,
                tilt_rad=tilt,
                card_w=cw,
                card_l=cl,
                fold_rad=fold,
                material=lmat,
            )


def build_street_furniture_and_trees(
    cfg: dict[str, Any],
    ir_dir: Path,
) -> tuple[CustomMeshSpec, CustomMeshSpec, CustomMeshSpec]:
    """Build Beijing round-arch-top white guardrails, signals/lamps/overpass, and alpha-masked branching trees."""
    _ = cfg
    rh_center = _line_point(RJ_ORIGIN, RJ_BRG, INT_RONGHUA_S)
    hd_center = _line_point(RJ_ORIGIN, RJ_BRG, INT_HONGDA_S)

    # =========================================================================
    # 1. ROUND-ARCH-TOP WHITE BEIJING GUARDRAILS (`圆拱顶白色护栏`, `beijing_guardrails.obj`)
    # =========================================================================
    gmb = MeshBuilder("beijing_guardrails")

    # Rongjing East St motor/non-motor separator guardrails (`offset_right = +-10.42m`, H=0.94m)
    r10 = bool(cfg.get("a1_street_r10"))
    if r10:
        from .a1_r10_hongda import street_edge, PITS
    setback = 18.9 if r10 else 16.5
    rj_guardrail_runs = [
        (-225.0, INT_RONGHUA_S - 21.5),
        (INT_RONGHUA_S + 21.5, INT_HONGDA_S - setback),
        (INT_HONGDA_S + setback, 260.0),
    ]
    road_paint = "r05_road_fence" if cfg.get("a1_street_r05") else "guardrail_white"
    for sa, sb in rj_guardrail_runs:
        for side in (-1.0, 1.0):
            if cfg.get("a1_street_r07") and sa < 99. < sb:
                from .a1_r07_barriers import barrier
                _add_beijing_guardrail_run(gmb, RJ_ORIGIN, RJ_BRG, sa, 16., offset_right=side*10.42, paint=road_paint)
                # The support islands occupy s=95.26..102.74. Preserve clearances.
                barrier(gmb,16.1,94.98,side*10.42)
                barrier(gmb,103.02,sb,side*10.42)
            else:
                _add_beijing_guardrail_run(gmb, RJ_ORIGIN, RJ_BRG, sa, sb, offset_right=side * 10.42, height=0.94, paint=road_paint)

    # Rongjing East St central median approach barriers (`H = 1.10m` in the 8.5m median-nose tapers!)
    for ma, mb_s in (
        (INT_RONGHUA_S - 29.5, INT_RONGHUA_S - 21.5),
        (INT_RONGHUA_S + 21.5, INT_RONGHUA_S + 29.5),
        (INT_HONGDA_S - 24.5, INT_HONGDA_S - 16.5),
        (INT_HONGDA_S + 16.5, INT_HONGDA_S + 24.5),
    ):
        if r10 and ma>0:
            continue
        _add_beijing_guardrail_run(gmb, RJ_ORIGIN, RJ_BRG, ma, mb_s, offset_right=0.0, height=1.10, paint=road_paint)

    # Hongda Middle Rd central median arch-top white barrier (`bj_92237742.jpg` foreground!) + bike-lane guardrails
    for sa, sb in ((-180.0, -20.5), (20.5, 215.0)):
        if r10:
            # S10 and S11 show an open section, with a short rail at the junction only.
            if sa<0:
                _add_beijing_guardrail_run(gmb,hd_center,HD_BRG,-34.,sb,offset_right=0.,height=1.02,paint=road_paint)
            continue
        _add_beijing_guardrail_run(gmb, hd_center, HD_BRG, sa, sb, offset_right=0.0, height=1.12, paint=road_paint)
        for side in (-1.0, 1.0):
            _add_beijing_guardrail_run(gmb, hd_center, HD_BRG, sa, sb, offset_right=side * 7.20, height=0.92, paint=road_paint)

    # Ronghua Middle Rd motor/non-motor arch-top white guardrails
    for sa, sb in ((-175.0, -20.5), (20.5, 175.0)):
        for side in (-1.0, 1.0):
            _add_beijing_guardrail_run(gmb, rh_center, RH_BRG, sa, sb, offset_right=side * 11.40, height=0.94)

    guardrails_obj = ir_dir / "meshes" / "beijing_guardrails.obj"
    gmb.export_obj(guardrails_obj)
    guardrails_spec = CustomMeshSpec(
        id="beijing_guardrails",
        obj_path="meshes/beijing_guardrails.obj",
        category="prop",
        source="generated",
        materials=gmb.materials_used,
    )

    # =========================================================================
    # 2. OVERHEAD GANTRY, CANTILEVER COUNTDOWN SIGNALS, GOOSENECK LAMPS & PEDESTRIAN OVERPASS
    # =========================================================================
    fmb = MeshBuilder("beijing_street_furniture")

    # Overhead blue directional gantry on Rongjing East St at s=-64.0m (hero in View B)
    _add_overhead_sign_gantry(fmb, RJ_ORIGIN, RJ_BRG, s_pos=-64.0)
    # F-shaped cantilever blue directional lane-arrow sign at s=+86.0m (hero in View A left-of-station, per `yizhuang_A_*`!)
    _add_cantilever_lane_sign(fmb, RJ_ORIGIN, RJ_BRG, s_pos=+86.0)

    # R04_001 P04a/P04b show a separate pedestrian crossing SW of the rail deck.
    if cfg.get("a1_street_r05"):
        from .a1_r05_bridge import add_a1_r05_bridge
        add_a1_r05_bridge(fmb,r07=bool(cfg.get("a1_street_r07")))
        if cfg.get("a1_street_r07"):
            from .a1_r07_approach import add_approach
            add_approach(fmb)
    else:
        _add_pedestrian_overpass_bridge(fmb, RJ_ORIGIN, RJ_BRG, s_pos=+214.0)

    # Roadside blue/white street-name signs (`荣京东街`)
    s1_e, s1_n = _line_point(RJ_ORIGIN, RJ_BRG, INT_RONGHUA_S + 25.0, 14.85)
    _add_street_name_sign(fmb, s1_e, s1_n, facing_bearing=(RJ_BRG + 180.0) % 360.0, z_base=0.16)
    # Roadside sign on SE sidewalk near View C left curb (`rj_s = 123.5, rj_roff = 20.6` -> `(80.6, 23.4)` facing 302°)
    _add_street_name_sign(fmb, 80.6, 23.4, facing_bearing=302.0, z_base=0.16)

    # Gooseneck curved-arm double streetlamps along Rongjing central median (clear of viaduct span 136..158m)
    lamp_arm_brg = (RJ_BRG + 90.0) % 360.0
    for s in (-202.0, -166.0, -96.0, -68.0, -36.0, -4.0, 28.0, 60.0, 92.0, 124.0, 198.0, 234.0):
        le, ln = _line_point(RJ_ORIGIN, RJ_BRG, s, 0.0)
        _add_street_lamp(fmb, le, ln, arm_bearing=lamp_arm_brg, double_arm=True, z_base=0.20, pole_height=9.8)

    # Single-arm gooseneck pedestrian lamps along station forecourt promenade
    # Carefully positioned so ZERO pole slices across the station NW portal in `A-near` or sits on `shift`'s right edge!
    for st_u, st_r in ((-22.0, 26.2), (+8.0, 26.2), (+38.0, 26.2)):
        pe, pn = _st_point(st_u, st_r)
        _add_street_lamp(fmb, pe, pn, arm_bearing=57.8, double_arm=False, z_base=0.16, pole_height=7.6)

    # Single-arm gooseneck streetlamps along Hongda Middle Rd sidewalks (`bj_92237740.jpg` & `bj_92237742.jpg`)
    for hd_s in (-88.0, -52.0, 34.0, 74.0, 114.0, 154.0):
        for side in (-1.0, 1.0):
            if cfg.get("a1_street_r11") and hd_s==-88. and side<0:
                continue
            if side > 0 and 55.0 <= hd_s <= 175.0:
                continue  # Keep station NE wall edge clean
            le, ln = street_edge(hd_s,side,.9) if r10 else _line_point(hd_center, HD_BRG, hd_s, side * 10.9)
            _add_street_lamp(
                fmb,
                le,
                ln,
                arm_bearing=(HD_BRG - 90.0 * side) % 360.0,
                double_arm=False,
                z_base=0.16,
                pole_height=9.4,
            )

    # Cantilever Traffic Signal Poles with 3-aspect hooded heads + `29` / `30` green LED countdown display!
    # At Ronghua intersection (`s = -107.0m`, `countdown=29` hero in View B!) and Hongda intersection (`countdown=30`)
    for int_s, half_w, cd_eb, cd_wb in ((INT_RONGHUA_S, 21.0, 29, 30), (INT_HONGDA_S, 16.2, 30, 28)):
        dynamic = bool(cfg.get("a1_street_r18")) and int_s == INT_HONGDA_S
        te, tn = _line_point(RJ_ORIGIN, RJ_BRG, int_s + half_w, 14.95)
        _add_traffic_signal_pole(
            fmb,
            te,
            tn,
            arm_bearing=(RJ_BRG - 90.0) % 360.0,
            light_facing_bearing=(RJ_BRG + 180.0) % 360.0,
            green_on=True,
            countdown_num=cd_eb,
            dynamic=dynamic,
        )
        te2, tn2 = _line_point(RJ_ORIGIN, RJ_BRG, int_s - half_w, -14.95)
        _add_traffic_signal_pole(
            fmb,
            te2,
            tn2,
            arm_bearing=(RJ_BRG + 90.0) % 360.0,
            light_facing_bearing=RJ_BRG,
            green_on=True,
            countdown_num=cd_wb,
            dynamic=dynamic,
        )

    # Pedestrian crosswalk signal posts + orange/white striped flexible bike-lane nose bollards at both intersections
    for int_s, cw_d in ((INT_RONGHUA_S, 20.4), (INT_HONGDA_S, 15.6)):
        if r10 and int_s==INT_HONGDA_S:
            continue
        for ds in (-cw_d, +cw_d):
            for side in (-1.0, 1.0):
                pe, pn = _line_point(RJ_ORIGIN, RJ_BRG, int_s + ds, side * 14.75)
                face_b = (RJ_BRG - 90.0 * side) % 360.0
                _add_pedestrian_crosswalk_signal(fmb, pe, pn, facing_bearing=face_b, z_base=0.16)
            # 3 orange/white striped flexible warning bollards leading into bike-lane guardrail nose (`yizhuang_B_*`)
            s_dir = 1.0 if ds > 0 else -1.0
            for b_i in range(3):
                be, bn = _line_point(RJ_ORIGIN, RJ_BRG, int_s + ds + s_dir * (0.4 - b_i * 1.15), 10.42)
                _add_flexible_warning_bollard(fmb, be, bn, z_base=0.018)
                be2, bn2 = _line_point(RJ_ORIGIN, RJ_BRG, int_s + ds + s_dir * (0.4 - b_i * 1.15), -10.42)
                _add_flexible_warning_bollard(fmb, be2, bn2, z_base=0.018)

    if r10:
        from .a1_r10_intersection import add_intersection
        add_intersection(fmb, dynamic=bool(cfg.get("a1_street_r18")), refuge=bool(cfg.get("a1_street_r19")))
    furn_obj = ir_dir / "meshes" / "beijing_street_furniture.obj"
    fmb.export_obj(furn_obj)
    furn_spec = CustomMeshSpec(
        id="beijing_street_furniture",
        obj_path="meshes/beijing_street_furniture.obj",
        category="prop",
        source="generated",
        materials=fmb.materials_used,
    )

    # =========================================================================
    # 3. GROUNDED TREE PITS + MULTI-BRANCH ALPHA-MASKED BROADLEAF STREET TREES (`beijing_trees.obj`)
    #    Blanket `-18..194m` SE sidewalk tree ban REMOVED (`beijing.md` §3 BJ-02 #2)!
    #    Rhythmic ~14m curb spacing everywhere, shifting/culling ONLY the 2 entrance/portal-sightline
    #    trees (`s ~ +10..+24m` for View A portal window, `s ~ +86..+102m` for station drop-off / View A-near).
    # =========================================================================
    tmb = MeshBuilder("beijing_trees")
    street_tree = _add_branching_beijing_tree
    if cfg.get("a1_street_r06"):
        from .a1_r06_greenery import add_street_tree as street_tree, add_greenery
        if cfg.get("a1_street_r09"):
            from .a1_r09_trees import add_street_tree as street_tree
        if cfg.get("a1_winter"):
            from .a1_r10_winter import add_street_tree as street_tree

    # 3A. NW (Left) Sidewalk Trees along Rongjing East St (`~14m` rhythmic spacing, varied 7.2..11.0m crowns)
    nw_tree_s = [
        -224.0, -208.0, -192.0, -176.0, -160.0,
        -102.0, -88.0, -74.0, -60.0, -46.0, -32.0, -18.0, -4.0,
        10.0, 24.0, 38.0, 52.0, 66.0, 80.0, 94.0, 108.0, 122.0, 134.0,
        190.0, 204.0, 224.0, 240.0,
    ]
    for s in nw_tree_s:
        tid = f"bj:rongjing:tree_nw:s{int(round(s))}"
        rng = random.Random(_stable_seed(tid))
        te, tn = _line_point(RJ_ORIGIN, RJ_BRG, s, -16.25)
        style = "poplar" if rng.random() < 0.30 else "scholar"
        h = rng.uniform(8.8, 11.2) if style == "poplar" else rng.uniform(7.2, 9.8)
        rad = rng.uniform(2.0, 2.5) if style == "poplar" else rng.uniform(2.5, 3.3)
        street_tree(tmb, tid, te, tn, 0.160, height=h, canopy_radius=rad, style=style, with_pit=True, pit_bearing=RJ_BRG)

    # 3B. SE (Right / Station-Side) Sidewalk Trees along Rongjing East St (`~14m` rhythmic spacing!)
    #     Only individual sightline/entrance-clearance slots (`+10..+24`, `+86..+102`, viaduct `+140..+184`) are omitted!
    se_tree_s = [
        -224.0, -208.0, -192.0, -176.0, -160.0,
        -102.0, -88.0, -74.0, -60.0, -46.0, -32.0, -18.0, -4.0,
        # [Single portal-sightline opening at +10..+22m for View A -> viaduct-into-station portal]
        34.0, 48.0, 62.0, 74.0,
        # [Station forecourt drop-off & View A-near portal/Exit-A1 entrance clearance at +86..+102m]
        110.0, 124.0,
        # [Viaduct crossing +147m & Hongda intersection +154..+184m]
        190.0, 204.0, 224.0, 240.0,
    ]
    if cfg.get("a1_street_r05"):
        # The curbside compound is uninterrupted here. Re-use the pair at its mall end.
        se_tree_s = [s for s in se_tree_s if s not in (110.,124.)]
        for s, r in ((105.,24.1), (101.9,27.4), (96.8,34.7), (90.2,32.5), (87.6,32.8),
                     (99.6,45.8), (101.7,49.65), (103.8,46.6), (99.8,55.2)):
            te, tn = _line_point(RJ_ORIGIN, RJ_BRG, s, r)
            street_tree(tmb, f"bj:a1:r05:mall:{s}", te, tn, .16,
                height=5.4 + s % 2.65, canopy_radius=1.94 + r % .62,
                style="scholar", with_pit=True, pit_bearing=RJ_BRG)
    for s in se_tree_s:
        tid = f"bj:rongjing:tree_se:s{int(round(s))}"
        rng = random.Random(_stable_seed(tid))
        te, tn = _line_point(RJ_ORIGIN, RJ_BRG, s, +16.25)
        style = "scholar" if rng.random() < 0.78 else "poplar"
        # Moderate mature scholar-tree scale along station block so viaduct & behind-tree podiums remain visible!
        if 30.0 <= s <= 130.0:
            h = rng.uniform(6.6, 8.2)
            rad = rng.uniform(2.2, 2.75)
            style = "scholar"
        else:
            h = rng.uniform(7.4, 10.4)
            rad = rng.uniform(2.3, 3.1)
        street_tree(tmb, tid, te, tn, 0.160, height=h, canopy_radius=rad, style=style, with_pit=True, pit_bearing=RJ_BRG)

    # 3C. Hongda Middle Rd Street Trees (including the 2 mature trees flanking `宏达中路` signal & viaduct in `bj_92237742.jpg`!)
    for s in (-168.0, -140.0, -112.0, -84.0, -56.0, -28.0, 28.0, 42.0, 198.0, 216.0, 234.0) + (PITS if r10 else ()):
        tid = f"bj:hongda:tree_sw:s{int(round(s))}"
        rng = random.Random(_stable_seed(tid))
        te, tn = street_edge(s,1.,1.42) if r10 else _line_point(hd_center, HD_BRG, s, +12.15)
        street_tree(
            tmb,
            tid,
            te,
            tn,
            0.160,
            height=rng.uniform(7.6, 9.6),
            canopy_radius=rng.uniform(2.4, 3.0),
            style="scholar",
            with_pit=True,
            pit_bearing=HD_BRG,
        )
    for s in (-168.0, -140.0, -112.0, -84.0, -56.0, -28.0, 28.0, 56.0, 84.0, 112.0, 140.0, 168.0, 196.0):
        if cfg.get("a1_street_r11") and s in (-84.,-56.):
            continue
        tid = f"bj:hongda:tree_ne:s{int(round(s))}"
        rng = random.Random(_stable_seed(tid))
        te, tn = street_edge(s,-1.,1.39) if r10 else _line_point(hd_center, HD_BRG, s, -12.15)
        street_tree(
            tmb,
            tid,
            te,
            tn,
            0.160,
            height=rng.uniform(7.8, 10.6),
            canopy_radius=rng.uniform(2.3, 3.1),
            style="scholar" if rng.random() < 0.7 else "poplar",
            with_pit=True,
            pit_bearing=HD_BRG,
        )

    # 3D. Ronghua Middle Rd Street Trees (framing View B intersection approaches)
    for s in (-132.0, -104.0, -76.0, -48.0, -26.0, 26.0, 48.0, 76.0, 104.0, 132.0):
        for side, tag in ((-1.0, "ne"), (1.0, "sw")):
            tid = f"bj:ronghua:tree_{tag}:s{int(round(s))}"
            rng = random.Random(_stable_seed(tid))
            te, tn = _line_point(rh_center, RH_BRG, s, side * 17.6)
            street_tree(
                tmb,
                tid,
                te,
                tn,
                0.160,
                height=rng.uniform(7.8, 10.8),
                canopy_radius=rng.uniform(2.3, 3.0),
                style="scholar" if rng.random() < 0.65 else "poplar",
                with_pit=True,
                pit_bearing=RH_BRG,
            )

    # 3E. Station Forecourt SW Perimeter & Mall-Edge Shade Trees (`bj_92237740.jpg` far right & `bj_130855485.jpg`)
    #     Strictly outside `Camera C` / `shift` / `C-near` -> `Exit A1` central sightline cone!
    forecourt_trees = [
        ("bj:forecourt:tree:sw_01", _st_point(-16.0, 33.5)),
        ("bj:forecourt:tree:sw_02", _st_point(+8.0, 33.5)),
        ("bj:forecourt:tree:sw_03", _st_point(+32.0, 33.5)),
        ("bj:forecourt:tree:sw_04", _st_point(+54.0, 33.5)),
        ("bj:forecourt:tree:back_01", _st_point(-44.0, 56.0)),
        ("bj:forecourt:tree:back_02", _st_point(-16.0, 58.0)),
        ("bj:forecourt:tree:back_03", _st_point(+14.0, 58.0)),
        ("bj:forecourt:tree:back_04", _st_point(+44.0, 56.0)),
    ]
    for tid, (te, tn) in forecourt_trees:
        if cfg.get("a1_street_r28") and tid in {
            "bj:forecourt:tree:back_01","bj:forecourt:tree:back_02","bj:forecourt:tree:back_03"}:
            continue
        if (tid == "bj:forecourt:tree:sw_01" and cfg.get("a1_finish")
                and cfg.get("a1_tree_preview") in ("near", "mid")):
            _add_tree_pit(tmb, te, tn, 0.160, ST_BRG)
            continue
        rng = random.Random(_stable_seed(tid))
        street_tree(
            tmb,
            tid,
            te,
            tn,
            0.160,
            height=rng.uniform(8.2, 10.2),
            canopy_radius=rng.uniform(2.7, 3.3),
            style="scholar",
            with_pit=True,
            pit_bearing=ST_BRG,
        )

    if cfg.get("a1_street_r06"):
        add_greenery(tmb,street_tree) if cfg.get("a1_winter") else add_greenery(tmb)
    trees_obj = ir_dir / "meshes" / "beijing_trees.obj"
    if cfg.get("a1_street_r11"):
        from .a1_r11_showroom import add_tree_belt
        add_tree_belt(tmb,street_tree)
    if cfg.get("a1_street_r13") and cfg.get("a1_winter"):
        from .a1_r13_understory import add_winter_strip
        add_winter_strip(tmb)
    if cfg.get("a1_street_r15"):
        from .a1_r15_district import add_edges
        add_edges(tmb,street_tree)
    if cfg.get("a1_street_r09"):
        from .a1_r09_environment import share_smooth_vertices
        share_smooth_vertices(tmb)
    tmb.export_obj(trees_obj)
    trees_spec = CustomMeshSpec(
        id="beijing_trees",
        obj_path="meshes/beijing_trees.obj",
        category="vegetation",
        source="generated",
        materials=tmb.materials_used,
    )
    return guardrails_spec, furn_spec, trees_spec
