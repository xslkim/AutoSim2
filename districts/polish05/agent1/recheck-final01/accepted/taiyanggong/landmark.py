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
        "hotel_stone": ir.mat("TYG_L_LeftStone", "#CFC9BD", kind="plain", rough=0.62),
        "hotel_grid": ir.mat("TYG_L_LeftPilaster", "#A7A093", kind="plain", rough=0.58),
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
    exact_bays: int | None = None,
) -> None:
    """Build a multi-tier, per-bay subdivided glass curtain wall with floor spandrel bands, slabs & vent frames."""
    seg_len = math.hypot(xb - xa, yb - ya)
    if seg_len < 0.2 or len(z_bands) < 2:
        return
    gmats = (glass_mats,) if isinstance(glass_mats, int) else tuple(glass_mats)
    ux, uy = (xb - xa) / seg_len, (yb - ya) / seg_len
    nx_out, ny_out = -uy, ux
    nx_in, ny_in = uy, -ux
    n_bays = exact_bays if (exact_bays is not None and exact_bays >= 1) else max(1, int(round(seg_len / max(0.75, bay_target_m))))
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
    """`P10` + `P16` + Round 4 Group 4 (`Q35-CE-F/R`, `Eval_CE_F/R`, `Q01-C09-R`, `C09-KD-R` 5-station reconciliation):
    1) Street-Corner Municipal/Ventilation Kiosk (`(24.60, 75.80, z=0.16..2.88 m)`): triangulated along the `Q01-C09-R` /
       `C09-KD-R` street-corner sightline so `V1` stone mega-column & the 5-bay white curved-arch bicycle canopy
       (`(36.10, 68.35)`) remain 100% unobstructed in `Eval_CE_F` and `Q35-CE-F`!
    2) Calibrated Two-Tier `地铁太阳宫站 C口` (`M-C`) Glass Pavilion (`(49.65, 69.32)`, `10.20 m × 4.86 m`):
       - NW (`-X`) lower 7-bay dark-steel green-tinted glass tail cabin (`7.35 m` long, `H_tail = 3.16 m`, slim `0.15 m` roof
         overhang + 7 internal roof purlins) + adjacent compact low black switchgear box (`(43.25, 70.15)`),
       - SE (`+X`) raised thick-grey-frame sole entrance headhouse (`2.85 m` long, `H_head = 3.86 m`, `0.45 m`-thick
         overhanging flat dark-grey canopy with light silver-grey metallic underside soffit & warm linear downlight,
         3-sided rooftop navy-blue `地铁太阳宫站 C口` framed lightboxes, `C` plaques, 3-step `0.32 m` plinth & bollards),
       - Interior left 9-step granite staircase + central dividing wall + right descending escalator with **BOTH sides
         (`扶梯两侧`)** equipped with brushed-stainless deck skirtings, sloped tempered-glass balustrades, and black
         curved-newel moving handrail loops descending **from SE (`+X`) to NW (`-X`)**!
    """
    zb = 0.16
    yaw = math.atan2(-2.50, 27.15)  # `-5.26 deg` parallel to NE High Wing `V1..V2` & `太阳宫南街`

    # A) Street-Corner Silver-Grey Kiosk (`(24.60, 75.80)`: clear of `V1` in `Eval_CE_F` while matching `C09-KD-R` & `Q01-C09-R`!)
    vk = scope.child((24.60, 75.80, zb), yaw)
    vk.box((0.0, 0.0, 0.06), (3.04, 2.16, 0.12), p["step_granite"])
    vk.box((0.0, 0.0, 1.38), (2.86, 1.98, 2.52), p["metro_grey"])
    vk.box((0.0, 0.0, 2.70), (3.02, 2.14, 0.13), p["podium_charcoal"])
    for zv_l in (0.88, 1.62, 2.26):
        vk.box((0.0, 1.00, zv_l), (2.46, 0.03, 0.05), p["cm_mullion_dk"])
        vk.box((0.0, -1.00, zv_l), (2.46, 0.03, 0.05), p["cm_mullion_dk"])
        vk.box((-1.44, 0.0, zv_l), (0.03, 1.62, 0.05), p["cm_mullion_dk"])
    # Compact low matte-black switchgear cabinet immediately at Exit C's NW tail (`Q35-CE-F` `u=0.490..0.532` & `Q35-CE-R` `u=0.415..0.468`)
    vk2 = scope.child((43.25, 70.15, zb), yaw)
    vk2.box((0.0, 0.0, 0.05), (2.36, 1.54, 0.10), p["step_granite"])
    vk2.box((0.0, 0.0, 0.88), (2.24, 1.44, 1.56), p["cm_ad_black"])
    vk2.box((0.0, 0.0, 1.70), (2.36, 1.56, 0.08), p["podium_charcoal"])

    # B) 5-Bay White Curved-Arch Non-Motorized Bicycle Parking Canopy (`Q35-CE-F` `u=0.538..0.990`, between `V1` & Exit C)
    bs = scope.child((36.10, 68.35, zb), yaw)
    bs_len, bs_w, bs_h = 10.20, 2.56, 2.40
    n_bs = 5
    dx_bs = bs_len / n_bs
    for kb_s in range(n_bs + 1):
        xb_p = -0.5 * bs_len + kb_s * dx_bs
        for sgn_by in (-1.0, 1.0):
            bs.cylinder((xb_p, sgn_by * 0.5 * bs_w, 0.0), (xb_p, sgn_by * 0.5 * bs_w, bs_h - 0.16), 0.042, p["podium_charcoal"], 6)
        if kb_s < n_bs:
            xc_b = xb_p + 0.5 * dx_bs
            # White segmented curved-arch roof canopy (`3`-facet barrel vault) + white fence rail & vertical pickets
            bs.quad((xb_p, -0.56 * bs_w, bs_h - 0.18), (xb_p + dx_bs, -0.56 * bs_w, bs_h - 0.18),
                    (xb_p + dx_bs, -0.18 * bs_w, bs_h + 0.04), (xb_p, -0.18 * bs_w, bs_h + 0.04), p["mod_white"])
            bs.box((xc_b, 0.0, bs_h + 0.05), (dx_bs, 0.38 * bs_w, 0.05), p["mod_white"])
            bs.quad((xb_p, 0.18 * bs_w, bs_h + 0.04), (xb_p + dx_bs, 0.18 * bs_w, bs_h + 0.04),
                    (xb_p + dx_bs, 0.56 * bs_w, bs_h - 0.18), (xb_p, 0.56 * bs_w, bs_h - 0.18), p["mod_white"])
            bs.beam((xb_p, 0.5 * bs_w, 1.02), (xb_p + dx_bs, 0.5 * bs_w, 1.02), 0.038, 0.045, p["cm_fin_silver"])
            bs.beam((xb_p, 0.5 * bs_w, 0.22), (xb_p + dx_bs, 0.5 * bs_w, 0.22), 0.032, 0.035, p["cm_fin_silver"])

    # C) Two-Tier `地铁太阳宫站 C口` (`M-C`) Glass Pavilion at `(49.35, 68.78)` (`Q35-CE-F/R` & `Q35-EL-F` ground truth!):
    #    Round 5 Group 4: Crisp brushed-silver canopy corner drip fascia (`C口靠街檐角`), full-width navy-blue subway header +
    #    street-side projecting flag sign, 2-transom dark-steel glass side panels with `0.36 m` stainless kick-plates (`侧板`),
    #    light-granite raised perimeter plinth (`基座`), and 3-step granite entrance threshold (`阶梯`) with central assist rail!
    mx, my = 49.35, 68.78
    W_x, L_y = 10.20, 4.78
    hx, hy = 0.5 * W_x, 0.5 * L_y
    x_step = 2.15  # `-hx .. x_step` (`7.25 m`) = NW 7-bay lower glass tail (`H_tail=3.18`); `x_step .. +hx` (`2.95 m`) = SE raised portal (`H_head=3.94`)
    H_tail, H_head = 3.18, 3.94
    ms = scope.child((mx, my, zb), yaw)

    # 1) Light-granite raised perimeter plinth (`基座`, `kerb_h = 0.36 m`, high contrast against dark pavement!) + SE 3-step granite threshold (`阶梯`)
    kerb_h = 0.36
    ms.box((-0.18, 0.0, 0.045), (W_x + 0.72, L_y + 0.52, 0.09), p["step_granite"])
    for ks_e in range(3):
        sx_e = hx + 0.18 + ks_e * 0.34
        sh_e = kerb_h * (1.0 - ks_e / 3.15)
        ms.box((sx_e, 0.0, 0.5 * sh_e), (0.36, L_y + 0.22, sh_e), p["cm_col_stone"] if ks_e % 2 == 0 else p["step_granite"])
    # Central stainless entry assist handrail on the 3-step threshold + 4 yellow-black safety bollards
    ms.beam((hx + 0.05, -0.07, kerb_h + 0.88), (hx + 1.02, -0.07, 0.88), 0.042, 0.042, p["cm_fin_silver"])
    for kx_hr in (hx + 0.12, hx + 0.96):
        ms.cylinder((kx_hr, -0.07, 0.08), (kx_hr, -0.07, (kerb_h if kx_hr < hx + 0.5 else 0.08) + 0.86), 0.022, p["cm_fin_silver"], 6)
    for ky_mb in (-1.64, -0.56, 0.56, 1.64):
        ms.cylinder((hx + 1.26, ky_mb, 0.02), (hx + 1.26, ky_mb, 0.74), 0.048, p["cm_ad_gold"], 8)
        ms.cylinder((hx + 1.26, ky_mb, 0.52), (hx + 1.26, ky_mb, 0.60), 0.051, p["cm_ad_black"], 8)
    for sgn_y in (-1.0, 1.0):
        ms.box((-0.24, sgn_y * (hy - 0.12), 0.5 * kerb_h), (W_x - 0.48, 0.24, kerb_h), p["cm_col_stone"])
        ms.box((-0.24, sgn_y * (hy - 0.12), kerb_h + 0.025), (W_x - 0.42, 0.28, 0.05), p["step_granite"])
        # `0.26 m` brushed stainless-steel lower kick-plate along exterior side panels (`侧板踢脚带`)
        ms.box((-0.24, sgn_y * (hy - 0.08), kerb_h + 0.17), (W_x - 0.52, 0.14, 0.24), p["metro_grey"])
    ms.box((-hx + 0.12, 0.0, 0.5 * kerb_h), (0.24, L_y - 0.32, kerb_h), p["cm_col_stone"])
    ms.box((-hx + 0.09, 0.0, kerb_h + 0.17), (0.14, L_y - 0.36, 0.24), p["metro_grey"])

    # 2) NW Lower 7-Bay Dark-Steel Green-Tinted Glass Tail Cabin (`x = -hx .. x_step`, `z = 0.60..H_tail`, 2 horizontal transoms!)
    z_g0, z_tr_m, z_tr_t, z_gt1 = kerb_h + 0.29, 1.48, 2.34, H_tail - 0.14
    n_tail_bays = 7
    dx_tb = (x_step - (-hx + 0.16)) / n_tail_bays
    for sgn_y in (-1.0, 1.0):
        yw = sgn_y * (hy - 0.08)
        for z_rail in (z_tr_m, z_tr_t):
            ms.box((0.5 * (-hx + 0.16 + x_step), yw, z_rail), (x_step - (-hx + 0.16), 0.11, 0.065), p["podium_charcoal"])
        for kb in range(n_tail_bays + 1):
            xa_b = -hx + 0.16 + kb * dx_tb
            ms.box((xa_b, yw, 0.5 * (kerb_h + z_gt1)), (0.095, 0.13, z_gt1 - kerb_h), p["podium_charcoal"])
            if sgn_y > 0 and 0 < kb < n_tail_bays:
                ms.beam((xa_b, -hy + 0.14, z_gt1 - 0.03), (xa_b, hy - 0.14, z_gt1 - 0.03), 0.07, 0.08, p["podium_charcoal"])
            if kb < n_tail_bays:
                xb_b = xa_b + dx_tb
                for za_p, zb_p in ((z_g0, z_tr_m - 0.035), (z_tr_m + 0.035, z_tr_t - 0.035), (z_tr_t + 0.035, z_gt1)):
                    if sgn_y > 0:
                        _quad_v(ms, xb_b - 0.04, yw, xa_b + 0.04, yw, za_p, zb_p, p["cm_canopy_glass"])
                    else:
                        _quad_v(ms, xa_b + 0.04, yw, xb_b - 0.04, yw, za_p, zb_p, p["cm_canopy_glass"])
    # NW (`-X`) closed 4-bay glass rear wall
    xw_nw = -hx + 0.08
    for z_rail in (z_tr_m, z_tr_t):
        ms.box((xw_nw, 0.0, z_rail), (0.11, L_y - 0.24, 0.065), p["podium_charcoal"])
    dy_nw = (L_y - 0.32) / 4.0
    for kr in range(5):
        yr_p = -hy + 0.16 + kr * dy_nw
        ms.box((xw_nw, yr_p, 0.5 * (kerb_h + z_gt1)), (0.13, 0.09, z_gt1 - kerb_h), p["podium_charcoal"])
        if kr < 4:
            for za_p, zb_p in ((z_g0, z_tr_m - 0.035), (z_tr_m + 0.035, z_tr_t - 0.035), (z_tr_t + 0.035, z_gt1)):
                _quad_v(ms, xw_nw, yr_p + dy_nw - 0.04, xw_nw, yr_p + 0.04, za_p, zb_p, p["cm_canopy_glass"])
    # NW tail overhanging dark roof (`H_tail = 3.18 m`) with crisp `0.065 m` brushed-silver perimeter drip edge
    tail_cx, tail_wx = 0.5 * (-hx + x_step), x_step - (-hx)
    ms.box((tail_cx - 0.12, 0.0, H_tail - 0.06), (tail_wx + 0.36, L_y + 0.44, 0.16), p["podium_charcoal"])
    ms.box((tail_cx - 0.12, 0.0, H_tail + 0.035), (tail_wx + 0.42, L_y + 0.50, 0.065), p["cm_fin_silver"])

    # 3) SE (`+X`) Raised Glazed-Steel Open Portal Headhouse (`x = x_step .. +hx`, `H_head = 3.94 m`, `Q35-CE-R` `u=0.203..0.468`)
    head_cx, head_wx = 0.5 * (x_step + hx), hx - x_step
    for sgn_y in (-1.0, 1.0):
        # Crisp dark-charcoal + brushed-silver corner portal columns (slimmer `0.42 × 0.46 m` so side glass stays wide open!)
        ms.box((hx - 0.21, sgn_y * (hy - 0.24), 0.5 * (kerb_h + H_head - 0.46)), (0.42, 0.48, H_head - 0.46 - kerb_h), p["metro_grey"])
        ms.box((hx + 0.01, sgn_y * (hy - 0.24), 2.12), (0.04, 0.34, 0.46), p["cm_sign_white"])
        ms.box((hx + 0.026, sgn_y * (hy - 0.24), 2.20), (0.03, 0.24, 0.24), p["cm_logo_navy"])
        ms.box((x_step + 0.15, sgn_y * (hy - 0.17), 0.5 * (kerb_h + H_head - 0.46)), (0.30, 0.34, H_head - 0.46 - kerb_h), p["metro_grey"])
        yw_h = sgn_y * (hy - 0.09)
        for kx_hm in (0.33, 0.67):
            xm_h = (x_step + 0.30) + kx_hm * ((hx - 0.42) - (x_step + 0.30))
            ms.box((xm_h, yw_h, 0.5 * (kerb_h + H_head - 0.46)), (0.08, 0.12, H_head - 0.46 - kerb_h), p["podium_charcoal"])
        ms.box((0.5 * (x_step + 0.30 + hx - 0.42), yw_h, z_tr_m), (hx - 0.42 - (x_step + 0.30), 0.11, 0.065), p["podium_charcoal"])
        ms.box((0.5 * (x_step + 0.30 + hx - 0.42), yw_h, z_tr_t), (hx - 0.42 - (x_step + 0.30), 0.11, 0.065), p["podium_charcoal"])
        if sgn_y > 0:
            _quad_v(ms, hx - 0.42, yw_h, x_step + 0.30, yw_h, z_g0, H_head - 0.46, p["cm_canopy_glass"])
        else:
            _quad_v(ms, x_step + 0.30, yw_h, hx - 0.42, yw_h, z_g0, H_head - 0.46, p["cm_canopy_glass"])
    _quad_v(ms, x_step, -hy + 0.12, x_step, hy - 0.12, H_tail, H_head - 0.44, p["podium_charcoal"])
    # `0.48 m`-thick overhanging flat portal canopy (`顶棚`) with conspicuous brushed-silver street-side corner fascia (`靠街檐角`)!
    ms.box((head_cx + 0.28, 0.0, H_head - 0.48), (head_wx + 0.88, L_y + 0.48, 0.04), p["metro_grey"])
    ms.box((head_cx + 0.22, 0.0, H_head - 0.505), (head_wx - 0.15, L_y - 0.75, 0.025), p["cm_lobby_glow"])
    ms.box((head_cx + 0.30, 0.0, H_head - 0.23), (head_wx + 1.08, L_y + 0.86, 0.46), p["podium_charcoal"])
    ms.box((head_cx + 0.30, 0.0, H_head + 0.03), (head_wx + 1.16, L_y + 0.94, 0.075), p["cm_fin_silver"])
    ms.box((head_cx + 0.30, 0.0, H_head - 0.45), (head_wx + 1.12, L_y + 0.90, 0.045), p["cm_fin_silver"])
    # Full-Width Integrated Navy-Blue Subway Canopy Brow Signboards (`+X` SE front, `+Y` North street, `-Y` South plaza)
    # + Projecting Street-Side Corner Double-Faced Blue Flag Emblem (`Q35-CE-R` & `Q35-EL-F` signature subway marker!)
    ms.box((hx + 0.66, 0.0, H_head + 0.28), (0.16, L_y + 0.42, 0.52), p["cm_fin_silver"])
    ms.box((hx + 0.71, 0.0, H_head + 0.28), (0.09, L_y + 0.26, 0.44), p["cm_logo_navy"])
    ms.text_3d("地铁太阳宫站 C口", (hx + 0.78, 0.0, H_head + 0.28), 0.28, p["cm_sign_white"], local_yaw=1.5707963, max_width=4.55, bold=True, depth=0.03)
    for sgn_sb, lyaw_sb in ((1.0, 3.14159265), (-1.0, 0.0)):
        ms.box((head_cx + 0.26, sgn_sb * (hy + 0.36), H_head + 0.26), (head_wx + 0.86, 0.16, 0.48), p["cm_fin_silver"])
        ms.box((head_cx + 0.26, sgn_sb * (hy + 0.40), H_head + 0.26), (head_wx + 0.70, 0.09, 0.40), p["cm_logo_navy"])
        ms.text_3d("地铁太阳宫站 C口", (head_cx + 0.26, sgn_sb * (hy + 0.46), H_head + 0.26), 0.24, p["cm_sign_white"], local_yaw=lyaw_sb, max_width=head_wx + 0.45, bold=True, depth=0.03)
    # Street-side (`+Y`, SE corner) projecting double-faced blue `C` subway flag box (`C口靠街檐角标志牌`)
    ms.box((hx + 0.36, hy + 0.68, H_head - 0.52), (0.14, 0.68, 0.58), p["cm_logo_navy"])
    ms.box((hx + 0.36, hy + 0.68, H_head - 0.52), (0.16, 0.46, 0.36), p["cm_sign_white"])

    # 4) Interior Left 9-Step Staircase + Central Divider + Right Escalator with BOTH Sides (`扶梯两侧`) Balustrades (`Q35-CE-R`!)
    pit_xa, pit_xb = -hx + 0.34, hx - 0.56
    pit_hw = 1.72
    ms.box((0.5 * (pit_xa + pit_xb), 0.0, 0.03), (pit_xb - pit_xa, 2.0 * pit_hw, 0.03), p["cm_room_dk"])
    x_desc_top, x_desc_bot = hx - 0.78, -0.85
    # Left (`-Y`, `y = -1.64..-0.18 m`) 9-step descending granite staircase + dual stainless tubular handrails
    for ks_d in range(9):
        st_x = x_desc_top - ks_d * ((x_desc_top - x_desc_bot) / 9.0)
        st_z = max(0.04, kerb_h - ks_d * 0.032)
        ms.box((st_x, -0.91, 0.5 * st_z), (0.38, 1.44, st_z), p["step_granite"] if ks_d % 2 == 0 else p["cm_col_stone"])
    for sy_r in (-1.58, -0.22):
        ms.beam((x_desc_top + 0.18, sy_r, kerb_h + 0.90), (x_desc_bot, sy_r, 0.22), 0.042, 0.042, p["cm_fin_silver"])
        for kx_p in (x_desc_top + 0.12, 0.5 * (x_desc_top + x_desc_bot), x_desc_bot + 0.15):
            zp_b = kerb_h + 0.90 - ((x_desc_top + 0.18 - kx_p) / (x_desc_top + 0.18 - x_desc_bot)) * (kerb_h + 0.68)
            ms.cylinder((kx_p, sy_r, 0.06), (kx_p, sy_r, zp_b), 0.020, p["cm_fin_silver"], 6)
    # Central dividing granite-and-charcoal median wall (`y = -0.07 m`) separating stairs from escalator
    ms.box((0.5 * (x_desc_bot + x_desc_top + 0.20), -0.07, 0.52), (x_desc_top + 0.20 - x_desc_bot, 0.18, 0.96), p["cm_base_dark"])
    ms.box((0.5 * (x_desc_bot + x_desc_top + 0.20), -0.07, 1.02), (x_desc_top + 0.24 - x_desc_bot, 0.22, 0.04), p["cm_fin_silver"])

    # Right (`+Y`, `y = +0.06..+1.68 m`) Descending Escalator with Full Dual-Side (`扶梯两侧`) Skirtings, Glass Guards & Black Handrail Loops!
    esc_yc = 0.87
    ms.box((x_desc_top + 0.26, esc_yc, kerb_h - 0.01), (0.52, 1.36, 0.04), p["cm_fin_silver"])
    ms.beam((x_desc_top, esc_yc, kerb_h - 0.02), (x_desc_bot, esc_yc, 0.05), 1.24, 0.12, p["podium_charcoal"])
    for ke_s in range(8):
        te = ke_s / 8.0
        ex_s = x_desc_top + (x_desc_bot - x_desc_top) * te
        ez_s = (kerb_h - 0.01) + (0.06 - (kerb_h - 0.01)) * te
        ms.box((ex_s, esc_yc, ez_s + 0.03), (0.34, 1.18, 0.04), p["cm_fin_silver"])
    for yr_esc, sgn_ey in ((0.14, -1.0), (1.60, 1.0)):
        # 1) Inclined brushed-stainless lower deck skirting (`扶梯两侧不锈钢裙板`)
        ms.beam((x_desc_top + 0.34, yr_esc, kerb_h + 0.12), (x_desc_bot - 0.10, yr_esc, 0.14), 0.11, 0.22, p["cm_fin_silver"])
        # 2) Sloped tempered-glass balustrade panel (`扶梯两侧透明钢化玻璃护栏`)
        g_pts = [
            (x_desc_bot - 0.05, yr_esc, 0.24),
            (x_desc_top + 0.32, yr_esc, kerb_h + 0.22),
            (x_desc_top + 0.32, yr_esc, kerb_h + 0.84),
            (x_desc_bot - 0.05, yr_esc, 0.82),
        ]
        if sgn_ey > 0:
            ms.quad(g_pts[1], g_pts[0], g_pts[3], g_pts[2], p["cm_clear_glass"])
        else:
            ms.quad(g_pts[0], g_pts[1], g_pts[2], g_pts[3], p["cm_clear_glass"])
        # 3) Continuous black rubber moving handrail belt + SE top landing horizontal newel return (`扶梯两侧黑色环形扶手带与前端弧头`)
        ms.beam((x_desc_top + 0.05, yr_esc, kerb_h + 0.88), (x_desc_bot - 0.08, yr_esc, 0.85), 0.095, 0.075, p["cm_ad_black"])
        ms.box((x_desc_top + 0.24, yr_esc, kerb_h + 0.88), (0.42, 0.095, 0.075), p["cm_ad_black"])
        ms.box((x_desc_top + 0.44, yr_esc, kerb_h + 0.54), (0.12, 0.090, 0.68), p["cm_ad_black"])
        ms.box((x_desc_top + 0.34, yr_esc, kerb_h + 0.22), (0.28, 0.095, 0.070), p["cm_ad_black"])

    # Inner 3-sided granite stairwell safety kerb wall + NW sloped dark underground shaft hood
    par_h = 1.00
    for sgn_p in (-1.0, 1.0):
        ms.box((0.5 * (pit_xa + pit_xb), sgn_p * (pit_hw + 0.08), 0.5 * par_h + 0.04), (pit_xb - pit_xa + 0.16, 0.16, par_h), p["cm_base_dark"])
    ms.box((pit_xa - 0.08, 0.0, 0.5 * par_h + 0.04), (0.18, 2.0 * (pit_hw + 0.16), par_h), p["cm_base_dark"])
    hx0, hx1 = pit_xa - 0.06, -0.75
    hz0, hz1 = 1.32, 2.34
    hy_h = pit_hw + 0.07
    ms.quad((hx0, -hy_h, hz0), (hx1, -hy_h, hz1), (hx1, hy_h, hz1), (hx0, hy_h, hz0), p["podium_charcoal"])
    _quad_v(ms, hx1, -hy_h + 0.06, hx1, hy_h - 0.06, 0.05, hz1 - 0.02, p["cm_room_dk"])
    _quad_v(ms, hx0, hy_h, hx0, -hy_h, par_h + 0.04, hz0, p["podium_charcoal"])
    ms.quad((hx0, hy_h, par_h + 0.04), (hx0, hy_h, hz0), (hx1, hy_h, hz1), (hx1, hy_h, par_h + 0.04), p["podium_charcoal"])
    ms.quad((hx1, -hy_h, par_h + 0.04), (hx1, -hy_h, hz1), (hx0, -hy_h, hz0), (hx0, -hy_h, par_h + 0.04), p["podium_charcoal"])

    # Forecourt TWO side-by-side grey electrical utility enclosures embedded into the sloped terrace retaining wall (`Q35-NW-R` `u=0.345..0.620`!)
    # Round 5 Group 6: Grounded `10 mm` into `z = 0.150 m` sidewalk (`z0 = 0.140 m`, zero gap!), keeping `[45.85, 47.55] m` 100% clear
    # for short hedge (`TYG_E_Hedge1`) and strictly locking roof tops `z = 2.725 m` (`ks1`) & `z = 2.265 m` (`ks2`) in `p["podium_charcoal"]`!
    # 1) North larger 3-door grey transformer house (`lx = 20.75, ly = 49.35 m`, `ly ∈ [47.60, 51.10]`)
    ks1 = scope.child((20.75, 49.35, 0.0), 0.0)
    ks1.box((0.0, 0.0, 0.190), (2.32, 3.48, 0.10), p["cm_base_dark"])
    ks1.box((0.0, 0.0, 0.455), (2.28, 3.44, 0.45), p["step_granite"])
    ks1.box((0.0, 0.0, 0.700), (2.36, 3.50, 0.06), p["cm_col_stone"])
    ks1.box((0.0, 0.0, 1.665), (1.96, 3.24, 1.87), p["metro_grey"])
    ks1.box((0.0, 0.0, 2.660), (2.14, 3.42, 0.13), p["podium_charcoal"])  # exact `z_top = 2.725 m`!
    for dy_d, sgn_h in ((-1.02, 0.34), (0.0, -0.34), (1.02, -0.34)):
        ks1.box((-0.99, dy_d, 1.66), (0.024, 0.90, 1.54), p["podium_charcoal"])
        ks1.box((-1.002, dy_d, 1.66), (0.016, 0.84, 1.48), p["metro_grey"])
        ks1.box((-1.014, dy_d + sgn_h, 1.62), (0.018, 0.035, 0.14), p["cm_fin_silver"])
        for zl_grp in (1.18, 2.02):
            for kl_s in range(4):
                ks1.box((-1.014, dy_d, zl_grp + (kl_s - 1.5) * 0.065), (0.016, 0.40, 0.028), p["cm_mullion_dk"])
    # 2) South smaller grey switchgear cabinet (`lx = 21.05, ly = 44.65 m`, `ly ∈ [43.57, 45.73]`, clear `1.87 m` hedge gap south of `ks1`!)
    ks2 = scope.child((21.05, 44.65, 0.0), 0.0)
    ks2.box((0.0, 0.0, 0.190), (1.80, 2.18, 0.10), p["cm_base_dark"])
    ks2.box((0.0, 0.0, 0.450), (1.76, 2.14, 0.44), p["step_granite"])
    ks2.box((0.0, 0.0, 0.690), (1.82, 2.18, 0.05), p["cm_col_stone"])
    ks2.box((0.0, 0.0, 1.435), (1.52, 1.96, 1.45), p["metro_grey"])
    ks2.box((0.0, 0.0, 2.210), (1.66, 2.10, 0.11), p["podium_charcoal"])  # exact `z_top = 2.265 m`!
    for dy_s, sgn_hs in ((-0.44, 0.28), (0.44, -0.28)):
        ks2.box((-0.77, dy_s, 1.43), (0.024, 0.78, 1.18), p["podium_charcoal"])
        ks2.box((-0.782, dy_s, 1.43), (0.016, 0.72, 1.12), p["metro_grey"])
        ks2.box((-0.794, dy_s + sgn_hs, 1.42), (0.016, 0.03, 0.12), p["cm_fin_silver"])
        for kl_s2 in range(3):
            ks2.box((-0.794, dy_s, 1.12 + (kl_s2 - 1.0) * 0.065), (0.014, 0.34, 0.026), p["cm_mullion_dk"])

    # 3) Street-side Dark-Charcoal Accessible Elevator Cabin (`无障碍电梯口矮箱体`, `Q55-CP-F` `u=0.476..0.574`!)
    #    Positioned `1.85 m` NE of `M-C` on the flat granite plaza (`lx = 48.65, ly = 72.35`, strictly NW of `lx = 57.0` road polygon!)
    elv_sc = scope.child((48.65, 72.35, zb), yaw)
    elv_sc.box((0.0, 0.0, 0.10), (3.16, 2.08, 0.20), p["step_granite"])
    elv_sc.box((0.0, 0.0, 1.38), (3.02, 1.94, 2.36), p["podium_charcoal"])
    elv_sc.box((0.0, 0.0, 2.61), (3.18, 2.10, 0.12), p["cm_mullion_dk"])
    elv_sc.box((0.0, 0.99, 2.32), (2.88, 0.06, 0.32), p["cm_ad_black"])
    elv_sc.box((-0.65, 1.03, 2.32), (1.10, 0.02, 0.10), p["cm_sign_white"])
    _quad_v(elv_sc, -0.58, -0.98, 0.58, -0.98, 0.22, 2.18, p["cm_clear_glass"])


def _build_office_shaft_with_fins(
    scope,
    p,
    ox: float,
    oy: float,
    wx: float,
    wy: float,
    z0: float,
    z1: float,
    n_tiers: int = 10,
    recess_mech_east: float = 0.0,
    fin_depth_m: float = 0.28,
    bay_m: float = 1.16,
    yaw_deg: float = 0.0,
) -> None:
    """`P04` / `P11` / Round 5 Group 5 Vertical-fin Sun Palace office tower shaft with glazed corner windows (`写字楼角窗`),
    continuous unbroken full-height dense brushed-silver vertical ribs (`通高密集银白竖肋`, zero horizontal waffle stripes!),
    and optional yaw alignment (`EastTower` parallel to `-4.67°` `太阳宫南街` low wing).
    """
    t_sc = scope.child((ox, oy, 0.0), math.radians(yaw_deg))
    t_sc.box((0.0, 0.0, 0.5 * (z0 + z1)), (max(2.0, wx - 3.30), max(2.0, wy - 3.30), z1 - z0 - 0.25), p["podium_charcoal"])
    t_sc.box((0.0, 0.0, z1 + 0.16), (wx + 0.08, wy + 0.08, 0.32), p["podium_charcoal"])
    t_sc.box((0.0, 0.0, z1 + 0.35), (wx - 0.04, wy - 0.04, 0.07), p["cm_fin_silver"])
    t_sc.box((recess_mech_east, 0.8, z1 + 0.82), (0.38 * wx, 0.36 * wy, 0.92), p["podium_charcoal"])
    z_tiers = [z0 + k * ((z1 - z0) / float(n_tiers)) for k in range(n_tiers + 1)]
    for z_fl in z_tiers[1:-1]:
        t_sc.box((0.0, 0.0, z_fl), (wx - 0.32, wy - 0.32, 0.20), p["cm_slab"])
    corners = [
        (-0.5 * wx, -0.5 * wy),
        (-0.5 * wx, 0.5 * wy),
        (0.5 * wx, 0.5 * wy),
        (0.5 * wx, -0.5 * wy),
    ]
    for cx_k, cy_k in corners:
        t_sc.box((cx_k, cy_k, 0.5 * (z0 + z1)), (0.10, 0.10, z1 - z0), p["cm_mullion_dk"])
    tot_h = (z1 + 0.26) - (z0 + 0.04)
    cz_fin = 0.5 * ((z0 + 0.04) + (z1 + 0.26))
    for si in range(4):
        xa, ya = corners[si]
        xb, yb = corners[(si + 1) % 4]
        seg_l = math.hypot(xb - xa, yb - ya)
        n_b = max(4, int(round(seg_l / bay_m)))
        _subdivided_curtain_wall(
            t_sc, xa, ya, xb, yb, z_tiers, bay_target_m=bay_m,
            glass_mats=(p["cm_blue_deep"], p["cm_blue_glass"]), mullion_mat=p["podium_charcoal"],
            spandrel_mat=p["cm_spandrel"], mullion_depth_m=0.015, mullion_width_m=0.048,
            exterior_spandrel_h=0.30, exact_bays=n_b,
        )
        # Continuous unbroken full-height vertical silver-anodized fins (`Q01-C09-R`, `Q35-EL-F/R`, `Q35-SH-F`, `Q55-KA-R`)
        nx_o, ny_o = -(yb - ya) / seg_l, (xb - xa) / seg_l
        seg_yaw = math.atan2(yb - ya, xb - xa)
        for ib_f in range(1, n_b):
            tf = ib_f / n_b
            fx_p = xa + (xb - xa) * tf + nx_o * (0.5 * fin_depth_m + 0.02)
            fy_p = ya + (yb - ya) * tf + ny_o * (0.5 * fin_depth_m + 0.02)
            t_sc.box((fx_p, fy_p, cz_fin), (0.066, fin_depth_m, tot_h), p["cm_fin_silver"], local_yaw=seg_yaw)


def _build_blue_step_wing(
    scope, p, bx_c: float, by_c: float, bwx: float, bwy: float, z0: float, bz1: float, *, yaw_deg: float = 0.0
) -> None:
    """`P04` / `P11` / Round 5 Group 5 Crystal-blue stepped office wing (`蓝色退台翼`) with glazed corner returns,
    sleek sky-blue mirror curtain wall without heavy black spandrel bands, vertical glass ribs, and optional yaw alignment.
    """
    w_sc = scope.child((bx_c, by_c, 0.0), math.radians(yaw_deg))
    w_sc.box((0.0, 0.0, 0.5 * (z0 + bz1)), (max(1.6, bwx - 2.60), max(1.6, bwy - 2.60), bz1 - z0 - 0.25), p["cm_spandrel"])
    w_sc.box((0.0, 0.0, bz1 + 0.11), (bwx + 0.06, bwy + 0.06, 0.22), p["cm_mullion_dk"])
    w_sc.box((0.0, 0.0, bz1 + 0.24), (bwx - 0.04, bwy - 0.04, 0.05), p["cm_fin_silver"])
    z_tiers = [z0 + k * ((bz1 - z0) / 8.0) for k in range(9)]
    for z_fl in z_tiers[1:-1]:
        w_sc.box((0.0, 0.0, z_fl), (bwx - 0.28, bwy - 0.28, 0.16), p["cm_slab"])
    corners = [
        (-0.5 * bwx, -0.5 * bwy),
        (-0.5 * bwx, 0.5 * bwy),
        (0.5 * bwx, 0.5 * bwy),
        (0.5 * bwx, -0.5 * bwy),
    ]
    for cx_k, cy_k in corners:
        w_sc.box((cx_k, cy_k, 0.5 * (z0 + bz1)), (0.06, 0.06, bz1 - z0), p["cm_mullion_dk"])
    tot_h = bz1 - z0
    cz_rib = 0.5 * (z0 + bz1)
    for si in range(4):
        xa, ya = corners[si]
        xb, yb = corners[(si + 1) % 4]
        seg_l = math.hypot(xb - xa, yb - ya)
        n_b = max(2, int(round(seg_l / 2.15)))
        _subdivided_curtain_wall(
            w_sc, xa, ya, xb, yb, z_tiers, bay_target_m=2.15,
            glass_mats=(p["cm_FacetBlue"], p["cm_blue_upper"]), mullion_mat=p["cm_mullion_dk"],
            spandrel_mat=p["cm_blue_deep"], mullion_depth_m=0.07, mullion_width_m=0.048,
            exterior_spandrel_h=0.14, operable_vents=True, exact_bays=n_b,
        )
        # Single non-overlapping projecting crystal-blue glass rib (`0.22 m` deep)
        nx_o, ny_o = -(yb - ya) / seg_l, (xb - xa) / seg_l
        seg_yaw = math.atan2(yb - ya, xb - xa)
        for ib_r in range(1, n_b):
            tr = ib_r / n_b
            rx = xa + (xb - xa) * tr + nx_o * 0.13
            ry = ya + (yb - ya) * tr + ny_o * 0.13
            w_sc.box((rx, ry, cz_rib), (0.042, 0.22, tot_h - 0.12), p["cm_fin_silver"], local_yaw=seg_yaw)


def _build_corner_led_cabinet(scope, p, fx_c: float, fy_c: float, z_c: float, f_yaw: float, fw: float, fh: float) -> None:
    """`P06` 3D cantilevered corner LED cabinet (`0.82 m` total depth): open rear dark-steel outrigger truss (`Q25-KD-F`),
    `0.46 m` cabinet body with side louvers, 4 extruded brushed-silver perimeter edge bars + 4 corner castings,
    recessed bottom maintenance dark slot (`下方维护暗槽`), and original low-luminance winter geometric composition.
    """
    f_sc = scope.child((fx_c, fy_c, z_c), f_yaw)
    # 1. Open Rear Dark-Steel Outrigger Space-Truss (`y = +0.10 .. -0.26 m`, visible in oblique `Q25-KD-F` & `Q01-C09-F`!)
    truss_xs = (-0.46 * fw, -0.23 * fw, 0.0, 0.23 * fw, 0.46 * fw)
    truss_zs = (-0.44 * fh, 0.0, 0.44 * fh)
    for tx in truss_xs:
        f_sc.beam((tx, 0.08, -0.46 * fh), (tx, 0.08, 0.46 * fh), 0.11, 0.11, p["cm_mullion_dk"])
        for tz in truss_zs:
            f_sc.beam((tx, 0.10, tz), (tx, -0.26, tz), 0.12, 0.12, p["cm_mullion_dk"])
        f_sc.beam((tx, 0.08, -0.44 * fh), (tx, -0.25, 0.0), 0.075, 0.075, p["podium_charcoal"])
        f_sc.beam((tx, 0.08, 0.0), (tx, -0.25, 0.44 * fh), 0.075, 0.075, p["podium_charcoal"])
    for tz in (-0.44 * fh, 0.44 * fh):
        f_sc.beam((-0.47 * fw, -0.10, tz), (0.47 * fw, -0.10, tz), 0.09, 0.09, p["cm_mullion_dk"])

    # 2. Main 3D Dark-Charcoal Cabinet Housing (`y = -0.26 .. -0.70 m`) with Recessed Bottom Maintenance Dark Slot (`下方维护暗槽`)
    cab_w, cab_h = fw + 0.64, fh + 0.56
    # Upper & core cabinet body leaving a `0.16 m` recessed bottom maintenance trough at `z = -0.5 * cab_h`
    f_sc.box((0.0, -0.48, 0.08), (cab_w, 0.44, cab_h - 0.16), p["podium_charcoal"])
    # Bottom maintenance dark trough (`cm_room_dk` recessed core + front & rear structural drip flanges + 5 service hatch dividers)
    z_bot_cab = -0.5 * cab_h
    f_sc.box((0.0, -0.48, z_bot_cab + 0.11), (cab_w - 0.16, 0.26, 0.14), p["cm_room_dk"])
    f_sc.box((0.0, -0.30, z_bot_cab + 0.06), (cab_w, 0.08, 0.12), p["podium_charcoal"])
    f_sc.box((0.0, -0.66, z_bot_cab + 0.06), (cab_w, 0.08, 0.12), p["podium_charcoal"])
    for kh_m in range(-2, 3):
        f_sc.box((kh_m * (0.20 * fw), -0.48, z_bot_cab + 0.05), (0.09, 0.34, 0.08), p["cm_mullion_dk"])
    # Side ventilation louver panels on left & right cabinet cheeks
    for sgn_side in (-1.0, 1.0):
        sx_l = sgn_side * (0.5 * cab_w + 0.015)
        f_sc.box((sx_l, -0.48, 0.04), (0.03, 0.34, fh + 0.12), p["cm_mullion_dk"])
        for kz_l in range(-3, 4):
            f_sc.box((sx_l + sgn_side * 0.012, -0.48, kz_l * 1.12), (0.024, 0.30, 0.075), p["cm_fin_silver"])

    # 3. Extruded Brushed-Silver Perimeter Edge Bars (`边条`) + 4 Articulated Corner Castings (`角部收口`)
    bz_t = 0.24
    # Top & bottom horizontal silver edge bars
    for sgn_z in (-1.0, 1.0):
        f_sc.box((0.0, -0.73, sgn_z * (0.5 * fh + 0.5 * bz_t)), (fw, 0.12, bz_t), p["cm_fin_silver"])
        f_sc.box((0.0, -0.77, sgn_z * (0.5 * fh + 0.045)), (fw + 0.08, 0.05, 0.075), p["cm_mullion_dk"])
    # Left & right vertical silver edge bars
    for sgn_x in (-1.0, 1.0):
        f_sc.box((sgn_x * (0.5 * fw + 0.5 * bz_t), -0.73, 0.0), (bz_t, 0.12, fh), p["cm_fin_silver"])
        f_sc.box((sgn_x * (0.5 * fw + 0.045), -0.77, 0.0), (0.075, 0.05, fh + 0.08), p["cm_mullion_dk"])
    # 4 Reinforced Corner Castings (`角部收口块`: outer charcoal collar + brushed-silver bevel cap)
    for sgn_x in (-1.0, 1.0):
        for sgn_z in (-1.0, 1.0):
            cx_k = sgn_x * (0.5 * fw + 0.5 * bz_t + 0.01)
            cz_k = sgn_z * (0.5 * fh + 0.5 * bz_t + 0.01)
            f_sc.box((cx_k, -0.725, cz_k), (bz_t + 0.06, 0.15, bz_t + 0.06), p["cm_mullion_dk"])
            f_sc.box((cx_k, -0.755, cz_k), (bz_t - 0.02, 0.11, bz_t - 0.02), p["cm_fin_silver"])

    # 4. Base twilight-indigo LED matrix face (`y = -0.755`) & Original Low-Luminance Geometric Blocks (zero z-fighting!)
    f_sc.box((0.0, -0.750, 0.0), (fw, 0.04, fh), p["cm_frame_navy"])
    f_sc.box((-0.22 * fw, -0.780, -0.04 * fh), (0.46 * fw, 0.012, 0.74 * fh), p["cm_scr_cerulean"])
    f_sc.poly3d([
        (-0.46 * fw, -0.792, -0.41 * fh),
        (0.06 * fw, -0.792, -0.41 * fh),
        (-0.10 * fw, -0.792, 0.35 * fh),
        (-0.46 * fw, -0.792, 0.14 * fh),
    ], p["cm_scr_cyan"])
    f_sc.box((0.21 * fw, -0.782, -0.03 * fh), (0.38 * fw, 0.012, 0.68 * fh), p["cm_ad_rose"])
    f_sc.poly3d([
        (0.03 * fw, -0.794, -0.33 * fh),
        (0.42 * fw, -0.794, -0.16 * fh),
        (0.34 * fw, -0.794, 0.36 * fh),
        (-0.02 * fw, -0.794, 0.14 * fh),
    ], p["cm_scr_coral"])
    f_sc.box((-0.02 * fw, -0.800, 0.24 * fh), (0.28 * fw, 0.010, 0.13 * fh), p["cm_scr_amber"])
    f_sc.box((0.18 * fw, -0.802, -0.24 * fh), (0.25 * fw, 0.010, 0.14 * fh), p["cm_scr_mist"])
    f_sc.box((-0.26 * fw, -0.802, 0.22 * fh), (0.19 * fw, 0.010, 0.13 * fh), p["cm_scr_mist"])
    f_sc.beam((-0.38 * fw, -0.808, -0.27 * fh), (0.36 * fw, -0.808, 0.29 * fh), 0.012, 0.18, p["cm_scr_amber"])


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


# Round 4 Group 6 Massing & Twin-Tower Experiment Parameters — TRIAL B (`g06twrB`: Balanced 2-Step Mirror-Gable & Dual-Fin Silhouette)
_P03_CORNER_OUT: Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float]] = (
    (23.35, 56.55),  # V0: NW wing / 45-deg chamfer fold (`12` bays = `16.42 m`, `zc(V0) < zc(V1)` in `Review_C09_KD_R`!)
    (37.85, 64.25),  # V1: 45-deg chamfer / NE blue mirror wing fold (outward normal `+117.97°` toward intersection center)
    (63.60, 62.15),  # V2: NE blue mirror wing / stepped-down East charcoal podium junction (collinear along `-4.67°` South St!)
)
_P03_Y_WS = 26.80
_P03_Y_MID_S = 8.80
_P03_Z_NORTH_TOP = 25.35
_P03_Z_MID_TOP = 25.20
_P03_Z_SOUTH_TOP = 24.55
_P03_Z_EAST_TOP = 17.50
_P03_CTR_TOWER = (56.5, -42.5, 26.0, 36.0, 24.3, 67.5)
_P03_CTR_BLUE = (56.0, -19.5, 21.5, 10.0, 24.3, 61.5)
_P03_EAST_TOWER = (98.2, 41.2, 29.6, 27.4, 17.4, 54.6)
_P03_EAST_YAW_DEG = -4.67


def _build_rear_complex_towers(scope, p) -> None:
    """Round 5 Group 5 Multi-Station Verified Twin Towers (`Review_Q01_C09_R` far-view counterexample locks `EastTower`
    center `(98.2, 41.2)`, while `yaw_deg = -4.67°` aligns `EastTower` parallel to `太阳宫南街` low wing and `1.16 m`
    continuous unbroken silver vertical fins match `Q01-C09-R`, `Q35-EL-F/R`, `Q35-SH-F`, and `Q55-KA-R/F`).
    """
    # 1) South-Central Vertical-Fin Office Tower + North Step + Two-Tier Sky-Blue Mirror-Glass SW/SE Gable (`Q35-SH-F` `u=0.58..0.81`!)
    _build_office_shaft_with_fins(scope, p, *_P03_CTR_TOWER, n_tiers=11, recess_mech_east=3.2, fin_depth_m=0.29, bay_m=1.18)
    _build_blue_step_wing(scope, p, *_P03_CTR_BLUE)
    _build_blue_step_wing(scope, p, 73.0, -41.0, 7.0, 28.5, 24.3, 63.2)
    _build_blue_step_wing(scope, p, 78.5, -39.8, 4.0, 22.0, 24.3, 58.6)

    # 2) North-East Vertical-Fin Office Tower (center `(98.2, 41.2)` locked by `Review_Q01_C09_R`, rotated `-4.67°` parallel to `太阳宫南街`!)
    _build_office_shaft_with_fins(
        scope, p, *_P03_EAST_TOWER, n_tiers=10, recess_mech_east=3.8, fin_depth_m=0.27, bay_m=1.14, yaw_deg=_P03_EAST_YAW_DEG
    )
    et_ox, et_oy = _P03_EAST_TOWER[0], _P03_EAST_TOWER[1]
    et_ca, et_sa = math.cos(math.radians(_P03_EAST_YAW_DEG)), math.sin(math.radians(_P03_EAST_YAW_DEG))
    for dx_w, dy_w, bwx_w, bwy_w, bz0_w, bz1_w in (
        (-18.8, -0.8, 8.0, 20.6, 17.4, 51.4),   # 1st NW crystal-blue stepped wing (`Q35-EL-F` & `Q01-C09-R`)
        (-24.8, -0.2, 4.0, 16.2, 17.4, 46.8),   # 2nd NW crystal-blue stepped wing
        (5.8, -17.5, 16.4, 7.6, 17.4, 52.8),    # Rear-SW crystal-blue gable wing (`Q35-EL-R` `u=0.28..0.33`)
    ):
        wx_b = et_ox + dx_w * et_ca - dy_w * et_sa
        wy_b = et_oy + dx_w * et_sa + dy_w * et_ca
        _build_blue_step_wing(scope, p, wx_b, wy_b, bwx_w, bwy_w, bz0_w, bz1_w, yaw_deg=_P03_EAST_YAW_DEG)

    # 3) Sky-Blue Diamond-Diagrid Tower (`冠捷大厦`, `Q35-SH-R` `u=0.58..0.77` with clean sky gap from `CtrTower`!)
    dx_c, dy_c, dwx, dwy, dz0, dz1 = 48.5, -119.5, 30.0, 31.5, 0.16, 63.8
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
    z_north_top = _P03_Z_NORTH_TOP
    z_mid_top = _P03_Z_MID_TOP
    z_south_top = _P03_Z_SOUTH_TOP
    z_east_top = _P03_Z_EAST_TOP

    blue_tones = (p["cm_blue_glass"], p["cm_blue_alt"], p["cm_blue_upper"])

    # =========================================================================
    # 0. Watertight Recessed Podium Interior Core (strictly >=3.5 m behind ALL glass planes — zero penetration!)
    # =========================================================================
    v_corner_out: List[Tuple[float, float]] = list(_P03_CORNER_OUT)
    v0x, v0y = v_corner_out[0]
    v1x, v1y = v_corner_out[1]
    v2x, v2y = v_corner_out[2]
    y_ws, y_wn = _P03_Y_WS, v0y
    y_mid_s = _P03_Y_MID_S

    v_atrium_chamfer_in = _offset_polyline_inward(v_corner_out[:2], 5.85)
    v_ne_base_in = _offset_polyline_inward(v_corner_out[1:], 1.95)
    v_core_north = _offset_polyline_inward([*v_corner_out, (98.00, 58.95)], 10.75)

    podium_core_ring = [
        (29.80, -82.20),
        (29.80, y_ws),
        (28.20, y_ws),
        (28.20, y_wn - 4.80),
        *v_core_north,
        (127.80, 52.80),
        (124.50, 14.50),
        (76.50, 10.50),
        (76.50, -64.50),
        (62.50, -64.20),
        (58.00, -83.90),
    ]
    scope.prism(podium_core_ring, bz, z_east_top - 0.30, p["cm_room_dk"], cap_bottom=False, cap_top=True)
    upper_blue_core_ring = [
        (29.80, -82.20),
        (29.80, y_ws),
        (28.20, y_ws),
        (28.20, y_wn - 4.80),
        *_offset_polyline_inward(v_corner_out, 8.60),
        (v2x - 1.10, v2y - 7.90),
        (v2x - 1.10, -64.20),
        (58.00, -83.90),
    ]
    scope.prism(upper_blue_core_ring, z_east_top - 0.30, 23.10, p["cm_room_dk"], cap_bottom=False, cap_top=True)
    roof_deck_blue = [
        (26.40, -82.40),
        (26.40, y_wn - 1.80),
        *_offset_polyline_inward(v_corner_out, 1.10),
        (v2x - 0.30, v2y - 1.30),
        (v2x - 0.30, y_mid_s),
        (26.40, y_mid_s),
    ]
    scope.prism(roof_deck_blue, 23.10, z_mid_top - 0.12, p["cm_spandrel"], cap_bottom=False, cap_top=True)
    south_roof_deck = [
        (26.40, -82.40),
        (26.40, y_mid_s),
        (v2x - 0.30, y_mid_s),
        (v2x - 0.30, -64.50),
        (58.00, -84.10),
    ]
    scope.prism(south_roof_deck, 22.80, z_south_top - 0.10, p["cm_spandrel"], cap_bottom=False, cap_top=True)
    east_podium_roof = [
        (v2x - 0.30, v2y - 1.20),
        (98.00, 59.30),
        (131.20, 56.10),
        (127.20, 12.20),
        (76.80, 8.80),
        (76.80, -64.80),
        (v2x - 0.30, -64.50),
    ]
    scope.prism(east_podium_roof, z_east_top - 0.60, z_east_top, p["podium_charcoal"], cap_bottom=False, cap_top=True)

    # =========================================================================
    # 1. Zone A — Northern Projecting Wing (`ly = y_ws..y_wn`, `lx = v0x`, `z_top = z_north_top`)
    #    with Proud `CapitaMall` Dark-Framed Fin Feature Box (`lx = v0x - 0.75 m, z = 7.15..21.85 m`)
    # =========================================================================
    x_wing = v0x
    x_feat = v0x - 0.75
    x_wbase = v0x + 1.25
    wing_len = y_wn - y_ws
    wing_cy = 0.5 * (y_ws + y_wn)

    # a) L1-L2 Recessed Dark-Framed Reflective Glazed Base (`lx = 24.85 m`, `2.00 m` behind `x_feat`!)
    #    `Q35-NW-R` (`u = 0.218..0.820`) verified: continuous 9-bay dark-mullioned reflective curtain wall behind the 5-step stairs
    #    (NO cut-in door behind stairs — true NW side entrance is `E-NW1` projecting glass wind-vestibule south of `SEPHORA`!),
    #    plus 4-vertical-pane flush `HEYTEA` north-corner retail bay (`ly = y_wn - 4.80..y_wn`, `lx = x_wing + 0.16`)!
    y_flush_s = 49.55
    y_ht_n = 53.75
    x_flush_bay = x_wing + 1.30

    scope.box((x_wbase + 0.08, 0.5 * (y_ws + y_flush_s), 0.5 * (pz + bz + 0.16)),
              (0.34, y_flush_s - y_ws, (bz + 0.16) - pz), p["cm_base_dark"])
    scope.box((x_flush_bay + 0.08, 0.5 * (y_flush_s + y_wn), 0.5 * (pz + bz + 0.12)), (0.34, 4.80, (bz + 0.12) - pz), p["cm_base_dark"])

    _subdivided_curtain_wall(
        scope, x_wbase, y_ws, x_wbase, y_flush_s,
        z_bands=(bz + 0.14, bz + 3.32, z_col - 0.08),
        bay_target_m=2.60,
        glass_mats=(p["podium_glass"], p["cm_clear_glass"]),
        mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"],
        slab_mat=p["cm_slab"],
        slab_depth_m=2.60,
        silver_cap_mat=p["cm_fin_silver"],
        mullion_depth_m=0.16,
        mullion_width_m=0.082,
        exterior_spandrel_h=0.28,
        exact_bays=9,
    )

    # `P08` + Round 4 Group 5 Triangulated 5-Step Granite Staircase (`ly = 33.10..38.10 m`, `5.00 m` clear width + `45°` cheek walls
    # = `5.56 m` total break `[32.82, 38.38] m`, cross-verified in `Q25-KD-F` `u=0.400..0.555` & `Q35-NW-R` `u=0.758..0.852`)
    # + Flush Dark-Framed Secondary Double-Leaf Glass Door (`E-NW0`) integrated without bright fascia into the dark reflective base!
    st_y0, st_y1 = 33.10, 38.10
    st_yc, st_w = 0.5 * (st_y0 + st_y1), st_y1 - st_y0
    for ks_5 in range(5):
        sx_a = 19.62 + ks_5 * 0.36
        sz_top = 0.15 + (ks_5 + 1) * ((bz - 0.15) / 5.0)
        scope.box((0.5 * (sx_a + 21.46), st_yc, 0.5 * (0.14 + sz_top)),
                  (21.46 - sx_a, st_w, sz_top - 0.14),
                  p["cm_col_stone"] if ks_5 % 2 == 0 else p["step_granite"])
    for y_ck in (st_y0 - 0.28, st_y1 + 0.28):
        ck_sc = scope.child((0.0, y_ck, 0.0), 0.0)
        for wy_s in (-0.24, 0.24):
            pts_ck = [(19.58, wy_s, 0.15), (21.42, wy_s, 0.15), (21.42, wy_s, 0.90), (19.58, wy_s, 0.32)]
            if wy_s < 0:
                ck_sc.quad(pts_ck[0], pts_ck[1], pts_ck[2], pts_ck[3], p["step_granite"])
            else:
                ck_sc.quad(pts_ck[1], pts_ck[0], pts_ck[3], pts_ck[2], p["step_granite"])
        ck_sc.quad((19.58, -0.24, 0.32), (21.42, -0.24, 0.90), (21.42, 0.24, 0.90), (19.58, 0.24, 0.32), p["cm_col_stone"])
        ck_sc.quad((19.58, 0.24, 0.15), (19.58, 0.24, 0.32), (19.58, -0.24, 0.32), (19.58, -0.24, 0.15), p["step_granite"])
    for ky_bol in range(5):
        by_bol = st_y0 + 0.60 + ky_bol * ((st_w - 1.20) / 4.0)
        scope.box((21.48, by_bol, bz + 0.025), (0.18, 0.18, 0.05), p["cm_base_dark"])
        scope.cylinder((21.48, by_bol, bz + 0.05), (21.48, by_bol, bz + 0.78), 0.052, p["cm_ad_gold"], 8)
        for zb_ring in (bz + 0.50, bz + 0.68):
            scope.cylinder((21.48, by_bol, zb_ring), (21.48, by_bol, zb_ring + 0.055), 0.055, p["cm_ad_black"], 8)
    # Flush dark-framed secondary glass door (`E-NW0`) aligned behind `st_yc = 35.60 m` (`Q25-KD-F` `u=0.488..0.524`, zero bright fascia!)
    enw0_sc = scope.child((x_wbase - 0.03, st_yc, 0.0), -1.5707963)
    for sgn_d0 in (-1.0, 1.0):
        enw0_sc.box((sgn_d0 * 1.18, 0.02, bz + 1.56), (0.11, 0.16, 3.00), p["cm_mullion_dk"])
        enw0_sc.cylinder((sgn_d0 * 0.14, -0.06, bz + 0.95), (sgn_d0 * 0.14, -0.06, bz + 1.52), 0.018, p["cm_fin_silver"], 6)
    enw0_sc.box((0.0, 0.02, bz + 1.56), (0.08, 0.14, 2.98), p["cm_mullion_dk"])
    enw0_sc.box((0.0, 0.01, bz + 2.38), (2.46, 0.16, 0.09), p["cm_mullion_dk"])
    enw0_sc.box((0.0, 0.02, bz + 3.08), (2.46, 0.16, 0.10), p["cm_mullion_dk"])

    # 4-vertical-pane flush `HEYTEA` north-corner glass bay (`首跨`, `Q25-KD-R` `u=0.336..0.515` & `Q35-NW-R` `u=0.218..0.345`),
    # cleanly terminating at `y_ht_n = 53.75 m` (`1.45 m` SW of `Col_R`) so `Col_R` stands 100% free inside the cantilevered porch!
    _subdivided_curtain_wall(
        scope, x_flush_bay, y_flush_s, x_flush_bay, y_ht_n,
        z_bands=(pz + 0.12, bz + 3.38, z_col - 0.08),
        bay_target_m=1.05,
        glass_mats=(p["cm_clear_glass"],),
        mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"],
        silver_cap_mat=p["cm_fin_silver"],
        mullion_depth_m=0.14,
        mullion_width_m=0.076,
        exterior_spandrel_h=0.22,
        exact_bays=4,
    )
    ht_cy, ht_len = 0.5 * (y_flush_s + y_ht_n), y_ht_n - y_flush_s
    scope.box((x_flush_bay - 0.05, ht_cy, bz + 3.34), (0.14, ht_len - 0.08, 0.44), p["cm_ad_black"])
    scope.box((x_flush_bay - 0.13, y_ht_n - 1.55, bz + 3.34), (0.03, 1.25, 0.14), p["cm_fin_silver"])
    # Subtle door stiles on 2nd vertical pane of `HEYTEA` first bay (`首跨`)
    for dy_ht in (y_ht_n - 2.10, y_ht_n - 1.05):
        scope.box((x_flush_bay - 0.04, dy_ht, bz + 1.50), (0.10, 0.07, 2.86), p["cm_mullion_dk"])
    scope.cylinder((x_flush_bay - 0.10, y_ht_n - 1.58, bz + 0.96), (x_flush_bay - 0.10, y_ht_n - 1.58, bz + 1.48), 0.016, p["cm_fin_silver"], 6)
    _facade_quad_outward(scope, x_wbase, y_flush_s, x_flush_bay, y_flush_s, pz + 0.08, z_col - 0.06, p["cm_mullion_dk"])
    # Subdued interior enclosure strictly south of `y_ht_n - 0.45 m` so zero cream wall ever pokes into `Col_R` porch!
    scope.box((x_flush_bay + 1.15, ht_cy - 0.20, bz + 1.85), (2.20, ht_len - 0.55, 3.60), p["cm_room_dk"])
    scope.box((x_flush_bay + 1.95, ht_cy - 0.20, bz + 2.85), (0.10, ht_len * 0.55, 0.10), p["cm_soffit_warm"])

    for cy_b in (30.4, 41.2, 46.8):
        scope.box((x_wbase + 0.55, cy_b, 0.5 * (bz + z_col - 0.10)), (0.50, 0.50, z_col - 0.10 - bz), p["cm_mullion_dk"])
    for kb in range(6):
        ya_s = y_ws + kb * (wing_len / 6.0)
        yb_s = ya_s + (wing_len / 6.0)
        scope.box((0.5 * (x_feat + x_wbase) + 0.06, 0.5 * (ya_s + yb_s), z_col - 0.04), (2.10, (yb_s - ya_s) - 0.03, 0.14), p["cm_soffit_metal"])
        # Transverse structural soffit cantilever ribs (`挑檐底部支撑横梁`)
        scope.beam((x_feat + 0.06, ya_s, z_col - 0.12), (x_wbase + 0.08, ya_s, z_col - 0.12), 0.16, 0.07, p["cm_mullion_dk"])
    scope.beam((x_feat + 0.06, y_wn, z_col - 0.12), (x_wbase + 0.08, y_wn, z_col - 0.12), 0.16, 0.07, p["cm_mullion_dk"])

    # b) Non-Overlapping Partitioned North-Wing Curtain Wall (`P05`: eliminates all ~80 duplicate buried faces behind `x_feat`!)
    z_wing_bands = [z_col + 0.10, 10.80, 14.50, 18.20, 21.85, z_north_top - 0.10]
    y_fs, y_fn = y_ws + 0.65, y_wn - 0.75
    feat_len = y_fn - y_fs
    n_feat_bays = 20  # Crisp 1.34 m fine vertical mullion rhythm on `CapitaMall` proud box

    # b1) Continuous smooth sky-blue top crown band ONLY (`z = 21.85..z_north_top - 0.10 m`, `lx = x_wing`, zero overlap with `x_feat`)
    _subdivided_curtain_wall(
        scope, x_wing, y_ws, x_wing, y_wn,
        z_bands=[21.85, z_north_top - 0.10],
        bay_target_m=wing_len / 21.0,
        glass_mats=(p["cm_blue_upper"], p["cm_blue_alt"]),
        mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"],
        slab_mat=p["cm_slab"],
        slab_depth_m=2.80,
        silver_cap_mat=p["cm_fin_silver"],
        mullion_depth_m=0.10,
        mullion_width_m=0.052,
        exterior_spandrel_h=0.26,
        operable_vents=True,
        exact_bays=21,
    )
    # b2) Uncovered south & north margin strips on `x_wing` (`z = z_col + 0.10..21.85 m`, strictly outside `[y_fs, y_fn]`)
    for ya_m, yb_m in ((y_ws, y_fs), (y_fn, y_wn)):
        _subdivided_curtain_wall(
            scope, x_wing, ya_m, x_wing, yb_m,
            z_bands=[z_col + 0.10, 10.80, 14.50, 18.20, 21.85],
            bay_target_m=0.80,
            glass_mats=(p["cm_blue_deep"],),
            mullion_mat=p["cm_mullion_dk"],
            spandrel_mat=p["cm_spandrel"],
            mullion_depth_m=0.10,
            mullion_width_m=0.054,
            exact_bays=1,
        )
    # b3) Proud `CapitaMall` Dark-Framed Fin Feature Box (`lx = x_feat, ly = y_fs..y_fn, z = 7.15..21.85 m`)
    _subdivided_curtain_wall(
        scope, x_feat, y_fs, x_feat, y_fn,
        z_bands=[z_col + 0.12, 10.80, 14.50, 18.20, 21.82],
        bay_target_m=feat_len / n_feat_bays,
        glass_mats=(p["cm_blue_glass"], p["cm_blue_alt"]),
        mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"],
        slab_mat=p["cm_slab"],
        slab_depth_m=3.15,
        silver_cap_mat=p["cm_fin_silver"],
        mullion_depth_m=0.16,
        mullion_width_m=0.054,
        exterior_spandrel_h=0.30,
        exact_bays=n_feat_bays,
    )
    # Picture-frame border, underside steel soffit trim & side cheek returns of the `CapitaMall` proud feature box
    for kb in range(4):
        ya_f = y_fs + kb * (feat_len / 4.0)
        yb_f = ya_f + (feat_len / 4.0)
        scope.box((0.5 * (x_feat + x_wing), 0.5 * (ya_f + yb_f), 21.86), (0.86, yb_f - ya_f + 0.04, 0.26), p["cm_mullion_dk"])
        scope.box((0.5 * (x_feat + x_wing), 0.5 * (ya_f + yb_f), z_col + 0.06), (0.86, yb_f - ya_f + 0.04, 0.22), p["cm_mullion_dk"])
    for y_end_f, sgn_f in ((y_fs, -1.0), (y_fn, 1.0)):
        scope.box((0.5 * (x_feat + x_wing), y_end_f, 0.5 * (z_col + 21.86)), (0.84, 0.24, 21.86 - z_col), p["cm_mullion_dk"])
        if sgn_f < 0:
            _facade_quad_outward(scope, x_wing, y_end_f - 0.12, x_feat, y_end_f - 0.12, z_col + 0.12, 21.82, p["cm_blue_deep"])
        else:
            _facade_quad_outward(scope, x_feat, y_end_f + 0.12, x_wing, y_end_f + 0.12, z_col + 0.12, 21.82, p["cm_blue_deep"])
    for kb in range(4):
        ya_r = y_ws + kb * (wing_len / 4.0)
        yb_r = ya_r + (wing_len / 4.0)
        scope.box((0.5 * (x_wing + 25.60) + 0.18, 0.5 * (ya_r + yb_r), z_north_top - 0.04), (1.80, yb_r - ya_r, 0.16), p["cm_mullion_dk"])

    # Clean `2.00 m` inward step return wall & L2 soffit step closure at `ly = y_ws` (`转折收口和退台缝` — zero dark notch!)
    _subdivided_curtain_wall(
        scope, 25.60, y_ws, x_wing, y_ws,
        z_bands=z_wing_bands, bay_target_m=1.00,
        glass_mats=(p["cm_blue_deep"],), mullion_mat=p["cm_mullion_dk"], spandrel_mat=p["cm_spandrel"], exact_bays=2,
    )
    _facade_quad_outward(scope, 25.65, y_ws, x_wing, y_ws, 5.45, z_col + 0.04, p["cm_mullion_dk"])
    # `P15` dark stone/metal return wall closing `x_wbase (24.85) .. x_shop_glass (26.15)` behind B&W striped column (`消除背板漏光`)!
    scope.box((0.5 * (x_wbase + 26.25), y_ws - 0.08, 0.5 * (bz + 5.48)), (26.25 - x_wbase + 0.12, 0.22, 5.48 - bz), p["podium_charcoal"])
    scope.box((0.5 * (x_wing + 25.60), y_ws + 0.06, 0.5 * (5.45 + z_col)), (2.06, 0.16, z_col - 5.45), p["cm_soffit_metal"])
    # `P15` slim dark horizontal carrier rails & stand-off clips tying `CapitaMall / 凯德MALL` channel letters to `x_feat` (`消除招牌悬空`)
    for z_rl, w_rl in ((19.65, 11.8), (17.65, 9.2)):
        scope.box((x_feat - 0.08, wing_cy, z_rl), (0.14, w_rl, 0.07), p["cm_mullion_dk"])
    scope.text_3d("CapitaMall", (x_feat - 0.18, wing_cy, 19.65), 1.28, p["cm_logo_navy"], local_yaw=-1.5707963, max_width=13.0, bold=True, depth=0.09)
    scope.text_3d("凯德MALL", (x_feat - 0.18, wing_cy, 17.65), 1.16, p["cm_sign_white"], local_yaw=-1.5707963, max_width=10.0, bold=True, depth=0.08)

    # =========================================================================
    # 2. Zone B — Calibrated 12-Bay 45° Chamfer (`16.77 m`), 3D Projecting LED Cabinet (`0.64 m` deep),
    #    Two Stone Mega-Columns & Deep 2-Story Entrance Hall, plus `17.60 m` Stepped-Down East Dark-Charcoal Podium
    # =========================================================================
    z_corner_bands = [z_col + 0.10, 12.05, 16.82, 21.10, z_north_top - 0.10]
    chamfer_soffit_ring = [
        (x_wing, y_flush_s),
        v_corner_out[0],
        v_corner_out[1],
        v_atrium_chamfer_in[1],
        v_atrium_chamfer_in[0],
        (x_flush_bay, y_ht_n),
        (x_flush_bay, y_flush_s),
    ]
    # `P07` + Round 5 Groups 2-3 Continuous Mitered Dark-Charcoal Cantilevered Colonnade Ceiling (`大屏下悬挑`, seamlessly wrapping `V0` & `V1`!)
    scope.prism(chamfer_soffit_ring, z_col - 0.12, z_col + 0.10, p["podium_charcoal"], cap_bottom=True, cap_top=True)
    # Perimeter structural drip-edge fascia beam along `V0 -> V1` & `V0 -> y_flush_s` cantilever brow (`增强悬挑檐口厚度与暗部层次`)
    scope.beam((x_wing + 0.08, y_flush_s, z_col - 0.04), (v0x + 0.04, v0y, z_col - 0.04), 0.24, 0.26, p["cm_mullion_dk"])
    scope.beam((v0x, v0y, z_col - 0.04), (v1x, v1y, z_col - 0.04), 0.26, 0.26, p["cm_mullion_dk"])
    ne_soffit_ring = [v_corner_out[1], v_corner_out[2], v_ne_base_in[1], v_ne_base_in[0]]
    scope.prism(ne_soffit_ring, z_col - 0.10, z_col + 0.10, p["podium_charcoal"], cap_bottom=True, cap_top=True)

    # Dark coffered colonnade soffit ribs & subtle recessed downlight coves (`深色格栅吊顶`)
    for d_in in (1.15, 2.75, 4.35, 5.45):
        s_line = _offset_polyline_inward(v_corner_out[:2], d_in)
        scope.beam((s_line[0][0], s_line[0][1], z_col - 0.12), (s_line[1][0], s_line[1][1], z_col - 0.12), 0.22, 0.06, p["cm_mullion_dk"])
        if d_in > 2.0:
            scope.beam((s_line[0][0], s_line[0][1], z_col - 0.132), (s_line[1][0], s_line[1][1], z_col - 0.132), 0.10, 0.025, p["cm_soffit_warm"])
    for t_rib in (0.0, 0.25, 0.50, 0.75, 1.0):
        rx_o = v0x + (v1x - v0x) * t_rib
        ry_o = v0y + (v1y - v0y) * t_rib
        rx_i = v_atrium_chamfer_in[0][0] + (v_atrium_chamfer_in[1][0] - v_atrium_chamfer_in[0][0]) * t_rib
        ry_i = v_atrium_chamfer_in[0][1] + (v_atrium_chamfer_in[1][1] - v_atrium_chamfer_in[0][1]) * t_rib
        scope.beam((rx_o, ry_o, z_col - 0.115), (rx_i, ry_i, z_col - 0.115), 0.18, 0.065, p["cm_mullion_dk"])
    ne_mid_line = _offset_polyline_inward(v_corner_out[1:], 0.95)
    scope.beam((ne_mid_line[0][0], ne_mid_line[0][1], z_col - 0.125), (ne_mid_line[1][0], ne_mid_line[1][1], z_col - 0.125), 0.22, 0.035, p["cm_soffit_warm"])
    for t_nrib in (0.20, 0.40, 0.60, 0.80, 1.0):
        nx_ro = v1x + (v2x - v1x) * t_nrib
        ny_ro = v1y + (v2y - v1y) * t_nrib
        nx_ri = v_ne_base_in[0][0] + (v_ne_base_in[1][0] - v_ne_base_in[0][0]) * t_nrib
        ny_ri = v_ne_base_in[0][1] + (v_ne_base_in[1][1] - v_ne_base_in[0][1]) * t_nrib
        scope.beam((nx_ro, ny_ro, z_col - 0.115), (nx_ri, ny_ri, z_col - 0.115), 0.16, 0.06, p["cm_mullion_dk"])

    # Continuous mitered corner mullions & seamless mitered parapet coping across NW wing -> V0 -> V1 -> V2 (`P04` seam fix!)
    poly_parapet_out = [(x_wing - 0.06, y_ws), (v0x - 0.06, v0y + 0.04), (v1x, v1y + 0.08), (v2x + 0.06, v2y + 0.06)]
    poly_parapet_in = _offset_polyline_inward(poly_parapet_out, 0.44)
    parapet_ring = [*poly_parapet_out, *reversed(poly_parapet_in)]
    scope.prism(parapet_ring, z_north_top - 0.10, z_north_top + 0.18, p["cm_mullion_dk"], cap_bottom=True, cap_top=True)
    poly_drip_in = _offset_polyline_inward(poly_parapet_out, 0.10)
    scope.prism([*poly_parapet_out, *reversed(poly_drip_in)], z_north_top + 0.18, z_north_top + 0.22, p["cm_fin_silver"], cap_bottom=False, cap_top=True)

    for idx_v, (vx_c, vy_c) in enumerate(v_corner_out):
        v_yaw = math.atan2(v1y - v0y, v1x - v0x) * 0.5 if idx_v == 0 else math.atan2(v2y - v0y, v2x - v0x) * 0.5
        scope.box((vx_c, vy_c, 0.5 * (z_col + z_north_top)), (0.18, 0.18, z_north_top - z_col), p["cm_mullion_dk"], local_yaw=v_yaw)

    # 2a) `45°` 18-Bay Fine-Fin Chamfer (`V0 -> V1`, `16.42 m`, `0.912 m` bay pitch) + `Q55-KA-F/R` Verified Asymmetric `2 + 12 + 4`-Bay 3D LED Cabinet!
    #     - Left/NE (`V1` side): `2` vertical blue-glass bays (`1.82 m`);
    #     - LED white/silver frame: `12` vertical bays (`cab_w = 10.96 m, fw = 10.32 m`), shifted toward `V1` (`t_scr = 10/18 = 0.5556`);
    #     - Right/SW (`V0` side): `4` vertical blue-glass bays (`3.65 m`), keeping bottom-right corner strictly NE of `Col_R` inner face!
    scope.beam((v0x, v0y, z_col + 0.05), (v1x, v1y, z_col + 0.05), 0.28, 0.22, p["cm_mullion_dk"])
    _subdivided_curtain_wall(
        scope, v0x, v0y, v1x, v1y,
        z_bands=z_corner_bands, bay_target_m=0.912,
        glass_mats=blue_tones, mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], slab_mat=p["cm_slab"], slab_depth_m=3.10,
        silver_cap_mat=p["cm_fin_silver"], mullion_depth_m=0.14, mullion_width_m=0.050,
        exterior_spandrel_h=0.38, operable_vents=True, exact_bays=18,
    )
    ch_len = math.hypot(v1x - v0x, v1y - v0y)
    ux_ch_s, uy_ch_s = (v1x - v0x) / ch_len, (v1y - v0y) / ch_len
    nx_ch_o, ny_ch_o = -uy_ch_s, ux_ch_s
    ch_f_yaw = math.atan2(v1y - v0y, v1x - v0x) + math.pi
    t_scr_ka = 10.0 / 18.0  # Exact `4` bays (`3.65 m`) from `V0` (SW/right) and `2` bays (`1.82 m`) from `V1` (NE/left)!
    _build_corner_led_cabinet(
        scope, p,
        v0x + ux_ch_s * (t_scr_ka * ch_len) + nx_ch_o * 0.06,
        v0y + uy_ch_s * (t_scr_ka * ch_len) + ny_ch_o * 0.06,
        12.34, ch_f_yaw, fw=10.32, fh=8.32,
    )

    # 2b) `P11` NE Blue Mirror High Wing (`V1 -> V2`, `19` bays) verified against `Q25-YJ-R` (`x=365..628`) & `Q01-C09-R`:
    #     - Continuous smooth sky-blue top crown row (`z = 21.85..25.25 m`, `19` bays),
    #     - NW `11` bays (`t = 0.035..0.58`): `+0.62 m` proud dark-framed vertical-fin `CapitaMall 凯德MALL` feature box (`z = 7.25..21.85 m`, zero buried duplicate faces!),
    #     - SE `8` bays (`t = 0.58..1.00`): flush sky-blue mirror curtain wall approaching `V2`!
    scope.beam((v1x, v1y, z_col + 0.05), (v2x, v2y, z_col + 0.05), 0.28, 0.22, p["cm_mullion_dk"])
    ne_len = math.hypot(v2x - v1x, v2y - v1y)
    ux_ne, uy_ne = (v2x - v1x) / ne_len, (v2y - v1y) / ne_len
    nx_ne_o, ny_ne_o = -uy_ne, ux_ne
    ne_f_yaw = math.atan2(v2y - v1y, v2x - v1x) + math.pi
    _subdivided_curtain_wall(
        scope, v1x, v1y, v2x, v2y,
        z_bands=[21.85, z_north_top - 0.10], bay_target_m=ne_len / 19.0,
        glass_mats=(p["cm_blue_upper"], p["cm_blue_alt"]), mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], slab_mat=p["cm_slab"], slab_depth_m=2.80,
        operable_vents=True, exact_bays=19,
    )
    t_nb0, t_nb1 = 0.035, 0.58
    p_nb0 = (v1x + ux_ne * (t_nb0 * ne_len), v1y + uy_ne * (t_nb0 * ne_len))
    p_nb1 = (v1x + ux_ne * (t_nb1 * ne_len), v1y + uy_ne * (t_nb1 * ne_len))
    # NW tiny corner margin (`0..t_nb0`) & SE flush sky-blue mirror 8-bay section (`t_nb1..1.0`)
    _subdivided_curtain_wall(
        scope, v1x, v1y, p_nb0[0], p_nb0[1],
        z_bands=[z_col + 0.10, 10.80, 14.50, 18.20, 21.85], bay_target_m=0.95,
        glass_mats=(p["cm_blue_deep"],), mullion_mat=p["cm_mullion_dk"], spandrel_mat=p["cm_spandrel"], exact_bays=1,
    )
    _subdivided_curtain_wall(
        scope, p_nb1[0], p_nb1[1], v2x, v2y,
        z_bands=[z_col + 0.10, 10.80, 14.50, 18.20, 21.85], bay_target_m=1.42,
        glass_mats=blue_tones, mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], slab_mat=p["cm_slab"], slab_depth_m=3.00,
        silver_cap_mat=p["cm_fin_silver"], mullion_depth_m=0.12, mullion_width_m=0.052,
        exterior_spandrel_h=0.40, operable_vents=True, exact_bays=8,
    )
    # Proud `+0.62 m` dark-framed vertical-fin `CapitaMall` feature box on NW half of NE wing (`Q25-YJ-R` `x=505..626`)
    d_ne_proud = 0.62
    q_nb0 = (p_nb0[0] + nx_ne_o * d_ne_proud, p_nb0[1] + ny_ne_o * d_ne_proud)
    q_nb1 = (p_nb1[0] + nx_ne_o * d_ne_proud, p_nb1[1] + ny_ne_o * d_ne_proud)
    _subdivided_curtain_wall(
        scope, q_nb0[0], q_nb0[1], q_nb1[0], q_nb1[1],
        z_bands=[z_col + 0.14, 10.80, 14.50, 18.20, 21.82], bay_target_m=1.35,
        glass_mats=(p["cm_blue_glass"], p["cm_blue_alt"]), mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], slab_mat=p["cm_slab"], slab_depth_m=2.90,
        silver_cap_mat=p["cm_fin_silver"], mullion_depth_m=0.16, mullion_width_m=0.054,
        exterior_spandrel_h=0.32, exact_bays=11,
    )
    # Dark picture-frame border & side cheek returns for the NE proud feature box
    nb_mid = (0.5 * (p_nb0[0] + q_nb1[0]), 0.5 * (p_nb0[1] + q_nb1[1]))
    nb_len = math.hypot(q_nb1[0] - q_nb0[0], q_nb1[1] - q_nb0[1])
    ne_seg_yaw = math.atan2(v2y - v1y, v2x - v1x)
    scope.box((nb_mid[0], nb_mid[1], 21.86), (nb_len + 0.24, d_ne_proud + 0.16, 0.24), p["cm_mullion_dk"], local_yaw=ne_seg_yaw)
    scope.box((nb_mid[0], nb_mid[1], z_col + 0.08), (nb_len + 0.24, d_ne_proud + 0.16, 0.22), p["cm_mullion_dk"], local_yaw=ne_seg_yaw)
    _facade_quad_outward(scope, p_nb0[0], p_nb0[1], q_nb0[0], q_nb0[1], z_col + 0.12, 21.84, p["cm_mullion_dk"])
    _facade_quad_outward(scope, q_nb1[0], q_nb1[1], p_nb1[0], p_nb1[1], z_col + 0.12, 21.84, p["cm_mullion_dk"])
    sx_ne = 0.5 * (q_nb0[0] + q_nb1[0]) + nx_ne_o * 0.16
    sy_ne = 0.5 * (q_nb0[1] + q_nb1[1]) + ny_ne_o * 0.16
    sx_rl = 0.5 * (q_nb0[0] + q_nb1[0]) + nx_ne_o * 0.08
    sy_rl = 0.5 * (q_nb0[1] + q_nb1[1]) + ny_ne_o * 0.08
    for z_rl, w_rl in ((19.65, 10.6), (17.75, 8.4)):
        scope.box((sx_rl, sy_rl, z_rl), (w_rl, 0.14, 0.07), p["cm_mullion_dk"], local_yaw=ne_seg_yaw)
    scope.text_3d("CapitaMall", (sx_ne, sy_ne, 19.65), 1.18, p["cm_logo_navy"], local_yaw=ne_f_yaw, max_width=11.5, bold=True, depth=0.08)
    scope.text_3d("凯德MALL", (sx_ne, sy_ne, 17.75), 1.06, p["cm_sign_white"], local_yaw=ne_f_yaw, max_width=9.2, bold=True, depth=0.07)

    # 2c) `P11` + Round 5 Group 5 Stepped-Down `17.50 m` East Low Wing (`V2 -> E2 (131.50, 56.45)`), verified across `Q35-EL-F/R` & `Q01-C09-R`:
    #     - Orthogonal `V2` high-to-low eave step (`高低檐转折` `25.35 -> 17.50 m`) perpendicular to `e_seg_yaw` with mitered coping;
    #     - Upper `3F-4F` (`z = 9.22..17.50 m`): Continuous sky-blue reflective mirror glass with dense silver vertical fins wrapping `E2` onto `E2 -> p_se_a`!
    #     - Middle `2F` (`z = 5.08..9.22 m`): Dense warm-bronze vertical louvers extending down to sidewalk (`z = 0.16..9.22 m`) on the last `3.40 m`
    #       at `E2` (`低翼末跨` seamless bronze-louver corner wrap, eliminating the false white corner post at `E2`!);
    #     - Ground-floor last bay (`km = 4`, up to `E2 - 3.40 m`): Flush warm off-white stone wall behind `E-EL2` clear-glass wind-vestibule!
    e1x, e1y = 73.40, 61.35
    e2x, e2y = 131.50, 56.45
    e3x, e3y = 131.50, 56.45
    e_seg_yaw = math.atan2(e2y - v2y, e2x - v2x)
    e_f_yaw = e_seg_yaw + math.pi
    e_total_l = math.hypot(e2x - v2x, e2y - v2y)
    ux_ew, uy_ew = (e2x - v2x) / e_total_l, (e2y - v2y) / e_total_l
    nx_ew_o, ny_ew_o = -uy_ew, ux_ew
    nx_ew_i, ny_ew_i = uy_ew, -ux_ew

    # Orthogonal `V2` High-to-Low Eave Step Return (`高低檐转折`: perpendicular to `V1 -> V2 -> E2` with mitered dark coping & corner post!)
    v2_ret_x, v2_ret_y = v2x + nx_ew_i * 7.60, v2y + ny_ew_i * 7.60
    _subdivided_curtain_wall(
        scope, v2x, v2y, v2_ret_x, v2_ret_y,
        z_bands=[z_east_top, 21.42, z_north_top - 0.10], bay_target_m=1.90,
        glass_mats=(p["cm_blue_deep"], p["cm_blue_glass"]), mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], silver_cap_mat=p["cm_fin_silver"],
        mullion_depth_m=0.12, mullion_width_m=0.056, exact_bays=4,
    )
    scope.box((v2x, v2y, 0.5 * (z_east_top + z_north_top + 0.18)), (0.22, 0.22, (z_north_top + 0.18) - z_east_top), p["cm_mullion_dk"], local_yaw=e_seg_yaw)
    scope.beam((v2x, v2y, z_north_top + 0.04), (v2_ret_x, v2_ret_y, z_north_top + 0.04), 0.36, 0.28, p["cm_mullion_dk"])
    _facade_quad_outward(scope, v2x, v2y, v_ne_base_in[1][0], v_ne_base_in[1][1], pz, z_col, p["cm_col_stone"])

    # Macro-bay 1 (`V2 -> E1`): Sky-blue mirror upper transition (`z = 7.45..17.50 m`) above proud `1.5-2`-story (`z = 0.16..7.42 m`) `E-EL1` portal!
    _subdivided_curtain_wall(
        scope, v2x, v2y, e1x, e1y,
        z_bands=[7.45, 10.85, 14.20, z_east_top], bay_target_m=1.40,
        glass_mats=blue_tones, mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], slab_mat=p["cm_slab"], slab_depth_m=2.60,
        silver_cap_mat=p["cm_fin_silver"], mullion_depth_m=0.22, mullion_width_m=0.078,
        exterior_spandrel_h=0.34, operable_vents=True, exact_bays=7,
    )
    # `E-EL1` (`商城相邻整高门套`, `Q35-EL-F` `u=0.618..0.672` & `Q35-CE-F` `u=0.238..0.282`):
    # Round 5 Group 4: Proud `+0.92 m` outward-projecting `7.42 m`-tall dark-charcoal architectural portal surround with
    # crisp brushed-silver inner reveal bezel (`0.12 m`), separating `E-EL1` unmistakably from `C口` low pavilion & `5.10 m` stone bays!
    epor_sc = scope.child((0.5 * (v2x + e1x), 0.5 * (v2y + e1y), 0.0), e_f_yaw)
    pw_ep = 7.96
    z_ep_top = 7.42
    # Flanking light-stone return strips (`0.94 m` each side) + proud `+0.92 m` inverted-U dark charcoal portal surround + silver inner bezel!
    for sgn_ep in (-1.0, 1.0):
        epor_sc.box((sgn_ep * 4.44, 0.20, 0.5 * (pz + z_col)), (0.94, 0.44, z_col - pz), p["cm_col_stone"])
        epor_sc.box((sgn_ep * (0.5 * pw_ep - 0.40), -0.44, 0.5 * (pz + z_ep_top)), (0.80, 1.12, z_ep_top - pz), p["podium_charcoal"])
        epor_sc.box((sgn_ep * (0.5 * pw_ep - 0.84), -0.45, 0.5 * (pz + z_ep_top - 0.84)), (0.09, 1.06, z_ep_top - 0.84 - pz), p["metro_grey"])
        # Side-wall vertical mullion fins (`侧墙竖梃`) inside the deep porch reveal cheeks (`y = 0.22..2.20 m`)
        for ky_sm in (0.36, 0.96, 1.56, 2.12):
            epor_sc.box((sgn_ep * (0.5 * pw_ep - 0.78), ky_sm, 0.5 * (pz + z_ep_top - 0.84)), (0.09, 0.13, z_ep_top - 0.84 - pz), p["cm_mullion_dk"])
            epor_sc.box((sgn_ep * (0.5 * pw_ep - 0.73), ky_sm, 0.5 * (pz + z_ep_top - 0.84)), (0.025, 0.04, z_ep_top - 0.88 - pz), p["cm_fin_silver"])
    epor_sc.box((0.0, -0.46, z_ep_top - 0.42), (pw_ep + 0.14, 1.16, 0.84), p["podium_charcoal"])
    epor_sc.box((0.0, -0.47, z_ep_top - 0.86), (pw_ep - 1.60, 1.08, 0.08), p["metro_grey"])
    epor_sc.box((0.0, -1.03, z_ep_top - 0.04), (pw_ep + 0.18, 0.05, 0.09), p["cm_fin_silver"])
    # Subtle `凯德MALL` secondary portal emblem + `Q55-CP-F/R` horizontal louver texture on NW cheek of `E-EL1` (`1.5层深灰横百叶外凸门套箱`)
    epor_sc.text_3d("凯德MALL", (0.0, -1.06, z_ep_top - 0.44), 0.34, p["cm_sign_white"], local_yaw=0.0, max_width=3.60, bold=True, depth=0.04)
    for zl_ep in range(1, 13):
        zc_l = pz + 0.45 + zl_ep * 0.52
        if zc_l < z_ep_top - 0.15:
            epor_sc.box((0.5 * pw_ep - 0.40, -1.02, zc_l), (0.76, 0.03, 0.035), p["cm_fin_silver"])
            epor_sc.box((-0.5 * pw_ep + 0.40, -1.02, zc_l), (0.76, 0.03, 0.035), p["cm_fin_silver"])
    # Deep dark-charcoal porch shadow enclosure (`门廊阴影`: dark ceiling, dark side cheeks & deep dark inner lobby throat `y = 0.20..3.65 m`)
    epor_sc.box((0.0, 1.85, pz + 0.03), (pw_ep - 1.36, 3.60, 0.06), p["step_granite"])
    epor_sc.box((0.0, 1.85, z_ep_top - 0.82), (pw_ep - 1.36, 3.55, 0.10), p["podium_charcoal"])
    for sgn_sh in (-1.0, 1.0):
        epor_sc.box((sgn_sh * (0.5 * pw_ep - 0.78), 1.92, 0.5 * (pz + z_ep_top - 0.78)), (0.12, 3.45, z_ep_top - 0.78 - pz), p["cm_room_dk"])
    epor_sc.box((0.0, 3.58, 0.5 * (pz + z_ep_top - 0.78)), (pw_ep - 1.44, 0.16, z_ep_top - 0.78 - pz), p["cm_room_dk"])
    epor_sc.box((0.0, 3.15, z_ep_top - 0.90), (pw_ep - 2.20, 0.32, 0.04), p["cm_soffit_warm"])
    # 3D Projecting Glass Wind-Vestibule Planes (`门斗玻璃面`: front glass wall at `y = 0.52 m`, side return glass cheeks `y = 0.52..1.98 m`, slim roof `z = 3.38 m`)
    vw_ep = 5.20
    epor_sc.box((0.0, 1.25, pz + 3.36), (vw_ep + 0.12, 1.50, 0.10), p["cm_mullion_dk"])
    epor_sc.box((0.0, 1.25, pz + 3.30), (vw_ep - 0.24, 1.26, 0.03), p["cm_portal_white"])
    for sgn_vx in (-1.0, 1.0):
        vx_s = sgn_vx * 0.5 * vw_ep
        epor_sc.box((vx_s, 0.52, pz + 1.68), (0.09, 0.11, 3.36), p["cm_mullion_dk"])
        epor_sc.box((vx_s, 1.25, pz + 1.68), (0.07, 0.10, 3.32), p["cm_mullion_dk"])
        if sgn_vx > 0:
            _quad_v(epor_sc, vx_s, 0.56, vx_s, 1.96, pz + 0.08, pz + 3.32, p["cm_clear_glass"])
        else:
            _quad_v(epor_sc, vx_s, 1.96, vx_s, 0.56, pz + 0.08, pz + 3.32, p["cm_clear_glass"])
        _build_double_shop_door(
            epor_sc.child((sgn_vx * 1.24, 0.34, 0.0), 0.0),
            p, 2.24, 2.96, pz, p["cm_mullion_dk"], p["cm_fin_silver"], p["cm_clear_glass"], recess_y=0.20,
        )
    epor_sc.box((0.0, 0.52, pz + 1.68), (0.14, 0.12, 3.36), p["cm_mullion_dk"])
    epor_sc.quad((-0.5 * vw_ep + 0.06, 0.54, pz + 2.96), (0.5 * vw_ep - 0.06, 0.54, pz + 2.96),
                 (0.5 * vw_ep - 0.06, 0.54, pz + 3.32), (-0.5 * vw_ep + 0.06, 0.54, pz + 3.32), p["cm_clear_glass"])
    # Upper recessed dark-mullioned clerestory curtain wall (`y = 1.98 m, z = pz + 3.38 .. z_ep_top - 0.80`)
    epor_sc.quad((-3.08, 1.98, pz + 3.38), (3.08, 1.98, pz + 3.38), (3.08, 1.98, z_ep_top - 0.80), (-3.08, 1.98, z_ep_top - 0.80), p["cm_clear_glass"])
    for kx_cl in (-2.05, -1.02, 0.0, 1.02, 2.05):
        epor_sc.box((kx_cl, 1.94, 0.5 * (pz + 3.38 + z_ep_top - 0.80)), (0.08, 0.14, (z_ep_top - 0.80) - (pz + 3.38)), p["cm_mullion_dk"])
    # Razor-slim `0.11 m` steel-and-glass rain canopy (`雨棚厚度 0.11 m`, overhanging `1.52 m` outward + 3 stainless tie-rods)
    epor_sc.box((0.0, -0.72, 3.60), (pw_ep - 1.24, 1.54, 0.075), p["cm_mullion_dk"])
    epor_sc.box((0.0, -0.72, 3.655), (pw_ep - 1.38, 1.42, 0.035), p["cm_canopy_glass"])
    epor_sc.box((0.0, -1.50, 3.61), (pw_ep - 1.20, 0.04, 0.095), p["cm_fin_silver"])
    for kx_tr in (-2.25, 0.0, 2.25):
        epor_sc.beam((kx_tr, -1.46, 3.60), (kx_tr, 0.45, 3.60), 0.06, 0.075, p["cm_mullion_dk"])
        epor_sc.cylinder((kx_tr, -1.36, 3.65), (kx_tr, -0.22, 4.88), 0.020, p["cm_fin_silver"], 6)

    # Macro-bays 2..6 (`E1 -> E2`, `5` macro-bays):
    # - Upper `3F-4F` (`z = 9.22..17.50 m`): Continuous Sky-Blue Reflective Mirror Glass with dense silver vertical fins (`Q35-EL-F/R`!)
    # - Middle `2F` (`z = 5.08..9.22 m`): Dense warm-bronze vertical metal louvers (`cm_shop_bronze`) extending all the way to sidewalk (`z = pz..9.22 m`)
    #   on the last `3.40 m` at `E2` (`低翼末跨` bronze-louver corner wrap!)
    _subdivided_curtain_wall(
        scope, e1x, e1y, e2x, e2y,
        z_bands=[9.22, 13.36, z_east_top], bay_target_m=1.26,
        glass_mats=blue_tones, mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], slab_mat=p["cm_slab"], slab_depth_m=2.60,
        silver_cap_mat=p["cm_fin_silver"], mullion_depth_m=0.22, mullion_width_m=0.078,
        exterior_spandrel_h=0.34, operable_vents=True, exact_bays=46,
    )
    e12_len = math.hypot(e2x - e1x, e2y - e1y)
    e2_wrap_w = 3.40
    p_e2_stone_end = (e2x - ux_ew * e2_wrap_w, e2y - uy_ew * e2_wrap_w)
    _facade_quad_outward(scope, e1x, e1y, p_e2_stone_end[0], p_e2_stone_end[1], 5.08, 9.22, p["podium_charcoal"])
    _facade_quad_outward(scope, p_e2_stone_end[0], p_e2_stone_end[1], e2x, e2y, pz, 9.22, p["podium_charcoal"])
    n_elouv = int(round(e12_len / 0.58))
    for kel in range(n_elouv + 1):
        sl_e = kel * (e12_len / n_elouv)
        lx_el = e1x + ux_ew * sl_e + nx_ew_o * 0.11
        ly_el = e1y + uy_ew * sl_e + ny_ew_o * 0.11
        zl_bot = pz if sl_e >= (e12_len - e2_wrap_w - 0.05) else 5.08
        scope.box((lx_el, ly_el, 0.5 * (zl_bot + 9.22)), (0.085, 0.22, 9.22 - zl_bot), p["cm_shop_bronze"], local_yaw=e_seg_yaw)
    scope.beam((v2x, v2y, z_east_top + 0.12), (e3x, e3y, z_east_top + 0.12), 0.38, 0.28, p["podium_charcoal"])
    scope.beam((v2x + nx_ew_o * 0.16, v2y + ny_ew_o * 0.16, z_east_top + 0.27),
               (e3x + nx_ew_o * 0.16, e3y + ny_ew_o * 0.16, z_east_top + 0.27), 0.08, 0.05, p["cm_fin_silver"])

    # Structural Dark Vertical Macro-Dividers (`km = 0..4`) + Ground-Floor Stone Piers (`km = 0..4` ONLY — NO white pier at `E2`!)
    n_macro = 5
    macro_w = e12_len / n_macro
    fascia_accents = (p["cm_scr_cerulean"], p["cm_shop_bronze"], p["cm_ad_rose"], p["cm_shop_fascia"], p["cm_scr_amber"])
    for km in range(n_macro):
        px_m = e1x + ux_ew * (km * macro_w)
        py_m = e1y + uy_ew * (km * macro_w)
        # Upper dark macro-divider fin (`z = 5.08..z_east_top`)
        scope.box((px_m + nx_ew_o * 0.15, py_m + ny_ew_o * 0.15, 0.5 * (5.08 + z_east_top)),
                  (0.26, 0.32, z_east_top - 5.08), p["podium_charcoal"], local_yaw=e_seg_yaw)
        # Ground-floor East-facing Light-Stone Pier (`东向石材基座壁柱`, `z = 0.16..4.72 m`, stops cleanly before `E2` bronze wrap!)
        scope.box((px_m + nx_ew_i * 0.18, py_m + ny_ew_i * 0.18, 0.5 * (pz + 4.72)),
                  (1.24, 0.64, 4.72 - pz), p["cm_col_stone"], local_yaw=e_seg_yaw)
        scope.box((px_m + nx_ew_i * 0.16, py_m + ny_ew_i * 0.16, pz + 0.16),
                  (1.30, 0.68, 0.32), p["step_granite"], local_yaw=e_seg_yaw)

    # Continuous East-facing Light-Stone Cornice Lintel (`z = 4.72..5.10 m`, terminating at `p_e2_stone_end` against `E2` bronze louvers!)
    scope.beam((e1x + nx_ew_i * 0.12, e1y + ny_ew_i * 0.12, 4.90),
               (p_e2_stone_end[0] + nx_ew_i * 0.12, p_e2_stone_end[1] + ny_ew_i * 0.12, 4.90), 0.72, 0.38, p["cm_col_stone"])
    for km in range(n_macro):
        mc_s = (km + 0.5) * macro_w
        mcx = e1x + ux_ew * mc_s
        mcy = e1y + uy_ew * mc_s
        # Upper framed architectural display panel ONLY on NW/mid 3 bays (`km in (0, 1, 2)`), keeping `km = 3, 4` (`低翼末跨`) clean mirror glass (`Q35-EL-R`!)
        if km < 3:
            up_sc = scope.child((mcx + nx_ew_o * 0.18, mcy + ny_ew_o * 0.18, 10.85), e_f_yaw)
            up_sc.box((0.0, -0.04, 0.0), (5.10, 0.12, 3.25), p["cm_fin_silver"])
            up_sc.box((0.0, -0.09, 0.0), (4.78, 0.06, 2.94), p["cm_shop_bronze"] if km % 2 == 0 else p["cm_frame_navy"])
        if km == 4:
            # `低翼末跨` (`Q35-EL-R` `u = 0.39..0.48`): Flush warm off-white stone cladding wall (`4*macro_w .. e12_len - e2_wrap_w`)
            # framing `E-EL2` clear-glass wind-vestibule and meeting the `3.40 m` `E2` bronze-louver corner wrap cleanly!
            s4_a = 4.0 * macro_w + 0.55
            s4_b = e12_len - e2_wrap_w
            s4_c, s4_w = 0.5 * (s4_a + s4_b), s4_b - s4_a
            fl_sc = scope.child((e1x + ux_ew * s4_c + nx_ew_i * 0.16, e1y + uy_ew * s4_c + ny_ew_i * 0.16, 0.0), e_f_yaw)
            fl_sc.box((0.0, 0.0, pz + 0.16), (s4_w + 0.08, 0.62, 0.32), p["step_granite"])
            fl_sc.box((0.0, 0.0, 0.5 * (pz + 0.32 + 4.74)), (s4_w + 0.04, 0.56, 4.74 - (pz + 0.32)), p["cm_col_stone"])
            for xj_s4 in (-0.18 * s4_w, 0.22 * s4_w):
                fl_sc.box((xj_s4, -0.29, 0.5 * (pz + 0.32 + 4.72)), (0.05, 0.03, 4.40 - pz), p["cm_mullion_dk"])
            # Subtle low-relief red/navy architectural plaque above left stone sub-panel (`Q35-EL-R` `u = 0.415`, zero invented text)
            fl_sc.box((0.24 * s4_w, -0.31, 3.88), (1.85, 0.05, 0.46), p["cm_portal_white"])
            fl_sc.box((0.30 * s4_w, -0.34, 3.88), (0.34, 0.03, 0.34), p["cm_ad_red"])
            continue
        # Ground-floor recessed (`0.92 m` behind stone piers) retail shopfront bay (`km = 0..3`)
        sh_e = scope.child((mcx + nx_ew_i * 0.88, mcy + ny_ew_i * 0.88, 0.0), e_f_yaw)
        bw_e = macro_w - 1.30
        sh_e.box((0.0, -0.42, 4.66), (bw_e + 0.10, 0.90, 0.08), p["cm_soffit_warm"])
        sh_e.box((0.0, 0.06, 4.18), (bw_e, 0.22, 0.82), fascia_accents[km % len(fascia_accents)])
        sh_e.box((0.0, -0.06, 4.18), (bw_e * 0.58, 0.04, 0.15), p["cm_portal_white"])
        sh_e.box((0.0, 1.35, 0.5 * (pz + 3.85)), (bw_e - 0.16, 0.12, 3.85 - pz), p["cm_shop_wall"])
        sh_e.box((0.0, 1.25, pz + 2.80), (bw_e * 0.72, 0.08, 0.10), p["cm_lobby_glow"])
        _build_double_shop_door(sh_e, p, 2.35, 2.95, pz, p["cm_mullion_dk"], p["cm_fin_silver"], p["cm_clear_glass"], recess_y=0.22)
        for sgn_gl in (-1.0, 1.0):
            gx_a = 1.22 if sgn_gl > 0 else (-0.5 * bw_e + 0.08)
            gx_b = (0.5 * bw_e - 0.08) if sgn_gl > 0 else -1.22
            sh_e.quad((gx_a, 0.12, pz + 0.12), (gx_b, 0.12, pz + 0.12), (gx_b, 0.12, 3.74), (gx_a, 0.12, 3.74), p["cm_clear_glass"])
            sh_e.box((0.5 * (gx_a + gx_b), 0.10, pz + 0.06), (gx_b - gx_a, 0.14, 0.12), p["cm_base_dark"])
        sh_e.quad((-1.18, 0.14, pz + 2.95), (1.18, 0.14, pz + 2.95), (1.18, 0.14, 3.74), (-1.18, 0.14, 3.74), p["cm_clear_glass"])

    # `E-EL2` (`Q35-EL-R` `u=0.395..0.460`): Articulated single-plane glass wind-vestibule box centered on flush stone bay (`km = 4`)
    km4_s = 0.5 * ((4.0 * macro_w + 0.65) + (e12_len - e2_wrap_w))
    wv_sc = scope.child((e1x + ux_ew * km4_s + nx_ew_o * 0.42, e1y + uy_ew * km4_s + ny_ew_o * 0.42, 0.0), e_f_yaw)
    # `Q55-CP-F/R` Verified Slight Forecourt Terrace Edge & Black Vertical-Picket Iron Railing SE of `E-EL1` (`E1 -> E2 - 5.5 m`):
    # Strictly inside the mall's own `[2.85..3.35 m]` forecourt edge (`>= 1.8 m` south of `street.py` `south_aux_local` parking lane!)
    fc_len = e12_len - 5.50
    fc_cx = e1x + ux_ew * (0.5 * fc_len + 1.20) + nx_ew_o * 3.15
    fc_cy = e1y + uy_ew * (0.5 * fc_len + 1.20) + ny_ew_o * 3.15
    fc_sc = scope.child((fc_cx, fc_cy, 0.0), e_seg_yaw)
    fc_sc.box((0.0, 0.0, 0.34), (fc_len, 0.32, 0.40), p["step_granite"])
    fc_sc.box((0.0, 0.0, 0.56), (fc_len + 0.06, 0.38, 0.05), p["cm_col_stone"])
    fc_sc.box((0.0, 0.02, 1.32), (fc_len, 0.045, 0.045), p["cm_ad_black"])
    fc_sc.box((0.0, 0.02, 0.68), (fc_len, 0.040, 0.035), p["cm_ad_black"])
    n_fc_p = int(round(fc_len / 1.45))
    for kfp in range(n_fc_p + 1):
        xfp = -0.5 * fc_len + kfp * (fc_len / n_fc_p)
        fc_sc.box((xfp, 0.02, 0.96), (0.045, 0.045, 0.76), p["cm_ad_black"])
    wv_w, wv_h = 3.36, 3.06
    wv_sc.box((0.0, 0.14, pz + 0.02), (wv_w + 0.16, 1.44, 0.04), p["step_granite"])
    wv_sc.box((0.0, 0.12, pz + wv_h + 0.05), (wv_w + 0.22, 1.46, 0.10), p["podium_charcoal"])
    wv_sc.box((0.0, -0.62, pz + wv_h + 0.06), (wv_w + 0.26, 0.04, 0.09), p["cm_fin_silver"])
    wv_sc.box((0.0, 0.14, pz + wv_h - 0.02), (wv_w - 0.16, 1.20, 0.03), p["cm_portal_white"])
    _build_double_shop_door(wv_sc.child((0.0, -0.72, 0.0), 0.0), p, 2.08, 2.68, pz, p["cm_mullion_dk"], p["cm_fin_silver"], p["cm_clear_glass"], recess_y=0.18)
    wv_sc.quad((-0.5 * wv_w + 0.05, -0.54, pz + 2.68), (0.5 * wv_w - 0.05, -0.54, pz + 2.68),
               (0.5 * wv_w - 0.05, -0.54, pz + wv_h), (-0.5 * wv_w + 0.05, -0.54, pz + wv_h), p["cm_clear_glass"])
    for sgn_wv in (-1.0, 1.0):
        vx_w = sgn_wv * 0.5 * wv_w
        wv_sc.box((vx_w, -0.54, pz + 0.5 * wv_h), (0.085, 0.095, wv_h), p["podium_charcoal"])
        wv_sc.box((vx_w, 0.14, pz + 0.5 * wv_h), (0.07, 0.085, wv_h), p["cm_mullion_dk"])
        if sgn_wv > 0:
            _quad_v(wv_sc, 1.06, -0.54, vx_w - 0.04, -0.54, pz + 0.06, pz + 2.68, p["cm_clear_glass"])
            _quad_v(wv_sc, vx_w, -0.54, vx_w, 0.82, pz + 0.06, pz + wv_h, p["cm_clear_glass"])
        else:
            _quad_v(wv_sc, vx_w + 0.04, -0.54, -1.06, -0.54, pz + 0.06, pz + 2.68, p["cm_clear_glass"])
            _quad_v(wv_sc, vx_w, 0.82, vx_w, -0.54, pz + 0.06, pz + wv_h, p["cm_clear_glass"])

    # 2) Southeast End Facade (`裙房东南端立面`: `E2 (131.50, 56.45) -> E_SW (127.40, 12.00)`, `44.6 m` wide, `Q35-EL-R` `x=18.4%..37.8%W`!):
    #    - Flanking NE (`t = 0.00..0.24`) & SW (`t = 0.62..1.00`) zones clad in dense bronze-grey vertical metal louvers
    #      (with upper `z = 9.22..z_east_top` reflective fin glass wrapping the NE corner `t = 0.00..0.24`!),
    #    - Central recessed mirror-glass feature bay (`t = 0.24..0.62`) topped by a proud taupe-stone `凯德MALL` crown (`z = 13.90..18.05 m`)
    #      and a projecting **4-gable triangular pleated glass canopy (`4折三角玻璃挑篷`)** at `z = 5.30..6.35 m`!
    eswx, eswy = 127.40, 12.00
    se_len = math.hypot(eswx - e2x, eswy - e2y)
    ux_se, uy_se = (eswx - e2x) / se_len, (eswy - e2y) / se_len
    nx_se_o, ny_se_o = -uy_se, ux_se
    se_yaw = math.atan2(eswy - e2y, eswx - e2x)
    se_f_yaw = se_yaw + math.pi

    p_se_a = (e2x + ux_se * (0.24 * se_len), e2y + uy_se * (0.24 * se_len))
    p_se_b = (e2x + ux_se * (0.62 * se_len), e2y + uy_se * (0.62 * se_len))
    # NE corner wrap (`E2 -> p_se_a`): lower bronze-grey vertical louvers (`z = pz..9.22 m`) + upper sky-blue reflective fin glass (`z = 9.22..z_east_top`, continuous around `E2`!)
    _facade_quad_outward(scope, e2x, e2y, p_se_a[0], p_se_a[1], pz, 9.22, p["podium_charcoal"])
    _subdivided_curtain_wall(
        scope, e2x, e2y, p_se_a[0], p_se_a[1],
        z_bands=[9.22, 13.36, z_east_top], bay_target_m=1.22,
        glass_mats=blue_tones, mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], slab_mat=p["cm_slab"], slab_depth_m=2.40,
        silver_cap_mat=p["cm_fin_silver"],
        mullion_depth_m=0.22, mullion_width_m=0.078, exterior_spandrel_h=0.34, exact_bays=9,
    )
    scope.box((e2x, e2y, 0.5 * (9.22 + z_east_top + 0.16)), (0.20, 0.20, (z_east_top + 0.16) - 9.22), p["cm_mullion_dk"], local_yaw=e_seg_yaw)
    n_louv_ne = 18
    for kl in range(n_louv_ne + 1):
        tl = (kl / n_louv_ne) * 0.24
        lx_l = e2x + ux_se * (tl * se_len) + nx_se_o * 0.12
        ly_l = e2y + uy_se * (tl * se_len) + ny_se_o * 0.12
        scope.box((lx_l, ly_l, 0.5 * (pz + 9.22)), (0.09, 0.22, 9.22 - pz), p["cm_shop_bronze"], local_yaw=se_yaw)

    # SW flank (`p_se_b -> E_SW`): full-height dense bronze-grey vertical louver pier (`z = pz..z_east_top`) + SW return closure
    _facade_quad_outward(scope, p_se_b[0], p_se_b[1], eswx, eswy, pz, z_east_top, p["podium_charcoal"])
    n_louv_sw = 26
    for kl in range(n_louv_sw + 1):
        tl = 0.62 + (kl / n_louv_sw) * 0.38
        lx_l = e2x + ux_se * (tl * se_len) + nx_se_o * 0.12
        ly_l = e2y + uy_se * (tl * se_len) + ny_se_o * 0.12
        scope.box((lx_l, ly_l, 0.5 * (pz + z_east_top)), (0.09, 0.22, z_east_top - pz), p["cm_shop_bronze"], local_yaw=se_yaw)
    _facade_quad_outward(scope, eswx, eswy, 76.80, 8.80, pz, z_east_top, p["podium_charcoal"])
    _facade_quad_outward(scope, 76.80, 8.80, 76.80, -64.80, pz, z_east_top, p["podium_charcoal"])

    # Central Glazed Feature Bay (`p_se_a -> p_se_b`): dark mirror glass (`z = pz..13.95 m`) + proud taupe-stone `凯德MALL` crown + 4-peak glass canopy!
    _subdivided_curtain_wall(
        scope, p_se_a[0], p_se_a[1], p_se_b[0], p_se_b[1],
        z_bands=[pz + 0.10, 5.25, 9.60, 13.95], bay_target_m=2.12,
        glass_mats=(p["podium_glass"], p["cm_clear_glass"]), mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], silver_cap_mat=p["cm_fin_silver"], exact_bays=8,
    )
    se_ctr_w = math.hypot(p_se_b[0] - p_se_a[0], p_se_b[1] - p_se_a[1])
    se_ctr_sc = scope.child((0.5 * (p_se_a[0] + p_se_b[0]), 0.5 * (p_se_a[1] + p_se_b[1]), 0.0), se_f_yaw)
    # Proud warm-taupe stone crown panel (`z = 13.95..18.05 m`) + brushed-silver `凯德MALL` sign (`Q35-EL-R` `x=250..305`)
    se_ctr_sc.box((0.0, -0.24, 16.00), (se_ctr_w + 0.40, 0.56, 4.10), p["res_taupe"])
    se_ctr_sc.box((0.0, -0.26, 18.09), (se_ctr_w + 0.52, 0.64, 0.14), p["podium_charcoal"])
    se_ctr_sc.text_3d("凯德MALL", (0.0, -0.56, 16.05), 1.15, p["cm_sign_white"], local_yaw=0.0, max_width=se_ctr_w - 2.4, bold=True, depth=0.08)
    # 4-Gable Triangular Pleated Glass Canopy (`4折三角玻璃挑篷`, `z = 5.30..6.38 m`, projecting `2.15 m` outward!)
    n_gables = 4
    gw = (se_ctr_w - 0.60) / n_gables
    gx0 = -0.5 * (se_ctr_w - 0.60)
    for kg_c in range(n_gables):
        ga = gx0 + kg_c * gw
        gm = ga + 0.5 * gw
        gb = ga + gw
        gv = [
            (ga, 0.05, 5.32), (ga, -2.15, 5.26),
            (gm, 0.05, 6.36), (gm, -2.25, 6.24),
            (gb, 0.05, 5.32), (gb, -2.15, 5.26),
        ]
        se_ctr_sc.mesh(gv, ((0, 1, 3, 2), (2, 3, 5, 4)), p["cm_canopy_glass"])
        se_ctr_sc.beam((ga, 0.05, 5.32), (gm, -2.25, 6.24), 0.06, 0.07, p["podium_charcoal"])
        se_ctr_sc.beam((gb, 0.05, 5.32), (gm, -2.25, 6.24), 0.06, 0.07, p["podium_charcoal"])
        se_ctr_sc.beam((gm, 0.05, 6.36), (gm, -2.25, 6.24), 0.07, 0.08, p["cm_fin_silver"])
        se_ctr_sc.cylinder((gm, -1.95, 6.18), (gm, 0.02, 7.85), 0.022, p["cm_fin_silver"], 6)

    # 3) Freestanding White-and-Green Framed `"地下停车场"` Underground Parking Ramp Pavilion (`Q35-EL-R` `x=185..330, y=425..475`!):
    #    Positioned `3.8 m` east of the SE End Facade, opening toward NE (`+Y` toward `太阳宫南街`), with enclosed descending ramp!
    rg_sc = scope.child((0.5 * (p_se_a[0] + p_se_b[0]) + nx_se_o * 4.25, 0.5 * (p_se_a[1] + p_se_b[1]) + ny_se_o * 4.25 + 3.20, pz), se_yaw)
    rg_len, rg_w, rg_h = 12.60, 4.90, 3.26
    hrx, hry = 0.5 * rg_len, 0.5 * rg_w
    # Low granite ramp kerbs + enclosed descending ramp slab & dark underground tunnel bulkhead (opening at `-X` = NE toward `太阳宫南街`!)
    for sgn_ry in (-1.0, 1.0):
        rg_sc.box((0.0, sgn_ry * (hry - 0.12), 0.20), (rg_len, 0.24, 0.40), p["step_granite"])
    rg_sc.box((hrx - 0.12, 0.0, 0.20), (0.24, rg_w - 0.40, 0.40), p["step_granite"])
    rg_sc.quad((-hrx + 0.2, -hry + 0.24, 0.02), (hrx - 0.2, -hry + 0.24, 0.01),
               (hrx - 0.2, hry - 0.24, 0.01), (-hrx + 0.2, hry - 0.24, 0.02), p["cm_room_dk"])
    # Sloped interior ramp hood descending from `x = +0.5 -> +hrx` so transparent glass shows descending garage throat!
    rg_sc.quad((0.40, -hry + 0.22, 2.15), (hrx - 0.18, -hry + 0.22, 1.15),
               (hrx - 0.18, hry - 0.22, 1.15), (0.40, hry - 0.22, 2.15), p["podium_charcoal"])
    _quad_v(rg_sc, 0.40, hry - 0.24, 0.40, -hry + 0.24, 0.02, 2.14, p["cm_room_dk"])
    # Crisp white steel frame + green accent trim + 5-bay transparent glass side walls (`绿白框地下车库坡道出入口亭`)
    n_rg_bays = 5
    dx_rg = rg_len / n_rg_bays
    for krg in range(n_rg_bays + 1):
        xr_p = -hrx + krg * dx_rg
        for sgn_ry in (-1.0, 1.0):
            rg_sc.box((xr_p, sgn_ry * (hry - 0.10), 0.5 * (0.40 + rg_h - 0.36)), (0.18, 0.18, rg_h - 0.76), p["mod_white"])
        if krg < n_rg_bays:
            xa_g, xb_g = xr_p + 0.10, xr_p + dx_rg - 0.10
            _quad_v(rg_sc, xb_g, hry - 0.10, xa_g, hry - 0.10, 0.42, rg_h - 0.38, p["cm_canopy_glass"])
            _quad_v(rg_sc, xa_g, -hry + 0.10, xb_g, -hry + 0.10, 0.42, rg_h - 0.38, p["cm_canopy_glass"])
    _quad_v(rg_sc, hrx - 0.10, -hry + 0.18, hrx - 0.10, hry - 0.18, 0.42, rg_h - 0.38, p["cm_canopy_glass"])
    # White perimeter roof fascia + green lower accent stripe + NE entrance header `"地下停车场"`
    rg_sc.box((0.0, 0.0, rg_h - 0.18), (rg_len + 0.28, rg_w + 0.28, 0.36), p["mod_white"])
    rg_sc.box((0.0, 0.0, rg_h - 0.38), (rg_len + 0.30, rg_w + 0.30, 0.08), p["cm_canopy_grn"])
    rg_sc.box((0.40, 0.0, rg_h + 0.03), (rg_len - 0.90, rg_w - 0.10, 0.06), p["metro_grey"])
    rg_sc.box((-hrx - 0.12, 0.0, rg_h - 0.16), (0.12, rg_w - 0.30, 0.42), p["cm_canopy_grn"])
    rg_sc.text_3d("地下停车场", (-hrx - 0.20, 0.0, rg_h - 0.16), 0.28, p["cm_sign_white"], local_yaw=-1.5707963, max_width=rg_w - 0.80, bold=True, depth=0.03)

    # b) `P07` + Round 4 Group 5 THREE (`3`) Full-Height Off-White Stone Square Mega-Columns under the 45° LED Screen (`Q25-KD-R`!):
    #    Outer `V0`/`V1` columns inset `1.10 m` to align under the `13.60 m` LED screen bezel, `t_mid_col = 0.485` matching
    #    the `53.7% : 46.3%` (`NE showcase : SW main entrance`) visual inter-column span ratio in `Q25-KD-R`!
    chamfer_len = math.hypot(v1x - v0x, v1y - v0y)
    ux_ch, uy_ch = (v1x - v0x) / chamfer_len, (v1y - v0y) / chamfer_len
    nx_in_ch, ny_in_ch = uy_ch, -ux_ch
    chamfer_yaw = math.atan2(v1y - v0y, v1x - v0x)
    ne_yaw = math.atan2(v2y - v1y, v2x - v1x)
    d_col_center = 1.58  # `Q55-KA-F/R` verified: outer stone face recessed `0.94 m` inside `V0->V1` upper glass overhang (`大屏下悬挑`) + `4.27 m` inner porch!
    t_mid_col = 0.485    # `Q25-KD-R` & `Q55-KA-R` span ratio: NE showcase span slightly wider than SW-central Main Entrance span!
    mega_cols = [
        (v0x + ux_ch * 1.16 + nx_in_ch * d_col_center, v0y + uy_ch * 1.16 + ny_in_ch * d_col_center, chamfer_yaw, 1.28),  # Right/SW column (`Col_R` under Bay 12)
        (v0x + ux_ch * (t_mid_col * chamfer_len) + nx_in_ch * d_col_center, v0y + uy_ch * (t_mid_col * chamfer_len) + ny_in_ch * d_col_center, chamfer_yaw, 1.22),  # Middle dividing column (`Col_M`)
        (v0x + ux_ch * (chamfer_len - 1.16) + nx_in_ch * d_col_center, v0y + uy_ch * (chamfer_len - 1.16) + ny_in_ch * d_col_center, chamfer_yaw, 1.28),  # Left/NE column (`Col_L` under Bay 1)
        (v2x - 0.65, v2y - 1.45, ne_yaw, 1.06),  # Transition stone pier at `V2`
    ]
    for cx, cy, c_yaw, cs in mega_cols:
        c_sc = scope.child((cx, cy, 0.0), c_yaw)
        cap_h = 0.18
        sh_h = (z_col - 0.10) - pz - cap_h
        # Flush `0.05 m` stainless/granite base reveal directly on `pz = 0.16 m` plaza (`Q25-KD-R`: 柱脚直接落于平广场)
        c_sc.box((0.0, 0.0, pz + 0.025), (cs + 0.03, cs + 0.03, 0.05), p["step_granite"])
        c_sc.box((0.0, 0.0, pz + 0.5 * sh_h), (cs, cs, sh_h), p["cm_col_stone"])
        for z_j in (1.55, 2.70, 3.85, 5.00, 6.10):
            if z_j < z_col - 0.35:
                c_sc.box((0.0, 0.0, z_j), (cs + 0.022, cs + 0.022, 0.032), p["cm_mullion_dk"])
        c_sc.box((0.0, 0.0, z_col - 0.10 - 0.5 * cap_h), (cs + 0.02, cs + 0.02, cap_h), p["podium_charcoal"])

    # Clean flush terrace curb return strictly behind `HEYTEA` north corner (`y_ht_n`, `1.45 m` clear behind `Col_R`!)
    scope.box((x_flush_bay + 0.22, y_ht_n - 0.12, 0.5 * (pz + bz)), (0.55, 0.24, bz - pz), p["step_granite"])

    # c) `P07` + Round 5 Group 3 Deep-Recessed (`5.85 m` behind upper glass brow) Two-Span Screen-Underneath Elevation (`Q25-KD-R`!):
    #    - Clean inward glass return from `HEYTEA` north end `(x_flush_bay, y_ht_n)` directly behind `Col_R` to `v_atrium_chamfer_in[0]`!
    _subdivided_curtain_wall(
        scope, x_flush_bay, y_ht_n, v_atrium_chamfer_in[0][0], v_atrium_chamfer_in[0][1],
        z_bands=(pz + 0.10, 3.95, z_col - 0.10), bay_target_m=1.60,
        glass_mats=(p["cm_clear_glass"],), mullion_mat=p["cm_mullion_dk"], silver_cap_mat=p["cm_fin_silver"],
    )
    _subdivided_curtain_wall(
        scope, v_atrium_chamfer_in[1][0], v_atrium_chamfer_in[1][1], v_ne_base_in[0][0], v_ne_base_in[0][1],
        z_bands=(pz + 0.10, 3.95, z_col - 0.10), bay_target_m=2.10,
        glass_mats=(p["cm_clear_glass"],), mullion_mat=p["cm_mullion_dk"], silver_cap_mat=p["cm_fin_silver"],
    )
    # NW 54% of NE High Wing L1-L2 (`v_ne_base_in[0] -> ne_b_split`, behind Exit C) is dark-framed clear glass;
    # Mid 30% (`ne_b_split -> ne_b_glass2`, `Q55-CP-F` `u=0.275..0.370`) is light-stone base with crimson `"海底捞火锅"` sign;
    # SE 16% (`ne_b_glass2 -> v_ne_base_in[1]`, `Q55-CP-F` `u=0.222..0.275` immediately NW of `E-EL1`) is full-height dark-framed glass!
    ne_b_split = (
        v_ne_base_in[0][0] + (v_ne_base_in[1][0] - v_ne_base_in[0][0]) * 0.54,
        v_ne_base_in[0][1] + (v_ne_base_in[1][1] - v_ne_base_in[0][1]) * 0.54,
    )
    ne_b_glass2 = (
        v_ne_base_in[0][0] + (v_ne_base_in[1][0] - v_ne_base_in[0][0]) * 0.84,
        v_ne_base_in[0][1] + (v_ne_base_in[1][1] - v_ne_base_in[0][1]) * 0.84,
    )
    _subdivided_curtain_wall(
        scope, v_ne_base_in[0][0], v_ne_base_in[0][1], ne_b_split[0], ne_b_split[1],
        z_bands=(pz + 0.10, 4.05, z_col - 0.10), bay_target_m=2.30,
        glass_mats=(p["cm_clear_glass"],), mullion_mat=p["cm_mullion_dk"],
        slab_mat=p["cm_slab"], slab_depth_m=2.20, silver_cap_mat=p["cm_fin_silver"],
    )
    _facade_quad_outward(scope, ne_b_split[0], ne_b_split[1], ne_b_glass2[0], ne_b_glass2[1], pz, z_col - 0.10, p["cm_col_stone"])
    _subdivided_curtain_wall(
        scope, ne_b_glass2[0], ne_b_glass2[1], v_ne_base_in[1][0], v_ne_base_in[1][1],
        z_bands=(pz + 0.10, 4.05, z_col - 0.10), bay_target_m=2.05,
        glass_mats=(p["cm_clear_glass"],), mullion_mat=p["cm_mullion_dk"],
        slab_mat=p["cm_slab"], slab_depth_m=2.20, silver_cap_mat=p["cm_fin_silver"], exact_bays=2,
    )
    hdl_sc = scope.child((0.5 * (ne_b_split[0] + ne_b_glass2[0]), 0.5 * (ne_b_split[1] + ne_b_glass2[1]), 0.0), ne_f_yaw)
    hdl_sc.box((0.0, -0.10, 3.65), (4.50, 0.18, 1.35), p["cm_ad_red"])
    hdl_sc.text_3d("海底捞火锅", (0.0, -0.22, 3.65), 0.48, p["cm_sign_white"], local_yaw=0.0, max_width=4.05, bold=True, depth=0.04)

    (wa, wya), (wb, wyb) = v_atrium_chamfer_in[0], v_atrium_chamfer_in[1]
    w_len = math.hypot(wb - wa, wyb - wya)
    ux_w, uy_w = (wb - wa) / w_len, (wyb - wya) / w_len
    zb_w = pz
    p_yaw = math.atan2(wyb - wya, wb - wa) + math.pi

    # Split point `p_mid` aligned directly behind the Middle Stone Column (`t_mid_col`)
    s_mid = t_mid_col * w_len
    p_mid = (wa + ux_w * s_mid, wya + uy_w * s_mid)
    # Interior structural dark mullion pier aligned behind `Col_MID` separating Main Entrance from NE Showcase
    mid_pier_sc = scope.child((p_mid[0], p_mid[1], 0.0), p_yaw)
    mid_pier_sc.box((0.0, 0.08, 0.5 * (zb_w + z_col - 0.10)), (0.44, 0.56, z_col - 0.10 - zb_w), p["cm_mullion_dk"])

    # c1) Northeast Span (`p_mid -> wb`, left span in `Q25-KD-R`): Full-Height 1F-2F Floor-to-Ceiling Glass Showcase (`整片通高落地玻璃橱窗`)
    ne_show_len = w_len - s_mid - 0.24
    p_show_a = (p_mid[0] + ux_w * 0.22, p_mid[1] + uy_w * 0.22)
    _subdivided_curtain_wall(
        scope, p_show_a[0], p_show_a[1], wb, wyb,
        z_bands=(zb_w + 0.08, zb_w + 3.85, z_col - 0.10),
        bay_target_m=1.95,
        glass_mats=(p["cm_clear_glass"],),
        mullion_mat=p["cm_mullion_dk"],
        slab_mat=p["cm_slab"],
        slab_depth_m=2.60,
        silver_cap_mat=p["cm_fin_silver"],
        mullion_depth_m=0.13,
        mullion_width_m=0.068,
        exact_bays=4,
    )
    # 2-Story Illuminated Display Interior behind the NE Floor-to-Ceiling Showcase (`屏下东北侧落地橱窗内景`)
    sh_sc = scope.child((0.5 * (p_show_a[0] + wb), 0.5 * (p_show_a[1] + wyb), 0.0), p_yaw)
    sh_d, sh_h = 3.10, z_col - 0.24
    sh_sc.box((0.0, 0.5 * sh_d + 0.20, zb_w + 0.03), (ne_show_len - 0.16, sh_d, 0.06), p["cm_col_stone"])
    sh_sc.box((0.0, 0.5 * sh_d + 0.20, sh_h), (ne_show_len - 0.16, sh_d, 0.08), p["cm_portal_white"])
    sh_sc.box((0.0, 1.35, sh_h - 0.06), (ne_show_len * 0.76, 0.36, 0.04), p["cm_lobby_glow"])
    sh_sc.box((0.0, sh_d + 0.16, zb_w + 0.5 * (sh_h - zb_w)), (ne_show_len - 0.12, 0.12, sh_h - zb_w), p["cm_shop_wall"])
    sh_sc.box((0.0, sh_d + 0.08, zb_w + 2.15), (ne_show_len * 0.68, 0.06, 2.50), p["cm_scr_amber"])
    for sgn_shw in (-1.0, 1.0):
        sh_sc.box((sgn_shw * (0.5 * ne_show_len - 0.08), 0.5 * sh_d + 0.18, zb_w + 0.5 * (sh_h - zb_w)), (0.14, sh_d, sh_h - zb_w), p["cm_room_dk"])
    for kx_pl in (-0.26 * ne_show_len, 0.22 * ne_show_len):
        sh_sc.box((kx_pl, 1.55, zb_w + 0.45), (1.15, 0.85, 0.90), p["cm_portal_white"])

    # c2) Central-South Main Span (`wa -> p_mid`, right span in `Q25-KD-R`): True `凯德MALL` Main Entrance & Dual Double Glass Doors!
    ent_span = s_mid - 0.24
    pw = min(6.90, ent_span - 0.70)
    flank_e = 0.5 * (ent_span - pw)
    p_sw = (wa + ux_w * flank_e, wya + uy_w * flank_e)
    p_ne = (wa + ux_w * (flank_e + pw), wya + uy_w * (flank_e + pw))
    if flank_e > 0.25:
        _subdivided_curtain_wall(scope, wa, wya, p_sw[0], p_sw[1], (zb_w + 0.08, zb_w + 3.85, z_col - 0.10), 1.2, (p["cm_clear_glass"],), p["cm_mullion_dk"], exact_bays=1)
        _subdivided_curtain_wall(scope, p_ne[0], p_ne[1], p_mid[0] - ux_w * 0.22, p_mid[1] - uy_w * 0.22, (zb_w + 0.08, zb_w + 3.85, z_col - 0.10), 1.2, (p["cm_clear_glass"],), p["cm_mullion_dk"], exact_bays=1)
    z_dtop, z_htop = zb_w + 3.75, zb_w + 5.25
    _subdivided_curtain_wall(scope, p_sw[0], p_sw[1], p_ne[0], p_ne[1], (z_htop, z_col - 0.10), 2.2, (p["cm_clear_glass"],), p["cm_mullion_dk"], exact_bays=3)

    p_sc = scope.child((0.5 * (p_sw[0] + p_ne[0]), 0.5 * (p_sw[1] + p_ne[1]), 0.0), p_yaw)
    # Deep Dark Recessed 2-Story Main Entrance Atrium (`入口暗部`, `Q25-KD-R` `u=0.214..0.298`: replaces glaring white board & bright beige wall
    # with deep dark-charcoal/navy glass vestibule & deep recessed warm cove glow, strictly keeping true portal location without shifting for bus!)
    lob_w, lob_d, lob_h = pw + 0.60, 4.40, z_col - 0.22
    p_sc.box((0.0, 0.5 * lob_d + 0.30, zb_w + 0.03), (lob_w, lob_d, 0.06), p["step_granite"])
    p_sc.box((0.0, 0.5 * lob_d + 0.30, lob_h), (lob_w, lob_d, 0.10), p["podium_charcoal"])
    for lx_cove in (-0.26 * lob_w, 0.26 * lob_w):
        p_sc.box((lx_cove, 3.35, lob_h - 0.07), (1.20, 1.15, 0.035), p["cm_soffit_warm"])
    p_sc.box((0.0, lob_d + 0.24, zb_w + 0.5 * (lob_h - zb_w)), (lob_w, 0.16, lob_h - zb_w), p["cm_room_dk"])
    p_sc.box((0.0, lob_d + 0.12, zb_w + 3.95), (lob_w * 0.72, 0.10, 0.22), p["cm_soffit_warm"])
    for sgn_lc in (-1.0, 1.0):
        p_sc.box((sgn_lc * (0.5 * pw - 0.12), 2.35, zb_w + 0.5 * (lob_h - zb_w)), (0.24, 4.10, lob_h - zb_w), p["cm_room_dk"])

    # Clear Glass Transom Header + Centered Deep-Navy 3D Channel Letters `"凯德MALL"` (`Q55-KA-R` `u=0.283..0.326` & `C09-KD-R` `0.263..0.312`!)
    for sgn in (-1.0, 1.0):
        p_sc.box((sgn * (0.5 * pw + 0.16), -0.08, 0.5 * (zb_w + z_col - 0.10)), (0.34, 0.44, z_col - 0.10 - zb_w), p["cm_mullion_dk"])
    p_sc.quad((-0.5 * pw, -0.10, z_dtop + 0.04), (0.5 * pw, -0.10, z_dtop + 0.04),
              (0.5 * pw, -0.10, z_htop - 0.04), (-0.5 * pw, -0.10, z_htop - 0.04), p["cm_clear_glass"])
    p_sc.box((0.0, 0.22, 0.5 * (z_dtop + z_htop)), (pw - 0.12, 0.12, z_htop - z_dtop - 0.08), p["cm_soffit_metal"])
    p_sc.box((0.0, -0.09, z_dtop - 0.05), (pw + 0.14, 0.36, 0.10), p["cm_mullion_dk"])
    p_sc.box((0.0, -0.09, z_htop + 0.04), (pw + 0.14, 0.34, 0.09), p["cm_mullion_dk"])
    p_sc.box((0.0, -0.13, 0.5 * (z_dtop + z_htop)), (pw - 1.40, 0.05, 0.045), p["cm_mullion_dk"])
    p_sc.text_3d("凯德MALL", (0.0, -0.18, 0.5 * (z_dtop + z_htop)), 0.62, p["cm_logo_navy"], local_yaw=0.0, max_width=pw - 2.10, bold=True, depth=0.055)

    # Slim glass-and-steel vestibule rain canopy inside colonnade
    p_sc.box((0.0, -0.88, z_dtop - 0.12), (pw + 0.44, 1.56, 0.08), p["cm_mullion_dk"])
    p_sc.box((0.0, -0.88, z_dtop - 0.06), (pw + 0.30, 1.42, 0.04), p["cm_canopy_glass"])
    p_sc.box((0.0, -0.72, z_dtop - 0.17), (pw * 0.74, 0.18, 0.03), p["cm_lobby_glow"])
    for rx_rod in (-0.36 * pw, -0.12 * pw, 0.12 * pw, 0.36 * pw):
        p_sc.beam((rx_rod, -1.62, z_dtop - 0.12), (rx_rod, -0.08, z_dtop - 0.12), 0.07, 0.09, p["cm_mullion_dk"])
        p_sc.cylinder((rx_rod, -1.52, z_dtop - 0.06), (rx_rod, -0.18, z_htop - 0.10), 0.020, p["cm_fin_silver"], 6)

    # Dual pairs of automatic double-leaf glass entrance doors (`双组玻璃门`, 4 leaves total + central dividing mullion)
    p_sc.box((0.0, 0.55, z_dtop - 0.07), (pw - 0.06, 1.20, 0.10), p["podium_charcoal"])
    p_sc.box((0.0, 0.24, zb_w + 0.5 * 3.05), (0.18, 0.22, 3.05), p["cm_mullion_dk"])
    bay_dw = 0.5 * (pw - 0.34)
    for sgn_d in (-1.0, 1.0):
        d_sc = p_sc.child((sgn_d * (0.5 * bay_dw + 0.09), 0.08, 0.0), 0.0)
        _build_double_shop_door(d_sc, p, bay_dw, 3.05, zb_w, p["cm_mullion_dk"], p["cm_fin_silver"], p["cm_clear_glass"], recess_y=0.28)
        d_sc.quad((-0.5 * bay_dw + 0.05, 0.28, zb_w + 3.05), (0.5 * bay_dw - 0.05, 0.28, zb_w + 3.05),
                  (0.5 * bay_dw - 0.05, 0.28, z_dtop - 0.10), (-0.5 * bay_dw + 0.05, 0.28, z_dtop - 0.10), p["cm_clear_glass"])

    # =========================================================================
    # 3. Zones C & D — Mid-North Recessed Wall (`ly = y_mid_s..y_ws`) & Main South Wing (`ly = -84.0..y_mid_s`)
    # =========================================================================
    z_mid_bands = [5.45, 9.35, 13.20, 17.05, 20.95, z_mid_top]
    _subdivided_curtain_wall(
        scope, 25.60, y_mid_s, 25.60, y_ws,
        z_bands=z_mid_bands, bay_target_m=2.44,
        glass_mats=blue_tones, mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], slab_mat=p["cm_slab"], slab_depth_m=2.90,
        silver_cap_mat=p["cm_fin_silver"], mullion_depth_m=0.12, mullion_width_m=0.06,
        exterior_spandrel_h=0.34, operable_vents=True,
    )
    _facade_quad_outward(scope, 28.80, y_mid_s, 25.60, y_mid_s, z_south_top, z_mid_top, p["cm_blue_deep"])
    scope.box((27.20, 0.5 * (y_mid_s + y_ws), z_mid_top + 0.06), (3.40, (y_ws - y_mid_s) + 0.10, 0.20), p["cm_mullion_dk"])

    z_south_bands = [5.45, 10.35, 13.90, 17.45, 21.00, z_south_top]
    _subdivided_curtain_wall(
        scope, 25.60, -82.80, 25.60, y_mid_s,
        z_bands=z_south_bands, bay_target_m=2.45,
        glass_mats=blue_tones, mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], slab_mat=p["cm_slab"], slab_depth_m=2.90,
        silver_cap_mat=p["cm_fin_silver"], mullion_depth_m=0.14, mullion_width_m=0.064,
        exterior_spandrel_h=0.34, operable_vents=True,
    )
    _subdivided_curtain_wall(
        scope, 58.20, -84.30, 25.60, -82.80,
        z_bands=[bz, 5.45, 10.35, 17.45, z_south_top], bay_target_m=2.75,
        glass_mats=(p["cm_blue_deep"], p["cm_blue_glass"]), mullion_mat=p["cm_mullion_dk"],
        spandrel_mat=p["cm_spandrel"], silver_cap_mat=p["cm_fin_silver"], exact_bays=12,
    )

    # Round 5 Group 3 (`Ref_TYG_02_facade` & `Test04_Q35_NW_F` verified!):
    # 1) Authentic L-Stepped Vertical-Fin Reflective Breakpoint (`反光带断点` at `ly = y_mid_s = 8.80 m` between `苏式汤面 4F` & `BHG 生活超市`,
    #    directly above `E-NW1` side entrance!):
    #    - North Mid-Block (`ly = 8.95..y_ws - 0.35 m`): 3-tier full-height vertical fins (`z = 5.55..20.92 m`, `0.33 m` deep dark carrier + silver nose)
    #      leaving 1 smooth sky-blue crown glass row (`z = 20.95..25.20 m`);
    #    - Recessed dark vertical expansion-joint shadow reveal (`0.42 m` wide) at `ly = y_mid_s = 8.80 m` & `ly = -29.95 m`;
    #    - South Mid-Block (`ly = -29.80..8.55 m`, under `BHG` & `海底捞火锅`): 2-tier lower vertical fins (`z = 5.55..14.85 m`) below smooth
    #      fin-free mirror-blue upper curtain wall (`z = 14.85..24.55 m`)!
    scope.box((25.56, y_mid_s, 0.5 * (5.45 + z_mid_top)), (0.34, 0.42, z_mid_top - 5.45), p["cm_room_dk"])
    scope.box((25.56, -29.95, 0.5 * (5.45 + z_south_top)), (0.34, 0.36, z_south_top - 5.45), p["cm_room_dk"])
    n_louvers = max(10, int(round(((y_ws - 0.35) - (-29.8)) / 0.84)))
    for kf in range(n_louvers + 1):
        fy = -29.8 + kf * 0.84
        if fy > y_ws - 0.32 or abs(fy - y_mid_s) < 0.24:
            continue
        z_lv_top = 20.92 if fy > y_mid_s else 14.85
        z_lv_c, h_lv = 0.5 * (5.58 + z_lv_top), z_lv_top - 5.58
        # Single clean non-overlapping `0.31 × 0.075 m` brushed-silver vertical louver blade (eliminates distant 4mm Z-fight moiré!)
        scope.box((25.43, fy, z_lv_c), (0.31, 0.075, h_lv), p["cm_fin_silver"])

    # 2) Non-Uniform Window-Backing Structural Shear-Wall & Blind-Zone Partitions (`玻璃后墙` & `窗后明暗`: `0.68 m` behind glass
    #    at real cinema/supermarket/stairwell bays, breaking uniform glass reflections in Cycles & UE without touching glass planes!)
    for bx_bk, ya_bk, yb_bk, za_bk, zb_bk in (
        (x_feat + 0.68, 34.5, 43.2, 7.35, 21.65),
        (26.28, 14.8, 21.8, 5.65, 20.80),
        (26.28, -2.5, 6.2, 10.50, 20.80),
        (26.28, -24.5, -13.5, 10.50, 24.20),
        (26.28, -56.0, -44.0, 10.50, 24.20),
    ):
        scope.box((bx_bk, 0.5 * (ya_bk + yb_bk), 0.5 * (za_bk + zb_bk)), (0.18, yb_bk - ya_bk, zb_bk - za_bk), p["cm_spandrel"])

    # South-Wing `2F/3F` Dense Bronze-Grey Vertical Louver Band (`ly = -82.8..-30.0 m`, `z = 5.50..10.35 m`, `Q35-SH-R` & `Q35-SH-F`!)
    # Single non-overlapping `0.29 × 0.085 m` bronze louver blades (eliminates 5mm Z-fight speckle!) wrapping onto SW End Facade!
    n_slouv = int(round((-30.0 - (-82.7)) / 0.62))
    for ksl in range(n_slouv + 1):
        sy_lv = -82.7 + ksl * 0.62
        scope.box((25.36, sy_lv, 7.92), (0.29, 0.085, 4.84), p["cm_shop_bronze"])
    sw_end_yaw = math.atan2(-84.30 - (-82.80), 58.20 - 25.60)
    sw_end_len = math.hypot(58.20 - 25.60, -84.30 - (-82.80))
    for ksw in range(28):
        tsw = ksw / 28.0
        lx_sw = 25.60 + (58.20 - 25.60) * tsw - 0.05
        ly_sw = -82.80 + (-84.30 - (-82.80)) * tsw - 0.22
        scope.box((lx_sw, ly_sw, 7.92), (0.085, 0.28, 4.84), p["cm_shop_bronze"], local_yaw=sw_end_yaw)

    # Southwest End Facade `凯德MALL` Light-Silver/Stone Shield Emblem (`Q35-SH-F` `u=0.772..0.840`, outward `+Y_local` = `local_yaw=pi`!)
    sw_em_sc = scope.child((35.80, -83.50, 17.60), sw_end_yaw + math.pi)
    sw_em_sc.box((0.0, 0.14, 0.0), (9.80, 0.34, 3.85), p["cm_col_stone"])
    sw_em_sc.box((0.0, 0.16, 1.98), (10.00, 0.40, 0.12), p["podium_charcoal"])
    sw_em_sc.text_3d("凯德MALL", (0.0, 0.35, -0.10), 1.12, p["cm_logo_navy"], local_yaw=3.14159265, max_width=8.60, bold=True, depth=0.08)
    # SW Corner Wide Granite Grand Terrace Steps (`lx = 20.2..30.5, ly = -88.2..-82.8 m`, `Q35-SH-F` `u=0.86..1.00`)
    for ks_sw in range(5):
        sy_st = -88.0 + ks_sw * 1.02
        sz_st = 0.15 + (ks_sw + 1) * ((bz - 0.15) / 5.0)
        scope.box((25.40, 0.5 * (sy_st + (-82.80)), 0.5 * (0.14 + sz_st)), (9.80, (-82.80) - sy_st, sz_st - 0.14),
                  p["cm_col_stone"] if ks_sw % 2 == 0 else p["step_granite"])
    # SW Green-Tinted Glass Underground Passage/Garage Canopy (`lx = 32.5..44.0, ly = -88.5..-84.4 m`, `Q35-SH-F` `u=0.835..0.960`)
    sw_rg = scope.child((38.20, -86.45, 0.15), sw_end_yaw)
    sw_rg.box((0.0, 0.0, 0.22), (10.80, 3.60, 0.44), p["step_granite"])
    sw_rg.box((0.0, 0.0, 2.74), (11.10, 3.84, 0.16), p["cm_canopy_grn"])
    sw_rg.box((0.0, 0.0, 2.84), (11.16, 3.90, 0.04), p["mod_white"])
    for kx_sr in range(-2, 3):
        sw_rg.box((kx_sr * 2.55, -1.72, 1.48), (0.12, 0.12, 2.40), p["mod_white"])
        if kx_sr < 2:
            _quad_v(sw_rg, kx_sr * 2.55 + 0.08, -1.72, (kx_sr + 1) * 2.55 - 0.08, -1.72, 0.44, 2.66, p["cm_canopy_glass"])

    # Verified 2022-12 Facade Lightboxes with `P15` dark rear backplates & steel stand-off brackets (`+ 新店进驻` directory board in `Q35-SH-R`!)
    for by_c, bz_c, bw, bh, bg_m, fg_m, btxt in (
        (19.6, 13.2, 4.8, 3.8, p["cm_ad_rose"], p["cm_sign_white"], "4F 品质烤肉"),
        (13.0, 14.3, 5.2, 3.9, p["cm_ad_rose"], p["cm_sign_white"], "苏式汤面 4F"),
        (4.2, 16.0, 5.4, 4.2, p["cm_ad_black"], p["cm_ad_gold"], "BHG 生活超市"),
        (-6.8, 17.6, 9.6, 4.8, p["cm_ad_red"], p["cm_sign_white"], "海底捞火锅"),
        (-20.8, 18.0, 9.8, 4.8, p["cm_col_stone"], p["cm_ad_rose"], ""),
        (-33.8, 15.6, 6.8, 4.2, p["cm_frame_navy"], p["cm_sign_white"], ""),
    ):
        # Dark enclosed rear lightbox housing (`lx = 25.18..25.38 m`) + brushed-silver perimeter bezel + sign face
        scope.box((25.28, by_c, bz_c), (0.22, bw + 0.24, bh + 0.24), p["podium_charcoal"])
        scope.box((25.15, by_c, bz_c), (0.14, bw + 0.30, bh + 0.30), p["cm_fin_silver"])
        scope.box((25.05, by_c, bz_c), (0.09, bw, bh), bg_m)
        # Structural dark-steel stand-off brackets anchoring lightbox backplate directly into `lx = 25.60 m` curtain-wall mullions
        for sy_br in (-0.42 * bw, 0.0, 0.42 * bw):
            for sz_br in (-0.38 * bh, 0.38 * bh):
                scope.box((25.49, by_c + sy_br, bz_c + sz_br), (0.32, 0.11, 0.11), p["cm_mullion_dk"])
        if btxt:
            scope.text_3d(btxt, (24.96, by_c, bz_c), 0.72, fg_m, local_yaw=-1.5707963, max_width=bw - 0.6, bold=True, depth=0.06)

    # =========================================================================
    # 4. Ground-Floor Stone-Column Arcade (`2.10 m` clear setback!), Supported Canopy & `3.05 m`-Deep Illuminated Shops
    # =========================================================================
    x_col_arcade = 24.05
    x_shop_glass = 26.15
    x_shop_disp = 26.42

    # Subdivided deeper arcade lintel fascia, coffered ceiling & warm downlight strips (`4.0 m` bays from `-82.8` up to `y_ws`)
    for by0 in range(-82, int(math.ceil(y_ws)), 4):
        by1 = min(y_ws, float(by0 + 4))
        if by1 - by0 < 0.25:
            continue
        b_cy, b_len = 0.5 * (by0 + by1), by1 - by0
        scope.box((24.95, b_cy, 5.22), (2.55, b_len - 0.02, 0.52), p["cm_base_dark"])
        scope.box((25.05, b_cy, 4.93), (2.30, b_len - 0.04, 0.08), p["cm_soffit_metal"])
        scope.box((25.10, b_cy, 4.88), (0.34, b_len * 0.62, 0.035), p["cm_lobby_glow"])

    # `C09-CE1` Fix + `Q35-SH-R` 6-Bay South Wing Arcade Columns (`lx = 24.05 m`):
    # - Removes `22.4` stone column so `SEPHORA` (`ly = 20.5..26.0 m`) has 100% unobstructed view south of `Col-BW1`!
    # - South Wing `ly = -82.8..-30.6 m` (`6` clean `8.70 m` bays): north 3 bays (`-48.0, -39.3`) have dark-clad square columns,
    #   while `酷秀KTV` (`-30.0, -22.0, -14.0`) & south 3 bays (`-82.8, -74.1, -65.4, -56.7`) have light cream-stone piers!
    south_6bay_cols = [(-82.8 + k * 8.70, k in (3, 4)) for k in range(7)]  # `-82.8, -74.1, -65.4, -56.7, -48.0(dk), -39.3(dk), -30.6`
    mid_arcade_cols = [(-22.0, False), (-14.0, False), (-6.0, False), (2.0, False)]
    for col_y, is_dark_clad in (*south_6bay_cols, *mid_arcade_cols):
        c_mat = p["podium_charcoal"] if is_dark_clad else p["cm_col_stone"]
        j_mat = p["cm_fin_silver"] if is_dark_clad else p["cm_mullion_dk"]
        scope.box((x_col_arcade, col_y, bz + 0.18), (0.92, 0.92, 0.36), p["cm_base_dark"])
        scope.box((x_col_arcade, col_y, 0.5 * (bz + 0.36 + 4.96)), (0.86, 0.86, 4.96 - (bz + 0.36)), c_mat)
        for z_cj in (2.10, 3.55):
            scope.box((x_col_arcade, col_y, z_cj), (0.89, 0.89, 0.042), j_mat)
        scope.box((x_col_arcade, col_y, 4.84), (0.90, 0.90, 0.10), p["cm_mullion_dk"])

    # Second Terrace Granite Staircase in front of `酷秀KTV` 2-Bay Cream-Stone Portal (`ly = -31.0..-25.6 m`, `Q35-SH-R` `u=0.18..0.36`!)
    # Strictly preserves the 5 tread elevations `0.25..0.65 m` (`anchors-check.json` `-30.4, -28.3, -26.1`) and adds `45°` sloped
    # granite cheek curbs at `-31.20 / -25.40` closing the `[ -31.40, -25.20 ]` retaining-wall cut cleanly onto `z = 0.150 m` sidewalk!
    st2_y0, st2_y1 = -31.00, -25.60
    st2_yc, st2_w = 0.5 * (st2_y0 + st2_y1), st2_y1 - st2_y0
    for ks_s2 in range(5):
        sx_a2 = 19.62 + ks_s2 * 0.36
        sz_t2 = 0.15 + (ks_s2 + 1) * ((bz - 0.15) / 5.0)
        scope.box((0.5 * (sx_a2 + 21.46), st2_yc, 0.5 * (0.14 + sz_t2)),
                  (21.46 - sx_a2, st2_w, sz_t2 - 0.14),
                  p["cm_col_stone"] if ks_s2 % 2 == 0 else p["step_granite"])
    for y_ck2 in (st2_y0 - 0.20, st2_y1 + 0.20):
        ck2_sc = scope.child((0.0, y_ck2, 0.0), 0.0)
        for wy_s2 in (-0.18, 0.18):
            pts_c2 = [(19.58, wy_s2, 0.145), (21.42, wy_s2, 0.145), (21.42, wy_s2, 0.88), (19.58, wy_s2, 0.31)]
            if wy_s2 < 0:
                ck2_sc.quad(pts_c2[0], pts_c2[1], pts_c2[2], pts_c2[3], p["step_granite"])
            else:
                ck2_sc.quad(pts_c2[1], pts_c2[0], pts_c2[3], pts_c2[2], p["step_granite"])
        ck2_sc.quad((19.58, -0.18, 0.31), (21.42, -0.18, 0.88), (21.42, 0.18, 0.88), (19.58, 0.18, 0.31), p["cm_col_stone"])
        ck2_sc.quad((19.58, 0.18, 0.145), (19.58, 0.18, 0.31), (19.58, -0.18, 0.31), (19.58, -0.18, 0.145), p["step_granite"])
    # `酷秀KTV` 2-Bay Projecting Cream-Stone Portal Lintel (`ly = -30.6..-14.0 m`, `lx = 24.05 m`, `z = 4.35..4.96 m`)
    scope.box((x_col_arcade, -22.30, 4.65), (0.90, 16.80, 0.62), p["cm_col_stone"])

    # `E-S1` South-Wing Secondary Main Entrance with Overhanging Dual Tie-Rod Matte-Black Flat Canopy (`ly = -65.4..-56.7 m`, `Q35-SH-R` `u=0.53..0.64`!)
    es1_yc, es1_w = -61.05, 8.20
    scope.box((22.95, es1_yc, 4.62), (2.25, es1_w, 0.16), p["cm_ad_black"])
    scope.box((21.81, es1_yc, 4.62), (0.04, es1_w + 0.08, 0.13), p["cm_fin_silver"])
    scope.box((23.02, es1_yc, 4.52), (1.95, es1_w - 0.40, 0.03), p["cm_portal_white"])
    for dy_tr in (-2.65, 2.65):
        scope.cylinder((22.05, es1_yc + dy_tr, 4.70), (25.45, es1_yc + dy_tr, 6.25), 0.024, p["cm_fin_silver"], 6)

    # TWO Black-and-White Horizontally Banded Square Columns (`Col-BW1` at `ly = y_ws - 0.38 = 26.42 m` north of `SEPHORA`,
    # AND `Col-BW2` at `ly = 7.82 m` immediately south of `E-NW1` glass wind-vestibule, `Q35-NW-F` `u=0.53 & 0.92` verified!)
    bw_z0, bw_z1 = bz, 5.02
    n_stripes = 9
    stripe_h = (bw_z1 - bw_z0) / n_stripes
    for bw_col_y in (y_ws - 0.38, 7.82):
        for ks_bw in range(n_stripes):
            sz_c = bw_z0 + (ks_bw + 0.5) * stripe_h
            s_mat = p["cm_ad_black"] if ks_bw % 2 == 0 else p["cm_portal_white"]
            scope.box((x_col_arcade - 0.04, bw_col_y, sz_c), (0.94, 0.94, stripe_h + 0.004), s_mat)

    # `E-NW1` (`C09-CE2` Fix + `Q35-NW-F` `u=0.805..0.916`): Outward-Projecting Full-Glass Wind-Vestibule Side Entrance (`ly = 8.45..12.48 m`)
    # with super-slim `0.09 m` dark roof rim & conspicuously visible bright-white luminous flat ceiling (`z = 4.38..4.52 m`)!
    enw_y0, enw_y1 = 8.45, 12.48
    enw_yc, enw_w = 0.5 * (enw_y0 + enw_y1), enw_y1 - enw_y0
    enw_x0, enw_x1 = 22.95, x_shop_glass + 0.05
    enw_xc, enw_d = 0.5 * (enw_x0 + enw_x1), enw_x1 - enw_x0
    enw_zt = 4.64
    scope.box((enw_xc - 0.04, enw_yc, bz + 0.025), (enw_d + 0.20, enw_w + 0.16, 0.05), p["step_granite"])
    # Razor-slim `0.08 m` dark roof rim + exposed `0.18 m` bright-white glowing flat ceiling fascia (`Q35-NW-F` `C09-CE2` fix!)
    scope.box((enw_xc - 0.05, enw_yc, enw_zt - 0.04), (enw_d + 0.20, enw_w + 0.16, 0.08), p["podium_charcoal"])
    scope.box((enw_x0 - 0.15, enw_yc, enw_zt - 0.04), (0.035, enw_w + 0.20, 0.07), p["cm_fin_silver"])
    scope.box((enw_xc + 0.01, enw_yc, enw_zt - 0.17), (enw_d - 0.04, enw_w - 0.06, 0.18), p["cm_sign_white"])
    # Front (`-X`, `lx = enw_x0`) glass plane + central double-leaf glass entrance door + clerestory transom
    enw_f_sc = scope.child((enw_x0, enw_yc, 0.0), -1.5707963)
    _build_double_shop_door(enw_f_sc.child((0.0, -0.22, 0.0), 0.0), p, 2.36, 3.00, bz, p["cm_mullion_dk"], p["cm_fin_silver"], p["cm_clear_glass"], recess_y=0.22)
    for sgn_ef in (-1.0, 1.0):
        xa_ef = 1.20 if sgn_ef > 0 else (-0.5 * enw_w + 0.06)
        xb_ef = (0.5 * enw_w - 0.06) if sgn_ef > 0 else -1.20
        enw_f_sc.quad((xa_ef, 0.02, bz + 0.08), (xb_ef, 0.02, bz + 0.08), (xb_ef, 0.02, bz + 3.00), (xa_ef, 0.02, bz + 3.00), p["cm_clear_glass"])
        enw_f_sc.box((0.5 * (xa_ef + xb_ef), 0.02, bz + 0.04), (xb_ef - xa_ef, 0.10, 0.08), p["cm_base_dark"])
    enw_f_sc.box((0.0, 0.02, bz + 3.03), (enw_w, 0.11, 0.08), p["cm_mullion_dk"])
    enw_f_sc.quad((-0.5 * enw_w + 0.06, 0.02, bz + 3.07), (0.5 * enw_w - 0.06, 0.02, bz + 3.07),
                  (0.5 * enw_w - 0.06, 0.02, enw_zt - 0.26), (-0.5 * enw_w + 0.06, 0.02, enw_zt - 0.26), p["cm_clear_glass"])
    # Vertical mullions on front corners, door jambs, and 2-bay transparent North/South glass cheek walls (`侧墙竖梃与门斗玻璃面`)
    for ky_em in (enw_y0, enw_y0 + 0.82, enw_y1 - 0.82, enw_y1):
        scope.box((enw_x0, ky_em, 0.5 * (bz + enw_zt - 0.08)), (0.10, 0.085, enw_zt - 0.08 - bz), p["cm_mullion_dk"])
    for y_chk, sgn_chk in ((enw_y0, -1.0), (enw_y1, 1.0)):
        scope.box((enw_xc, y_chk, bz + 0.04), (enw_d, 0.10, 0.08), p["cm_base_dark"])
        scope.box((enw_xc, y_chk, bz + 3.03), (enw_d, 0.10, 0.08), p["cm_mullion_dk"])
        for kx_cm in (0.5 * (enw_x0 + enw_x1), enw_x1 - 0.05):
            scope.box((kx_cm, y_chk, 0.5 * (bz + enw_zt - 0.08)), (0.085, 0.10, enw_zt - 0.08 - bz), p["cm_mullion_dk"])
        if sgn_chk < 0:
            _facade_quad_outward(scope, enw_x1, y_chk, enw_x0, y_chk, bz + 0.08, enw_zt - 0.26, p["cm_clear_glass"])
        else:
            _facade_quad_outward(scope, enw_x0, y_chk, enw_x1, y_chk, bz + 0.08, enw_zt - 0.26, p["cm_clear_glass"])
    # Deep dark inner vestibule shadow throat behind `lx = 26.15 m` (`侧门暗部`: `lx = 26.15..30.25 m`, matte dark interior throat
    # contrasting cleanly beneath the bright-white vestibule ceiling, strictly outside Showcase #5 `ly <= 7.12`!)
    scope.box((x_shop_glass + 2.05, enw_yc, bz + 0.02), (4.00, enw_w - 0.10, 0.04), p["cm_base_dark"])
    scope.box((x_shop_glass + 2.05, enw_yc, 4.55), (4.00, enw_w - 0.10, 0.08), p["cm_room_dk"])
    scope.box((x_shop_glass + 4.02, enw_yc, 0.5 * (bz + 4.55)), (0.16, enw_w - 0.08, 4.55 - bz), p["cm_room_dk"])
    for sgn_iw in (-1.0, 1.0):
        scope.box((x_shop_glass + 2.05, enw_yc + sgn_iw * (0.5 * enw_w - 0.07), 0.5 * (bz + 4.55)), (4.00, 0.14, 4.55 - bz), p["cm_room_dk"])
        # Brushed-silver inner portal reveal jambs at `lx = x_shop_glass` framing the dark entrance throat!
        scope.box((x_shop_glass - 0.02, enw_yc + sgn_iw * (0.5 * enw_w - 0.12), 0.5 * (bz + 4.38)), (0.22, 0.18, 4.38 - bz), p["metro_grey"])

    # a) Preserved 6 storefront display showcases (`ly_c in (-26, -18, -10, -2, +6, +18)`, `0 / 6 blocked`, `0 / 54 hits`!)
    #    Round 4 Group 5: Varied tenant storefront fascia profiles, transom grids & side-pilaster trims (`消除沿街橱窗机械同质化`)
    #    strictly keeping the `[sy_c - 1.15, sy_c + 1.15] × [1.38, 2.78]` showcase ray cones 100% clear glass!
    shop_centers = (-26.0, -18.0, -10.0, -2.0, 6.0, 18.0)
    disp_tones = (p["cm_ad_red"], p["cm_ad_gold"], p["cm_sign_white"], p["cm_canopy_grn"])
    shop_styles = (
        # (hdr_mat, accent_mat, z_hdr_bot, hdr_dx, n_transom_divs, pil_mat)
        (p["cm_col_stone"], p["cm_ad_black"], 3.92, -0.14, 2, p["cm_col_stone"]),   # -26 (`酷秀KTV` south cream-stone bay!)
        (p["cm_col_stone"], p["cm_ad_black"], 3.86, -0.14, 3, p["cm_col_stone"]),   # -18 (`酷秀KTV` north cream-stone bay!)
        (p["cm_ad_black"], p["cm_ad_gold"], 4.02, -0.06, 2, p["cm_mullion_dk"]),    # -10 (luxury black-and-gold fascia)
        (p["cm_shop_bronze"], p["cm_portal_white"], 3.78, -0.11, 4, p["cm_shop_bronze"]),  # -2 (deep bronze multi-transom boutique)
        (p["cm_frame_navy"], p["cm_fin_silver"], 3.96, -0.08, 3, p["cm_mullion_dk"]),      # +6 (navy-and-silver boutique south of Col-BW2)
        (p["cm_ad_black"], p["cm_sign_white"], 3.88, -0.09, 2, p["cm_mullion_dk"]),        # +18 (`SEPHORA` south display window under canopy)
    )
    for s_idx, sy_c in enumerate(shop_centers):
        hdr_m, acc_m, z_hb, hdr_dx, n_tr_div, pil_m = shop_styles[s_idx]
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
        _facade_quad_outward(scope, x_shop_glass, sy_c - 1.90, x_shop_glass, sy_c + 1.90, bz + 0.08, z_hb, p["cm_clear_glass"])
        scope.box((x_shop_glass - 0.03, sy_c, bz + 0.05), (0.14, 3.80, 0.10), p["cm_base_dark"])
        # Varied transom bar at `z = 2.98..3.12 m` (strictly above `z_ray_max = 0.65 + 2.11 = 2.76 m`!) + upper transom vertical mullions
        z_tr_bar = 2.96 + (s_idx % 3) * 0.08
        scope.box((x_shop_glass - 0.04, sy_c, z_tr_bar), (0.10, 3.74, 0.07), p["cm_mullion_dk"])
        for kt_m in range(1, n_tr_div):
            ym_t = (sy_c - 1.84) + kt_m * (3.68 / n_tr_div)
            scope.box((x_shop_glass - 0.04, ym_t, 0.5 * (z_tr_bar + z_hb)), (0.07, 0.06, z_hb - z_tr_bar), p["cm_mullion_dk"])
        # Varied-height & varied-relief tenant fascia box (`z = z_hb..4.86 m`) + non-uniform asymmetric graphic/frame plaques
        hdr_h = 4.86 - z_hb
        scope.box((x_shop_glass + hdr_dx, sy_c, z_hb + 0.5 * hdr_h), (0.22, 3.78, hdr_h), hdr_m)
        scope.box((x_shop_glass + hdr_dx - 0.02, sy_c, z_hb + 0.04), (0.25, 3.82, 0.07), p["cm_mullion_dk"])
        if s_idx in (0, 1):
            # `酷秀KTV` cream-stone surround with inset dark-black backlit plaque (`Q35-SH-R` `u=0.06..0.32`)
            scope.box((x_shop_glass + hdr_dx - 0.12, sy_c + (0.15 if s_idx == 1 else -0.15), z_hb + 0.48 * hdr_h), (0.06, 2.35, 0.54), acc_m)
            scope.box((x_shop_glass + hdr_dx - 0.16, sy_c + (0.15 if s_idx == 1 else -0.15), z_hb + 0.48 * hdr_h), (0.03, 1.65, 0.14), p["cm_sign_white"])
        elif s_idx % 2 == 0:
            scope.box((x_shop_glass + hdr_dx - 0.12, sy_c - 0.32, z_hb + 0.52 * hdr_h), (0.05, 1.95, 0.24), acc_m)
            scope.box((x_shop_glass + hdr_dx - 0.12, sy_c + 1.15, z_hb + 0.52 * hdr_h), (0.05, 0.44, 0.34), acc_m)
        else:
            scope.box((x_shop_glass + hdr_dx - 0.12, sy_c + 0.22, z_hb + 0.46 * hdr_h), (0.05, 2.40, 0.16), acc_m)
        # Side architectural pilasters strictly at `sy_c ± 1.88 m` (well outside `±1.12 m` ray cone!)
        for s_edge in (-1.88, 1.88):
            scope.box((x_shop_glass - 0.10, sy_c + s_edge, 0.5 * (bz + 4.88)), (0.26, 0.22, 4.88 - bz), pil_m)

    # b) Inter-window Commercial Shop Entrance Sub-Bays (`2.10 m` recessed doors + varied tenant fascias & transoms;
    #    `ly = -22.0` is `酷秀KTV` central cream-stone portal bay; `ly = 8.45..12.48 m` is `E-NW1` projecting glass wind-vestibule!)
    door_bays = [
        (-30.0, 3.8, p["cm_shop_bronze"], 3.88),
        (-22.0, 3.8, p["cm_col_stone"], 3.88),
        (-14.0, 3.8, p["cm_shop_fascia"], 4.04),
        (-6.0, 3.8, p["cm_ad_black"], 3.82),
        (2.0, 3.8, p["cm_shop_bronze"], 3.96),
        (14.4, 3.2, p["cm_ad_black"], 3.90),
    ]
    for d_idx, (dy_c, db_w, d_hdr_m, d_zhb) in enumerate(door_bays):
        _build_shop_interior_alcove(scope, p, x_shop_glass, dy_c, db_w, bz, variant=d_idx + 2, with_counter=False)
        d_sc = scope.child((x_shop_glass - 0.07, dy_c, 0.0), -1.5707963)
        door_w_cur = min(2.35 if d_idx % 2 == 0 else 2.05, db_w - 0.86)
        _build_double_shop_door(d_sc, p, door_w_cur, 2.92, bz, p["cm_mullion_dk"], p["cm_fin_silver"], p["cm_clear_glass"], recess_y=0.24)
        side_w = 0.5 * (db_w - door_w_cur)
        if side_w > 0.18:
            for sgn_s in (-1.0, 1.0):
                sx_a = sgn_s * (0.5 * db_w - side_w)
                sx_b = sgn_s * (0.5 * db_w - 0.05)
                xa_l, xb_l = min(sx_a, sx_b), max(sx_a, sx_b)
                d_sc.quad((xa_l, 0.14, bz + 0.12), (xb_l, 0.14, bz + 0.12), (xb_l, 0.14, bz + 2.92), (xa_l, 0.14, bz + 2.92), p["cm_clear_glass"])
                d_sc.box((0.5 * (xa_l + xb_l), 0.12, bz + 0.06), (xb_l - xa_l, 0.14, 0.12), p["cm_base_dark"])
        d_sc.quad((-0.5 * db_w + 0.08, 0.16, bz + 2.92), (0.5 * db_w - 0.08, 0.16, bz + 2.92),
                  (0.5 * db_w - 0.08, 0.16, d_zhb), (-0.5 * db_w + 0.08, 0.16, d_zhb), p["cm_clear_glass"])
        dh_cur = 4.86 - d_zhb
        d_sc.box((0.0, 0.02, d_zhb + 0.5 * dh_cur), (db_w - 0.08, 0.24, dh_cur), d_hdr_m)
        if d_idx == 1:
            d_sc.box((0.0, -0.11, d_zhb + 0.48 * dh_cur), (2.20, 0.05, 0.48), p["cm_ad_black"])
            d_sc.box((0.0, -0.15, d_zhb + 0.48 * dh_cur), (1.55, 0.03, 0.12), p["cm_sign_white"])
        else:
            d_sc.box(((0.22 if d_idx % 2 else -0.20), -0.11, d_zhb + 0.50 * dh_cur), (db_w * 0.48, 0.04, 0.15), p["cm_fin_silver"] if d_idx % 2 == 0 else p["cm_ad_gold"])

    # c) `P08` / `P09` / Group 6 Bay-by-bay Refined South Retail Frontage (`ly = -82.5..-31.9 m`, 12 sub-bays across 6 arcade bays):
    #    Preserves non-operating architectural blank stone/spandrel panels on far-south end bay (`ks_b == 0`, `保留非营业空白面`)!
    for ks_b in range(12):
        sy0 = -82.5 + ks_b * 4.22
        sy1 = sy0 + 4.22
        sy_m = 0.5 * (sy0 + sy1)
        scope.box((x_shop_glass - 0.09, sy0, 0.5 * (bz + 4.88)), (0.22, 0.14, 4.88 - bz), p["cm_mullion_dk"])
        if ks_b < 1:
            # Non-operating blank architectural wall face (`保留非营业空白面`: clean ashlar stone/slate panels, zero fake signs/doors!)
            scope.box((x_shop_glass + 0.04, sy_m, 0.5 * (bz + 3.92)), (0.16, 4.06, 3.92 - bz), p["podium_charcoal"])
            scope.box((x_shop_glass - 0.05, sy_m, 3.94), (0.18, 4.06, 0.14), p["cm_mullion_dk"])
            scope.box((x_shop_glass - 0.06, sy_m, 4.44), (0.16, 4.06, 0.86), p["podium_charcoal"])
            continue
        _build_shop_interior_alcove(scope, p, x_shop_glass, sy_m, 4.12, bz, variant=ks_b, with_counter=(ks_b % 2 == 0))
        # Unified L1 transfer transom beam (`换层横梁 z = 3.90..4.02 m`) + varied shop fascia band (`STARBUCKS` dark green at `ks_b in (7, 8)`)
        scope.box((x_shop_glass - 0.08, sy_m, 3.94), (0.24, 4.06, 0.12), p["cm_mullion_dk"])
        s_fmat = p["cm_canopy_grn"] if ks_b in (7, 8) else (p["cm_shop_fascia"] if ks_b % 2 == 0 else p["cm_shop_bronze"])
        scope.box((x_shop_glass - 0.09, sy_m, 4.42), (0.20, 4.06, 0.84), s_fmat)
        if ks_b % 2 == 1:
            ds_s = scope.child((x_shop_glass - 0.07, sy_m, 0.0), -1.5707963)
            _build_double_shop_door(ds_s, p, 2.26, 2.95, bz, p["cm_mullion_dk"], p["cm_fin_silver"], p["cm_clear_glass"], recess_y=0.22)
            for sgn_s in (-1.0, 1.0):
                ds_s.quad((sgn_s * 1.15, 0.14, bz + 0.12), (sgn_s * 1.98, 0.14, bz + 0.12),
                          (sgn_s * 1.98, 0.14, bz + 2.95), (sgn_s * 1.15, 0.14, bz + 2.95), p["cm_clear_glass"]) if sgn_s > 0 else \
                ds_s.quad((-1.98, 0.14, bz + 0.12), (-1.15, 0.14, bz + 0.12),
                          (-1.15, 0.14, bz + 2.95), (-1.98, 0.14, bz + 2.95), p["cm_clear_glass"])
            ds_s.quad((-1.98, 0.16, bz + 2.95), (1.98, 0.16, bz + 2.95), (1.98, 0.16, 3.88), (-1.98, 0.16, 3.88), p["cm_clear_glass"])
        else:
            _facade_quad_outward(scope, x_shop_glass, sy0 + 0.08, x_shop_glass, sy1 - 0.08, bz + 0.12, 3.88, p["cm_clear_glass"])
            scope.box((x_shop_glass - 0.03, sy_m, bz + 0.06), (0.14, 4.06, 0.12), p["cm_base_dark"])
            scope.box((x_shop_glass - 0.05, sy_m, 3.05), (0.10, 4.06, 0.08), p["cm_mullion_dk"])
            scope.box((x_shop_glass - 0.05, sy_m, 0.5 * (bz + 0.12 + 3.88)), (0.09, 0.07, 3.88 - (bz + 0.12)), p["cm_mullion_dk"])
        scope.box((x_shop_glass - 0.20, sy_m, 4.42), (0.04, 2.65, 0.14), p["cm_fin_silver"] if ks_b % 2 == 0 else p["cm_portal_white"])

    # d) `P09` `SEPHORA` Storefront & Secondary Portal (`ly = 20.50..26.00 m`: exposed `0.86 m` black fascia north of pavilion in `Q25-KD-F`!)
    _build_shop_interior_alcove(scope, p, x_shop_glass, 23.25, 5.30, bz, variant=1, with_counter=False)
    sec_ent = scope.child((x_shop_glass - 0.07, 23.25, 0.0), -1.5707963)
    for sgn_e in (-1.0, 1.0):
        _build_double_shop_door(sec_ent.child((sgn_e * 1.20, 0.10, 0.0), 0.0), p, 2.24, 3.08, bz, p["cm_mullion_dk"], p["cm_fin_silver"], p["cm_clear_glass"], recess_y=0.30)
    sec_ent.box((0.0, 0.14, 3.92), (5.20, 0.24, 0.14), p["cm_mullion_dk"])
    sec_ent.quad((-2.45, 0.34, bz + 3.08), (2.45, 0.34, bz + 3.08), (2.45, 0.34, 3.86), (-2.45, 0.34, 3.86), p["cm_clear_glass"])
    # Recessed `SEPHORA` black storefront fascia (`ly = 20.48..26.04 m`) with full `lx = 25.12..26.22 m` box closure & side jamb piers (`消除背板漏光`)!
    scope.box((25.67, 23.26, 4.42), (1.10, 5.62, 0.88), p["cm_ad_black"])
    for y_jamb_s in (20.52, 26.02):
        scope.box((25.72, y_jamb_s, 0.5 * (bz + 4.88)), (0.98, 0.18, 4.88 - bz), p["cm_mullion_dk"])
    scope.text_3d("SEPHORA", (25.08, 23.26, 4.42), 0.54, p["cm_sign_white"], local_yaw=-1.5707963, max_width=4.8, bold=True, depth=0.05)

    # e) `P08` / `P09` Green-and-Cream Herringbone Pleated Glazed Canopy Pavilion (`ly = 12.60..20.55 m`, immediately south of `SEPHORA` fascia!):
    #    Supported by slender dark square steel posts (`ly = 12.75, 15.85, 20.40 m` -> 4.55 m clear span over Showcase #6 `ly = +18.0 m`!)
    can_y0, can_y1 = 12.60, 20.55
    can_yc, can_len = 0.5 * (can_y0 + can_y1), can_y1 - can_y0
    n_pleats = 10
    dy_pl = can_len / n_pleats
    scope.box((23.80, can_yc, 4.66), (4.50, can_len - 0.10, 0.08), p["cm_soffit_warm"])
    for py_dl in (14.2, 16.6, 19.0):
        scope.box((23.40, py_dl, 4.61), (2.60, 0.28, 0.03), p["cm_lobby_glow"])
    scope.box((21.56, can_yc, 4.68), (0.15, can_len + 0.16, 0.18), p["cm_mullion_dk"])
    for py_bm in (12.75, 15.85, 20.40):
        scope.beam((21.58, py_bm, 4.64), (26.05, py_bm, 4.64), 0.12, 0.14, p["cm_mullion_dk"])
    for kp in range(n_pleats):
        py0 = can_y0 + kp * dy_pl
        py_mid = py0 + 0.5 * dy_pl
        py1 = py0 + dy_pl
        pleat_v = [
            (21.66, py0, 4.76), (26.08, py0, 4.88),
            (26.08, py_mid, 5.26), (21.30, py_mid, 5.22),
            (21.66, py1, 4.76), (26.08, py1, 4.88),
        ]
        scope.mesh(pleat_v, ((0, 1, 2, 3), (3, 2, 5, 4)), p["cm_canopy_grn"])
        scope.poly3d([(21.66, py0, 4.72), (21.28, py_mid, 5.20), (21.66, py_mid, 4.72)], p["cm_canopy_lt"])
        scope.poly3d([(21.28, py_mid, 5.20), (21.66, py1, 4.72), (21.66, py_mid, 4.72)], p["cm_canopy_grn"])
    for py_sup in (12.75, 15.85, 20.40):
        scope.box((21.65, py_sup, bz + 0.04), (0.24, 0.24, 0.08), p["cm_base_dark"])
        scope.box((21.65, py_sup, 0.5 * (bz + 0.08 + 4.66)), (0.13, 0.13, 4.66 - (bz + 0.08)), p["cm_mullion_dk"])
    for ya_cf, yb_cf in ((12.82, 15.78), (15.92, 20.33)):
        _facade_quad_outward(scope, 21.66, ya_cf, 21.66, yb_cf, 4.12, 4.58, p["cm_canopy_glass"])
        scope.box((21.65, 0.5 * (ya_cf + yb_cf), 4.10), (0.09, yb_cf - ya_cf, 0.05), p["cm_shop_bronze"])
    for py_rod in (13.6, 16.8, 19.8):
        scope.cylinder((21.95, py_rod, 5.06), (25.48, py_rod, 6.55), 0.024, p["cm_fin_silver"], 6)
        scope.box((25.48, py_rod, 6.55), (0.10, 0.12, 0.12), p["cm_fin_silver"])

    # Vertical free-standing directory totem on forecourt terrace (`TYG_02_facade` right foreground)
    scope.box((21.85, 1.50, 3.75), (0.85, 1.55, 6.20), p["cm_base_dark"])
    scope.box((21.38, 1.50, 3.85), (0.08, 1.25, 4.20), p["cm_ad_red"])
    scope.box((21.85, 1.50, 6.95), (0.95, 1.65, 0.24), p["cm_fin_silver"])

    # 5. Metro Exit C Pavilion & Rear Complex Office Towers
    _build_metro_exit_c_pavilion(scope, p)
    _build_rear_complex_towers(scope, p)


def _build_residential_slab(scope, p, x0, x1, y0, y1, z_top, n_floors, wall_mat, accent_mat, *, variant: int = 0):
    """`P13` High-rise residential slab (`新纪家园 / 丰和园`) with clean 4-sided window-wall rhythm (`后方住宅窗墙节奏`:
    wide living-room bay windows alternating with narrow kitchen/bath strips, vertical cream architectural piers on all
    4 faces including boundary backs, flush sill bands, and stepped `新纪家园` cornice crowns — zero sawtooth fin artifacts!).
    """
    cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
    wx, wy = x1 - x0, y1 - y0
    scope.box((cx, cy, 1.90), (wx, wy, 3.80), p["cm_base_dark"])
    scope.box((cx, cy, 3.92), (wx + 0.24, wy + 0.24, 0.24), p["res_trim"])
    for kt_z in range(3):
        za_t = 4.04 + kt_z * ((z_top - 4.04) / 3.0)
        zb_t = 4.04 + (kt_z + 1) * ((z_top - 4.04) / 3.0)
        for sgn_hy in (-0.25, 0.25):
            scope.box((cx, cy + sgn_hy * (wy - 0.12), 0.5 * (za_t + zb_t)), (wx - 0.12, 0.5 * (wy - 0.12) + 0.02, zb_t - za_t + 0.02), wall_mat)

    # Stepped residential parapet & elevator core crown (`C09-HK-F` & `C09-BY-R` `新纪家园` cornice profile)
    scope.box((cx, cy, z_top + 0.28), (wx + 0.36, wy + 0.36, 0.56), p["res_trim"])
    if variant % 3 == 0:
        scope.box((cx, cy, z_top + 1.35), (0.50 * wx, 0.54 * wy, 1.58), accent_mat)
        scope.box((cx, cy, z_top + 2.24), (0.56 * wx, 0.60 * wy, 0.22), p["res_trim"])
    elif variant % 3 == 1:
        scope.box((cx, cy, z_top + 1.25), (0.64 * wx, 0.58 * wy, 1.38), p["res_trim"])
        scope.box((cx, cy, z_top + 2.04), (0.68 * wx, 0.62 * wy, 0.20), accent_mat)
    else:
        scope.box((cx, cy, z_top + 1.15), (0.68 * wx, 0.64 * wy, 1.20), wall_mat)
        scope.box((cx, cy, z_top + 1.84), (0.72 * wx, 0.68 * wy, 0.18), p["res_trim"])

    # Full-height vertical architectural shear-wall trim pilasters on all 4 facades (including boundary back walls!)
    zh_mid, zh_len = 0.5 * (4.04 + z_top), z_top - 4.04
    for s_frac in (-0.30, 0.0, 0.30) if variant % 2 == 0 else (-0.24, 0.24):
        scope.box((x0 - 0.03, cy + s_frac * wy, zh_mid), (0.14, 0.10 * wy, zh_len), p["res_trim"])
        scope.box((x1 + 0.03, cy + s_frac * wy, zh_mid), (0.14, 0.10 * wy, zh_len), p["res_trim"])
        scope.box((cx + s_frac * wx, y0 - 0.03, zh_mid), (0.10 * wx, 0.14, zh_len), p["res_trim"])
        scope.box((cx + s_frac * wx, y1 + 0.03, zh_mid), (0.10 * wx, 0.14, zh_len), p["res_trim"])

    fh = (z_top - 4.04) / max(1, n_floors)
    n_bx = max(3, int(round((wx - 2.0) / 3.8)))
    n_by = max(3, int(round((wy - 2.0) / 3.8)))
    step_x = (wx - 2.0) / n_bx
    step_y = (wy - 2.0) / n_by
    for fi in range(n_floors):
        fz0 = 4.04 + fi * fh
        wz0, wz1 = fz0 + 0.36, fz0 + fh - 0.26
        scope.box((cx, cy, fz0 + fh - 0.10), (wx + 0.08, wy + 0.08, 0.16), p["res_trim"])
        for bi in range(n_by):
            # Alternating wide living-room window (`72%` bay) & narrower paired kitchen/bath window (`48%` bay)
            fill_r = 0.72 if (bi + variant) % 3 != 1 else 0.48
            pad_y = 0.5 * (1.0 - fill_r) * step_y
            by0 = y0 + 1.0 + bi * step_y + pad_y
            by1 = y0 + 1.0 + (bi + 1) * step_y - pad_y
            _quad_v(scope, x0 - 0.02, by1, x0 - 0.02, by0, wz0, wz1, p["res_glass"])
            _quad_v(scope, x1 + 0.02, by0, x1 + 0.02, by1, wz0, wz1, p["res_glass"])
        for bi in range(n_bx):
            fill_r = 0.72 if (bi + variant) % 3 != 1 else 0.48
            pad_x = 0.5 * (1.0 - fill_r) * step_x
            bx0 = x0 + 1.0 + bi * step_x + pad_x
            bx1 = x0 + 1.0 + (bi + 1) * step_x - pad_x
            _quad_v(scope, bx0, y0 - 0.02, bx1, y0 - 0.02, wz0, wz1, p["res_glass"])
            _quad_v(scope, bx1, y1 + 0.02, bx0, y1 + 0.02, wz0, wz1, p["res_glass"])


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
    # Subdivide longitudinal massing into `<= 14 m` chunks to prevent close-range near-plane single-box dropout
    n_ck = max(2, int(math.ceil(length / 14.0)))
    ck_l = length / n_ck
    for kc in range(n_ck):
        xc_k = -0.5 * length + (kc + 0.5) * ck_l
        sc.box((xc_k, 0.0, 2.05), (ck_l, depth, 4.10), p["cm_base_dark"])
        sc.box((xc_k, 0.0, 0.5 * (4.10 + z_top)), (ck_l - 0.02, depth - 0.12, z_top - 4.10), wall_m)
        sc.box((xc_k, 0.0, 4.22), (ck_l + 0.04, depth + 0.36, 0.30), p["res_trim"])
        sc.box((xc_k, 0.0, z_top + 0.25), (ck_l + 0.06, depth + 0.56, 0.50), p["res_trim"])
    sc.box((0.0, 0.0, 1.95), (length - 1.2, depth - 1.2, 3.10), p["cm_soffit_warm"])

    n_bl = max(2, int((length - 1.6) // 4.6))
    step_l = (length - 1.6) / n_bl
    mid_ib = n_bl // 2
    for ib in range(n_bl):
        bx0 = -0.5 * (length - 1.6) + ib * step_l + 0.35
        bx1 = bx0 + step_l - 0.70
        yf_pos = 0.5 * depth + 0.02
        yf_neg = -0.5 * depth - 0.02
        if not (with_portal and ib == mid_ib):
            _quad_v(sc, bx1, yf_pos, bx0, yf_pos, 0.18, 3.82, p["cm_clear_glass"])
            sc.box((0.5 * (bx0 + bx1), yf_pos + 0.01, 2.00), (0.06, 0.05, 3.60), p["cm_mullion_dk"])
        _quad_v(sc, bx0, yf_neg, bx1, yf_neg, 0.18, 3.82, p["cm_clear_glass"])
        _quad_v(sc, bx1, yf_pos, bx0, yf_pos, 4.95, z_top - 0.75, p["hotel_glass"])
        _quad_v(sc, bx0, yf_neg, bx1, yf_neg, 4.95, z_top - 0.75, p["hotel_glass"])
        sc.box((0.5 * (bx0 + bx1), yf_pos + 0.02, 4.86), (bx1 - bx0 + 0.16, 0.12, 0.16), p["res_trim"])
        px_pil = bx0 - 0.35
        sc.box((px_pil, 0.0, 0.5 * z_top), (0.28, depth + 0.14, z_top), p["hotel_grid"])

    if with_portal:
        p_xc = -0.5 * (length - 1.6) + (mid_ib + 0.5) * step_l
        _add_forecourt_portal(sc, p, p_xc, 0.5 * depth, min(4.2, step_l + 0.6), height=3.65)

    n_bd = max(2, int((depth - 1.6) // 4.2))
    step_d = (depth - 1.6) / n_bd
    for jd in range(n_bd):
        dy0 = -0.5 * (depth - 1.6) + jd * step_d + 0.35
        dy1 = dy0 + step_d - 0.70
        xf_neg = -0.5 * length - 0.02
        xf_pos = 0.5 * length + 0.02
        _quad_v(sc, xf_neg, dy1, xf_neg, dy0, 0.18, 3.82, p["cm_clear_glass"])
        _quad_v(sc, xf_pos, dy0, xf_pos, dy1, 0.18, 3.82, p["cm_clear_glass"])
        _quad_v(sc, xf_neg, dy1, xf_neg, dy0, 4.95, z_top - 0.75, p["hotel_glass"])
        _quad_v(sc, xf_pos, dy0, xf_pos, dy1, 4.95, z_top - 0.75, p["hotel_glass"])

    f_len = min(13.0, 0.65 * length)
    sc.box((0.0, 0.5 * depth + 0.18, 4.30), (f_len + 0.36, 0.20, 0.84), p["cm_fin_silver"])
    sc.box((0.0, 0.5 * depth + 0.24, 4.30), (f_len, 0.14, 0.68), p["cm_logo_navy"])
    sc.box((0.0, 0.5 * depth + 0.32, 4.30), (f_len * 0.72, 0.06, 0.15), p["cm_sign_white"])
    if sign_t:
        sc.text_3d(sign_t, (0.0, 0.5 * depth + 0.34, 4.30), 0.40, p["cm_sign_white"], local_yaw=3.14159265, max_width=11.5, bold=True, depth=0.04)


def _build_unicom_grey_corner_building(ws, p, wx_c: float, wy_c: float, yaw_along: float) -> None:
    """`P13` + Round 5 Group 7 3-story classical grey-stone corner commercial building (`联通/德全灰楼`, verified across 3 independent
    stations: `C09-BY-F` SW approach, `C09-BY-R` intersection crossing, and `Q35-NE-R` NE look-back!):
    - SW (`-X`) approach elevation (`C09-BY-F` `u=0.73..1.00`): stone pilasters, moulded window surrounds with cross mullions, & blue canopy wrap;
    - NW (`+Y`) main avenue elevation (`Q35-NE-R` `u=0.24..0.51`): 6 stone-pilastered bays with `2F` continuous sky-blue ribbon window across
      central 4 bays, `3F` dark-slate frieze band below classical balustrade parapet, and crisp corner pilaster exposure (`角楼露边`);
    - Strictly keeps `wy <= 6985.0 m < 7000.0 m` (`零越界`)!
    """
    L, D, H = 25.6, 19.2, 12.6
    sc = ws.child((wx_c, wy_c, 0.15), yaw_along)
    # Chunked main 3-story grey-stone body + slightly recessed (`1.1 m`) NE corner pavilion (`x = +6.8..+12.8`)
    for xc_u, wl_u, d_u, yc_u in ((-3.0, 19.6, D, 0.0), (9.8, 6.0, D - 1.10, -0.55)):
        sc.box((xc_u, yc_u, 0.40), (wl_u + 0.12, d_u + 0.12, 0.80), p["cm_base_dark"])
        sc.box((xc_u, yc_u, 0.5 * H), (wl_u, d_u, H), p["unicom_stone"])
        for z_c, h_c, out_c in ((4.05, 0.30, 0.26), (8.10, 0.22, 0.20), (11.75, 0.42, 0.48), (12.50, 0.24, 0.30)):
            sc.box((xc_u, yc_u, z_c), (wl_u + out_c, d_u + out_c, h_c), p["unicom_cornice"])
    # Classical rooftop parapet balustrade crown + prominent corner pilasters (`角楼露边`)
    sc.box((0.5, 0.0, H + 0.38), (18.4, D - 0.8, 0.52), p["unicom_stone"])
    sc.box((0.5, 0.0, H + 0.70), (18.8, D - 0.4, 0.16), p["unicom_cornice"])
    for cx_p, cy_p in ((-0.5 * L, 0.5 * D), (-0.5 * L, -0.5 * D), (6.8, 0.5 * D), (0.5 * L, 0.5 * D - 1.10)):
        sc.box((cx_p, cy_p, 0.5 * H), (0.48, 0.48, H + 0.16), p["unicom_cornice"])

    # Ground-floor blue commercial awning on NW (`+Y`) & wrapping SW (`-X`) approach face (`C09-BY-F`!) + dark canopy on NE (`+X`)
    sc.box((-3.0, 0.5 * D + 0.52, 3.48), (19.8, 1.08, 0.28), p["unicom_blue"])
    sc.box((-0.5 * L - 0.48, 1.60, 3.48), (1.02, 13.6, 0.26), p["unicom_blue"])
    sc.box((9.8, 0.5 * D - 0.58, 3.48), (6.1, 1.02, 0.28), p["unicom_blue"])
    sc.box((0.5 * L + 0.52, -0.55, 3.56), (1.08, 7.60, 0.26), p["podium_charcoal"])
    _add_forecourt_portal(sc, p, -2.4, 0.5 * D, 4.1, height=3.32)
    # Upper `3F` dark architectural fascia frieze on NW avenue face (`Q35-NE-R` `德全` header band, neutral clean architectural plaque)
    sc.box((-1.2, 0.5 * D + 0.12, 11.22), (14.6, 0.18, 0.72), p["podium_charcoal"])
    sc.box((-1.2, 0.5 * D + 0.22, 11.22), (10.4, 0.04, 0.22), p["cm_fin_silver"])

    # 6 Street-facing bays on NW (`+Y`) facade: `2F` continuous sky-blue ribbon window across central 4 bays (`ib = 1..4`, `Q35-NE-R`!)
    bay_specs = [
        (-10.6, 0.5 * D), (-6.5, 0.5 * D), (-2.4, 0.5 * D), (1.7, 0.5 * D), (5.6, 0.5 * D), (9.8, 0.5 * D - 1.10),
    ]
    _quad_v(sc, 6.65, 0.5 * D + 0.03, -7.75, 0.5 * D + 0.03, 4.66, 7.48, p["cm_FacetBlue"])
    sc.box((-0.55, 0.5 * D + 0.06, 4.58), (14.6, 0.14, 0.14), p["unicom_cornice"])
    for xm_rib in range(-7, 7, 2):
        sc.box((float(xm_rib), 0.5 * D + 0.05, 6.07), (0.06, 0.06, 2.82), p["res_trim"])
    for ib, (bx_c, yf_b) in enumerate(bay_specs):
        bw_u = 2.45
        bx0, bx1 = bx_c - 0.5 * bw_u, bx_c + 0.5 * bw_u
        sc.box((bx0 - 0.62, yf_b - 0.02, 0.5 * H), (0.36, 0.18, H - 0.12), p["unicom_cornice"])
        for fi_u, (fz0, fz1) in enumerate(((0.28, 3.16), (4.62, 7.52), (8.55, 10.78))):
            if fi_u == 1 and 1 <= ib <= 4:
                continue
            if not (ib == 2 and fi_u == 0):
                _quad_v(sc, bx1, yf_b + 0.02, bx0, yf_b + 0.02, fz0, fz1, p["hotel_glass"])
                sc.box((bx_c, yf_b + 0.05, fz0 - 0.07), (bw_u + 0.24, 0.12, 0.14), p["unicom_cornice"])
                sc.box((bx_c, yf_b + 0.03, 0.5 * (fz0 + fz1)), (0.06, 0.05, fz1 - fz0), p["res_trim"])
                sc.box((bx_c, yf_b + 0.03, fz0 + 0.62 * (fz1 - fz0)), (bw_u, 0.05, 0.055), p["res_trim"])
            _quad_v(sc, bx0, -0.5 * D - 0.02, bx1, -0.5 * D - 0.02, fz0, fz1, p["hotel_glass"])

    # NE (`+X`) & SW (`-X`, `C09-BY-F` approach!) 5-bay side elevations with stone pilasters, window sills & cross mullions!
    xf_ne = 0.5 * L
    xf_sw = -0.5 * L
    for kp_ne in range(6):
        py_ne = -8.2 + kp_ne * 3.10
        sc.box((xf_ne + 0.06, py_ne, 0.5 * H), (0.18, 0.36, H - 0.12), p["unicom_cornice"])
        sc.box((xf_sw - 0.06, py_ne, 0.5 * H), (0.18, 0.36, H - 0.12), p["unicom_cornice"])
    _quad_v(sc, xf_ne + 0.03, -6.55, xf_ne + 0.03, 5.75, 4.65, 7.45, p["cm_FacetBlue"])
    for ky_m in range(-6, 6, 2):
        sc.box((xf_ne + 0.05, float(ky_m), 6.05), (0.05, 0.06, 2.80), p["res_trim"])
    for jd in range(5):
        dy_c = -6.65 + jd * 3.10
        dy0, dy1 = dy_c - 1.05, dy_c + 1.05
        _quad_v(sc, xf_ne + 0.03, dy0, xf_ne + 0.03, dy1, 8.55, 11.15, p["hotel_glass"])
        sc.box((xf_ne + 0.05, dy_c, 9.85), (0.05, 0.06, 2.60), p["res_trim"])
        _quad_v(sc, xf_ne + 0.03, dy0, xf_ne + 0.03, dy1, 0.25, 3.25, p["cm_clear_glass"] if 1 <= jd <= 3 else p["hotel_glass"])
        for fz0, fz1 in ((0.28, 3.16), (4.62, 7.52), (8.55, 11.18)):
            _quad_v(sc, xf_sw - 0.03, dy1, xf_sw - 0.03, dy0, fz0, fz1, p["hotel_glass"])
            sc.box((xf_sw - 0.06, dy_c, fz0 - 0.07), (0.12, 2.30, 0.13), p["unicom_cornice"])
            sc.box((xf_sw - 0.05, dy_c, 0.5 * (fz0 + fz1)), (0.05, 0.06, fz1 - fz0), p["res_trim"])
            sc.box((xf_sw - 0.05, dy_c, fz0 + 0.62 * (fz1 - fz0)), (0.05, 2.10, 0.055), p["res_trim"])
    # Low black iron perimeter railing in front of NE & SW forecourts (`Q35-NE-R` & `C09-BY-F`)
    sc.box((xf_ne + 2.15, -0.55, 0.65), (0.08, D - 2.4, 1.10), p["cm_mullion_dk"])
    sc.box((xf_sw - 2.10, 1.20, 0.65), (0.08, D - 3.6, 1.05), p["cm_mullion_dk"])


def _build_fenghe_stepped_tower_and_podium(scope, p) -> None:
    """Round 5 Group 7 Multi-Station Verified `丰和大厦` Tower-to-Podium Occlusion (`Q35-HT-R`, `Q35-HT-F`, `TYG_02_axis`, `Check_Q35_CE_R`):
    - North/Central 5-story projecting `3`-ribbon-window light-grey stone podium (`lx = -79.5..-34.5 m, ly = 38.8..77.5 m, z = 0.15..20.65 m`),
      leaving the South `3`-column tower wing (`ly = 24.0..38.8 m`) dropping straight to the ground (`lx = -49.0/-46.5 m`) with `1F-5F`
      square punch windows (`Q35-HT-R` `u=0.468..0.655` & `Q35-HT-F` `u=0.585..0.768` podium step!);
    - 19-story `3+6+3` three-stepped light-stone square-window main office tower (`z_top = 65.6 m` core / `61.4 m` N&S wings).
    """
    hp_x0, hp_x1 = -79.5, -34.5
    hp_y0, hp_y1 = 38.8, 77.5
    hp_cx = 0.5 * (hp_x0 + hp_x1)
    hp_wx, hp_wy, hp_h = hp_x1 - hp_x0, hp_y1 - hp_y0, 20.50
    n_hp_ck = 4
    hp_ck_y = hp_wy / n_hp_ck
    for khp in range(n_hp_ck):
        hcy = hp_y0 + (khp + 0.5) * hp_ck_y
        scope.box((hp_cx, hcy, 0.15 + 0.5 * hp_h), (hp_wx, hp_ck_y + 0.02, hp_h), p["hotel_stone"])
        scope.box((hp_cx, hcy, 0.55), (hp_wx + 0.16, hp_ck_y + 0.04, 0.80), p["cm_base_dark"])
        scope.box((hp_cx, hcy, 8.75), (hp_wx + 0.28, hp_ck_y + 0.06, 0.28), p["hotel_grid"])
        scope.box((hp_cx, hcy, 20.52), (hp_wx + 0.56, hp_ck_y + 0.12, 0.38), p["hotel_grid"])
        scope.box((hp_cx, hcy, 20.82), (hp_wx + 0.72, hp_ck_y + 0.16, 0.20), p["res_trim"])

    # `3F–5F` Three Continuous Horizontal Sky-Blue Ribbon Window Bands (`ly = 40.4..65.4 m`, `Q35-HT-R` `u=0.67..0.94`!)
    rib_y0, rib_y1 = 40.4, 65.4
    for rz0, rz1 in ((9.45, 11.75), (13.15, 15.45), (16.85, 19.15)):
        _quad_v(scope, hp_x1 + 0.04, rib_y0, hp_x1 + 0.04, rib_y1, rz0, rz1, p["cm_FacetBlue"])
        scope.box((hp_x1 + 0.08, 0.5 * (rib_y0 + rib_y1), rz0 - 0.09), (0.16, rib_y1 - rib_y0 + 0.20, 0.16), p["hotel_grid"])
        for ym_r in range(42, 66, 3):
            scope.box((hp_x1 + 0.06, float(ym_r), 0.5 * (rz0 + rz1)), (0.07, 0.06, rz1 - rz0), p["res_trim"])
    # Also wrap the `3F-5F` ribbon bands onto the projecting podium's `12.0 m` South return cheek (`ly = hp_y0 = 38.8 m, lx = -46.2..-35.2 m`, `TYG_02_axis` & `Q35-HT-F`!)
    for rz0, rz1 in ((9.45, 11.75), (13.15, 15.45), (16.85, 19.15)):
        _quad_v(scope, -46.0, hp_y0 - 0.04, hp_x1 - 0.8, hp_y0 - 0.04, rz0, rz1, p["cm_FacetBlue"])
    # NE 4-Story Sky-Blue Glass Corner Curtain-Wall Bay (`ly = 66.2..76.8 m`, `Q35-HT-R` right edge `u=0.94..1.00`!)
    _subdivided_curtain_wall(
        scope, hp_x1 + 0.04, 76.8, hp_x1 + 0.04, 66.2,
        z_bands=[5.35, 9.20, 12.95, 16.70, 19.50], bay_target_m=2.10,
        glass_mats=(p["cm_FacetBlue"], p["cm_blue_alt"]), mullion_mat=p["res_trim"],
        spandrel_mat=p["cm_spandrel"], mullion_depth_m=0.08, mullion_width_m=0.06,
    )
    _subdivided_curtain_wall(
        scope, hp_x0 + 4.0, hp_y1 + 0.04, hp_x1 - 0.4, hp_y1 + 0.04,
        z_bands=[5.35, 9.20, 12.95, 16.70, 19.50], bay_target_m=2.60,
        glass_mats=(p["cm_FacetBlue"],), mullion_mat=p["hotel_grid"], spandrel_mat=p["cm_spandrel"],
    )
    # `1F–2F` Recessed Dark-Glass Main Entrance Hall (`ly = 43.5..58.5 m`, `Q35-HT-R` `u=0.770..0.895`) + Flanking 1F-2F Punch Windows
    scope.box((hp_x1 - 1.45, 51.0, 4.30), (3.00, 15.0, 8.20), p["cm_room_dk"])
    _quad_v(scope, hp_x1 - 0.65, 43.8, hp_x1 - 0.65, 58.2, 0.20, 8.15, p["podium_glass"])
    for py_col in (43.7, 48.5, 53.5, 58.3):
        scope.box((hp_x1 - 0.08, py_col, 4.30), (0.76, 0.76, 8.25), p["hotel_stone"])
    scope.box((hp_x1 + 1.35, 51.0, 4.85), (2.85, 11.20, 0.26), p["podium_charcoal"])
    scope.box((hp_x1 + 1.30, 51.0, 4.69), (2.60, 10.80, 0.06), p["cm_soffit_warm"])
    for gy_s in (39.6, 68.5, 73.0):
        for fz0_s, fz1_s in ((0.95, 4.15), (5.05, 8.05)):
            if gy_s < 66.0 or fz1_s < 5.2:
                _quad_v(scope, hp_x1 + 0.04, gy_s, hp_x1 + 0.04, gy_s + 3.2, fz0_s, fz1_s, p["hotel_glass"])
    # Low Dark-Green Landscaping/Perimeter Fence along `丰和大厦` Forecourt (`lx = -25.8 m, ly = 23.5..77.5 m`, `Q35-HT-R` foreground!)
    for kf_fh in range(9):
        fyc = 23.5 + (kf_fh + 0.5) * (54.0 / 9.0)
        scope.box((-25.8, fyc, 1.05), (0.16, 5.96, 1.80), p["hoard_green"])
        scope.box((-25.75, 23.5 + kf_fh * 6.0, 1.10), (0.24, 0.16, 1.92), p["cm_fin_silver"])

    # 19-Story `3+6+3` Three-Stepped Light-Stone Square-Window Main Office Tower:
    # South 3-column stepped wing (`ly = 24.0..35.2 m`) + southern `3.6 m` of central core (`ly = 35.2..38.8 m`) drop ALL THE WAY to ground (`z0 = 0.15 m`)!
    tower_parts = [
        # (x0, x1, y0, y1, z0, z1, n_floors, n_cols_y, n_cols_x)
        (-81.0, -49.0, 24.0, 35.2, 0.15, 61.4, 17, 3, 5),   # South 3-column stepped wing (`1F-18F` full ground-to-sky shaft, `Q35-HT-R` `u=0.47..0.58`!)
        (-83.5, -46.5, 35.2, 38.8, 0.15, 20.6, 5, 1, 6),    # Exposed 1F-5F ground-level column of central core south of `ly=38.8` podium (`u=0.58..0.65`!)
        (-83.5, -46.5, 35.2, 57.8, 20.6, 65.6, 13, 6, 6),   # Central 6-column tall core (`19F` total)
        (-81.0, -49.0, 57.8, 69.0, 20.6, 61.4, 12, 3, 5),   # North 3-column stepped wing (`18F` total)
    ]
    # Also carry south wing face down to ground on SW side (`ly = 24.0..35.2, lx = -81..-49` behind/flush with podium)
    for tx0, tx1, ty0, ty1, tz0, tz1, n_fl, n_cy, n_cx in tower_parts:
        tcx, tcy = 0.5 * (tx0 + tx1), 0.5 * (ty0 + ty1)
        twx, twy, th = tx1 - tx0, ty1 - ty0, tz1 - tz0
        scope.box((tcx, tcy, tz0 + 0.5 * th), (twx, twy, th), p["res_trim"])
        scope.box((tcx, tcy, tz1 + 0.28), (twx + 0.44, twy + 0.44, 0.56), p["hotel_stone"])
        scope.box((tcx, tcy, tz1 + 0.64), (twx + 0.60, twy + 0.60, 0.16), p["hotel_grid"])
        fh_t = (th - 1.0) / n_fl
        step_ty = (twy - 1.8) / n_cy
        step_tx = (twx - 2.4) / n_cx
        # Crisp vertical architectural grid pilasters between square window columns
        for icy in range(n_cy + 1):
            py_p = ty0 + 0.9 + icy * step_ty
            scope.box((tx1 + 0.04, py_p, tz0 + 0.5 * th), (0.14, 0.42, th), p["hotel_stone"])
            scope.box((tx0 - 0.04, py_p, tz0 + 0.5 * th), (0.14, 0.42, th), p["hotel_stone"])
        for tfi in range(n_fl):
            wz0 = tz0 + 0.45 + tfi * fh_t + 0.42
            wz1 = tz0 + 0.45 + (tfi + 1) * fh_t - 0.36
            scope.box((tcx, tcy, wz1 + 0.20), (twx + 0.10, twy + 0.10, 0.18), p["hotel_stone"])
            for icy in range(n_cy):
                wy_a = ty0 + 0.9 + icy * step_ty + 0.44
                wy_b = ty0 + 0.9 + (icy + 1) * step_ty - 0.44
                _quad_v(scope, tx1 + 0.03, wy_a, tx1 + 0.03, wy_b, wz0, wz1, p["res_glass"])
                _quad_v(scope, tx0 - 0.03, wy_b, tx0 - 0.03, wy_a, wz0, wz1, p["res_glass"])
            for icx in range(n_cx):
                wx_a = tx0 + 1.2 + icx * step_tx + 0.52
                wx_b = tx0 + 1.2 + (icx + 1) * step_tx - 0.52
                _quad_v(scope, wx_a, ty0 - 0.03, wx_b, ty0 - 0.03, wz0, wz1, p["res_glass"])
                _quad_v(scope, wx_b, ty1 + 0.03, wx_a, ty1 + 0.03, wz0, wz1, p["res_glass"])
    # Vertical recessed glass shadow slots at the `3|6|3` step joints (`ly = 35.2` & `ly = 57.8`, `Q35-HT-R` `u=0.58 & 0.78`!)
    for y_slot in (35.25, 57.75):
        _quad_v(scope, -48.95, y_slot - 0.35, -46.55, y_slot - 0.35, 20.8, 61.2, p["cm_blue_deep"])
        _quad_v(scope, -46.55, y_slot + 0.35, -48.95, y_slot + 0.35, 20.8, 61.2, p["cm_blue_deep"])


def _build_surrounding_and_northern_streetwalls(scope, p):
    ws = world_scope(scope)

    # 1. Round 4 Group 7 (`C09-CE3` Fix): In-Boundary Opposite West `丰和大厦` (`ly = 23.5..77.5 m`), `火星园` (`ly = -72..-4 m`),
    #    and `丰和园` Terracotta High-Rise Residential Group (`Q35-HT-F/R`, `TYG_02_axis`, `Eval_CE_R`, `Eval_YJ_R`, `Q01-C09-R`):
    #    a) `丰和大厦` 5F Three-Ribbon-Window Light-Stone Podium + 19F `3+6+3` Stepped Square-Window Office Tower (`ly = 23.5..77.5 m`)
    _build_fenghe_stepped_tower_and_podium(scope, p)

    #    b) `ly < +20 m` Open Greenbelt Iron Perimeter Fence + `1F` White Guardhouse (`Q35-HT-F` bottom-left: NO 4F stone wall!)
    #       + `火星园` Stepped `25F` (`z = 74.8 m`) & `18F` (`z = 56.5 m`) Pale-Cream Bay-Window Residential Towers (`Q35-HT-F` `u=0.23..0.58`!)
    for kf_sw in range(16):
        f_ya = -82.0 + kf_sw * 6.25
        f_yc = f_ya + 3.125
        scope.box((-28.6, f_yc, 0.35), (0.34, 6.20, 0.42), p["step_granite"])
        scope.box((-28.6, f_yc, 1.15), (0.09, 6.12, 1.15), p["cm_mullion_dk"])
        scope.box((-28.6, f_ya, 1.02), (0.46, 0.46, 1.76), p["hotel_stone"])
    # `1F` White Guardhouse Cabin at SW gate (`Q35-HT-F` bottom-left `u=0.00..0.11`) + Courtyard White Curved Bike Canopy (`Q35-HT-R` `u=0.28..0.38`)
    scope.box((-31.8, -74.5, 1.65), (4.20, 6.40, 3.00), p["mod_white"])
    scope.box((-31.8, -74.5, 3.22), (4.44, 6.64, 0.16), p["cm_FacetBlue"])
    _quad_v(scope, -29.68, -76.2, -29.68, -72.8, 1.05, 2.45, p["cm_clear_glass"])
    scope.box((-58.5, 10.5, 2.75), (7.50, 12.50, 0.18), p["mod_white"])
    for ky_bc in (-5.0, 0.0, 5.0):
        scope.box((-55.2, 10.5 + ky_bc, 1.45), (0.14, 0.14, 2.55), p["cm_fin_silver"])
    # `火星园` Twin Stepped Pale-Cream Residential Towers (`25F` North + `18F` South, clean `27.5 m` courtyard sky gap south of `丰和大厦`!)
    _build_residential_slab(scope, p, -69.0, -36.5, -36.0, -4.0, 74.8, 24, p["res_cream"], p["res_trim"], variant=0)
    _build_residential_slab(scope, p, -76.0, -43.5, -71.5, -39.5, 56.5, 18, p["res_cream"], p["res_warm"], variant=1)

    #    c) Deeper-West & Far-South `丰和园` Terracotta-Red High-Rise Slabs (`Q35-HT-R` left `u=0.015..0.382`, `Q35-HT-F` far-left `u=0.00..0.12`, `Q01-C09-R` right!)
    _build_residential_slab(scope, p, -122.0, -90.0, -14.0, 26.0, 68.5, 22, p["res_orange"], p["res_trim"], variant=2)
    _build_residential_slab(scope, p, -126.0, -94.0, 38.0, 78.0, 69.5, 22, p["res_orange"], p["res_trim"], variant=1)
    _build_residential_slab(scope, p, -74.0, -33.0, -138.0, -92.0, 64.0, 20, p["res_orange"], p["res_trim"], variant=0)
    _build_residential_slab(scope, p, -78.0, -35.0, -198.0, -152.0, 59.0, 19, p["res_warm"], p["res_orange"], variant=2)

    # NW Corner Open-Sky Green Construction Hoarding (`ly = 78.0..104.0 m`, `2022-12` `Q35-NE-F` left `u=0.115..0.355` & `C09-KD-F`!)
    for kh_nw in range(6):
        hy_c = 78.0 + (kh_nw + 0.5) * (26.0 / 6.0)
        scope.box((-23.2, hy_c, 1.35), (0.18, 4.30, 2.40), p["hoard_green"])
        scope.box((-23.15, 78.0 + kh_nw * (26.0 / 6.0), 1.40), (0.26, 0.16, 2.52), p["cm_fin_silver"])

    # SE far-south `太阳星城` residential context towers (`Q35-EL-R` & `Eval_EL_R` verified: tall slender residential tower
    # rising behind SE `凯德MALL` crown, eliminating the old squat 7-story horizontal box `(87..143, -144..-106)`!)
    _build_residential_slab(scope, p, 36.0, 66.0, -196.0, -162.0, 56.0, 18, p["res_warm"], p["res_trim"], variant=0)
    _build_residential_slab(scope, p, 102.0, 128.0, -132.0, -106.0, 63.5, 20, p["res_warm"], p["res_trim"], variant=1)

    # 2. SE (Right) Northern Corridor (`Y = 6711 -> 6994`, strictly `<= 6995 m` inside `C09`!):
    #    `P11` + Round 4 Group 7 Articulated `太阳宫广场` 4F Stepped Silver-Fin Commercial Podium (`Q35-NE-F` `u=0.505..0.945` & `Q25-YJ-F`):
    #    Chamfered SW pavilion + recessed central entrance court with golden `"太阳宫广场"` sign & dark canopy + SE LED display bay,
    #    backed directly by pale-cream `新纪家园` 24F-25F high-rise residential slabs!
    plz_ring = [
        (29.0, 213.5),
        (95.0, 213.5),
        (95.0, 150.5),
        (68.5, 150.5),
        (68.5, 153.2),
        (43.5, 153.2),
        (41.5, 150.2),
        (33.2, 150.2),
        (29.0, 154.4),
    ]
    plz_core = _offset_polyline_inward([*plz_ring, plz_ring[0]], 2.20)[:-1]
    scope.prism(plz_core, 0.15, 16.50, p["podium_charcoal"], cap_bottom=False, cap_top=True)
    # Articulated dark-charcoal roof crown caps (chamfered SW pavilion `17.35 m` + SE pavilion `17.10 m` + main coping `16.75 m`)
    scope.prism(plz_ring, 16.45, 16.78, p["podium_charcoal"], cap_bottom=True, cap_top=True)
    scope.box((36.2, 158.0, 17.06), (11.6, 12.8, 0.56), p["podium_charcoal"])
    scope.box((81.5, 158.0, 16.96), (22.0, 12.4, 0.36), p["podium_charcoal"])
    # Ground-floor light-stone cornice & piers (`z = 0.15..4.45 m`) + Round 5 Group 7 Multi-Station (`Ref_TYG_02_axis`, `Review_Q01_C09_F`,
    # `Test_C09_KD_F`, `Test04_Q35_NE_F`) Verified Pavilion Contrast:
    # - Central recessed `"太阳宫广场"` entrance court (`idx_pl == 4`, `43.5..68.5`): smooth fin-free blue-grey mirror glass (`无竖肋凹门厅`);
    # - Flanking SW chamfered corner pavilion (`idx_pl in (6, 7, 8)`) & SE projecting wing (`idx_pl in (2, 3)`): continuous full-height
    #   bright silver vertical fins (`1.12 m` pitch, `0.28 m` deep, zero overlap!) framing the dark-blue recessed portal!
    for idx_pl in range(len(plz_ring)):
        pa_x, pa_y = plz_ring[idx_pl]
        pb_x, pb_y = plz_ring[(idx_pl + 1) % len(plz_ring)]
        seg_pl = math.hypot(pb_x - pa_x, pb_y - pa_y)
        is_recessed_center = idx_pl in (3, 4, 5)
        _subdivided_curtain_wall(
            scope, pa_x, pa_y, pb_x, pb_y,
            z_bands=[4.50, 8.50, 12.50, 16.45], bay_target_m=2.10 if is_recessed_center else 1.15,
            glass_mats=(p["cm_blue_glass"], p["cm_blue_alt"]) if is_recessed_center else (p["cm_blue_deep"], p["podium_glass"]),
            mullion_mat=p["cm_mullion_dk"],
            spandrel_mat=p["podium_charcoal"],
            mullion_depth_m=0.06 if is_recessed_center else 0.02,
            mullion_width_m=0.05, exterior_spandrel_h=0.30,
        )
        ux_pl, uy_pl = (pb_x - pa_x) / seg_pl, (pb_y - pa_y) / seg_pl
        nx_pl_o, ny_pl_o = -uy_pl, ux_pl
        nx_pl_i, ny_pl_i = uy_pl, -ux_pl
        pl_yaw = math.atan2(pb_y - pa_y, pb_x - pa_x)
        if not is_recessed_center and idx_pl in (2, 6, 7):
            n_pfin = max(3, int(round(seg_pl / 1.12)))
            for kpf in range(n_pfin + 1):
                spf = kpf * (seg_pl / n_pfin)
                scope.box(
                    (pa_x + ux_pl * spf + nx_pl_o * 0.16, pa_y + uy_pl * spf + ny_pl_o * 0.16, 10.58),
                    (0.082, 0.28, 12.16), p["cm_fin_silver"], local_yaw=pl_yaw,
                )
        scope.beam((pa_x, pa_y, 4.38), (pb_x, pb_y, 4.38), 0.48, 0.28, p["cm_col_stone"])
        n_g_pl = max(1, int(round(seg_pl / 5.2)))
        for kg in range(n_g_pl + 1):
            gx_p = pa_x + ux_pl * (kg * (seg_pl / n_g_pl))
            gy_p = pa_y + uy_pl * (kg * (seg_pl / n_g_pl))
            scope.box((gx_p + nx_pl_i * 0.12, gy_p + ny_pl_i * 0.12, 2.22), (0.82, 0.48, 4.14), p["cm_col_stone"], local_yaw=pl_yaw)
        _subdivided_curtain_wall(
            scope, pa_x + nx_pl_i * 0.45, pa_y + ny_pl_i * 0.45, pb_x + nx_pl_i * 0.45, pb_y + ny_pl_i * 0.45,
            z_bands=[0.22, 3.65, 4.26], bay_target_m=2.60,
            glass_mats=(p["cm_clear_glass"],), mullion_mat=p["cm_mullion_dk"],
            spandrel_mat=p["podium_charcoal"], exterior_spandrel_h=0.55,
        )
    # Recessed Central Entrance Canopy + Golden `"太阳宫广场"` Sign (`Q35-NE-F` `u=0.560..0.602`) + SE Silver-Framed Display Bay (`u=0.830..0.870`)
    scope.box((56.0, 151.6, 4.58), (16.5, 3.40, 0.28), p["podium_charcoal"])
    scope.box((56.0, 151.7, 4.41), (15.6, 2.90, 0.06), p["cm_soffit_warm"])
    scope.box((56.0, 153.05, 14.65), (12.4, 0.24, 1.35), p["podium_charcoal"])
    scope.text_3d("太阳宫广场", (56.0, 152.84, 14.65), 0.92, p["cm_ad_gold"], local_yaw=0.0, max_width=11.0, bold=True, depth=0.07)
    # SE Vertical Architectural Display Box (`lx = 81.8, ly = 150.2 m`, silver outer frame + low-luminance glacier/mist geometric blocks, zero text!)
    scope.box((81.8, 150.16, 10.20), (6.64, 0.42, 7.84), p["cm_fin_silver"])
    scope.box((81.8, 150.08, 10.20), (6.24, 0.34, 7.44), p["podium_charcoal"])
    scope.box((81.8, 149.88, 10.20), (5.76, 0.08, 6.96), p["cm_scr_cyan"])
    scope.box((81.8, 149.82, 11.40), (4.60, 0.05, 3.40), p["cm_scr_mist"])
    # Compact Metro Exit B Glass Pavilion at SW Plaza Forecourt (`(25.8, 162.0)`, `Q35-NE-F` `u=0.46..0.50` & `Q01-C09-F` `u=0.31..0.33`)
    scope.box((25.8, 162.0, 0.25), (4.44, 8.04, 0.20), p["step_granite"])
    scope.box((25.8, 162.0, 1.92), (4.20, 7.80, 3.20), p["cm_canopy_glass"])
    scope.box((25.8, 162.0, 3.60), (4.64, 8.24, 0.18), p["podium_charcoal"])
    scope.box((25.8, 162.0, 3.72), (4.72, 8.32, 0.06), p["cm_fin_silver"])
    scope.box((25.8, 157.82, 3.36), (4.36, 0.16, 0.46), p["cm_logo_navy"])
    scope.box((23.48, 162.0, 3.36), (0.16, 7.84, 0.44), p["cm_logo_navy"])

    # In-Boundary Pale-Cream `新纪家园` 23F–25F High-Rise Residential Slabs rising directly behind `太阳宫广场` (`Q35-NE-F` `u=0.44..1.00`!)
    _build_residential_slab(scope, p, 42.0, 72.0, 218.5, 245.5, 75.5, 24, p["res_cream"], p["res_trim"], variant=0)
    _build_residential_slab(scope, p, 78.0, 108.0, 218.5, 246.5, 78.0, 25, p["res_cream"], p["res_warm"], variant=1)
    _build_residential_slab(scope, p, 103.0, 132.0, 160.0, 190.0, 73.5, 23, p["res_cream"], p["res_trim"], variant=2)

    av_yaw_se = math.radians(54.0)
    av_yaw_nw = math.radians(54.0 + 180.0)
    _avenue_streetwall_podium(ws, p, -1186.0, 6852.0, 52.0, 14.0, 9.6, av_yaw_se, p["hotel_stone"], "", with_portal=True)
    _avenue_streetwall_podium(ws, p, -1140.0, 6915.0, 48.0, 14.0, 10.2, av_yaw_se, p["res_cream"], "", with_portal=True)
    _build_unicom_grey_corner_building(ws, p, -1103.5, 6966.5, av_yaw_se)

    # Street-facing courtyard gate piers (`临街开口`: low stone gate piers framing courtyard driveway gaps between SE streetwall podiums!)
    for gx_se, gy_se in ((-1163.5, 6883.0), (-1120.5, 6942.0)):
        gp_se = ws.child((gx_se, gy_se, 0.15), av_yaw_se)
        for sx_g in (-3.6, 3.6):
            gp_se.box((sx_g, 6.2, 1.15), (0.75, 0.75, 2.30), p["cm_col_stone"])
            gp_se.box((sx_g, 6.2, 2.36), (0.88, 0.88, 0.14), p["unicom_cornice"])
        gp_se.box((0.0, 5.2, 0.03), (6.6, 3.2, 0.06), p["step_granite"])

    _build_residential_slab(ws, p, -1183.5, -1151.8, 6821.5, 6853.0, 74.5, 24, p["res_cream"], p["res_trim"], variant=0)
    _build_residential_slab(ws, p, -1150.4, -1118.2, 6871.0, 6902.5, 79.0, 25, p["res_orange"], p["res_trim"], variant=1)
    # Round 5 Group 7 (`C09-BY-F` + `Q35-NE-R` 2-station verified!): Recessed east into courtyard (`-1096.0..-1064.5` & `-1074.0..-1038.0`,
    # strictly `< -1000` & `< 7000` inside `C09`!) so `联通/德全灰楼 (-1103.5, 6966.5)` SW & NE corners stand 100% free with clear sky gap!
    _build_residential_slab(ws, p, -1096.0, -1064.5, 6912.0, 6943.0, 76.0, 24, p["res_orange"], p["res_trim"], variant=2)
    _build_residential_slab(ws, p, -1074.0, -1038.0, 6948.0, 6973.0, 81.0, 26, p["res_orange"], p["res_trim"], variant=1)
    _build_residential_slab(ws, p, -1059.0, -1027.2, 6916.5, 6948.0, 72.0, 23, p["res_cream"], p["res_orange"], variant=0)
    _build_residential_slab(ws, p, -1114.5, -1025.0, 6802.5, 6828.5, 71.0, 22, p["res_cream"], p["res_trim"], variant=2)

    # 3. NW (Left) Continuous Bay-by-Bay Green Construction Hoarding (`太阳宫南街 -> 太阳宫北街`, `Q35-NE-F` left `u=0.115..0.355`,
    #    `C09-KD-F` left, `Q01-C09-F` left, & `C09-BY-F/R`: removes legacy fake street-edge 3F podiums & high-rises over the
    #    open-sky construction plot while preserving deep-west background residential towers!)
    hoard_sc = ws.child((-1175.0, 6961.0, 0.15), av_yaw_nw)
    # Subdivide hoarding wall into individual `<= 6.5 m` panel bays so close-range `BJ12_C09_01` NEVER near-clips the hoarding panels!
    hoard_post_xs_n = (-31.0, -25.0, -19.0, -12.5, -6.0, 0.0, 6.0, 12.0, 16.0)
    hoard_post_xs_s = tuple([25.0, 31.0] + [37.5 + 6.0 * k for k in range(28)])  # `25.0 -> 199.5 m` right down to `太阳宫南街` NW corner!
    for post_seq in (hoard_post_xs_n, hoard_post_xs_s):
        for kp_h in range(len(post_seq) - 1):
            xa_h, xb_h = post_seq[kp_h], post_seq[kp_h + 1]
            xc_h, wl_h = 0.5 * (xa_h + xb_h), xb_h - xa_h
            hoard_sc.box((xc_h, 4.60, 0.16), (wl_h, 0.44, 0.32), p["step_granite"])
            hoard_sc.box((xc_h, 4.60, 1.56), (wl_h - 0.04, 0.36, 2.56), p["hoard_green"])
            hoard_sc.box((xc_h, 4.60, 2.94), (wl_h + 0.06, 0.54, 0.20), p["unicom_cornice"])
    for hp in (*hoard_post_xs_n, *hoard_post_xs_s):
        hoard_sc.box((float(hp), 4.60, 1.52), (0.34, 0.50, 3.04), p["cm_fin_silver"])
    # Chamfered NE Corner Return (`围合拐角`: `(-31.0, 4.60) -> (-34.0, 1.60) -> (-34.0, -9.20)`, strictly `Y <= 6994.2 m` inside `C09`!)
    hoard_sc.beam((-31.0, 4.60, 0.16), (-34.0, 1.60, 0.16), 0.44, 0.32, p["step_granite"])
    hoard_sc.beam((-31.0, 4.60, 1.56), (-34.0, 1.60, 1.56), 0.36, 2.56, p["hoard_green"])
    hoard_sc.beam((-31.0, 4.60, 2.94), (-34.0, 1.60, 2.94), 0.54, 0.20, p["unicom_cornice"])
    hoard_sc.box((-34.0, 1.60, 1.52), (0.42, 0.42, 3.04), p["cm_fin_silver"])
    for ky_ret in range(2):
        ya_r = 1.60 - ky_ret * 5.4
        yb_r = ya_r - 5.4
        yc_r = 0.5 * (ya_r + yb_r)
        hoard_sc.box((-34.0, yc_r, 0.16), (0.44, 5.4, 0.32), p["step_granite"])
        hoard_sc.box((-34.0, yc_r, 1.56), (0.36, 5.36, 2.56), p["hoard_green"])
        hoard_sc.box((-34.0, yc_r, 2.94), (0.54, 5.44, 0.20), p["unicom_cornice"])
        hoard_sc.box((-34.0, yb_r, 1.52), (0.48, 0.34, 3.04), p["cm_fin_silver"])
    # Chamfered SW Intersection Corner Return facing `太阳宫南街` (`(199.5, 4.60) -> (202.8, 1.30) -> (202.8, -11.50)`, `Q35-NE-F` left!)
    hoard_sc.beam((199.5, 4.60, 0.16), (202.8, 1.30, 0.16), 0.44, 0.32, p["step_granite"])
    hoard_sc.beam((199.5, 4.60, 1.56), (202.8, 1.30, 1.56), 0.36, 2.56, p["hoard_green"])
    hoard_sc.beam((199.5, 4.60, 2.94), (202.8, 1.30, 2.94), 0.54, 0.20, p["unicom_cornice"])
    hoard_sc.box((202.8, 1.30, 1.52), (0.42, 0.42, 3.04), p["cm_fin_silver"])
    for ky_sr in range(2):
        ya_sr = 1.30 - ky_sr * 6.2
        yb_sr = ya_sr - 6.2
        yc_sr = 0.5 * (ya_sr + yb_sr)
        hoard_sc.box((202.8, yc_sr, 0.16), (0.44, 6.2, 0.32), p["step_granite"])
        hoard_sc.box((202.8, yc_sr, 1.56), (0.36, 6.16, 2.56), p["hoard_green"])
        hoard_sc.box((202.8, yc_sr, 2.94), (0.54, 6.24, 0.20), p["unicom_cornice"])
        hoard_sc.box((202.8, yb_sr, 1.52), (0.48, 0.34, 3.04), p["cm_fin_silver"])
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

    # Deep-West Background High-Rise Residential Towers (`wx <= -1355 m`, set `> 125 m` behind the NW construction hoarding
    # so `Q35-NE-F` / `C09-KD-F` / `C09-BY-F` keep their open sky above the green hoarding while `C09-BY-R` retains far-west towers!)
    _build_residential_slab(ws, p, -1442.0, -1404.0, 6822.0, 6856.0, 61.5, 19, p["res_warm"], p["res_trim"], variant=0)
    _build_residential_slab(ws, p, -1392.0, -1355.0, 6884.0, 6918.0, 66.5, 21, p["res_taupe"], p["res_trim"], variant=2)


def build_landmark(ir, root) -> None:
    p = _palette(ir)
    _build_capitamall_and_north_corner(root, p)
    _build_surrounding_and_northern_streetwalls(root, p)
