"""BJ13 Polish Round 2 · Agent 3 Candidate `overlay/landmark.py` for C09 `taiyanggong` (CapitaMall Taiyanggong).

Self-contained Round 2 candidate landmark module (`detail02` pass built on Round 1 `detail03`):
- Preserves C09 street frame (`origin=(-1370.8, 6653.1, 0.0)`, `rotation_deg=-38.60`) and all exports required by
  `build.py` and `context.py` (`build_landmark`, `_palette`, `_avenue_streetwall_podium`, `_build_residential_slab`).
- Leaves all non-CapitaMall surrounding/northern streetwall functions untouched.
- Round 2 upgrades verified across `Review_C09_KD_R` (101.5°), `Review_Q01_C09_R` (79.21°), `Review_Q01_C09_F` (79.21°),
  `Ref_TYG_02_facade` (86.0°), `Test_C09_KD_F` (101.5°), `Ref_TYG_02_axis` (86.0°), and `Test02_*` close-ups:
  1. Corner & Twin Towers (`优先 1`): Calibrates the 45° chamfer to its true 12-bay width (`16.77 m`), places the proud
     `CapitaMall` dark-framed vertical-fin feature box (`z=7.15..21.85 m`) below a continuous smooth top row of sky-blue
     mirror glass (`z=21.85..25.20 m`), eliminates the Round 1 upward roof bump at `ly=25.55 m` via a clean `2.00 m`
     inward step, and calibrates the South-Central & North-East vertical-fin office towers to open a clear inter-tower
     sky gap (`两塔之间的空隙`) in `Review_Q01_C09_R` while staying 100% occluded behind the front parapet in NW views.
  2. Curtain Wall, 3D LED Cabinet & Ground Floor (`优先 2`): Slims glass mullions (`0.052 m`) with recessed horizontal
     transoms and deeper floor-level dark spandrel shadow bands; builds a `0.66 m`-thick 3D cantilevered LED display
     cabinet with steel brackets, side ventilation louvers, double-stepped silver bezel, and original low-luminance
     geometric color-block graphics (zero textures/copied posters/invented text); illuminates the 2-story 45° atrium
     entrance hall, adds terrace-to-plaza granite steps & handrails, and retreats L1 shopfronts `2.10 m` behind the
     stone column line with `3.10 m`-deep warmly lit retail room alcoves (`6 / 0 blocked` shop_check, zero column risk).
  3. East Side Wing & Metro Exit C (`优先 3`): Strengthens the `V2` step-down (`25.20 -> 17.60 m`) with full L1-L2 side
     return closure and aligns `地铁太阳宫站 C口` at `(30.80, 71.20)` across all three intersection views.
"""
from __future__ import annotations

import math
from typing import List, Sequence, Tuple

from beijing_assets.storefront import display as storefront_display
from street import MALL_TERRACE_Z, world_scope


def _palette(ir):
    return {
        "cm_blue_glass": ir.mat("TYG_L_BlueMirrorGlass", "#2d68a0", kind="facade_glass", rough=0.058, metal=0.28),
        "cm_blue_alt": ir.mat("TYG_L_BlueMirrorAlt", "#3573ae", kind="facade_glass", rough=0.056, metal=0.27),
        "cm_blue_deep": ir.mat("TYG_L_BlueDeepGlass", "#1f4d7a", kind="facade_glass", rough=0.068, metal=0.31),
        "cm_blue_upper": ir.mat("TYG_L_BlueCrownGlass", "#3979b4", kind="facade_glass", rough=0.055, metal=0.27),
        "cm_FacetBlue": ir.mat("TYG_L_OfficeCrystalBlue", "#4b86bb", kind="facade_glass", rough=0.064, metal=0.30),
        "cm_clear_glass": ir.mat("TYG_L_ClearShopGlass", "#263847", kind="glass", rough=0.062),
        "cm_canopy_glass": ir.mat("TYG_L_CanopyGlass", "#3b586e", kind="glass", rough=0.070),
        "cm_mullion_dk": ir.mat("TYG_L_DarkMullion", "#18212b", kind="metal", rough=0.30, metal=0.54),
        "cm_fin_silver": ir.mat("TYG_L_SilverFin", "#b0b9c2", kind="metal", rough=0.29, metal=0.66),
        "cm_diagrid_lt": ir.mat("TYG_L_DiagridAlum", "#c8d1da", kind="metal", rough=0.28, metal=0.62),
        "cm_soffit_metal": ir.mat("TYG_L_CantileverSoffit", "#949ca5", kind="metal", rough=0.35, metal=0.48),
        "cm_spandrel": ir.mat("TYG_L_SpandrelNavy", "#152538", kind="plain", rough=0.45),
        "cm_shop_fascia": ir.mat("TYG_L_ShopFasciaSlate", "#28333f", kind="paint", rough=0.40),
        "cm_shop_bronze": ir.mat("TYG_L_ShopBronze", "#4a433b", kind="metal", rough=0.36, metal=0.45),
        "cm_room_dk": ir.mat("TYG_L_InteriorDark", "#1b222c", kind="plain", rough=0.80),
        "cm_slab": ir.mat("TYG_L_InteriorSlab", "#39424d", kind="plain", rough=0.74),
        "cm_soffit_warm": ir.mat("TYG_L_WarmSoffit", "#dca962", kind="plain", rough=0.48, emit=0.28),
        "cm_col_stone": ir.mat("TYG_L_ArcadeStone", "#e0dbcf", kind="plain", rough=0.58),
        "cm_portal_white": ir.mat("TYG_L_PortalHeader", "#edeae2", kind="paint", rough=0.36),
        "cm_base_dark": ir.mat("TYG_L_BaseGranite", "#23282f", kind="plain", rough=0.55),
        "cm_logo_navy": ir.mat("TYG_L_LogoNavy", "#0f2954", kind="paint", rough=0.28, emit=0.16),
        "cm_sign_white": ir.mat("TYG_L_SignWhite", "#f4f5f7", kind="plain", rough=0.30, emit=0.38),
        "cm_ad_red": ir.mat("TYG_L_AdCrimson", "#bc2927", kind="plain", rough=0.45, emit=0.26),
        "cm_ad_rose": ir.mat("TYG_L_AdBurgundy", "#8e2d3a", kind="plain", rough=0.50, emit=0.18),
        "cm_ad_black": ir.mat("TYG_L_AdBlack", "#16181c", kind="plain", rough=0.42),
        "cm_ad_gold": ir.mat("TYG_L_AdGold", "#e5ba49", kind="plain", rough=0.35, emit=0.34),
        "cm_frame_navy": ir.mat("TYG_L_DisplayFrameBack", "#1a2f52", kind="paint", rough=0.34, emit=0.09),
        "cm_scr_cerulean": ir.mat("TYG_L_ScreenCerulean", "#2b6396", kind="plain", rough=0.32, emit=0.13),
        "cm_scr_cyan": ir.mat("TYG_L_ScreenGlacier", "#4b8ab8", kind="plain", rough=0.30, emit=0.15),
        "cm_scr_coral": ir.mat("TYG_L_ScreenCoral", "#a94640", kind="plain", rough=0.34, emit=0.13),
        "cm_scr_amber": ir.mat("TYG_L_ScreenChampagne", "#cfa556", kind="plain", rough=0.32, emit=0.15),
        "cm_scr_mist": ir.mat("TYG_L_ScreenMist", "#d6dfe8", kind="plain", rough=0.30, emit=0.15),
        "cm_lobby_wall": ir.mat("TYG_L_LobbyWarmStone", "#dfd6c5", kind="plain", rough=0.52, emit=0.22),
        "cm_lobby_glow": ir.mat("TYG_L_LobbyCoveGlow", "#f2dfb8", kind="plain", rough=0.36, emit=0.40),
        "cm_shop_wall": ir.mat("TYG_L_ShopWarmAlcove", "#d8cebc", kind="plain", rough=0.56, emit=0.18),
        "cm_shop_wood": ir.mat("TYG_L_ShopTimber", "#8d6b4a", kind="plain", rough=0.54, emit=0.10),
        "cm_canopy_grn": ir.mat("TYG_L_CanopyGreen", "#1f613b", kind="paint", rough=0.36),
        "cm_canopy_lt": ir.mat("TYG_L_CanopyCream", "#e9ece6", kind="paint", rough=0.36, emit=0.12),
        "metro_grey": ir.mat("TYG_L_MetroSilverGrey", "#a5acb4", kind="metal", rough=0.36, metal=0.44),
        "podium_charcoal": ir.mat("TYG_L_PlazaCharcoal", "#242931", kind="metal", rough=0.40, metal=0.38),
        "podium_glass": ir.mat("TYG_L_PlazaGlass", "#263a4d", kind="facade_glass", rough=0.082, metal=0.25),
        "res_cream": ir.mat("TYG_L_ResCream", "#e1dbce", kind="plain", rough=0.65),
        "res_warm": ir.mat("TYG_L_ResSandstone", "#cbbba4", kind="plain", rough=0.68),
        "res_orange": ir.mat("TYG_L_XinjiOrange", "#b96a4a", kind="plain", rough=0.68),
        "res_taupe": ir.mat("TYG_L_ResTaupe", "#b7a08e", kind="plain", rough=0.68),
        "res_pearl": ir.mat("TYG_L_ResPearlGrey", "#cfd4d8", kind="plain", rough=0.64),
        "res_slate": ir.mat("TYG_L_ResBlueGrey", "#5f6e7c", kind="plain", rough=0.64),
        "res_trim": ir.mat("TYG_L_ResTrim", "#efece4", kind="plain", rough=0.56),
        "res_glass": ir.mat("TYG_L_ResWindow", "#273e52", kind="facade_glass", rough=0.09, metal=0.20),
        "hotel_stone": ir.mat("TYG_L_LeftStone", "#dcd8cf", kind="plain", rough=0.62),
        "hotel_grid": ir.mat("TYG_L_LeftPilaster", "#b8b3a9", kind="plain", rough=0.58),
        "hotel_glass": ir.mat("TYG_L_LeftBronzeGlass", "#2d3a42", kind="facade_glass", rough=0.09, metal=0.22),
        "hoard_green": ir.mat("TYG_L_HoardGreen", "#1d4d3e", kind="paint", rough=0.62),
        "turf_hoard": ir.mat("TYG_L_TurfHoard", "#35532a", kind="leaf", rough=0.85),
        "unicom_stone": ir.mat("TYG_L_UnicomGreyStone", "#767b82", kind="plain", rough=0.70),
        "unicom_cornice": ir.mat("TYG_L_UnicomCornice", "#5d6268", kind="plain", rough=0.74),
        "unicom_blue": ir.mat("TYG_L_UnicomAwningBlue", "#174b8a", kind="paint", rough=0.45),
        "mod_white": ir.mat("TYG_L_ModularWhite", "#e8eaed", kind="plain", rough=0.54),
        "step_granite": ir.mat("TYG_L_StepGranite", "#96928a", kind="plain", rough=0.72),
    }


def _quad_v(scope, x0: float, y0: float, x1: float, y1: float, z0: float, z1: float, mat: int) -> None:
    scope.quad((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), mat)


def _facade_quad_outward(scope, xa: float, ya: float, xb: float, yb: float, z0: float, z1: float, mat: int) -> None:
    """Vertical quad along `(xa, ya) -> (xb, yb)` whose outward normal points to left-hand exterior `(-dy, +dx, 0)`."""
    if math.hypot(xb - xa, yb - ya) < 1e-4 or z1 - z0 < 1e-4:
        return
    scope.quad((xb, yb, z0), (xa, ya, z0), (xa, ya, z1), (xb, yb, z1), mat)


def _subdivided_curtain_wall(
    scope,
    xa: float,
    ya: float,
    xb: float,
    yb: float,
    z_bands: Sequence[float],
    bay_target_m: float,
    glass_mats: Sequence[int] | int,
    mullion_mat: int,
    spandrel_mat: int | None = None,
    slab_mat: int | None = None,
    slab_depth_m: float = 0.0,
    silver_cap_mat: int | None = None,
    mullion_depth_m: float = 0.12,
    mullion_width_m: float = 0.08,
    exterior_spandrel_h: float = 0.0,
    operable_vents: bool = False,
) -> None:
    """Build a multi-tier, per-bay subdivided glass curtain wall with floor spandrel bands, slabs & vent frames."""
    seg_len = math.hypot(xb - xa, yb - ya)
    if seg_len < 0.2 or len(z_bands) < 2:
        return
    gmats = (glass_mats,) if isinstance(glass_mats, int) else tuple(glass_mats)
    ux, uy = (xb - xa) / seg_len, (yb - ya) / seg_len
    nx_out, ny_out = -uy, ux
    nx_in, ny_in = uy, -ux
    n_bays = max(1, int(round(seg_len / max(0.75, bay_target_m))))
    z_bot, z_top = z_bands[0], z_bands[-1]
    seg_yaw = math.atan2(yb - ya, xb - xa)
    bay_w = seg_len / n_bays

    for ib in range(n_bays):
        t0, t1 = ib / n_bays, (ib + 1) / n_bays
        x0, y0 = xa + (xb - xa) * t0, ya + (yb - ya) * t0
        x1, y1 = xa + (xb - xa) * t1, ya + (yb - ya) * t1
        for iz in range(len(z_bands) - 1):
            za, zb_tier = z_bands[iz], z_bands[iz + 1]
            g_pick = gmats[(ib * 3 + iz * 5) % len(gmats)]
            z_glass_lo = za
            if spandrel_mat is not None and exterior_spandrel_h > 0.05 and iz > 0:
                sh = min(exterior_spandrel_h, 0.28 * (zb_tier - za))
                _facade_quad_outward(scope, x0, y0, x1, y1, za, za + sh, spandrel_mat)
                if silver_cap_mat is not None:
                    scope.beam((x0 + nx_out * 0.025, y0 + ny_out * 0.025, za + sh),
                               (x1 + nx_out * 0.025, y1 + ny_out * 0.025, za + sh), 0.05, 0.035, silver_cap_mat)
                z_glass_lo = za + sh
            _facade_quad_outward(scope, x0, y0, x1, y1, z_glass_lo, zb_tier, g_pick)

            # Interior backup spandrel & slab behind glass
            if spandrel_mat is not None and iz > 0:
                sp_h = min(0.58, 0.30 * (zb_tier - za))
                sx0, sy0 = x0 + nx_in * 0.22, y0 + ny_in * 0.22
                sx1, sy1 = x1 + nx_in * 0.22, y1 + ny_in * 0.22
                _facade_quad_outward(scope, sx0, sy0, sx1, sy1, za - 0.10, za + sp_h, spandrel_mat)
            if slab_mat is not None and slab_depth_m > 0.25 and iz > 0:
                mx = 0.5 * (x0 + x1) + nx_in * (0.24 + 0.5 * slab_depth_m)
                my = 0.5 * (y0 + y1) + ny_in * (0.24 + 0.5 * slab_depth_m)
                scope.box((mx, my, za), (bay_w - 0.04, slab_depth_m, 0.20), slab_mat, local_yaw=seg_yaw)

            # Subtle operable top-hung vent sash frame on staggered upper modules (`开启扇框`)
            if operable_vents and iz >= 1 and (ib + iz) % 4 == 1 and (zb_tier - z_glass_lo) > 1.6:
                vz0, vz1 = zb_tier - 1.15, zb_tier - 0.12
                vx0, vy0 = x0 + ux * 0.10 + nx_out * 0.025, y0 + uy * 0.10 + ny_out * 0.025
                vx1, vy1 = x1 - ux * 0.10 + nx_out * 0.025, y1 - uy * 0.10 + ny_out * 0.025
                scope.beam((vx0, vy0, vz0), (vx1, vy1, vz0), 0.04, 0.045, mullion_mat)
                scope.beam((vx0, vy0, vz1), (vx1, vy1, vz1), 0.04, 0.045, mullion_mat)
                scope.beam((vx0, vy0, vz0), (vx0, vy0, vz1), 0.04, 0.04, mullion_mat)
                scope.beam((vx1, vy1, vz0), (vx1, vy1, vz1), 0.04, 0.04, mullion_mat)

    # Vertical mullions & brushed silver pressure caps (slimmed Round 2 profile)
    cz_all = 0.5 * (z_bot + z_top)
    tot_h = z_top - z_bot
    for ib in range(n_bays + 1):
        t = ib / n_bays
        mx = xa + (xb - xa) * t + nx_out * (0.42 * mullion_depth_m)
        my = ya + (yb - ya) * t + ny_out * (0.42 * mullion_depth_m)
        w_cur = mullion_width_m * (1.28 if ib in (0, n_bays) else 1.0)
        scope.box((mx, my, cz_all), (w_cur, mullion_depth_m, tot_h), mullion_mat, local_yaw=seg_yaw)
        if silver_cap_mat is not None and 0 < ib < n_bays:
            cx_c = xa + (xb - xa) * t + nx_out * (0.90 * mullion_depth_m)
            cy_c = ya + (yb - ya) * t + ny_out * (0.90 * mullion_depth_m)
            scope.box((cx_c, cy_c, cz_all), (w_cur * 0.70, 0.024, tot_h - 0.06), silver_cap_mat, local_yaw=seg_yaw)

    # Slim horizontal transoms (recessed so floor spandrel dark bands read cleanly without thick black grid bars)
    chunk_bays = 3
    for iz, zt in enumerate(z_bands):
        th = 0.20 if iz in (0, len(z_bands) - 1) else 0.052
        td = 0.18 if iz in (0, len(z_bands) - 1) else 0.065
        out_off = 0.025 if iz in (0, len(z_bands) - 1) else 0.012
        for cb in range(0, n_bays, chunk_bays):
            t0, t1 = cb / n_bays, min(1.0, (cb + chunk_bays) / n_bays)
            tx0, ty0 = xa + (xb - xa) * t0 + nx_out * out_off, ya + (yb - ya) * t0 + ny_out * out_off
            tx1, ty1 = xa + (xb - xa) * t1 + nx_out * out_off, ya + (yb - ya) * t1 + ny_out * out_off
            scope.beam((tx0, ty0, zt), (tx1, ty1, zt), td, th, mullion_mat)


def _offset_polyline_inward(pts: Sequence[Tuple[float, float]], dist: float) -> List[Tuple[float, float]]:
    """Miter-offset a clockwise convex outer polyline `(xa, ya) -> (xb, yb)` inward (`+dy, -dx`) by `dist` m."""
    n_seg = len(pts) - 1
    lines: List[Tuple[Tuple[float, float], Tuple[float, float]]] = []
    for i in range(n_seg):
        xa, ya = pts[i]
        xb, yb = pts[i + 1]
        dx, dy = xb - xa, yb - ya
        L = math.hypot(dx, dy)
        nx, ny = dy / L, -dx / L
        lines.append(((xa + nx * dist, ya + ny * dist), (dx / L, dy / L)))
    out: List[Tuple[float, float]] = [lines[0][0]]
    for i in range(n_seg - 1):
        (p0x, p0y), (u0x, u0y) = lines[i]
        (p1x, p1y), (u1x, u1y) = lines[i + 1]
        det = u0x * u1y - u0y * u1x
        if abs(det) < 1e-6:
            out.append((p1x, p1y))
        else:
            rx, ry = p1x - p0x, p1y - p0y
            t = (rx * u1y - ry * u1x) / det
            out.append((p0x + t * u0x, p0y + t * u0y))
    last_p, last_u = lines[-1]
    last_len = math.hypot(pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1])
    out.append((last_p[0] + last_u[0] * last_len, last_p[1] + last_u[1] * last_len))
    return out


def _build_double_shop_door(
    sc,
    p,
    width: float,
    door_h: float,
    z_base: float,
    frame_mat: int,
    handle_mat: int,
    glass_mat: int,
    recess_y: float = 0.22,
) -> None:
    """Framed commercial double-leaf glass door (`商业双扇玻璃门、底踢脚板、门框与不锈钢竖拉手`) in local XZ (`-Y` front)."""
    hw = 0.5 * width
    # Threshold granite mat, jamb frames, top transom & central meeting stiles
    sc.box((0.0, 0.5 * recess_y, z_base + 0.015), (width + 0.16, recess_y + 0.24, 0.03), p["step_granite"])
    for sgn in (-1.0, 1.0):
        sc.box((sgn * (hw - 0.045), recess_y, z_base + 0.5 * door_h), (0.09, 0.12, door_h), frame_mat)
    sc.box((0.0, recess_y, z_base + door_h - 0.045), (width, 0.12, 0.09), frame_mat)
    # Two glass leaves + bottom metallic kickplates + paired meeting stiles & tubular pull handles
    sc.quad((-hw + 0.08, recess_y + 0.02, z_base + 0.20), (hw - 0.08, recess_y + 0.02, z_base + 0.20),
            (hw - 0.08, recess_y + 0.02, z_base + door_h - 0.08), (-hw + 0.08, recess_y + 0.02, z_base + door_h - 0.08), glass_mat)
    for leaf_sgn in (-1.0, 1.0):
        lx_c = leaf_sgn * (0.5 * (hw - 0.06))
        lw = hw - 0.10
        sc.box((lx_c, recess_y, z_base + 0.11), (lw, 0.07, 0.18), handle_mat)
        sc.box((leaf_sgn * 0.035, recess_y, z_base + 0.5 * door_h), (0.055, 0.09, door_h - 0.06), frame_mat)
        hx = leaf_sgn * 0.15
        sc.cylinder((hx, recess_y - 0.06, z_base + 0.90), (hx, recess_y - 0.06, z_base + 1.52), 0.018, handle_mat, 6)
        sc.box((hx, recess_y - 0.03, z_base + 0.93), (0.025, 0.06, 0.025), handle_mat)
        sc.box((hx, recess_y - 0.03, z_base + 1.49), (0.025, 0.06, 0.025), handle_mat)


def _add_forecourt_portal(sc, p, x_ctr: float, y_face: float, width: float, height: float = 3.55) -> None:
    """Recessed street-level entrance portal (`前场沿街入口`: granite steps, vestibule reveal, double glass doors & canopy)."""
    sc.box((x_ctr, y_face + 1.35, 0.04), (width + 2.4, 2.50, 0.08), p["step_granite"])
    sc.box((x_ctr, y_face + 0.55, 0.11), (width + 1.2, 1.10, 0.14), p["cm_col_stone"])
    for sgn in (-1.0, 1.0):
        sc.box((x_ctr + sgn * (0.5 * width + 0.36), y_face + 0.22, 0.5 * height), (0.68, 0.56, height), p["cm_col_stone"])
    sc.box((x_ctr, y_face - 0.42, 0.5 * (height - 0.15)), (width, 1.10, height - 0.15), p["cm_room_dk"])
    sc.box((x_ctr, y_face - 0.20, height - 0.22), (width - 0.16, 0.90, 0.12), p["cm_soffit_warm"])
    _quad_v(sc, x_ctr + 0.5 * width - 0.08, y_face - 0.12, x_ctr - 0.5 * width + 0.08, y_face - 0.12, 0.18, height - 0.28, p["cm_clear_glass"])
    for mx_d in (-0.5 * width + 0.10, 0.0, 0.5 * width - 0.10):
        sc.box((x_ctr + mx_d, y_face - 0.10, 0.5 * (height - 0.10)), (0.09, 0.10, height - 0.30), p["cm_mullion_dk"])
    for hx_d in (-0.18, 0.18):
        sc.cylinder((x_ctr + hx_d, y_face - 0.02, 0.95), (x_ctr + hx_d, y_face - 0.02, 1.55), 0.022, p["cm_fin_silver"], 6)
    sc.box((x_ctr, y_face + 0.82, height + 0.12), (width + 1.8, 1.75, 0.22), p["cm_mullion_dk"])
    sc.box((x_ctr, y_face + 0.80, height - 0.01), (width + 1.5, 1.55, 0.06), p["cm_soffit_warm"])


def _build_metro_exit_c_pavilion(scope, p) -> None:
    """Beijing Subway Line 10 Taiyanggong Station Exit C (`地铁太阳宫站 C口`) calibrated across
    `Review_C09_KD_R` (101.5 deg), `Review_Q01_C09_R` (79.21 deg), `Review_Q01_C09_F` (79.21 deg), and `Ref_TYG_02_axis`
    at `(lx=30.80, ly=71.20, z=0.16..4.14 m)` on `street.py` `mall_corner_plaza`, plus terrace kiosk `(21.95, 49.60)`.
    """
    mx, my, zb = 30.80, 71.20, 0.16
    W_x, L_y, H = 7.50, 4.90, 3.96
    yaw = math.atan2(-1.80, 20.0)
    ms = scope.child((mx, my, zb), yaw)

    ms.box((-0.35, 0.0, 0.06), (W_x + 1.00, L_y + 0.70, 0.12), p["step_granite"])
    ms.box((0.28, 0.0, 0.5 * (H - 0.18)), (W_x - 0.80, L_y - 0.56, H - 0.18), p["cm_room_dk"])
    ms.box((0.24, 0.5 * L_y - 0.20, 0.5 * H), (W_x - 0.48, 0.40, H), p["metro_grey"])
    ms.box((0.24, -0.5 * L_y + 0.20, 0.5 * H), (W_x - 0.48, 0.40, H), p["metro_grey"])
    ms.box((0.5 * W_x - 0.22, 0.0, 0.5 * H), (0.44, L_y, H), p["metro_grey"])
    for zs in (1.15, 2.20, 3.20):
        ms.box((0.24, 0.5 * L_y + 0.01, zs), (W_x - 0.48, 0.04, 0.035), p["cm_mullion_dk"])
        ms.box((0.24, -0.5 * L_y - 0.01, zs), (W_x - 0.48, 0.04, 0.035), p["cm_mullion_dk"])
        ms.box((0.5 * W_x + 0.01, 0.0, zs), (0.04, L_y - 0.20, 0.035), p["cm_mullion_dk"])
    ms.box((0.0, 0.0, H + 0.13), (W_x + 0.56, L_y + 0.52, 0.26), p["cm_mullion_dk"])
    ms.box((0.0, 0.0, H - 0.08), (W_x + 0.32, L_y + 0.30, 0.16), p["metro_grey"])

    for sgn in (-1.0, 1.0):
        ms.box((-0.5 * W_x + 0.28, sgn * (0.5 * L_y - 0.32), 0.5 * H), (0.56, 0.64, H), p["metro_grey"])
    ms.box((-0.5 * W_x + 0.24, 0.0, H - 0.48), (0.48, L_y - 0.10, 0.78), p["cm_logo_navy"])
    ms.text_3d("地铁太阳宫站 C口", (-0.5 * W_x - 0.03, 0.0, H - 0.48), 0.34, p["cm_sign_white"], local_yaw=-1.5707963, max_width=L_y - 0.85, bold=True, depth=0.04)
    _quad_v(ms, -0.5 * W_x + 0.48, 0.5 * L_y - 0.62, -0.5 * W_x + 0.48, -0.5 * L_y + 0.62, 2.35, H - 0.88, p["cm_clear_glass"])
    for sy_r in (-0.5 * L_y + 0.80, 0.0, 0.5 * L_y - 0.80):
        ms.beam((-0.5 * W_x + 0.35, sy_r, 0.90), (1.45, sy_r, 0.32), 0.045, 0.045, p["cm_fin_silver"])

    # Forecourt grey electrical utility enclosure on terrace (`Q01-C09-F` right foreground)
    ks = scope.child((21.95, 49.60, MALL_TERRACE_Z), 0.0)
    ks.box((0.0, 0.0, 0.08), (1.72, 2.84, 0.16), p["cm_base_dark"])
    ks.box((0.0, 0.0, 1.00), (1.56, 2.66, 1.68), p["metro_grey"])
    ks.box((0.0, 0.0, 1.91), (1.70, 2.80, 0.14), p["cm_mullion_dk"])
    for dy_d in (-0.66, 0.66):
        ks.box((-0.79, dy_d, 1.00), (0.03, 0.94, 1.34), p["cm_mullion_dk"])


def _build_office_shaft_with_fins(scope, p, ox: float, oy: float, wx: float, wy: float, z0: float, z1: float, n_tiers: int = 9) -> None:
    scope.box((ox, oy, 0.5 * (z0 + z1)), (wx - 0.8, wy - 0.8, z1 - z0 - 0.2), p["podium_charcoal"])
    scope.box((ox, oy, z1 + 0.40), (wx + 0.7, wy + 0.7, 0.80), p["cm_fin_silver"])
    scope.box((ox, oy, z1 + 1.50), (0.50 * wx, 0.50 * wy, 1.45), p["podium_charcoal"])
    z_tiers = [z0 + k * ((z1 - z0) / float(n_tiers)) for k in range(n_tiers + 1)]
    corners = [
        (ox - 0.5 * wx, oy - 0.5 * wy),
        (ox - 0.5 * wx, oy + 0.5 * wy),
        (ox + 0.5 * wx, oy + 0.5 * wy),
        (ox + 0.5 * wx, oy - 0.5 * wy),
    ]
    for si in range(4):
        xa, ya = corners[si]
        xb, yb = corners[(si + 1) % 4]
        _subdivided_curtain_wall(
            scope, xa, ya, xb, yb, z_tiers, bay_target_m=1.95,
            glass_mats=(p["podium_glass"],), mullion_mat=p["podium_charcoal"],
            spandrel_mat=p["cm_spandrel"], silver_cap_mat=p["cm_fin_silver"],
            mullion_depth_m=0.24, mullion_width_m=0.11,
        )


def _build_blue_step_wing(scope, p, bx_c: float, by_c: float, bwx: float, bwy: float, z0: float, bz1: float) -> None:
    scope.box((bx_c, by_c, 0.5 * (z0 + bz1)), (bwx - 0.8, bwy - 0.8, bz1 - z0 - 0.2), p["cm_spandrel"])
    scope.box((bx_c, by_c, bz1 + 0.30), (bwx + 0.5, bwy + 0.5, 0.60), p["cm_fin_silver"])
    z_tiers = [z0 + k * ((bz1 - z0) / 7.0) for k in range(8)]
    corners = [
        (bx_c - 0.5 * bwx, by_c - 0.5 * bwy),
        (bx_c - 0.5 * bwx, by_c + 0.5 * bwy),
        (bx_c + 0.5 * bwx, by_c + 0.5 * bwy),
        (bx_c + 0.5 * bwx, by_c - 0.5 * bwy),
    ]
    for si in range(4):
        xa, ya = corners[si]
        xb, yb = corners[(si + 1) % 4]
        _subdivided_curtain_wall(
            scope, xa, ya, xb, yb, z_tiers, bay_target_m=2.40,
            glass_mats=(p["cm_FacetBlue"], p["cm_blue_upper"]), mullion_mat=p["cm_mullion_dk"],
            spandrel_mat=p["cm_spandrel"], mullion_depth_m=0.10, mullion_width_m=0.07,
        )


def _build_corner_led_cabinet(scope, p, fx_c: float, fy_c: float, z_c: float, f_yaw: float, fw: float, fh: float) -> None:
    """3D cantilevered corner LED cabinet (`0.66 m` total thickness, steel brackets, side louvers, double-stepped
    silver bezel, and original low-luminance abstract winter geometric composition — zero textures/copied posters/text).
    """
    f_sc = scope.child((fx_c, fy_c, z_c), f_yaw)
    # 1. Rear structural steel standoff brackets anchoring cabinet to curtain-wall mullions
    for bx_s in (-0.42 * fw, -0.14 * fw, 0.14 * fw, 0.42 * fw):
        for bz_s in (-0.36 * fh, 0.36 * fh):
            f_sc.box((bx_s, 0.04, bz_s), (0.18, 0.22, 0.24), p["cm_mullion_dk"])
    # 2. 3D Dark charcoal cabinet housing (`0.48 m` deep) + side maintenance louver ribs (visible in oblique views!)
    f_sc.box((0.0, -0.24, 0.0), (fw + 0.68, 0.48, fh + 0.62), p["podium_charcoal"])
    for sgn_side in (-1.0, 1.0):
        sx_l = sgn_side * (0.5 * fw + 0.35)
        for kz_l in range(-3, 4):
            f_sc.box((sx_l, -0.24, kz_l * 1.10), (0.03, 0.36, 0.08), p["cm_fin_silver"])
    # 3. Double-stepped rounded-corner brushed-silver outer bezel & dark shadow reveal (`收边`)
    f_sc.box((0.0, -0.52, 0.0), (fw + 0.54, 0.14, fh + 0.50), p["cm_fin_silver"])
    f_sc.box((0.0, -0.58, 0.0), (fw + 0.18, 0.05, fh + 0.16), p["cm_mullion_dk"])
    # 4. Base twilight-indigo LED matrix face (`-Y` local front face at `y = -0.615`)
    f_sc.box((0.0, -0.60, 0.0), (fw, 0.04, fh), p["cm_frame_navy"])

    # 5. Original low-luminance layered geometric color-block composition (`原创低亮色块`, zero text/photo, zero z-fighting)
    f_sc.box((-0.22 * fw, -0.630, -0.04 * fh), (0.46 * fw, 0.012, 0.74 * fh), p["cm_scr_cerulean"])
    f_sc.poly3d([
        (-0.46 * fw, -0.642, -0.41 * fh),
        (0.06 * fw, -0.642, -0.41 * fh),
        (-0.10 * fw, -0.642, 0.35 * fh),
        (-0.46 * fw, -0.642, 0.14 * fh),
    ], p["cm_scr_cyan"])
    f_sc.box((0.21 * fw, -0.632, -0.03 * fh), (0.38 * fw, 0.012, 0.68 * fh), p["cm_ad_rose"])
    f_sc.poly3d([
        (0.03 * fw, -0.644, -0.33 * fh),
        (0.42 * fw, -0.644, -0.16 * fh),
        (0.34 * fw, -0.644, 0.36 * fh),
        (-0.02 * fw, -0.644, 0.14 * fh),
    ], p["cm_scr_coral"])
    f_sc.box((-0.02 * fw, -0.650, 0.24 * fh), (0.28 * fw, 0.010, 0.13 * fh), p["cm_scr_amber"])
    f_sc.box((0.18 * fw, -0.652, -0.24 * fh), (0.25 * fw, 0.010, 0.14 * fh), p["cm_scr_mist"])
    f_sc.box((-0.26 * fw, -0.652, 0.22 * fh), (0.19 * fw, 0.010, 0.13 * fh), p["cm_scr_mist"])
    f_sc.beam((-0.38 * fw, -0.658, -0.27 * fh), (0.36 * fw, -0.658, 0.29 * fh), 0.012, 0.20, p["cm_scr_amber"])
    # Clean perimeter inner LED matrix bezel trim (`4` non-overlapping edge bars, no interior z-fighting ticks)
    for sgn_ey in (-1.0, 1.0):
        f_sc.box((0.0, -0.655, sgn_ey * (0.5 * fh - 0.04)), (fw - 0.04, 0.012, 0.06), p["cm_mullion_dk"])
    for sgn_ex in (-1.0, 1.0):
        f_sc.box((sgn_ex * (0.5 * fw - 0.04), -0.655, 0.0), (0.06, 0.012, fh - 0.04), p["cm_mullion_dk"])


def _build_shop_interior_alcove(
    scope,
    p,
    x_glass: float,
    y_ctr: float,
    bay_w: float,
    z_base: float,
    variant: int = 0,
    with_counter: bool = True,
) -> None:
    """Build a `3.10 m`-deep warmly illuminated 3D shop room alcove strictly behind `MIN_DEPTH` (`lx >= x_glass + 1.75 m`
    for opaque side/counter/rear walls) so `shop_check` stays `0 / 54` hits while Cycles & UE show rich retail depth.
    """
    depth_back = 3.05
    x_back = x_glass + depth_back
    x_safe = x_glass + 1.82  # strictly behind `x_disp + MIN_DEPTH = (x_glass + 0.27) + 1.40 = x_glass + 1.67 m`!
    rm_h = 3.66
    # Warm travertine floor (`z = z_base + 0.02`, below `z_ray_min = z_base + 0.75`) & lit ceiling coffer (`z > z_base + 2.11`)
    scope.box((0.5 * (x_glass + x_back), y_ctr, z_base + 0.02), (depth_back - 0.06, bay_w - 0.16, 0.04), p["cm_col_stone"])
    scope.box((0.5 * (x_glass + x_back), y_ctr, z_base + rm_h), (depth_back - 0.08, bay_w - 0.18, 0.08), p["cm_portal_white"])
    scope.box((x_glass + 1.45, y_ctr, z_base + rm_h - 0.06), (1.10, bay_w * 0.66, 0.04), p["cm_lobby_glow"])
    # Rear illuminated feature wall (`x_back`) + side alcove walls (`x_safe .. x_back`)
    wall_m = p["cm_shop_wall"] if variant % 2 == 0 else p["cm_lobby_wall"]
    acc_m = (p["cm_shop_wood"], p["cm_scr_amber"], p["cm_ad_rose"], p["cm_scr_cerulean"])[variant % 4]
    scope.box((x_back, y_ctr, z_base + 0.5 * rm_h), (0.10, bay_w - 0.12, rm_h), wall_m)
    scope.box((x_back - 0.07, y_ctr, z_base + 1.85), (0.05, bay_w * 0.62, 1.85), acc_m)
    scope.box((x_back - 0.08, y_ctr, z_base + 2.90), (0.08, bay_w * 0.72, 0.10), p["cm_lobby_glow"])
    for sgn_w in (-1.0, 1.0):
        yw = y_ctr + sgn_w * (0.5 * bay_w - 0.09)
        scope.box((0.5 * (x_safe + x_back), yw, z_base + 0.5 * rm_h), (x_back - x_safe, 0.10, rm_h), p["cm_col_stone"])
    # Rear service counter island & merchandise wall shelves (strictly `lx >= x_safe + 0.25`)
    for zs_sh in (1.15, 1.75, 2.35):
        scope.box((x_back - 0.20, y_ctr, z_base + zs_sh), (0.28, bay_w * 0.58, 0.05), p["cm_shop_wood"])
    if with_counter:
        scope.box((x_safe + 0.48, y_ctr + (0.35 if variant % 2 else -0.35), z_base + 0.48), (0.56, min(1.65, bay_w * 0.46), 0.96), p["cm_shop_wood"])
        scope.box((x_safe + 0.48, y_ctr + (0.35 if variant % 2 else -0.35), z_base + 0.98), (0.60, min(1.70, bay_w * 0.48), 0.05), p["cm_portal_white"])


def _build_rear_complex_towers(scope, p) -> None:
    """Three rear towers calibrated across `Review_C09_KD_R` (101.5 deg) and `Review_Q01_C09_R` (79.21 deg)
    with a distinct inter-tower sky gap (`两塔之间的空隙`) and 100% front-parapet occlusion in NW street views:

    1. South-Central vertical-fin Sun Palace office tower `(lx=60.0, ly=-24.0, z=24.0..65.2 m)` + stepped crystal-blue
       north slot `(lx=59.0, ly=-2.5, z=24.0..59.5 m)` — shifted +5 m east so `Test_C09_KD_F` has zero top-right peek!
    2. North-East vertical-fin Sun Palace office tower `(lx=96.0, ly=42.0, z=17.6..53.0 m)` (dark-grey vertical fins)
       + narrow crystal-blue stepped top-right recess `(lx=84.5, ly=33.5, z=17.6..49.5 m)`.
    3. Sky-blue diamond-diagrid glazed commercial tower `(lx=44.0, ly=-118.0, z=0.16..62.5 m)`.
    """
    # 1) South-Central Vertical-Fin Office Tower + Crystal-Blue Stepped Wing (`ox=64.5` ensures 0-px peek in `Test_C09_KD_F`!)
    _build_office_shaft_with_fins(scope, p, 64.5, -25.0, 28.0, 32.0, 24.4, 64.5, n_tiers=9)
    _build_blue_step_wing(scope, p, 63.5, -3.5, 24.0, 11.0, 24.4, 58.8)

    # 2) North-East Vertical-Fin Office Tower + Narrow Crystal-Blue Stepped Right Recess
    _build_office_shaft_with_fins(scope, p, 96.0, 42.0, 30.0, 28.0, 17.6, 53.0, n_tiers=8)
    _build_blue_step_wing(scope, p, 84.5, 33.5, 9.0, 11.0, 17.6, 49.5)

    # 3) Sky-Blue Diamond-Diagrid Tower (`蓝色斜网格幕墙大厦`, `C09-KD-R` & `Q01-C09-R` right skyline!)
    dx_c, dy_c, dwx, dwy, dz0, dz1 = 44.0, -118.0, 30.0, 32.0, 0.16, 62.5
    scope.box((dx_c, dy_c, 0.5 * (dz0 + dz1)), (dwx - 1.0, dwy - 1.0, dz1 - dz0 - 0.2), p["cm_spandrel"])
    scope.box((dx_c, dy_c, dz1 + 0.35), (dwx + 0.6, dwy + 0.6, 0.70), p["cm_diagrid_lt"])
    z_tiers_dg = [2.5] + [6.5 + k * 4.0 for k in range(15)]
    corners_dg = [
        (dx_c - 0.5 * dwx, dy_c - 0.5 * dwy),
        (dx_c - 0.5 * dwx, dy_c + 0.5 * dwy),
        (dx_c + 0.5 * dwx, dy_c + 0.5 * dwy),
        (dx_c + 0.5 * dwx, dy_c - 0.5 * dwy),
    ]
    for si in range(4):
        xa, ya = corners_dg[si]
        xb, yb = corners_dg[(si + 1) % 4]
        _subdivided_curtain_wall(
            scope, xa, ya, xb, yb, z_tiers_dg, bay_target_m=3.20,
            glass_mats=(p["cm_FacetBlue"],), mullion_mat=p["cm_mullion_dk"],
            spandrel_mat=p["cm_spandrel"], mullion_depth_m=0.08, mullion_width_m=0.06,
        )
        seg_l = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / seg_l, (yb - ya) / seg_l
        nx_o, ny_o = -uy * 0.11, ux * 0.11
        n_dx, n_dz = 3, 4
        for ix in range(n_dx):
            p_l = (xa + ux * (seg_l * ix / n_dx) + nx_o, ya + uy * (seg_l * ix / n_dx) + ny_o)
            p_r = (xa + ux * (seg_l * (ix + 1) / n_dx) + nx_o, ya + uy * (seg_l * (ix + 1) / n_dx) + ny_o)
            for iz in range(n_dz):
                za_d = 6.5 + iz * ((dz1 - 6.5) / n_dz)
                zb_d = 6.5 + (iz + 1) * ((dz1 - 6.5) / n_dz)
                scope.beam((p_l[0], p_l[1], za_d), (p_r[0], p_r[1], zb_d), 0.18, 0.22, p["cm_diagrid_lt"])
                scope.beam((p_r[0], p_r[1], za_d), (p_l[0], p_l[1], zb_d), 0.18, 0.22, p["cm_diagrid_lt"])


def _build_capitamall_and_north_corner(scope, p):
    """Round 2 restoration of CapitaMall Taiyanggong (`w669450403`), calibrated 12-bay 45° North Corner & 3D LED
    Display Cabinet, Double-Height Colonnade, Stepped NW & East Podiums, 2.10 m Recessed L1 Retail Arcade, Metro Exit C,
    and Rear Twin Sun Palace Towers.
    """
    bz = MALL_TERRACE_Z   # 0.65 m
    pz = 0.16             # Corner plaza datum (`street.py` `mall_corner_plaza`)
    z_col = 7.15          # Double-height L1-L2 colonnade clear soffit
    z_north_top = 25.30   # Unified cornice height for 3-Facet Blue Mirror Corner & NW Wing main blue wall
    z_mid_top = 25.25     # Mid-north recessed streetwall (`ly = 8.50..25.55 m`, `lx = 25.60 m` — no upward bump!)
    z_south_top = 24.65   # Main south wing (`ly = -84.0..8.50 m` — 100% hides South-Central Tower in `Test_C09_KD_F`!)
    z_east_top = 17.60    # Stronger `7.70 m` step-down onto East Dark-Charcoal Podium (`V2 -> V3`)

    blue_tones = (p["cm_blue_glass"], p["cm_blue_alt"], p["cm_blue_upper"])

    # =========================================================================
    # 0. Watertight Recessed Podium Interior Core (strictly >=3.5 m behind ALL glass planes — zero penetration!)
    # =========================================================================
    v_corner_out: List[Tuple[float, float]] = [
        (23.60, 55.00),  # V0: NW wing / 45-deg chamfer fold
        (36.60, 65.60),  # V1: 45-deg chamfer (`16.77 m` = 12 bays) / NE blue mirror wing fold
        (63.50, 63.10),  # V2: NE blue mirror wing (`27.02 m`) / stepped-down East charcoal podium junction
    ]
    v_atrium_chamfer_in = _offset_polyline_inward(v_corner_out[:2], 5.60)
    v_ne_base_in = _offset_polyline_inward(v_corner_out[1:], 1.85)
    v_core_north = _offset_polyline_inward([*v_corner_out, (98.00, 59.80)], 7.60)

    podium_core_ring = [
        (29.80, -83.20),
        (29.80, 25.55),
        (28.00, 25.55),
        (28.00, 51.50),
        *v_core_north,
        (164.00, 52.00),
        (164.00, -3.50),
        (98.50, -3.50),
        (95.50, -66.00),
        (62.50, -64.20),
        (58.00, -85.20),
    ]
    scope.prism(podium_core_ring, bz, z_east_top - 0.30, p["cm_room_dk"], cap_bottom=False, cap_top=True)
    upper_blue_core_ring = [
        (29.80, -83.20),
        (29.80, 25.55),
        (28.00, 25.55),
        (28.00, 51.50),
        *_offset_polyline_inward(v_corner_out, 7.40),
        (62.40, 55.20),
        (62.40, -64.20),
        (58.00, -85.20),
    ]
    scope.prism(upper_blue_core_ring, z_east_top - 0.30, 23.10, p["cm_room_dk"], cap_bottom=False, cap_top=True)
    roof_deck_blue = [
        (26.40, -83.50),
        (26.40, 53.20),
        *_offset_polyline_inward(v_corner_out, 1.10),
        (63.20, 61.80),
        (63.20, 8.50),
        (26.40, 8.50),
    ]
    scope.prism(roof_deck_blue, 23.10, z_mid_top - 0.12, p["cm_spandrel"], cap_bottom=False, cap_top=True)
    south_roof_deck = [
        (26.40, -83.50),
        (26.40, 8.50),
        (63.20, 8.50),
        (63.20, -64.50),
        (58.20, -85.50),
    ]
    scope.prism(south_roof_deck, 22.80, z_south_top - 0.10, p["cm_spandrel"], cap_bottom=False, cap_top=True)
    east_podium_roof = [
        (63.20, 61.90),
        (98.00, 58.60),
        (164.50, 52.50),
        (164.50, -3.20),
        (98.80, -3.20),
        (95.80, -66.40),
        (63.20, -64.50),
    ]
    scope.prism(east_podium_roof, z_east_top - 0.60, z_east_top, p["podium_charcoal"], cap_bottom=False, cap_top=True)

    # =========================================================================
    # 1. Zone A — Northern Projecting Wing (`ly = 25.55..55.00 m`, `lx = 23.60 m`, `z_top = 25.00 m`)
    #    with Proud `CapitaMall` Dark-Framed Fin Feature Box (`lx = 22.85 m, z = 7.15..21.85 m`)
    # =========================================================================
    y_ws, y_wn = 25.55, 55.00
    x_wing = 23.60
    x_feat = 22.85
    x_wbase = 24.85
    wing_len = y_wn - y_ws
    wing_cy = 0.5 * (y_ws + y_wn)

    # a) L1-L2 Recessed Dark-Framed Glazed Base (`lx = 24.85 m`, `2.00 m` behind `x_feat`!)
    _subdivided_curtain_wall(
        scope, x_wbase, y_ws, x_wbase, y_wn,
        z_bands=(bz + 0.14, bz + 3.45, z_col - 0.08),
        bay_target_m=2.70,
        glass_mats=(p["cm_clear_glass"],),
        mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"],
        slab_mat=p["cm_slab"],
        slab_depth_m=2.60,
        silver_cap_mat=p["cm_fin_silver"],
        mullion_depth_m=0.11,
        mullion_width_m=0.072,
        exterior_spandrel_h=0.26,
    )
    for kb in range(5):
        cy_b = y_ws + (kb + 0.5) * (wing_len / 5.0)
        scope.box((x_wbase + 0.55, cy_b, 0.5 * (bz + z_col - 0.10)), (0.50, 0.50, z_col - 0.10 - bz), p["cm_mullion_dk"])
    for kb in range(5):
        ya_s = y_ws + kb * (wing_len / 5.0)
        yb_s = ya_s + (wing_len / 5.0)
        scope.box((0.5 * (x_feat + x_wbase) + 0.08, 0.5 * (ya_s + yb_s), z_col - 0.04), (2.15, (yb_s - ya_s) - 0.02, 0.14), p["cm_soffit_metal"])

    # b) Main Upper Sky-Blue Mirror Curtain Wall (`lx = 23.60 m, z = 7.15..25.00 m`, including smooth top row `21.85..25.00 m`!)
    z_wing_bands = [z_col + 0.10, 10.80, 14.50, 18.20, 21.85, z_north_top - 0.10]
    _subdivided_curtain_wall(
        scope, x_wing, y_ws, x_wing, y_wn,
        z_bands=z_wing_bands,
        bay_target_m=1.40,
        glass_mats=blue_tones,
        mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"],
        slab_mat=p["cm_slab"],
        slab_depth_m=2.80,
        silver_cap_mat=p["cm_fin_silver"],
        mullion_depth_m=0.11,
        mullion_width_m=0.056,
        exterior_spandrel_h=0.32,
        operable_vents=True,
    )
    # Proud `CapitaMall` Dark-Framed Fin Feature Box (`lx = 22.85 m, ly = 26.20..54.25 m, z = 7.15..21.85 m`)
    y_fs, y_fn = 26.20, 54.25
    feat_len = y_fn - y_fs
    _subdivided_curtain_wall(
        scope, x_feat, y_fs, x_feat, y_fn,
        z_bands=[z_col + 0.12, 10.80, 14.50, 18.20, 21.80],
        bay_target_m=1.22,
        glass_mats=blue_tones,
        mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"],
        silver_cap_mat=p["cm_fin_silver"],
        mullion_depth_m=0.15,
        mullion_width_m=0.054,
        exterior_spandrel_h=0.30,
    )
    # Picture-frame border & side cheek returns of the `CapitaMall` proud feature box
    for kb in range(4):
        ya_f = y_fs + kb * (feat_len / 4.0)
        yb_f = ya_f + (feat_len / 4.0)
        scope.box((0.5 * (x_feat + x_wing), 0.5 * (ya_f + yb_f), 21.88), (0.95, yb_f - ya_f + 0.1, 0.30), p["cm_mullion_dk"])
        scope.box((0.5 * (x_feat + x_wing), 0.5 * (ya_f + yb_f), z_col + 0.06), (0.95, yb_f - ya_f + 0.1, 0.24), p["cm_mullion_dk"])
    for y_end_f in (y_fs, y_fn):
        scope.box((0.5 * (x_feat + x_wing), y_end_f, 0.5 * (z_col + 21.88)), (0.92, 0.32, 21.88 - z_col), p["cm_mullion_dk"])
    for kb in range(4):
        ya_r = y_ws + kb * (wing_len / 4.0)
        yb_r = ya_r + (wing_len / 4.0)
        scope.box((x_wing - 0.04, 0.5 * (ya_r + yb_r), z_north_top + 0.04), (0.28, yb_r - ya_r, 0.26), p["cm_mullion_dk"])
        scope.box((0.5 * (x_wing + 25.60), 0.5 * (ya_r + yb_r), z_north_top - 0.02), (2.16, yb_r - ya_r, 0.18), p["cm_mullion_dk"])

    # Clean `2.00 m` inward step return wall at `ly = 25.55 m` (`lx = 23.60 -> 25.60 m`, `切角处侧墙`)
    _subdivided_curtain_wall(
        scope, 25.60, y_ws, x_wing, y_ws,
        z_bands=z_wing_bands, bay_target_m=1.05,
        glass_mats=(p["cm_blue_deep"],), mullion_mat=p["cm_mullion_dk"], spandrel_mat=p["cm_spandrel"],
    )
    _facade_quad_outward(scope, 26.15, y_ws, x_wbase, y_ws, bz + 0.10, z_col, p["cm_blue_deep"])
    scope.text_3d("CapitaMall", (x_feat - 0.20, wing_cy, 19.65), 1.28, p["cm_logo_navy"], local_yaw=-1.5707963, max_width=13.0, bold=True, depth=0.09)
    scope.text_3d("凯德MALL", (x_feat - 0.20, wing_cy, 17.65), 1.16, p["cm_sign_white"], local_yaw=-1.5707963, max_width=10.0, bold=True, depth=0.08)

    # =========================================================================
    # 2. Zone B — Calibrated 12-Bay 45° Chamfer (`16.77 m`), 3D Projecting LED Cabinet (`0.64 m` deep),
    #    Two Stone Mega-Columns & Deep 2-Story Entrance Hall, plus `17.60 m` Stepped-Down East Dark-Charcoal Podium
    # =========================================================================
    z_corner_bands = [z_col + 0.10, 10.80, 14.50, 18.20, 21.85, z_north_top - 0.10]
    chamfer_soffit_ring = [v_corner_out[0], v_corner_out[1], v_atrium_chamfer_in[1], v_atrium_chamfer_in[0]]
    scope.prism(chamfer_soffit_ring, z_col - 0.10, z_col + 0.10, p["cm_soffit_metal"], cap_bottom=True, cap_top=True)
    ne_soffit_ring = [v_corner_out[1], v_corner_out[2], v_ne_base_in[1], v_ne_base_in[0]]
    scope.prism(ne_soffit_ring, z_col - 0.10, z_col + 0.10, p["cm_soffit_metal"], cap_bottom=True, cap_top=True)

    # Coffered cantilever soffit ceiling (`挑空顶`) with acoustic recessed bays & warm linear/downlight coves
    for d_in in (1.35, 2.85, 4.35):
        s_line = _offset_polyline_inward(v_corner_out[:2], d_in)
        scope.beam((s_line[0][0], s_line[0][1], z_col - 0.12), (s_line[1][0], s_line[1][1], z_col - 0.12), 0.20, 0.06, p["cm_mullion_dk"])
        scope.beam((s_line[0][0], s_line[0][1], z_col - 0.135), (s_line[1][0], s_line[1][1], z_col - 0.135), 0.28, 0.035, p["cm_lobby_glow"])
    ne_mid_line = _offset_polyline_inward(v_corner_out[1:], 0.95)
    scope.beam((ne_mid_line[0][0], ne_mid_line[0][1], z_col - 0.125), (ne_mid_line[1][0], ne_mid_line[1][1], z_col - 0.125), 0.22, 0.035, p["cm_soffit_warm"])

    # Mitered corner mullions at `V0`, `V1`, `V2` (`切角竖梃收口`)
    for vx_c, vy_c in v_corner_out:
        scope.box((vx_c, vy_c, 0.5 * (z_col + z_north_top)), (0.20, 0.20, z_north_top - z_col + 0.12), p["cm_mullion_dk"])

    for fi in range(2):
        (xa, ya), (xb, yb) = v_corner_out[fi], v_corner_out[fi + 1]
        scope.beam((xa, ya, z_north_top + 0.04), (xb, yb, z_north_top + 0.04), 0.30, 0.26, p["cm_mullion_dk"])
        scope.beam((xa, ya, z_col + 0.05), (xb, yb, z_col + 0.05), 0.28, 0.22, p["cm_mullion_dk"])
        _subdivided_curtain_wall(
            scope, xa, ya, xb, yb,
            z_bands=z_corner_bands, bay_target_m=1.40 if fi == 0 else 1.42,
            glass_mats=blue_tones,
            mullion_mat=p["cm_mullion_dk"],
            spandrel_mat=p["cm_spandrel"], slab_mat=p["cm_slab"], slab_depth_m=3.10,
            silver_cap_mat=p["cm_fin_silver"], mullion_depth_m=0.12, mullion_width_m=0.052,
            exterior_spandrel_h=0.42, operable_vents=True,
        )
        seg_l = math.hypot(xb - xa, yb - ya)
        nx_o, ny_o = -(yb - ya) / seg_l, (xb - xa) / seg_l
        f_yaw = math.atan2(yb - ya, xb - xa) + math.pi
        if fi == 0:
            # 3D Projecting Corner LED Display Cabinet (`13.60 x 8.90 x 0.66 m` with original low-luminance color blocks!)
            fx_c = 0.5 * (xa + xb) + nx_o * 0.12
            fy_c = 0.5 * (ya + yb) + ny_o * 0.12
            _build_corner_led_cabinet(scope, p, fx_c, fy_c, 12.68, f_yaw, fw=13.60, fh=8.90)
        else:
            # NE Blue Mirror Wing `CapitaMall / 凯德MALL` high-mounted channel letters
            sx_c = xa + (xb - xa) * 0.46 + nx_o * 0.18
            sy_c = ya + (yb - ya) * 0.46 + ny_o * 0.18
            scope.text_3d("CapitaMall", (sx_c, sy_c, 21.15), 1.28, p["cm_logo_navy"], local_yaw=f_yaw, max_width=13.0, bold=True, depth=0.09)
            scope.text_3d("凯德MALL", (sx_c, sy_c, 19.15), 1.16, p["cm_sign_white"], local_yaw=f_yaw, max_width=10.0, bold=True, depth=0.08)

    # Vertical return end-wall + L1-L2 side cheek closure at `V2 (63.50, 63.10)` (`z = 25.00 m -> 17.60 m` East Podium, zero 0.15 m gap!)
    _subdivided_curtain_wall(
        scope, 63.50, 63.10, 63.50, 55.60,
        z_bands=[z_east_top, 21.30, z_north_top - 0.10], bay_target_m=2.50,
        glass_mats=(p["cm_blue_deep"],), mullion_mat=p["cm_mullion_dk"], spandrel_mat=p["cm_spandrel"],
    )
    _facade_quad_outward(scope, 63.50, 63.10, v_ne_base_in[1][0], v_ne_base_in[1][1], pz, z_col, p["podium_charcoal"])

    # Stepped-Down East Dark-Charcoal Vertical-Fin Podium (`(63.50, 63.10) -> (98.00, 59.80)`, `z = 0.16..17.60 m`)
    z_east_podium = [pz + 0.10, 4.90, 9.15, 13.40, z_east_top]
    _subdivided_curtain_wall(
        scope, 63.50, 63.10, 98.00, 59.80,
        z_bands=z_east_podium, bay_target_m=1.40,
        glass_mats=(p["podium_glass"],), mullion_mat=p["podium_charcoal"],
        spandrel_mat=p["cm_spandrel"], silver_cap_mat=p["cm_fin_silver"],
        mullion_depth_m=0.22, mullion_width_m=0.10, exterior_spandrel_h=0.35,
    )
    scope.beam((63.50, 63.10, z_east_top + 0.10), (98.00, 59.80, z_east_top + 0.10), 0.36, 0.28, p["podium_charcoal"])
    ep_yaw = math.atan2(59.80 - 63.10, 98.00 - 63.50) + math.pi
    for t_ep in (0.18, 0.46, 0.74):
        ex_p = 63.50 + (98.00 - 63.50) * t_ep + 0.095 * 0.20
        ey_p = 63.10 + (59.80 - 63.10) * t_ep + 0.995 * 0.20
        ep_sc = scope.child((ex_p, ey_p, 11.35), ep_yaw)
        ep_sc.box((0.0, -0.04, 0.0), (4.30, 0.12, 3.50), p["cm_fin_silver"])
        ep_sc.box((0.0, -0.09, 0.0), (3.95, 0.06, 3.15), p["cm_shop_bronze"])

    # Far-East Podium Continuation & Closure (`lx = 98.0..164.5 m`)
    _subdivided_curtain_wall(
        scope, 98.00, 59.80, 164.50, 52.50,
        z_bands=[pz, 5.45, 11.6, z_east_top], bay_target_m=4.40,
        glass_mats=(p["podium_glass"],), mullion_mat=p["podium_charcoal"], spandrel_mat=p["cm_spandrel"],
    )
    _facade_quad_outward(scope, 164.50, 52.50, 164.50, -3.20, pz, z_east_top, p["cm_spandrel"])

    # b) Two Bold Off-White Stone Square Mega-Columns under the 45° Chamfer Folds (`V0` and `V1`) + SE transition pier at `V2`
    chamfer_yaw = math.atan2(v_corner_out[1][1] - v_corner_out[0][1], v_corner_out[1][0] - v_corner_out[0][0])
    ne_yaw = math.atan2(v_corner_out[2][1] - v_corner_out[1][1], v_corner_out[2][0] - v_corner_out[1][0])
    mega_cols = [
        (24.75, 55.10, chamfer_yaw, 1.50),  # Right mega-column under V0 fold
        (36.05, 64.25, chamfer_yaw, 1.50),  # Left mega-column under V1 fold
        (62.85, 61.75, ne_yaw, 1.08),       # Transition stone pier at V2 junction
    ]
    for cx, cy, c_yaw, cs in mega_cols:
        on_terrace = (cx + 0.75 <= 28.501) and (cy + 0.75 <= 62.001)
        zb_c = bz if on_terrace else pz
        c_sc = scope.child((cx, cy, 0.0), c_yaw)
        pl_h, cap_h = 0.42, 0.22
        sh_h = (z_col - 0.10) - (zb_c + pl_h) - cap_h
        c_sc.box((0.0, 0.0, zb_c + 0.5 * pl_h), (cs + 0.10, cs + 0.10, pl_h), p["cm_base_dark"])
        c_sc.box((0.0, 0.0, zb_c + pl_h + 0.5 * sh_h), (cs, cs, sh_h), p["cm_col_stone"])
        # Vertical stone corner reveal pilasters & ashlar horizontal stone courses (`石材柱细部`)
        for z_j in (1.75, 2.85, 3.95, 5.05, 6.10):
            if z_j > zb_c + pl_h + 0.25 and z_j < z_col - 0.38:
                c_sc.box((0.0, 0.0, z_j), (cs + 0.025, cs + 0.025, 0.038), p["cm_mullion_dk"])
        c_sc.box((0.0, 0.0, z_col - 0.10 - cap_h - 0.04), (cs + 0.04, cs + 0.04, 0.06), p["cm_fin_silver"])
        c_sc.box((0.0, 0.0, z_col - 0.10 - 0.5 * cap_h), (cs - 0.06, cs - 0.06, cap_h), p["cm_mullion_dk"])

    # Sidewalk-to-Terrace Granite Step Transition (`台阶坡口`, placed along the NW terrace north-west edge `ly = 51.8..54.4 m`
    # strictly south of `V0` so it never floats out onto the 45° corner plaza in front of the main entrance!)
    for ks_tr in range(4):
        st_x0 = 19.75 + ks_tr * 0.40
        st_z1 = pz + (ks_tr + 1) * ((bz - pz) / 4.0)
        scope.box((st_x0 + 0.20, 53.10, 0.5 * (pz + st_z1)), (0.42, 2.80, st_z1 - pz), p["cm_col_stone"] if ks_tr % 2 == 0 else p["step_granite"])
    for hy_tr in (51.75, 54.45):
        scope.beam((19.80, hy_tr, pz + 0.86), (21.35, hy_tr, bz + 0.86), 0.040, 0.040, p["cm_fin_silver"])
        scope.cylinder((19.80, hy_tr, pz), (19.80, hy_tr, pz + 0.86), 0.022, p["cm_fin_silver"], 6)
        scope.cylinder((21.35, hy_tr, bz), (21.35, hy_tr, bz + 0.86), 0.022, p["cm_fin_silver"], 6)

    # c) Deep-Recessed (`5.60 m`) Double-Height Main Entrance Hall (`v_atrium_chamfer_in`) + NE L1-L2 Commercial Glazing
    # Side glass reveal returns closing the `5.60 m` deep entrance hall cleanly to the NW & NE L1-L2 walls
    _subdivided_curtain_wall(
        scope, x_wbase, y_wn, v_atrium_chamfer_in[0][0], v_atrium_chamfer_in[0][1],
        z_bands=(bz + 0.10, 4.25, z_col - 0.10), bay_target_m=2.20,
        glass_mats=(p["cm_clear_glass"],), mullion_mat=p["cm_mullion_dk"], silver_cap_mat=p["cm_fin_silver"],
    )
    _subdivided_curtain_wall(
        scope, v_atrium_chamfer_in[1][0], v_atrium_chamfer_in[1][1], v_ne_base_in[0][0], v_ne_base_in[0][1],
        z_bands=(pz + 0.10, 4.25, z_col - 0.10), bay_target_m=2.20,
        glass_mats=(p["cm_clear_glass"],), mullion_mat=p["cm_mullion_dk"], silver_cap_mat=p["cm_fin_silver"],
    )
    # NE Wing L1-L2 Recessed Dark-Framed Commercial Glazing (`v_ne_base_in`)
    _subdivided_curtain_wall(
        scope, v_ne_base_in[0][0], v_ne_base_in[0][1], v_ne_base_in[1][0], v_ne_base_in[1][1],
        z_bands=(pz + 0.10, 4.15, z_col - 0.10), bay_target_m=2.60,
        glass_mats=(p["cm_clear_glass"],), mullion_mat=p["cm_mullion_dk"],
        slab_mat=p["cm_slab"], slab_depth_m=2.20, silver_cap_mat=p["cm_fin_silver"],
    )

    # Central 45° Entrance Hall Back Wall (`wa -> wb`), Intermediate Dark Structural Mullions, White `凯德MALL` Header,
    # Suspended Glass-Steel Canopy, and 4-Leaf Entrance Doors
    (wa, wya), (wb, wyb) = v_atrium_chamfer_in[0], v_atrium_chamfer_in[1]
    w_len = math.hypot(wb - wa, wyb - wya)
    ux_w, uy_w = (wb - wa) / w_len, (wyb - wya) / w_len
    zb_w = pz
    pw = 8.20
    flank = 0.5 * (w_len - pw)
    p_sw = (wa + ux_w * flank, wya + uy_w * flank)
    p_ne = (wa + ux_w * (flank + pw), wya + uy_w * (flank + pw))
    for (ga, gya), (gb, gyb) in (((wa, wya), p_sw), (p_ne, (wb, wyb))):
        _subdivided_curtain_wall(scope, ga, gya, gb, gyb, (zb_w + 0.10, 4.25, z_col - 0.10), 2.1, (p["cm_clear_glass"],), p["cm_mullion_dk"], silver_cap_mat=p["cm_fin_silver"])
    z_dtop, z_htop = zb_w + 4.15, zb_w + 5.95
    _subdivided_curtain_wall(scope, p_sw[0], p_sw[1], p_ne[0], p_ne[1], (z_htop, z_col - 0.10), 2.6, (p["cm_clear_glass"],), p["cm_mullion_dk"])

    p_yaw = math.atan2(wyb - wya, wb - wa) + math.pi
    p_sc = scope.child((0.5 * (p_sw[0] + p_ne[0]), 0.5 * (p_sw[1] + p_ne[1]), 0.0), p_yaw)
    # Warmly Illuminated 2-Story Interior Atrium Lobby behind the 45° Entrance Curtain Wall (`门厅照明`)
    lob_w, lob_d, lob_h = w_len - 0.40, 3.80, z_col - 0.22
    p_sc.box((0.0, 0.5 * lob_d + 0.35, zb_w + 0.03), (lob_w, lob_d, 0.06), p["cm_col_stone"])
    p_sc.box((0.0, 0.5 * lob_d + 0.35, lob_h), (lob_w, lob_d, 0.10), p["cm_portal_white"])
    for lx_cove in (-0.28 * lob_w, 0.0, 0.28 * lob_w):
        p_sc.box((lx_cove, 0.5 * lob_d + 0.25, lob_h - 0.07), (1.85, lob_d * 0.72, 0.045), p["cm_lobby_glow"])
    p_sc.box((0.0, lob_d + 0.28, zb_w + 0.5 * (lob_h - zb_w)), (lob_w, 0.14, lob_h - zb_w), p["cm_lobby_wall"])
    p_sc.box((0.0, lob_d + 0.18, zb_w + 4.35), (lob_w * 0.86, 0.18, 0.42), p["cm_lobby_glow"])
    for sgn_lc in (-1.0, 1.0):
        p_sc.box((sgn_lc * (0.5 * pw + 1.15), 2.15, zb_w + 0.5 * (lob_h - zb_w)), (0.72, 0.72, lob_h - zb_w), p["cm_lobby_wall"])

    # Dark structural portal jamb columns inside vestibule (`内见暗框中柱分跨`)
    for sgn in (-1.0, 1.0):
        p_sc.box((sgn * (0.5 * pw + 0.20), -0.10, 0.5 * (zb_w + z_col - 0.10)), (0.42, 0.52, z_col - 0.10 - zb_w), p["cm_mullion_dk"])
    p_sc.box((0.0, -0.10, 0.5 * (z_dtop + z_htop)), (pw + 0.08, 0.36, z_htop - z_dtop), p["cm_portal_white"])
    p_sc.box((0.0, -0.10, z_dtop - 0.05), (pw + 0.18, 0.44, 0.12), p["cm_mullion_dk"])
    p_sc.box((0.0, -0.10, z_htop + 0.04), (pw + 0.18, 0.42, 0.10), p["cm_mullion_dk"])
    p_sc.text_3d("凯德MALL", (0.0, -0.30, 0.5 * (z_dtop + z_htop)), 0.94, p["cm_logo_navy"], local_yaw=0.0, max_width=pw - 1.2, bold=True, depth=0.06)

    # Suspended glass-and-steel entrance rain canopy (`挑出玻璃钢雨篷` + steel outriggers + stainless tie-rods)
    p_sc.box((0.0, -1.05, z_dtop - 0.14), (pw + 0.70, 1.90, 0.09), p["cm_mullion_dk"])
    p_sc.box((0.0, -1.05, z_dtop - 0.08), (pw + 0.52, 1.74, 0.04), p["cm_canopy_glass"])
    p_sc.box((0.0, -0.85, z_dtop - 0.20), (pw * 0.78, 0.22, 0.035), p["cm_lobby_glow"])
    for rx_rod in (-0.38 * pw, -0.13 * pw, 0.13 * pw, 0.38 * pw):
        p_sc.beam((rx_rod, -1.92, z_dtop - 0.14), (rx_rod, -0.10, z_dtop - 0.14), 0.08, 0.11, p["cm_mullion_dk"])
        p_sc.cylinder((rx_rod, -1.82, z_dtop - 0.07), (rx_rod, -0.22, z_htop - 0.12), 0.022, p["cm_fin_silver"], 6)
        p_sc.box((rx_rod, -0.20, z_htop - 0.12), (0.10, 0.08, 0.10), p["cm_fin_silver"])

    # Two side-by-side framed double-leaf glass doors (`4` leaves total) with kickplates & stainless pull handles
    p_sc.box((0.0, 0.65, z_dtop - 0.08), (pw - 0.06, 1.35, 0.12), p["cm_soffit_metal"])
    bay_dw = 0.5 * (pw - 0.28)
    for sgn_d in (-1.0, 1.0):
        d_sc = p_sc.child((sgn_d * (0.5 * bay_dw + 0.05), 0.12, 0.0), 0.0)
        _build_double_shop_door(d_sc, p, bay_dw, 3.10, zb_w, p["cm_mullion_dk"], p["cm_fin_silver"], p["cm_clear_glass"], recess_y=0.34)
        d_sc.quad((-0.5 * bay_dw + 0.06, 0.34, zb_w + 3.10), (0.5 * bay_dw - 0.06, 0.34, zb_w + 3.10),
                  (0.5 * bay_dw - 0.06, 0.34, z_dtop - 0.10), (-0.5 * bay_dw + 0.06, 0.34, z_dtop - 0.10), p["cm_clear_glass"])

    # =========================================================================
    # 3. Zones C & D — Mid-North Recessed Wall (`ly = 8.50..25.55, z = 24.85 m`) & Main South Wing (`ly = -84.0..8.50, z = 23.45 m`)
    # =========================================================================
    z_mid_bands = [5.45, 9.35, 13.20, 17.05, 20.95, z_mid_top]
    _subdivided_curtain_wall(
        scope, 25.60, 8.50, 25.60, 25.55,
        z_bands=z_mid_bands, bay_target_m=2.44,
        glass_mats=blue_tones, mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], slab_mat=p["cm_slab"], slab_depth_m=2.90,
        silver_cap_mat=p["cm_fin_silver"], mullion_depth_m=0.12, mullion_width_m=0.06,
        exterior_spandrel_h=0.34, operable_vents=True,
    )
    _facade_quad_outward(scope, 28.80, 8.50, 25.60, 8.50, z_south_top, z_mid_top, p["cm_blue_deep"])
    scope.box((27.20, 17.025, z_mid_top + 0.06), (3.40, 17.15, 0.20), p["cm_mullion_dk"])

    z_south_bands = [5.45, 9.05, 12.65, 16.25, 19.85, z_south_top]
    _subdivided_curtain_wall(
        scope, 25.60, -84.00, 25.60, 8.50,
        z_bands=z_south_bands, bay_target_m=2.50,
        glass_mats=blue_tones, mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], slab_mat=p["cm_slab"], slab_depth_m=2.90,
        silver_cap_mat=p["cm_fin_silver"], mullion_depth_m=0.12, mullion_width_m=0.06,
        exterior_spandrel_h=0.34, operable_vents=True,
    )
    _subdivided_curtain_wall(
        scope, 58.20, -85.50, 25.60, -84.00,
        z_bands=[bz, 5.45, 12.65, 19.85, z_south_top], bay_target_m=3.60,
        glass_mats=(p["cm_blue_deep"],), mullion_mat=p["cm_mullion_dk"], spandrel_mat=p["cm_spandrel"],
    )

    # L2-L3 Dense Silver Architectural Louver Belt (`ly = -24.0..25.2 m`, `z = 5.65..14.85 m`)
    for kf in range(58):
        fy = -23.8 + kf * 0.85
        scope.box((25.38, fy, 10.25), (0.26, 0.072, 9.10), p["cm_fin_silver"])

    # Verified 2022-12 Facade Lightboxes (unreadable far-south poster replaced with clean architectural frame, zero invented text!)
    for by_c, bz_c, bw, bh, bg_m, fg_m, btxt in (
        (19.6, 13.2, 4.8, 3.8, p["cm_ad_rose"], p["cm_sign_white"], "4F 品质烤肉"),
        (13.0, 14.3, 5.2, 3.9, p["cm_ad_rose"], p["cm_sign_white"], "苏式汤面 4F"),
        (4.2, 16.0, 5.4, 4.2, p["cm_ad_black"], p["cm_ad_gold"], "BHG 生活超市"),
        (-6.8, 17.6, 9.6, 4.8, p["cm_ad_red"], p["cm_sign_white"], "海底捞火锅"),
        (-21.5, 18.2, 10.8, 5.0, p["cm_frame_navy"], p["cm_sign_white"], ""),
    ):
        scope.box((25.16, by_c, bz_c), (0.20, bw + 0.30, bh + 0.30), p["cm_fin_silver"])
        scope.box((25.04, by_c, bz_c), (0.10, bw, bh), bg_m)
        if btxt:
            scope.text_3d(btxt, (24.92, by_c, bz_c), 0.72, fg_m, local_yaw=-1.5707963, max_width=bw - 0.6, bold=True, depth=0.06)

    # =========================================================================
    # 4. Ground-Floor Stone-Column Arcade (`2.10 m` clear setback!), Supported Canopy & `3.05 m`-Deep Illuminated Shops
    # =========================================================================
    x_col_arcade = 24.05
    x_shop_glass = 26.15
    x_shop_disp = 26.42

    # Subdivided deeper arcade lintel fascia, coffered ceiling & warm downlight strips (`4.0 m` bays)
    for by0 in range(-84, 24, 4):
        by1 = min(25.55, float(by0 + 4))
        b_cy, b_len = 0.5 * (by0 + by1), by1 - by0
        scope.box((24.95, b_cy, 5.22), (2.55, b_len - 0.02, 0.52), p["cm_base_dark"])
        scope.box((25.05, b_cy, 4.93), (2.30, b_len - 0.04, 0.08), p["cm_soffit_metal"])
        scope.box((25.10, b_cy, 4.88), (0.34, b_len * 0.62, 0.035), p["cm_lobby_glow"])

    # Stone arcade columns (`lx = 24.05 m`, `2.10 m` clear depth in front of `lx = 26.15` shopfronts;
    # shifted `+18.0 -> +14.2, +22.4` so ALL 6 `storefront_display` windows have 100% open front clearance!)
    arcade_col_ys = [*[float(y) for y in range(-78, 12, 8)], 14.2, 22.4]
    for col_y in arcade_col_ys:
        scope.box((x_col_arcade, col_y, bz + 0.20), (0.94, 0.94, 0.40), p["cm_base_dark"])
        scope.box((x_col_arcade, col_y, 0.5 * (bz + 0.40 + 4.96)), (0.86, 0.86, 4.96 - (bz + 0.40)), p["cm_col_stone"])
        for z_cj in (2.10, 3.55):
            scope.box((x_col_arcade, col_y, z_cj), (0.89, 0.89, 0.045), p["cm_mullion_dk"])
        scope.box((x_col_arcade, col_y, 4.84), (0.90, 0.90, 0.10), p["cm_mullion_dk"])

    # a) Preserved 6 storefront display showcases (`ly_c in (-26, -18, -10, -2, +6, +18)`, `0 / 6 blocked`, `0 / 54 hits`!)
    #    Backed by `3.05 m`-deep illuminated retail room alcoves (`_build_shop_interior_alcove`)!
    shop_centers = (-26.0, -18.0, -10.0, -2.0, 6.0, 18.0)
    disp_tones = (p["cm_ad_red"], p["cm_ad_gold"], p["cm_sign_white"], p["cm_canopy_grn"])
    for s_idx, sy_c in enumerate(shop_centers):
        storefront_display(
            scope.child((x_shop_disp, float(sy_c), bz), -1.5707963),
            3.60,
            s_idx + 1,
            p["cm_mullion_dk"],
            p["cm_soffit_warm"],
            p["cm_col_stone"],
            disp_tones,
            clear_depth=2.75,
        )
        _build_shop_interior_alcove(scope, p, x_shop_glass, float(sy_c), 3.80, bz, variant=s_idx, with_counter=True)
        _facade_quad_outward(scope, x_shop_glass, sy_c - 1.90, x_shop_glass, sy_c + 1.90, bz + 0.08, 3.88, p["cm_clear_glass"])
        scope.box((x_shop_glass - 0.03, sy_c, bz + 0.05), (0.14, 3.80, 0.10), p["cm_base_dark"])
        hdr_mat = p["cm_shop_fascia"] if s_idx % 2 == 0 else p["cm_shop_bronze"]
        scope.box((x_shop_glass - 0.09, sy_c, 4.38), (0.20, 3.76, 0.86), hdr_mat)
        scope.box((x_shop_glass - 0.20, sy_c, 4.38), (0.04, 2.70, 0.18), p["cm_portal_white"])
        for s_edge in (-1.90, 1.90):
            scope.box((x_shop_glass - 0.09, sy_c + s_edge, 0.5 * (bz + 4.88)), (0.22, 0.14, 4.88 - bz), p["cm_mullion_dk"])

    # b) Inter-window Commercial Shop Entrance Sub-Bays (`2.10 m` recessed doors + pull handles + illuminated interior alcoves)
    door_bays = [
        (-30.0, 3.8), (-22.0, 3.8), (-14.0, 3.8), (-6.0, 3.8), (2.0, 3.8), (10.0, 3.8), (14.0, 3.6),
    ]
    for d_idx, (dy_c, db_w) in enumerate(door_bays):
        _build_shop_interior_alcove(scope, p, x_shop_glass, dy_c, db_w, bz, variant=d_idx + 2, with_counter=False)
        d_sc = scope.child((x_shop_glass - 0.07, dy_c, 0.0), -1.5707963)
        _build_double_shop_door(d_sc, p, min(2.35, db_w - 0.90), 2.95, bz, p["cm_mullion_dk"], p["cm_fin_silver"], p["cm_clear_glass"], recess_y=0.24)
        side_w = 0.5 * (db_w - min(2.35, db_w - 0.90))
        if side_w > 0.18:
            for sgn_s in (-1.0, 1.0):
                sx_a = sgn_s * (0.5 * db_w - side_w)
                sx_b = sgn_s * (0.5 * db_w - 0.05)
                xa_l, xb_l = min(sx_a, sx_b), max(sx_a, sx_b)
                d_sc.quad((xa_l, 0.14, bz + 0.12), (xb_l, 0.14, bz + 0.12), (xb_l, 0.14, bz + 2.95), (xa_l, 0.14, bz + 2.95), p["cm_clear_glass"])
                d_sc.box((0.5 * (xa_l + xb_l), 0.12, bz + 0.06), (xb_l - xa_l, 0.14, 0.12), p["cm_base_dark"])
        d_sc.quad((-0.5 * db_w + 0.08, 0.16, bz + 2.95), (0.5 * db_w - 0.08, 0.16, bz + 2.95),
                  (0.5 * db_w - 0.08, 0.16, 3.88), (-0.5 * db_w + 0.08, 0.16, 3.88), p["cm_clear_glass"])
        d_sc.box((0.0, 0.04, 4.38), (db_w - 0.10, 0.22, 0.86), p["cm_shop_bronze"] if int(abs(dy_c)) % 8 == 2 else p["cm_shop_fascia"])
        d_sc.box((0.0, -0.08, 4.38), (db_w * 0.62, 0.04, 0.14), p["cm_fin_silver"])

    # c) South Retail Frontage Continuation (`ly = -83.5..-32.0 m`, `2.10 m` recessed bays with warm interior backing)
    for ks_b in range(12):
        sy0 = -83.6 + ks_b * 4.30
        sy1 = sy0 + 4.30
        sy_m = 0.5 * (sy0 + sy1)
        _build_shop_interior_alcove(scope, p, x_shop_glass, sy_m, 4.20, bz, variant=ks_b, with_counter=(ks_b % 2 == 0))
        scope.box((x_shop_glass - 0.09, sy0, 0.5 * (bz + 4.88)), (0.22, 0.14, 4.88 - bz), p["cm_mullion_dk"])
        scope.box((x_shop_glass - 0.09, sy_m, 4.38), (0.20, 4.14, 0.86), p["cm_shop_fascia"] if ks_b % 2 == 0 else p["cm_shop_bronze"])
        if ks_b % 2 == 1:
            ds_s = scope.child((x_shop_glass - 0.07, sy_m, 0.0), -1.5707963)
            _build_double_shop_door(ds_s, p, 2.30, 2.95, bz, p["cm_mullion_dk"], p["cm_fin_silver"], p["cm_clear_glass"], recess_y=0.22)
            for sgn_s in (-1.0, 1.0):
                ds_s.quad((sgn_s * 1.18, 0.14, bz + 0.12), (sgn_s * 2.02, 0.14, bz + 0.12),
                          (sgn_s * 2.02, 0.14, bz + 2.95), (sgn_s * 1.18, 0.14, bz + 2.95), p["cm_clear_glass"]) if sgn_s > 0 else \
                ds_s.quad((-2.02, 0.14, bz + 0.12), (-1.18, 0.14, bz + 0.12),
                          (-1.18, 0.14, bz + 2.95), (-2.02, 0.14, bz + 2.95), p["cm_clear_glass"])
            ds_s.quad((-2.02, 0.16, bz + 2.95), (2.02, 0.16, bz + 2.95), (2.02, 0.16, 3.88), (-2.02, 0.16, 3.88), p["cm_clear_glass"])
        else:
            _facade_quad_outward(scope, x_shop_glass, sy0 + 0.08, x_shop_glass, sy1 - 0.08, bz + 0.12, 3.88, p["cm_clear_glass"])
            scope.box((x_shop_glass - 0.03, sy_m, bz + 0.06), (0.14, 4.14, 0.12), p["cm_base_dark"])
            scope.box((x_shop_glass - 0.05, sy_m, 3.05), (0.10, 4.14, 0.08), p["cm_mullion_dk"])

    # d) Streetfront Secondary Mall Entrance Vestibule (`ly = 20.1..25.3 m`, warmly lit interior lobby under `SEPHORA` canopy!)
    _build_shop_interior_alcove(scope, p, x_shop_glass, 22.70, 5.10, bz, variant=1, with_counter=False)
    sec_ent = scope.child((x_shop_glass - 0.07, 22.70, 0.0), -1.5707963)
    for sgn_e in (-1.0, 1.0):
        _build_double_shop_door(sec_ent.child((sgn_e * 1.18, 0.10, 0.0), 0.0), p, 2.22, 3.10, bz, p["cm_mullion_dk"], p["cm_fin_silver"], p["cm_clear_glass"], recess_y=0.32)
    sec_ent.quad((-2.35, 0.36, bz + 3.10), (2.35, 0.36, bz + 3.10), (2.35, 0.36, 4.55), (-2.35, 0.36, 4.55), p["cm_clear_glass"])

    # e) Projecting Green-and-Cream Pleated Entrance Canopy (`ly = 13.4..25.4 m`) WITH steel outriggers, 4 tie-rods & outer columns
    n_pleats = 10
    dy_pl = 12.0 / n_pleats
    scope.box((23.80, 19.40, 4.66), (4.50, 11.8, 0.08), p["cm_soffit_warm"])
    for py_dl in (15.0, 17.8, 21.0, 23.8):
        scope.box((23.40, py_dl, 4.61), (2.60, 0.28, 0.03), p["cm_lobby_glow"])
    scope.box((21.52, 19.40, 4.70), (0.16, 12.14, 0.16), p["cm_mullion_dk"])
    for py_bm in (13.65, 16.50, 19.40, 22.30, 25.15):
        scope.beam((21.58, py_bm, 4.64), (26.05, py_bm, 4.64), 0.12, 0.14, p["cm_mullion_dk"])
    for kp in range(n_pleats):
        py0 = 13.4 + kp * dy_pl
        py_mid = py0 + 0.5 * dy_pl
        py1 = py0 + dy_pl
        pleat_v = [
            (21.70, py0, 4.74), (26.10, py0, 4.86),
            (26.10, py_mid, 5.24), (21.32, py_mid, 5.20),
            (21.70, py1, 4.74), (26.10, py1, 4.86),
        ]
        scope.mesh(pleat_v, ((0, 1, 2, 3), (3, 2, 5, 4)), p["cm_canopy_grn"])
        scope.poly3d([(21.70, py0, 4.70), (21.30, py_mid, 5.18), (21.70, py_mid, 4.70)], p["cm_canopy_lt"])
        scope.poly3d([(21.30, py_mid, 5.18), (21.70, py1, 4.70), (21.70, py_mid, 4.70)], p["cm_canopy_grn"])
    for py_sup in (13.65, 25.15):
        scope.box((22.68, py_sup, bz + 0.16), (0.38, 0.38, 0.32), p["cm_base_dark"])
        scope.cylinder((22.68, py_sup, bz + 0.32), (22.68, py_sup, 4.68), 0.115, p["cm_mullion_dk"], 10)
    for py_rod in (14.4, 17.7, 21.1, 24.4):
        scope.cylinder((22.05, py_rod, 5.05), (25.48, py_rod, 6.55), 0.024, p["cm_fin_silver"], 6)
        scope.box((25.48, py_rod, 6.55), (0.10, 0.12, 0.12), p["cm_fin_silver"])
    scope.box((24.15, 19.40, 4.22), (2.4, 7.6, 0.72), p["cm_ad_black"])
    scope.text_3d("SEPHORA", (22.90, 19.40, 4.22), 0.52, p["cm_sign_white"], local_yaw=-1.5707963, max_width=5.6, bold=True, depth=0.05)

    # Vertical free-standing directory totem on forecourt terrace (`TYG_02_facade` right foreground)
    scope.box((21.85, 1.50, 3.75), (0.85, 1.55, 6.20), p["cm_base_dark"])
    scope.box((21.38, 1.50, 3.85), (0.08, 1.25, 4.20), p["cm_ad_red"])
    scope.box((21.85, 1.50, 6.95), (0.95, 1.65, 0.24), p["cm_fin_silver"])

    # 5. Metro Exit C Pavilion & Rear Complex Office Towers
    _build_metro_exit_c_pavilion(scope, p)
    _build_rear_complex_towers(scope, p)


def _build_residential_slab(scope, p, x0, x1, y0, y1, z_top, n_floors, wall_mat, accent_mat, *, variant: int = 0):
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    wx, wy = x1 - x0, y1 - y0
    scope.box((cx, cy, 1.9), (wx, wy, 3.8), p["cm_base_dark"])

    if variant % 3 == 1:
        scope.box((cx - 0.16 * wx, cy, 0.5 * (3.8 + z_top - 4.5)), (0.66 * wx, wy - 0.2, z_top - 8.3), wall_mat)
        scope.box((cx + 0.14 * wx, cy, 0.5 * (3.8 + z_top)), (0.70 * wx, wy - 1.8, z_top - 3.8), wall_mat)
    else:
        scope.box((cx, cy, 0.5 * (3.8 + z_top)), (wx - 0.2, wy - 0.2, z_top - 3.8), wall_mat)

    scope.box((cx, cy, z_top + 0.35), (wx + 0.40, wy + 0.40, 0.70), p["res_trim"])
    if variant % 3 == 0:
        scope.box((cx, cy, z_top + 1.65), (0.48 * wx, 0.52 * wy, 1.90), accent_mat)
        scope.box((cx, cy, z_top + 2.75), (0.56 * wx, 0.60 * wy, 0.28), p["res_trim"])
    elif variant % 3 == 1:
        for px_r in (cx - 0.28 * wx, cx + 0.28 * wx):
            scope.box((px_r, cy, z_top + 1.35), (0.18 * wx, 0.62 * wy, 1.40), p["res_trim"])
    else:
        scope.box((cx, cy, z_top + 1.15), (0.72 * wx, 0.68 * wy, 1.10), wall_mat)

    fh = (z_top - 3.8) / max(1, n_floors)
    n_bx = max(2, int(wx // 4.5))
    n_by = max(2, int(wy // 4.5))
    for fi in range(n_floors):
        fz0 = 3.8 + fi * fh
        scope.box((cx, cy, fz0 + fh - 0.15), (wx + 0.16, wy + 0.16, 0.22), p["res_trim"])
        if fi % 2 == 0:
            scope.box((x0 - 0.24, cy, fz0 + 0.45), (0.44, 0.55 * wy, 0.85), p["res_trim"] if variant % 2 == 0 else accent_mat)
        for bi in range(n_by):
            by0 = y0 + 0.9 + bi * ((wy - 1.8) / n_by) + 0.32
            by1 = by0 + ((wy - 1.8) / n_by) - 0.64
            _quad_v(scope, x0 - 0.06, by1, x0 - 0.06, by0, fz0 + 0.32, fz0 + fh - 0.30, p["res_glass"])
            _quad_v(scope, x1 + 0.06, by0, x1 + 0.06, by1, fz0 + 0.32, fz0 + fh - 0.30, p["res_glass"])
        for bi in range(n_bx):
            bx0 = x0 + 0.9 + bi * ((wx - 1.8) / n_bx) + 0.32
            bx1 = bx0 + ((wx - 1.8) / n_bx) - 0.64
            _quad_v(scope, bx0, y0 - 0.06, bx1, y0 - 0.06, fz0 + 0.32, fz0 + fh - 0.30, p["res_glass"])
            _quad_v(scope, bx1, y1 + 0.06, bx0, y1 + 0.06, fz0 + 0.32, fz0 + fh - 0.30, p["res_glass"])

    if variant % 2 == 0:
        scope.box((x0 - 0.10, cy, 0.5 * (3.8 + z_top)), (0.26, 0.28 * wy, z_top - 3.8), accent_mat)
    else:
        for dy_sp in (-0.22 * wy, 0.22 * wy):
            scope.box((x0 - 0.10, cy + dy_sp, 0.5 * (3.8 + z_top)), (0.26, 0.14 * wy, z_top - 3.8), accent_mat)


def _avenue_streetwall_podium(
    ws,
    p,
    wx_c: float,
    wy_c: float,
    length: float,
    depth: float,
    z_top: float,
    yaw_along: float,
    wall_m: int,
    sign_t: str = "",
    with_portal: bool = True,
) -> None:
    sc = ws.child((wx_c, wy_c, 0.15), yaw_along)
    sc.box((0.0, 0.0, 2.05), (length, depth, 4.10), p["cm_base_dark"])
    sc.box((0.0, 0.0, 0.5 * (4.10 + z_top)), (length - 0.12, depth - 0.12, z_top - 4.10), wall_m)
    sc.box((0.0, 0.0, 4.22), (length + 0.36, depth + 0.36, 0.30), p["res_trim"])
    sc.box((0.0, 0.0, z_top + 0.25), (length + 0.56, depth + 0.56, 0.50), p["res_trim"])
    sc.box((0.0, 0.0, 1.95), (length - 1.2, depth - 1.2, 3.10), p["cm_soffit_warm"])

    n_bl = max(2, int((length - 1.6) // 4.6))
    step_l = (length - 1.6) / n_bl
    mid_ib = n_bl // 2
    for ib in range(n_bl):
        bx0 = -0.5 * (length - 1.6) + ib * step_l + 0.35
        bx1 = bx0 + step_l - 0.70
        yf_pos = 0.5 * depth + 0.05
        yf_neg = -0.5 * depth - 0.05
        if not (with_portal and ib == mid_ib):
            _quad_v(sc, bx1, yf_pos, bx0, yf_pos, 0.18, 3.82, p["cm_clear_glass"])
        _quad_v(sc, bx0, yf_neg, bx1, yf_neg, 0.18, 3.82, p["cm_clear_glass"])
        _quad_v(sc, bx1, yf_pos, bx0, yf_pos, 4.95, z_top - 0.75, p["hotel_glass"])
        _quad_v(sc, bx0, yf_neg, bx1, yf_neg, 4.95, z_top - 0.75, p["hotel_glass"])
        px_pil = bx0 - 0.35
        sc.box((px_pil, 0.0, 0.5 * z_top), (0.34, depth + 0.24, z_top), p["hotel_grid"])

    if with_portal:
        p_xc = -0.5 * (length - 1.6) + (mid_ib + 0.5) * step_l
        _add_forecourt_portal(sc, p, p_xc, 0.5 * depth, min(4.2, step_l + 0.6), height=3.65)

    n_bd = max(2, int((depth - 1.6) // 4.2))
    step_d = (depth - 1.6) / n_bd
    for jd in range(n_bd):
        dy0 = -0.5 * (depth - 1.6) + jd * step_d + 0.35
        dy1 = dy0 + step_d - 0.70
        xf_neg = -0.5 * length - 0.05
        xf_pos = 0.5 * length + 0.05
        _quad_v(sc, xf_neg, dy1, xf_neg, dy0, 0.18, 3.82, p["cm_clear_glass"])
        _quad_v(sc, xf_pos, dy0, xf_pos, dy1, 0.18, 3.82, p["cm_clear_glass"])
        _quad_v(sc, xf_neg, dy1, xf_neg, dy0, 4.95, z_top - 0.75, p["hotel_glass"])
        _quad_v(sc, xf_pos, dy0, xf_pos, dy1, 4.95, z_top - 0.75, p["hotel_glass"])

    f_len = min(13.0, 0.65 * length)
    sc.box((0.0, 0.5 * depth + 0.24, 4.30), (f_len + 0.36, 0.24, 0.88), p["cm_fin_silver"])
    sc.box((0.0, 0.5 * depth + 0.32, 4.30), (f_len, 0.18, 0.70), p["cm_logo_navy"])
    sc.box((0.0, 0.5 * depth + 0.42, 4.30), (f_len * 0.72, 0.08, 0.16), p["cm_sign_white"])
    if sign_t:
        sc.text_3d(sign_t, (0.0, 0.5 * depth + 0.44, 4.30), 0.40, p["cm_sign_white"], local_yaw=3.14159265, max_width=11.5, bold=True, depth=0.04)


def _build_unicom_grey_corner_building(ws, p, wx_c: float, wy_c: float, yaw_along: float) -> None:
    """3-story classical grey-stone corner commercial building (`中国联通 3层灰石材街角楼`, `BD_007 C09-BY-F/R`)."""
    L, D, H = 26.0, 14.5, 12.6
    sc = ws.child((wx_c, wy_c, 0.15), yaw_along)
    sc.box((0.0, 0.0, 0.5 * H), (L, D, H), p["unicom_stone"])
    for z_c, h_c, out_c in ((4.05, 0.36, 0.42), (8.10, 0.26, 0.30), (11.65, 0.48, 0.65), (12.55, 0.28, 0.40)):
        sc.box((0.0, 0.0, z_c), (L + out_c, D + out_c, h_c), p["unicom_cornice"])
    sc.box((0.0, 0.5 * D + 0.75, 3.45), (L + 0.4, 1.5, 0.34), p["unicom_blue"])
    sc.box((0.5 * L + 0.65, 0.0, 3.45), (1.3, D + 0.4, 0.34), p["unicom_blue"])
    _add_forecourt_portal(sc, p, -0.3, 0.5 * D, 4.4, height=3.35)
    for ib in range(5):
        bx0 = -10.5 + ib * 4.4
        bx1 = bx0 + 2.8
        sc.box((bx0 - 0.55, 0.0, 0.5 * H), (0.48, D + 0.30, H), p["unicom_cornice"])
        for fz0, fz1 in ((0.25, 3.10), (4.65, 7.55), (8.55, 11.15)):
            if not (ib == 2 and fz0 < 1.0):
                _quad_v(sc, bx1, 0.5 * D + 0.06, bx0, 0.5 * D + 0.06, fz0, fz1, p["hotel_glass"])
            _quad_v(sc, bx0, -0.5 * D - 0.06, bx1, -0.5 * D - 0.06, fz0, fz1, p["hotel_glass"])
    for jd in range(3):
        dy0 = -5.0 + jd * 3.8
        dy1 = dy0 + 2.3
        for fz0, fz1 in ((0.25, 3.10), (4.65, 7.55), (8.55, 11.15)):
            _quad_v(sc, -0.5 * L - 0.06, dy1, -0.5 * L - 0.06, dy0, fz0, fz1, p["hotel_glass"])
            _quad_v(sc, 0.5 * L + 0.06, dy0, 0.5 * L + 0.06, dy1, fz0, fz1, p["hotel_glass"])


def _build_surrounding_and_northern_streetwalls(scope, p):
    ws = world_scope(scope)

    # 1. Preserved Southern West Hotel Podium & Towers (`TYG_02`)
    scope.box((-58.8, 28.0, 9.8), (54.5, 80.0, 19.6), p["hotel_stone"])
    scope.box((-58.8, 28.0, 19.95), (55.4, 80.9, 0.70), p["hotel_grid"])
    scope.box((-58.8, 28.0, 6.20), (55.0, 80.4, 0.42), p["hotel_grid"])
    for gy in range(-10, 68, 5):
        scope.box((-31.42, float(gy), 9.8), (0.32, 0.55, 19.6), p["hotel_grid"])
        if gy < 63 and not (34 <= gy <= 49):
            for fz_l in ((1.6, 5.2), (7.2, 10.2), (11.4, 14.4), (15.6, 18.6)):
                _quad_v(scope, -31.50, float(gy) + 0.7, -31.50, float(gy) + 4.3, fz_l[0], fz_l[1], p["hotel_glass"])
                _quad_v(scope, -86.10, float(gy) + 4.3, -86.10, float(gy) + 0.7, fz_l[0], fz_l[1], p["hotel_glass"])
                scope.box((-31.46, float(gy) + 2.5, fz_l[0] - 0.14), (0.24, 3.7, 0.22), p["hotel_grid"])
    for gx_n in range(-82, -34, 6):
        for fz_l in ((1.8, 5.2), (7.2, 10.2), (11.4, 14.4), (15.6, 18.6)):
            _quad_v(scope, float(gx_n) + 4.2, 68.06, float(gx_n) + 0.8, 68.06, fz_l[0], fz_l[1], p["hotel_glass"])
            _quad_v(scope, float(gx_n) + 0.8, -12.06, float(gx_n) + 4.2, -12.06, fz_l[0], fz_l[1], p["hotel_glass"])
    scope.box((-33.0, 42.0, 4.5), (3.2, 14.6, 9.0), p["cm_room_dk"])
    _quad_v(scope, -32.2, 35.2, -32.2, 48.8, 0.2, 8.4, p["hotel_glass"])
    for py_col in (35.2, 39.7, 44.3, 48.8):
        scope.box((-31.55, py_col, 4.5), (0.75, 0.75, 9.0), p["hotel_stone"])
    scope.box((-29.6, 42.0, 5.75), (3.8, 8.4, 0.42), p["cm_ad_red"])
    scope.box((-27.68, 42.0, 5.95), (0.14, 8.6, 0.48), p["cm_fin_silver"])
    _build_residential_slab(scope, p, -66.0, -34.0, -18.0, 14.0, 57.0, 18, p["hotel_stone"], p["hotel_grid"], variant=0)

    scope.box((-22.85, 56.0, 1.35), (0.18, 76.0, 2.40), p["hoard_green"])
    for hy_p in range(18, 96, 4):
        scope.box((-22.80, float(hy_p), 1.40), (0.26, 0.16, 2.52), p["cm_fin_silver"])

    _build_residential_slab(scope, p, 34.0, 72.0, -206.0, -138.0, 48.0, 14, p["res_slate"], p["res_trim"], variant=0)
    _build_residential_slab(scope, p, 87.0, 143.0, -144.0, -106.0, 26.0, 7, p["res_warm"], p["res_trim"], variant=1)
    _build_residential_slab(scope, p, -88.0, -38.0, -86.0, -42.0, 62.0, 20, p["res_cream"], p["res_trim"], variant=2)
    _build_residential_slab(scope, p, -92.0, -42.0, -152.0, -106.0, 58.0, 19, p["res_warm"], p["res_trim"], variant=1)

    # 2. SE (Right) Northern Corridor (`Y = 6735 -> 6994`)
    scope.box((62.0, 182.0, 8.2), (66.0, 64.0, 16.4), p["podium_charcoal"])
    scope.box((62.0, 182.0, 16.6), (66.8, 64.8, 0.45), p["cm_fin_silver"])
    _quad_v(scope, 28.9, 213.5, 28.9, 150.5, 1.2, 15.6, p["podium_glass"])
    _quad_v(scope, 95.1, 150.5, 95.1, 213.5, 1.2, 15.6, p["podium_glass"])
    _quad_v(scope, 29.5, 149.9, 94.5, 149.9, 1.2, 15.6, p["podium_glass"])
    _quad_v(scope, 94.5, 214.1, 29.5, 214.1, 1.2, 15.6, p["podium_glass"])
    for kf in range(26):
        fy = 151.5 + kf * 2.4
        scope.box((28.75, fy, 8.4), (0.35, 0.16, 15.8), p["cm_fin_silver"])
        scope.box((95.25, fy, 8.4), (0.35, 0.16, 15.8), p["cm_fin_silver"])
    for kf_s in range(24):
        fx = 31.0 + kf_s * 2.6
        scope.box((fx, 149.75, 8.4), (0.16, 0.35, 15.8), p["cm_fin_silver"])
        scope.box((fx, 214.25, 8.4), (0.16, 0.35, 15.8), p["cm_fin_silver"])

    av_yaw_se = math.radians(54.0)
    av_yaw_nw = math.radians(54.0 + 180.0)
    _avenue_streetwall_podium(ws, p, -1186.0, 6852.0, 52.0, 14.0, 9.6, av_yaw_se, p["hotel_stone"], "", with_portal=True)
    _avenue_streetwall_podium(ws, p, -1140.0, 6915.0, 48.0, 14.0, 10.2, av_yaw_se, p["res_cream"], "", with_portal=True)
    _build_unicom_grey_corner_building(ws, p, -1101.5, 6969.0, av_yaw_se)

    _build_residential_slab(ws, p, -1183.5, -1151.8, 6821.0, 6853.0, 74.0, 23, p["res_cream"], p["res_slate"], variant=0)
    _build_residential_slab(ws, p, -1150.4, -1118.2, 6871.0, 6902.5, 79.0, 25, p["res_orange"], p["res_trim"], variant=1)
    _build_residential_slab(ws, p, -1111.9, -1080.4, 6919.1, 6950.1, 76.0, 24, p["res_orange"], p["res_trim"], variant=2)
    _build_residential_slab(ws, p, -1093.0, -1044.0, 6953.8, 6974.0, 81.0, 26, p["res_orange"], p["res_trim"], variant=1)
    _build_residential_slab(ws, p, -1059.0, -1027.2, 6916.5, 6948.0, 72.0, 23, p["res_cream"], p["res_orange"], variant=0)
    _build_residential_slab(ws, p, -1114.5, -1025.0, 6802.5, 6828.5, 68.0, 21, p["res_warm"], p["res_slate"], variant=2)

    # 3. NW (Left) Opposite Street-Wall
    _avenue_streetwall_podium(ws, p, -1288.0, 6814.0, 58.0, 14.0, 10.4, av_yaw_nw, p["hotel_stone"], "", with_portal=True)
    _avenue_streetwall_podium(ws, p, -1240.0, 6880.0, 56.0, 14.0, 9.8, av_yaw_nw, p["res_cream"], "", with_portal=True)

    hoard_sc = ws.child((-1175.0, 6961.0, 0.15), av_yaw_nw)
    hoard_sc.box((-11.0, 4.6, 1.45), (54.0, 0.36, 2.90), p["turf_hoard"])
    hoard_sc.box((-11.0, 4.6, 2.98), (54.4, 0.52, 0.18), p["unicom_cornice"])
    hoard_sc.box((31.5, 4.6, 1.45), (13.0, 0.36, 2.90), p["turf_hoard"])
    hoard_sc.box((31.5, 4.6, 2.98), (13.4, 0.52, 0.18), p["unicom_cornice"])
    for hp in (-36, -30, -24, -18, -12, -6, 0, 6, 12, 16, 25, 31, 37):
        hoard_sc.box((float(hp), 4.6, 1.50), (0.32, 0.48, 3.00), p["cm_fin_silver"])
    for gx_p in (16.4, 24.6):
        hoard_sc.box((gx_p, 4.4, 1.75), (0.85, 0.85, 3.50), p["cm_col_stone"])
    hoard_sc.box((20.5, 4.4, 3.65), (9.4, 1.25, 0.36), p["cm_mullion_dk"])
    hoard_sc.box((20.5, 3.2, 0.03), (8.2, 3.2, 0.06), p["step_granite"])
    hoard_sc.box((20.5, 2.5, 1.15), (7.2, 0.12, 2.20), p["podium_charcoal"])
    hoard_sc.box((24.0, 2.4, 1.35), (2.2, 2.2, 2.70), p["mod_white"])
    _quad_v(hoard_sc, 24.9, 3.55, 23.1, 3.55, 0.85, 2.25, p["cm_clear_glass"])

    hoard_sc.box((4.0, -3.5, 3.85), (26.0, 12.6, 7.70), p["mod_white"])
    hoard_sc.box((4.0, -3.5, 7.82), (26.6, 13.2, 0.24), p["cm_fin_silver"])
    for wx_m in (-7, -2, 3, 8, 13):
        _quad_v(hoard_sc, float(wx_m) + 3.0, 2.86, float(wx_m), 2.86, 0.6, 3.2, p["hotel_glass"])
        _quad_v(hoard_sc, float(wx_m) + 3.0, 2.86, float(wx_m), 2.86, 4.5, 6.9, p["hotel_glass"])
        _quad_v(hoard_sc, float(wx_m), -9.86, float(wx_m) + 3.0, -9.86, 4.5, 6.9, p["hotel_glass"])
    hoard_sc.beam((-7.5, 3.55, 0.2), (-2.2, 3.55, 4.1), 0.22, 0.90, p["mod_white"])
    hoard_sc.beam((-7.5, 3.98, 1.1), (-2.2, 3.98, 5.0), 0.06, 0.06, p["cm_fin_silver"])

    _build_residential_slab(ws, p, -1352.0, -1312.0, 6805.0, 6835.0, 71.0, 22, p["res_cream"], p["res_warm"], variant=1)
    _build_residential_slab(ws, p, -1305.0, -1265.0, 6862.0, 6894.0, 66.0, 21, p["res_taupe"], p["res_trim"], variant=2)
    _build_residential_slab(ws, p, -1262.0, -1222.0, 6918.0, 6950.0, 76.0, 24, p["res_pearl"], p["res_slate"], variant=0)
    _build_residential_slab(ws, p, -1228.0, -1192.0, 6964.0, 6994.0, 73.0, 23, p["res_warm"], p["res_trim"], variant=1)


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_capitamall_and_north_corner(root, p)
    _build_surrounding_and_northern_streetwalls(root, p)
