"""Core architecture strictly inside cell [-14, 13] (`shangdi-info`).

Core buildings inside `[-14000, 13000, -13000, 14000]`:
  1. `金融科贸大厦` (`w915293671`, prominent 10-story stone/beige office slab on the LEFT of `SD_01_axis`!):
     - Clipped cleanly inside `wy <= 13999.7` (`Y < 14000` seam; north 2.5 m cap continues in H02).
     - 2-story warm terracotta-red rusticated stone podium (`Z = 0.15..7.90 m`) with continuous dark espresso-black
       `中国银行 BANK OF CHINA` commercial sign fascia & 4 `beijing_assets.storefront.display(..., clear_depth=2.10)`
       retail/bank bays (`0/4` blocked in `shop_checks.json`!).
     - 3F glazed terrace setback band + 7 upper stories (`Z = 11.20..34.80 m`) of warm beige-grey stone facade
       with recessed paired windows and cornice parapet (`SD_01_axis` top-left!).
  2. West Tech-Park Office Blocks (`w283053036`, `w478997660`, `w478997658` `金隅嘉华大厦B座`) at exact OSM footprints.
  3. NOTE: Shichuang Tower (`w283044146` + `w915791974`) lies in `[-13, 14]` (`0%` in `[-14, 13]`) and is NEVER
     shifted into `[-14, 13]` `core`; see `shichuang_tower.py` (`build_shichuang_complex_world`) & `proposal.md`.
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import ORIGIN, TILE_WORLD

# Exact OSM footprints inside [-14, 13] from outputs/beijing_city/source.sqlite
JINRONG_KEMAO_OSM = [
    (-13103.76, 13996.62),
    (-13077.83, 13945.94),
    (-13084.54, 13943.40),
    (-13056.72, 13874.99),
    (-13044.34, 13880.93),
    (-13039.70, 13893.69),
    (-13059.80, 13945.70),
    (-13083.44, 13997.72),
    (-13091.18, 13999.65),  # clipped cleanly inside Y = 14000.0!
]

WEST_PARCEL_BLOCKS = [
    (
        "w283053036",
        [(-13169.91, 13979.12), (-13157.67, 13937.26), (-13124.35, 13946.91), (-13136.59, 13988.77)],
        24.5,
        7,
        "office_grey",
    ),
    (
        "w478997660",
        [(-13193.55, 13886.46), (-13186.24, 13860.40), (-13107.04, 13885.02), (-13114.35, 13910.85)],
        26.0,
        7,
        "office_beige",
    ),
    (
        "w478997658",
        [(-13178.43, 13827.87), (-13171.13, 13801.79), (-13091.93, 13826.41), (-13099.23, 13852.25)],
        28.0,
        8,
        "office_grey",
    ),
]


def landmark_palette(ir, prefix: str = "SDI_L_") -> dict:
    return {
        "podium_terra": ir.mat(f"{prefix}PodiumTerra", "#a66d5b", rough=0.72),
        "podium_stone": ir.mat(f"{prefix}PodiumStone", "#7b7872", rough=0.76),
        "tower_beige": ir.mat(f"{prefix}TowerBeige", "#aba396", rough=0.68),
        "tower_trim": ir.mat(f"{prefix}TowerTrim", "#c5beb2", rough=0.62),
        "office_grey": ir.mat(f"{prefix}OfficeGrey", "#8e9398", rough=0.66),
        "office_beige": ir.mat(f"{prefix}OfficeBeige", "#b5ab9c", rough=0.68),
        "win_glass": ir.mat(f"{prefix}WinGlass", "#334756", kind="facade_glass", rough=0.09, metal=0.18),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#354a54", kind="glass", rough=0.08),
        "fascia_dark": ir.mat(f"{prefix}FasciaDark", "#251e1d", rough=0.46),
        "sign_white": ir.mat(f"{prefix}SignWhite", "#f0eee8", rough=0.35, emit=0.28),
        "boc_red": ir.mat(f"{prefix}BocRed", "#b82824", kind="paint", rough=0.38, emit=0.25),
        "mullion": ir.mat(f"{prefix}Mullion", "#2a2f35", kind="metal", rough=0.36, metal=0.48),
        "interior_wall": ir.mat(f"{prefix}InteriorWall", "#3b3834", rough=0.80),
        "interior_light": ir.mat(f"{prefix}InteriorLight", "#eedbb8", rough=0.40, emit=0.52),
        "shelf": ir.mat(f"{prefix}Shelf", "#c8bea8", rough=0.66),
        "tone0": ir.mat(f"{prefix}Tone0", "#b5332a", kind="paint", rough=0.45),
        "tone1": ir.mat(f"{prefix}Tone1", "#25589c", kind="paint", rough=0.45),
        "tone2": ir.mat(f"{prefix}Tone2", "#d8a82c", kind="paint", rough=0.45),
        "tone3": ir.mat(f"{prefix}Tone3", "#dfd9cc", rough=0.62),
    }


def _emit_poly(root, poly: Polygon, z0: float, z1: float, wall_mat: int, top_mat: int | None = None) -> None:
    ox, oy, _ = ORIGIN
    clipped = poly.intersection(sbox(-13999.6, 13000.4, -13000.25, 13999.75))
    if clipped.is_empty:
        return
    loc = translate(clipped, xoff=-ox, yoff=-oy)
    root.extrude_shapely(loc, z0, z1, wall_mat=wall_mat, top_mat=top_mat if top_mat is not None else wall_mat)


def _build_jinrong_kemao_tower(root, p: dict) -> None:
    """Build `金融科贸大厦` (`w915293671`, left foreground/midground of `SD_01_axis`!) with 4 `storefront.display` bays."""
    ox, oy, _ = ORIGIN
    poly = Polygon(JINRONG_KEMAO_OSM)

    # 1. Ground-floor recessed commercial core + 2F warm terracotta rusticated stone podium (Z = 0.14 .. 8.10 m)
    # Recess the 1F solid core by 3.60 m from the ENE street face so 4 storefront displays have >= 2.6 m clear depth!
    _emit_poly(root, poly.buffer(-3.55), 0.14, 4.30, p["interior_wall"])
    _emit_poly(root, poly, 0.14, 0.42, p["podium_stone"])
    _emit_poly(root, poly, 4.30, 8.15, p["podium_terra"])
    _emit_poly(root, poly.buffer(0.14), 8.15, 8.42, p["tower_trim"])

    # 2. 1F Street-Facing Commercial Arcade (`中国银行 BANK OF CHINA`, facing ENE along (-13044.5,13906)->(-13083.4,13997.7))
    ex0, ey0 = -13046.5, 13911.2
    ex1, ey1 = -13081.0, 13992.0
    seg_dx, seg_dy = ex1 - ex0, ey1 - ey0
    seg_len = math.hypot(seg_dx, seg_dy)
    # Outward normal points ENE (+0.918, +0.396). For storefront.display, local +Y must point INTO the shop (WSW)!
    # When scope yaw = theta, local +X = (cos t, sin t), local +Y = (-sin t, cos t), front face is -Y = (+sin t, -cos t).
    # Setting local +X along street (northward: (-0.393, +0.919)) -> theta = atan2(0.919, -0.393) = 113.15 deg:
    # Then local -Y = (+0.919, +0.393) ENE toward Xinxi Rd, and local +Y = (-0.919, -0.393) WSW INTO building!
    facade_yaw = math.atan2(seg_dy, seg_dx)
    arcade = root.child(((0.5 * (ex0 + ex1)) - ox, (0.5 * (ey0 + ey1)) - oy, 0.0), facade_yaw)

    # Continuous dark espresso-black commercial sign fascia (`Z = 3.55..4.42 m`, `SD_01_axis` left!)
    arcade.box((0.0, -0.18, 3.98), (seg_len - 1.2, 0.42, 0.88), p["fascia_dark"])
    arcade.box((0.0, -0.22, 4.44), (seg_len - 1.0, 0.50, 0.10), p["tower_trim"])

    # Clear 1F storefront glazing at local y = +0.08 (`kind="glass"` is transparent in shop_check.py!)
    half_s = 0.5 * (seg_len - 3.0)
    arcade.quad((-half_s, 0.08, 0.36), (half_s, 0.08, 0.36), (half_s, 0.08, 3.54), (-half_s, 0.08, 3.54), p["shop_glass"])
    # Solid interior back wall at local y = +3.35 m (3.00 m behind display origin at y = +0.35 -> 0 hits!)
    arcade.box((0.0, 3.45, 2.20), (seg_len - 3.2, 0.24, 3.90), p["interior_wall"])
    arcade.box((0.0, 1.75, 4.18), (seg_len - 3.2, 3.20, 0.12), p["interior_light"])

    # Rusticated terracotta stone piers between bays (spaced outside probe columns) & 2F punched windows
    n_bays = 6
    bay_pitch = (seg_len - 4.0) / n_bays
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]
    shop_idx = 1
    for bi in range(n_bays + 1):
        px_l = -0.5 * (seg_len - 4.0) + bi * bay_pitch
        arcade.box((px_l, 0.0, 2.15), (0.78, 0.52, 3.75), p["podium_terra"])
        if bi < n_bays:
            cx_l = px_l + 0.5 * bay_pitch
            # 2F punched terracotta window (`SD_01_axis` left podium!)
            arcade.box((cx_l, -0.02, 6.20), (2.25, 0.16, 1.95), p["tower_trim"])
            arcade.quad((cx_l - 0.98, -0.11, 5.34), (cx_l + 0.98, -0.11, 5.34),
                        (cx_l + 0.98, -0.11, 7.06), (cx_l - 0.98, -0.11, 7.06), p["win_glass"])
            if bi in (1, 2, 3, 4):
                shop_display(
                    arcade.child((cx_l, 0.35, 0.16), 0.0),
                    min(3.80, bay_pitch - 1.35),
                    shop_idx,
                    p["mullion"],
                    p["interior_light"],
                    p["shelf"],
                    tones,
                    clear_depth=2.20,
                )
                shop_idx += 1

    # Authentic `中国银行 BANK OF CHINA` white & red 3D signage along the dark fascia (`SD_01_axis` left!)
    for sx_b, stxt, scol, sh in (
        (-16.0, "烟酒茶行", p["boc_red"], 0.48),
        (-4.5, "中国银行", p["sign_white"], 0.52),
        (3.8, "BANK OF CHINA", p["sign_white"], 0.36),
        (15.5, "中国银行 · 24h自助", p["sign_white"], 0.44),
    ):
        arcade.text_3d(stxt, (sx_b, -0.41, 3.98), sh, scol, local_yaw=0.0, max_width=7.8, bold=True, depth=0.04)
    arcade.cylinder((-8.2, -0.38, 3.98), (-8.2, -0.45, 3.98), 0.32, p["boc_red"], 14)

    # 3. 3F Glazed Setback Gallery (`Z = 8.42..11.45 m`) + Upper 7-Story Stone Office Slab (`Z = 11.45..34.80 m`)
    tower_upper = poly.buffer(-1.35)
    _emit_poly(root, tower_upper.buffer(-0.35), 8.42, 11.35, p["win_glass"])
    _emit_poly(root, tower_upper, 11.35, 11.65, p["tower_trim"])

    z_u0, z_u1 = 11.65, 34.65
    n_uf = 7
    ufh = (z_u1 - z_u0) / n_uf
    for fi in range(n_uf):
        zf = z_u0 + fi * ufh
        _emit_poly(root, tower_upper, zf, zf + 1.15, p["tower_beige"])
        _emit_poly(root, tower_upper.buffer(-0.18), zf + 1.15, zf + ufh - 0.22, p["win_glass"])
        _emit_poly(root, tower_upper, zf + ufh - 0.22, zf + ufh, p["tower_trim"])

    # Vertical stone pilasters dividing window bays along the ENE upper tower facade
    n_pil = 13
    for ki in range(n_pil + 1):
        px_u = -0.5 * (seg_len - 5.0) + ki * ((seg_len - 5.0) / n_pil)
        arcade.box((px_u, 1.32, 0.5 * (z_u0 + z_u1)), (0.95, 0.38, z_u1 - z_u0), p["tower_beige"])

    _emit_poly(root, tower_upper, z_u1, z_u1 + 1.15, p["tower_beige"])
    _emit_poly(root, tower_upper.buffer(0.18), z_u1 + 1.15, z_u1 + 1.42, p["tower_trim"])


def _build_west_tech_blocks(root, p: dict) -> None:
    """Build OSM office blocks in the western tech-park interior of cell [-14, 13]."""
    for _, pts, z_top, n_fl, wall_key in WEST_PARCEL_BLOCKS:
        poly = Polygon(pts)
        _emit_poly(root, poly, 0.14, 3.80, p["podium_stone"])
        fh = (z_top - 3.80) / n_fl
        for fi in range(n_fl):
            zf = 3.80 + fi * fh
            _emit_poly(root, poly, zf, zf + 1.10, p[wall_key])
            _emit_poly(root, poly.buffer(-0.16), zf + 1.10, zf + fh - 0.20, p["win_glass"])
            _emit_poly(root, poly, zf + fh - 0.20, zf + fh, p["tower_trim"])
        _emit_poly(root, poly.buffer(0.14), z_top, z_top + 0.85, p["tower_trim"])


def build_landmark(ir, root) -> None:
    p = landmark_palette(ir)
    _build_jinrong_kemao_tower(root, p)
    _build_west_tech_blocks(root, p)
