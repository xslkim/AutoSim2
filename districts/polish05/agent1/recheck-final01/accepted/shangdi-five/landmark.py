"""BJ13 H02 `shangdi-five`: 6th St Glass Corner Landmarks (`弘源首著大厦`, `研华科技大厦`, `自主创新大厦`) & 5th-to-6th St Campus Walls.

BJ13 Upgrades (`BD_010 H02-LJ` & `BD_008 H02-TC`, `docs/parallel/BJ13-work.md` #2):
  1. Articulates North-Side Glass Corner Buildings (`北侧玻璃转角楼`, `BD_010 H02-LJ-F/R`):
     - **NW Corner `弘源首著大厦` (`w910718286`)**: 8F white architectural portal frame + east corner signage pier
       (`弘源首著大厦` + open parapet slots) wrapping a large recessed sky-blue/silver reflective glass curtain-wall
       facade (`Z = 4.8..27.4 m`) with outward-oriented silver mullions, 1F dark glass colonnade, festive red column
       accents, and projecting entrance canopy facing the open bollard pedestrian plaza.
     - **NE Corner `上地研华科技大厦` (`w910718288`)**: 8F stepped white spandrel block + full-height vertical pale-blue-green
       curtain-wall glass corner tower (`Z = 4.0..29.6 m`) crowned by a white roof portal frame, behind the NE wrought-iron
       campus fence and red-brick pedestrian corner walkway.
     - **SE Corner `自主创新大厦` (`w911133300`)**: 7F warm yellow-ochre & curtain-glass chamfered NW corner R&D building
       (`H02-LJ-R` right background) behind the SE trimmed evergreen hedge.
  2. Connects continuous 5th-to-6th St campus perimeter wrought-iron fences, trimmed evergreen hedges, and vehicle gate
     stations (`步行通道和园区车口逐段衔接`) along both West (`开拓科技园`) and East (`自主创新园西门`) sides of Information Rd.
  3. Preserves 100% of `BD_008 H02-TC` South 4th-St Tech Complex, `BD_007 H02-CX` north green-mesh low wall, `inno`
     tower clearance (`sd4_fixed` `0` bad/hits), and `SHICHUANG_KEEP_OUT` (`0.000 m^2` overlap).
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from beijing_assets.storefront import display as shop_display
from street import (
    CHUANGYE_EXT_LINE,
    E_COS,
    INFO_EAST_PTS,
    INFO_WEST_PTS,
    ORIGIN,
    P4_0,
    P5_0,
    P5_1,
    SD4_EXT_LINE,
    SD5_EAST_EXT_LINE,
    W_COS,
    YAW4,
    YAW5,
    YAW5E,
    pt4,
    pt5,
    x_on_polyline_at_y,
)

CORE_CLIP = sbox(-13999.8, 14000.02, -13000.0, 14999.9)

INNO_CENTER = (-13037.5, 14087.5)
INNO_YAW_DEG = 24.0

SHICHUANG_KEEP_OUT = Polygon([
    (-13002.6, 14045.0),
    (-12996.0, 14027.0),
    (-12980.0, 14001.0),
    (-12904.0, 14050.0),
    (-12915.0, 14077.0),
    (-13000.5, 14047.5),
]).buffer(0.8)


def landmark_palette(ir, prefix: str = "SD5_L_") -> dict:
    return {
        "yellow_brick": ir.mat(f"{prefix}YellowBrick", "#c49c72", rough=0.72),
        "yellow_brick_warm": ir.mat(f"{prefix}YellowBrickWarm", "#c9a176", rough=0.70),
        "yellow_brick_shade": ir.mat(f"{prefix}YellowBrickShade", "#ba9268", rough=0.75),
        "ochre_facade": ir.mat(f"{prefix}OchreFacade", "#cfb06a", rough=0.66),
        "tan_band": ir.mat(f"{prefix}TanBand", "#9e7758", rough=0.75),
        "trellis_white": ir.mat(f"{prefix}TrellisWhite", "#e6e7e4", rough=0.42, metal=0.22),
        "portal_white": ir.mat(f"{prefix}PortalWhite", "#eceee9", rough=0.52),
        "win_frame_w": ir.mat(f"{prefix}WinFrameWhite", "#dedfda", rough=0.46),
        "corner_glass": ir.mat(f"{prefix}CornerGlass", "#263b38", kind="facade_glass", rough=0.08, metal=0.16),
        "sky_curtain": ir.mat(f"{prefix}SkyCurtainGlass", "#4e6d84", kind="facade_glass", rough=0.06, metal=0.24),
        "cpe_deep_blue": ir.mat(f"{prefix}CpeDeepBlueGlass", "#1d3d63", kind="facade_glass", rough=0.06, metal=0.26),
        "cpe_louver_blue": ir.mat(f"{prefix}CpeLouverBlue", "#5f84a8", kind="metal", rough=0.34, metal=0.45),
        "cpe_gate_blue": ir.mat(f"{prefix}CpePortalBlue", "#3a7ab5", kind="paint", rough=0.36, metal=0.24),
        "verge_lawn": ir.mat(f"{prefix}VergeLawn", "#5a6244", rough=0.90),
        "mint_curtain": ir.mat(f"{prefix}MintCurtainGlass", "#496963", kind="facade_glass", rough=0.07, metal=0.20),
        "office_glass": ir.mat(f"{prefix}OfficeGlass", "#2e3f49", kind="facade_glass", rough=0.09, metal=0.15),
        "office_glass_blind": ir.mat(f"{prefix}OfficeGlassBlind", "#56686e", kind="facade_glass", rough=0.14, metal=0.10),
        "blind_slat": ir.mat(f"{prefix}VenetianBlind", "#c8ccc8", rough=0.68),
        "cyl_glass": ir.mat(f"{prefix}CylCurtainGlass", "#465f73", kind="facade_glass", rough=0.07, metal=0.22),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#374c52", kind="glass", rough=0.08),
        "red_brick": ir.mat(f"{prefix}SouthRedBrick", "#8f4e42", rough=0.76),
        "tech_red_brick": ir.mat(f"{prefix}TechComplexBrick", "#8a483c", rough=0.72),
        "rustic_granite": ir.mat(f"{prefix}RusticGreyGranite", "#aba8a0", rough=0.70),
        "monument_white": ir.mat(f"{prefix}MonumentStoneWhite", "#e7e5de", rough=0.52),
        "hedge_green": ir.mat(f"{prefix}TrimmedHedge", "#2d4226", kind="leaf", rough=0.84),
        "cream_trim": ir.mat(f"{prefix}CreamTrim", "#d8d1c3", rough=0.66),
        "white_wall": ir.mat(f"{prefix}AnnexWhite", "#e3e4df", rough=0.64),
        "alu_silver": ir.mat(f"{prefix}AluSilverPanel", "#bfc5cc", kind="metal", rough=0.38, metal=0.32),
        "inno_panel": ir.mat(f"{prefix}InnoOffWhitePanel", "#d6dade", kind="metal", rough=0.54, metal=0.10),
        "inno_seam": ir.mat(f"{prefix}InnoPanelSeam", "#989fa7", kind="metal", rough=0.52, metal=0.12),
        "inno_reveal": ir.mat(f"{prefix}InnoWindowReveal", "#b7bec6", rough=0.60, metal=0.08),
        "inno_slate_band": ir.mat(f"{prefix}InnoSlateBand", "#545b63", kind="metal", rough=0.50, metal=0.18),
        "dark_band": ir.mat(f"{prefix}AluDarkBand", "#323840", kind="metal", rough=0.42, metal=0.40),
        "green_mesh": ir.mat(f"{prefix}GreenWireMesh", "#2b4d3b", kind="metal", rough=0.48, metal=0.35),
        "green_post": ir.mat(f"{prefix}GreenFencePost", "#234031", kind="metal", rough=0.44, metal=0.42),
        "plinth_stone": ir.mat(f"{prefix}FencePlinth", "#c4bfb5", rough=0.70),
        "teal_roof": ir.mat(f"{prefix}AnnexTealRoof", "#4e7573", kind="metal", rough=0.48, metal=0.28),
        "campus_grey": ir.mat(f"{prefix}CampusGrey", "#94979b", rough=0.70),
        "campus_beige": ir.mat(f"{prefix}CampusBeige", "#b4aa9a", rough=0.70),
        "campus_terra": ir.mat(f"{prefix}CampusTerra", "#a66452", rough=0.72),
        "gate_granite": ir.mat(f"{prefix}GateBlackGranite", "#1d2024", rough=0.38),
        "booth_dark": ir.mat(f"{prefix}BoothDark", "#25282c", kind="metal", rough=0.44, metal=0.35),
        "booth_soffit": ir.mat(f"{prefix}BoothSoffit", "#323539", rough=0.62),
        "booth_cabin": ir.mat(f"{prefix}BoothCabinGrey", "#5f6368", kind="metal", rough=0.48, metal=0.26),
        "booth_plaque": ir.mat(f"{prefix}BoothBronzePlaque", "#6e5d46", kind="metal", rough=0.38, metal=0.58),
        "haohai_stone": ir.mat(f"{prefix}HaohaiLightStone", "#b0ada6", rough=0.66),
        "haohai_stone_alt": ir.mat(f"{prefix}HaohaiMidStone", "#9e9b94", rough=0.68),
        "haohai_frame_glass": ir.mat(f"{prefix}HaohaiFrameGlass", "#222e36", kind="facade_glass", rough=0.07, metal=0.20),
        "haohai_base": ir.mat(f"{prefix}HaohaiDarkGranite", "#35383d", rough=0.52),
        "booth_roof": ir.mat(f"{prefix}BoothRoof", "#82807a", rough=0.68),
        "inox": ir.mat(f"{prefix}InoxGate", "#b6bcc2", kind="metal", rough=0.28, metal=0.78),
        "inox_dark": ir.mat(f"{prefix}InoxGateDark", "#888e94", kind="metal", rough=0.32, metal=0.76),
        "paver_perm": ir.mat(f"{prefix}PermeableBrick", "#999791", rough=0.82),
        "paver_perm_alt": ir.mat(f"{prefix}PermeableBrickAlt", "#908e88", rough=0.84),
        "paver_joint": ir.mat(f"{prefix}PermeableJoint", "#7c7b76", rough=0.86),
        "driveway_asph": ir.mat(f"{prefix}DrivewayAsphalt", "#686b6f", rough=0.84),
        "manhole_iron": ir.mat(f"{prefix}ManholeCastIron", "#43464a", kind="metal", rough=0.56, metal=0.46),
        "iron_fence": ir.mat(f"{prefix}IronFence", "#23262a", kind="metal", rough=0.42, metal=0.52),
        "boom_red": ir.mat(f"{prefix}BoomRed", "#c4302a", kind="paint", rough=0.45),
        "cardboard": ir.mat(f"{prefix}ParcelBox", "#a98860", rough=0.82),
        "cone_black": ir.mat(f"{prefix}ConeBlack", "#292b2e", rough=0.76),
        "interior_wall": ir.mat(f"{prefix}InteriorWall", "#3b3935", rough=0.80),
        "interior_light": ir.mat(f"{prefix}InteriorLight", "#eedcb9", rough=0.40, emit=0.50),
        "shelf": ir.mat(f"{prefix}Shelf", "#c8bea8", rough=0.66),
        "tone0": ir.mat(f"{prefix}Tone0", "#26589c", kind="paint", rough=0.45),
        "tone1": ir.mat(f"{prefix}Tone1", "#c24135", kind="paint", rough=0.45),
        "tone2": ir.mat(f"{prefix}Tone2", "#d6a62e", kind="paint", rough=0.45),
        "tone3": ir.mat(f"{prefix}Tone3", "#dfd9cc", rough=0.62),
    }


def _orient_ccw(geom):
    if geom.is_empty:
        return geom
    if isinstance(geom, Polygon):
        return orient(geom, sign=1.0)
    if isinstance(geom, MultiPolygon):
        return MultiPolygon([orient(g, sign=1.0) for g in geom.geoms if not g.is_empty])
    return geom


def _emit_poly(root, poly, z0: float, z1: float, wall_m: int, top_m: int | None = None, clip_box=CORE_CLIP) -> None:
    ox, oy, _ = ORIGIN
    c = _orient_ccw(poly.intersection(clip_box))
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)


def _road_sidewalk_keepout():
    sd5_west = LineString([(-13467.0, 14191.65), (-13333.81, 14252.79), (-13196.17, 14314.82), P5_0]).buffer(8.80, cap_style=2)
    sd5_mid = Polygon([pt5(-6.0, -9.35), pt5(149.0, -9.35), pt5(149.0, 8.95), pt5(-6.0, 8.95)])
    sd6 = LineString([(-13590.8, 14462.1), (-13456.6, 14524.7), (-13315.7, 14585.9), (-13301.5, 14592.7), (-13165.24, 14654.61), (-13024.6, 14714.1)]).buffer(8.80, cap_style=2)
    sd7 = LineString([(-13704.0, 14723.1), (-13435.3, 14843.5), (-13425.5, 14859.5), (-13282.57, 14908.31), (-13152.4, 14947.9)]).buffer(10.80, cap_style=2)
    kaituo = LineString([(-13220.92, 13995.33), (-13333.81, 14252.79), (-13456.6, 14524.7), (-13577.5, 14783.6)]).buffer(8.60, cap_style=2)
    throats = unary_union([
        LineString([(-13122.0, 14195.0), (-13098.0, 14205.5)]).buffer(4.70, cap_style=2),
        LineString([(-13248.0, 14474.0), (-13222.0, 14485.0)]).buffer(4.70, cap_style=2),
        LineString([(-13352.0, 14696.0), (-13325.0, 14708.0)]).buffer(4.70, cap_style=2),
        LineString([(-13168.0, 14232.0), (-13194.0, 14221.0)]).buffer(4.50, cap_style=2),
        LineString([(-13256.0, 14418.0), (-13284.0, 14406.0)]).buffer(4.70, cap_style=2),
        LineString([(-13022.5, 14333.0), (-12994.0, 14345.5)]).buffer(4.50, cap_style=2),
        LineString([(-13098.0, 14500.0), (-13072.0, 14512.0)]).buffer(4.70, cap_style=2),
    ])
    return unary_union([
        LineString(INFO_WEST_PTS).buffer(13.35, cap_style=2),
        LineString(INFO_EAST_PTS).buffer(13.35, cap_style=2),
        SD4_EXT_LINE.buffer(9.20, cap_style=2, join_style=2),
        CHUANGYE_EXT_LINE.buffer(9.50, cap_style=2, join_style=2),
        SD5_EAST_EXT_LINE.buffer(9.20, cap_style=2, join_style=2),
        sd5_west,
        sd5_mid,
        sd6,
        sd7,
        kaituo,
        throats,
    ])


def _secondary_gate_station(root, p: dict, wx: float, wy: float, yaw_deg: float, title: str, throat_half: float = 4.65) -> None:
    ox, oy, _ = ORIGIN
    if not (-13992.0 <= wx <= -13009.0 and 14008.0 <= wy <= 14992.0):
        return
    sc = root.child((wx - ox, wy - oy, 0.14), math.radians(yaw_deg))
    x_booth = -(throat_half + 1.15)
    x_wall = -(throat_half + 3.85)
    x_post = throat_half + 0.45
    sc.box((x_booth, 0.0, 1.15), (1.8, 2.2, 2.30), p["booth_dark"])
    sc.box((x_booth, 0.0, 2.38), (2.3, 2.6, 0.16), p["booth_roof"])
    sc.quad((x_booth - 0.65, -1.12, 0.95), (x_booth + 0.65, -1.12, 0.95),
            (x_booth + 0.65, -1.12, 2.05), (x_booth - 0.65, -1.12, 2.05), p["shop_glass"])
    sc.box((x_wall, -0.35, 0.88), (3.2, 0.46, 1.76), p["gate_granite"])
    sc.box((x_wall, -0.35, 1.80), (3.36, 0.56, 0.08), p["booth_roof"])
    sc.text_3d(title, (x_wall, -0.62, 0.98), 0.28, p["inox"], local_yaw=0.0, max_width=2.9, bold=True, depth=0.02)
    sc.box((x_post, 0.0, 0.62), (0.28, 0.28, 1.24), p["booth_dark"])
    sc.box((x_post, -0.55, 0.88), (0.18, 0.18, 1.65), p["booth_dark"])
    span = (x_post - 0.25) - (x_booth + 1.05)
    n_seg = 6
    seg_w = span / n_seg
    for ks in range(n_seg):
        xc = (x_booth + 1.05) + (ks + 0.5) * seg_w
        sc.box((xc, 0.10, 1.04), (seg_w, 0.06, 0.08), p["boom_red"] if ks % 2 == 0 else p["win_frame_w"])


def _lobby_entrance_canopy(root, p: dict, wx: float, wy: float, yaw_deg: float, width: float = 6.4) -> None:
    ox, oy, _ = ORIGIN
    if not (-13994.0 <= wx <= -13004.5 and 14006.0 <= wy <= 14994.0):
        return
    sc = root.child((wx - ox, wy - oy, 0.14), math.radians(yaw_deg))
    sc.box((0.0, -0.85, 0.05), (width + 1.2, 2.1, 0.10), p["cream_trim"])
    sc.box((0.0, -0.32, 1.72), (width, 0.72, 3.32), p["booth_dark"])
    sc.box((0.0, -0.95, 3.36), (width + 1.1, 2.05, 0.18), p["booth_dark"])
    sc.box((0.0, -0.95, 3.47), (width + 0.9, 1.85, 0.05), p["inox"])
    for dx_p in (-0.5 * width + 0.22, 0.5 * width - 0.22):
        sc.box((dx_p, -1.72, 1.66), (0.18, 0.18, 3.32), p["booth_dark"])
    for dx_g in (-0.26 * width, 0.0, 0.26 * width):
        sc.quad((dx_g - 0.11 * width, -0.70, 0.14), (dx_g + 0.11 * width, -0.70, 0.14),
                (dx_g + 0.11 * width, -0.70, 3.05), (dx_g - 0.11 * width, -0.70, 3.05), p["shop_glass"])
    sc.box((0.0, -0.71, 2.25), (width - 0.5, 0.05, 0.07), p["inox"])
    sc.box((0.0, -0.25, 3.02), (width - 0.8, 0.45, 0.08), p["interior_light"])


def _green_mesh_low_wall_world(root, p: dict, pts: list[tuple[float, float]]) -> None:
    ox, oy, _ = ORIGIN
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        seg = math.hypot(x1 - x0, y1 - y0)
        if seg < 0.8:
            continue
        yaw = math.atan2(y1 - y0, x1 - x0)
        nb = max(1, int(round(seg / 2.80)))
        bl = seg / nb
        for bi in range(nb + 1):
            t = bi / nb
            px, py = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            if not (-13998.0 <= px <= -13000.25 and 14002.0 <= py <= 14998.0):
                continue
            sc = root.child((px - ox, py - oy, 0.14), yaw)
            sc.box((0.0, 0.0, 0.86), (0.06, 0.06, 1.72), p["green_post"])
            if bi < nb and (x0 + (bi + 1) / nb * (x1 - x0)) <= -13000.25:
                sc.box((0.5 * bl, 0.0, 0.24), (bl, 0.26, 0.48), p["plinth_stone"])
                sc.box((0.5 * bl, 0.0, 0.50), (bl + 0.02, 0.30, 0.04), p["rustic_granite"])
                sc.box((0.5 * bl, 0.0, 1.68), (bl, 0.04, 0.04), p["green_post"])
                sc.box((0.5 * bl, 0.0, 1.08), (bl, 0.03, 0.03), p["green_post"])
                sc.box((0.5 * bl, 0.0, 0.56), (bl, 0.04, 0.04), p["green_post"])
                n_w = max(6, int(round(bl / 0.20)))
                for kw in range(1, n_w):
                    xw = kw * (bl / n_w)
                    sc.cylinder((xw, 0.0, 0.54), (xw, 0.0, 1.68), 0.011, p["green_mesh"], 5)


def _fence_run_world(root, p: dict, x0: float, y0: float, x1: float, y1: float, gate_t: tuple[float, float] | None = None, gate_title: str | None = None) -> None:
    ox, oy, _ = ORIGIN
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    if ln < 2.5:
        return
    yaw = math.atan2(dy, dx)
    sc = root.child((x0 - ox, y0 - oy, 0.14), yaw)
    n_bays = max(1, int(round(ln / 4.8)))
    step = ln / n_bays
    for kb in range(n_bays + 1):
        s_here = kb * step
        wx_h = x0 + (s_here / ln) * dx
        if wx_h > -13000.35:
            continue
        in_gate = gate_t is not None and (gate_t[0] + 0.15 < s_here < gate_t[1] - 0.15)
        if not in_gate:
            sc.box((s_here, 0.0, 0.88), (0.44, 0.44, 1.76), p["cream_trim"])
            sc.box((s_here, 0.0, 1.79), (0.52, 0.52, 0.07), p["booth_roof"])
        if kb < n_bays:
            s_mid = s_here + 0.5 * step
            wx_m = x0 + (s_mid / ln) * dx
            if wx_m > -13000.55:
                continue
            if gate_t is not None and not (s_here + step <= gate_t[0] + 0.05 or s_here >= gate_t[1] - 0.05):
                continue
            sc.box((s_mid, 0.0, 0.18), (step - 0.40, 0.24, 0.36), p["cream_trim"])
            sc.box((s_mid, 0.0, 1.50), (step - 0.40, 0.05, 0.05), p["iron_fence"])
            sc.box((s_mid, 0.0, 0.42), (step - 0.40, 0.05, 0.05), p["iron_fence"])
            n_pick = max(4, int(round((step - 0.5) / 0.52)))
            for kp in range(n_pick):
                sp = s_here + 0.32 + kp * ((step - 0.64) / max(1, n_pick - 1))
                sc.box((sp, 0.0, 0.96), (0.035, 0.035, 1.12), p["iron_fence"])
    if gate_t is not None:
        g0, g1 = gate_t
        for gs in (g0, g1):
            if x0 + (gs / ln) * dx <= -13000.45:
                sc.box((gs, 0.0, 1.04), (0.62, 0.62, 2.08), p["gate_granite"])
                sc.box((gs, 0.0, 2.12), (0.74, 0.74, 0.09), p["booth_roof"])
        if gate_title and x0 + ((g0 - 1.8) / ln) * dx <= -13001.5:
            sc.box((g0 - 1.65, -0.05, 0.92), (2.75, 0.44, 1.84), p["gate_granite"])
            sc.box((g0 - 1.65, -0.05, 1.88), (2.90, 0.54, 0.08), p["booth_roof"])
            sc.text_3d(gate_title, (g0 - 1.65, -0.30, 1.04), 0.25, p["inox"], local_yaw=0.0, max_width=2.45, bold=True, depth=0.02)
        sc.box((0.5 * (g0 + g1), 1.85, 0.01), (g1 - g0 - 0.5, 4.2, 0.02), p["campus_grey"])


def _build_gaoli_2000_building(root, p: dict) -> None:
    """Triangulated 5-story Gaoli 2000 R&D Building (`SD_03_*`, `BD_003 N02-GL-F/R` & `01-agent6 Q06-GL-F/R`).

    Verified 3D hierarchy (`shape01` -> `detail02` upgraded with `Q06-GL-F/R`):
      - 1F (`z = 0..4.25 m`): Open yellow-brick square-pier colonnade (`1.92 m` recessed under-eave walkway, soffit beams,
        zero retail shops!) + tall 3-facet dark-glass SW corner opening (`0.56 m` plinth, no white guardrail at 1F) +
        recessed Main Entrance Vestibule (`y = 3.05 m`, framed double glass doors, pull handles, side transoms & warm lobby).
      - 2F-4F (`3` yellow-brick upper stories, `fh = 4.10 m`, `z = 4.25..16.55 m` + `0.45 m` 4F parapet = `17.00 m`):
        * True unobstructed 3-facet SW corner curtain-wall opening (`West return + 45-deg chamfer + South return`)
          with dark-green reflective glass, interior concrete floor slabs/dark room cavity, charcoal mullions, and 3-bar
          white tubular guardrails on 2F, 3F, 4F.
        * South facade (`len_x = 39.40 m`, verified on `Q06-GL-R`): 1 transition single-window bay (`x = 3.55..7.75 m`)
          adjacent to SW corner + 4 wide structural colonnade bays (`x = 7.75..38.95 m`, `pitch = 7.80 m`) where each
          wide bay carries TWO recessed 3-pane white-framed windows on 2F-4F (with flat flush yellow brick between them)
          and ONE continuous wide 6-pane tall white-framed window / vestibule across the 1F colonnade span!
        * West gable wall: flush flat yellow-brick wall (`z = 0..19.36 m`, solid 1F base, ZERO protruding vertical fins!) with
          3 rows x 2 columns of true 3D recessed white-framed windows and a pale cream stone parapet coping.
      - 5F (`z = 17.00..19.75 m`): Recessed south clerestory glass penthouse + SW corner terrace 3-bar white guardrail.
      - Roof (`z = 20.06 m`): Cantilevered white lattice pergola supported by white columns on 4F south piers and west brackets.
    """
    ox, oy, _ = ORIGIN
    sw_wx, sw_wy = pt5(65.20, 23.40)
    b_yaw = YAW5 + math.radians(0.35)
    b = root.child((sw_wx - ox, sw_wy - oy, 0.14), b_yaw)

    stone_warm = p["haohai_stone"]
    dark_cavity = p["interior_wall"]
    brick_tones = (p["yellow_brick"], p["yellow_brick_warm"], p["yellow_brick_shade"])

    len_x = 39.40
    dep_y = 27.50
    z_1f = 4.25
    fh = 4.10
    n_brick_upper = 3  # 2F, 3F, 4F
    z_4f_top = z_1f + n_brick_upper * fh  # 16.55
    z_parapet = 17.00
    z_5f_top = 19.68
    z_west_parapet = 19.32

    # 1. Ground Floor (1F) & Grounded Perimeter Apron Plinth (`墙脚散水与勒脚`, embedded `-0.02 m` into `z = 0.140` courtyard asphalt)
    b.box((-0.19, 0.5 * dep_y, 0.002), (0.50, dep_y + 0.72, 0.044), p["rustic_granite"])
    b.box((0.5 * len_x, -0.20, 0.002), (len_x + 0.72, 0.40, 0.044), p["rustic_granite"])
    b.box((len_x + 0.14, 0.5 * dep_y, 0.002), (0.44, dep_y + 0.72, 0.044), p["rustic_granite"])
    for ky_dr in range(5):
        b.box((-0.34, 4.5 + ky_dr * 5.2, 0.027), (0.16, 0.68, 0.006), p["manhole_iron"])
    b.box((0.5 * (3.65 + len_x), 0.5 * (3.36 + dep_y), 0.5 * z_1f), (len_x - 3.65, dep_y - 3.36, z_1f), dark_cavity)
    # Solid 1F West Gable Wall (`y = 3.42 .. dep_y`, grounded grey granite base plinth + subtle brick course variation), East & North Walls
    b.box((0.32, 0.5 * (3.42 + dep_y), 0.205), (0.54, dep_y - 3.42, 0.47), p["rustic_granite"])
    b.box((0.34, 0.5 * (3.42 + dep_y), 0.5 * (0.44 + 2.25)), (0.56, dep_y - 3.42, 2.25 - 0.44), p["yellow_brick_shade"])
    b.box((0.34, 0.5 * (3.42 + dep_y), 0.5 * (2.25 + z_1f)), (0.56, dep_y - 3.42, z_1f - 2.25), p["yellow_brick"])
    b.box((len_x - 0.36, 0.5 * dep_y, 0.205), (0.80, dep_y, 0.47), p["rustic_granite"])
    b.box((len_x - 0.38, 0.5 * dep_y, 0.5 * (0.44 + z_1f)), (0.76, dep_y, z_1f - 0.44), p["yellow_brick"])
    b.box((len_x - 0.20, 1.06, z_1f - 0.16), (0.44, 2.12, 0.32), p["tan_band"])
    b.box((0.5 * len_x, dep_y - 0.36, 0.5 * z_1f), (len_x, 0.72, z_1f), p["yellow_brick"])
    # Flush-Seated Granite Colonnade Walkway Threshold (`基座尺度校准`: `y = 0.02..2.14 m`, `z = -0.02..0.125 m`, tucked cleanly
    # behind the `y = -0.03 m` front face of the brick colonnade piers per `SD_detail_02` & `Q06-GL-R`, eliminating extra front ledge!)
    b.box((0.5 * (3.46 + len_x), 1.08, 0.040), (len_x - 3.46, 2.12, 0.120), p["rustic_granite"])
    b.box((0.5 * (3.48 + len_x), 1.11, 0.110), (len_x - 3.48, 2.06, 0.030), p["haohai_stone"])
    b.box((0.5 * (3.45 + len_x), 1.04, z_1f - 0.14), (len_x - 3.45, 2.08, 0.28), p["tan_band"])
    b.box((0.5 * (3.55 + len_x - 0.4), 1.18, z_1f - 0.29), (len_x - 4.15, 1.56, 0.04), dark_cavity)

    # 2. Dark interior core behind 2F-4F punched windows (`strictly convex`, tucked cleanly behind west & south reveals)
    core_2_4 = Polygon([
        (2.35, 0.62), (len_x - 0.55, 0.62), (len_x - 0.55, dep_y - 0.55),
        (0.68, dep_y - 0.55), (0.68, 2.35),
    ])
    b.extrude_shapely(orient(core_2_4, sign=1.0), z_1f, z_4f_top, wall_mat=dark_cavity, top_mat=p["booth_roof"])
    b.box((0.5 * len_x, dep_y - 0.28, 0.5 * (z_1f + z_5f_top)), (len_x, 0.56, z_5f_top - z_1f), p["yellow_brick"])
    b.box((len_x - 0.32, 0.5 * (1.45 + dep_y), 0.5 * (z_1f + z_5f_top)), (0.64, dep_y - 1.45, z_5f_top - z_1f), p["yellow_brick"])
    b.box((len_x - 0.32, 0.73, 0.5 * (z_1f + z_parapet)), (0.64, 1.46, z_parapet - z_1f), p["yellow_brick"])

    # 3. SW 3-Facet Corner Glass Curtain Wall (`转角窗`: `1 + 2 + 1 = 4` wide panes per floor on `West + 45-deg Chamfer + South`,
    #    plus flush-inset 3-bar white tubular guardrails on `2F, 3F, 4F`, verified on `SD_detail_02` & `N02-GL-R`!)
    c_pts = [(0.10, 3.36), (0.10, 1.50), (1.50, 0.10), (3.36, 0.10)]
    rail_pts = [(0.055, 3.34), (0.055, 1.49), (1.49, 0.055), (3.34, 0.055)]
    b.box((3.95, 2.25, 0.5 * z_parapet), (0.24, 3.50, z_parapet), dark_cavity)
    b.box((2.25, 3.95, 0.5 * z_parapet), (3.50, 0.24, z_parapet), dark_cavity)

    sp_quads = [
        orient(Polygon([(0.06, 3.42), (0.06, 1.48), (0.42, 1.66), (0.42, 3.42)]), sign=1.0),
        orient(Polygon([(0.06, 1.48), (1.48, 0.00), (1.66, 0.42), (0.42, 1.66)]), sign=1.0),
        orient(Polygon([(1.48, 0.00), (3.42, 0.00), (3.42, 0.42), (1.66, 0.42)]), sign=1.0),
    ]
    sp_outer_quads = [
        orient(Polygon([(0.042, 3.43), (0.042, 1.47), (0.38, 1.65), (0.38, 3.43)]), sign=1.0),
        orient(Polygon([(0.042, 1.47), (1.47, -0.018), (1.65, 0.38), (0.38, 1.65)]), sign=1.0),
        orient(Polygon([(1.47, -0.018), (3.43, -0.018), (3.43, 0.38), (1.65, 0.38)]), sign=1.0),
    ]
    # Real interior concrete floor slabs visible behind corner glass (`1F` ceiling, `2F`, `3F`, `4F`)
    # Group 5 (`SD_detail_02` & `SD_03_facade` verified):
    #   - 1F chamfered corner plinth (`z = -0.03..0.48 m`) is dark charcoal granite (`haohai_base` + `rustic_granite` cap) with a lower transom at `z = 1.42 m`,
    #   - 2F-4F chamfered corner glass & 3-bar white tubular guardrails sit DIRECTLY on the `tan_band` belt coping (`z_g0 = zb_s + 0.28 m`, removing the extra `0.26 m` yellow-brick sill band)!
    corner_slab = orient(Polygon([(0.16, 3.40), (0.16, 1.54), (1.54, 0.16), (3.85, 0.16), (3.85, 3.85), (0.16, 3.85)]), sign=1.0)
    for sq in sp_outer_quads:
        b.extrude_shapely(sq, -0.03, 0.44, wall_mat=p["haohai_base"], top_mat=p["haohai_base"])
    for sq in sp_quads:
        b.extrude_shapely(sq, 0.44, 0.48, wall_mat=p["rustic_granite"], top_mat=p["booth_dark"])
    for fi_c in range(n_brick_upper + 1):
        zb_s = z_1f + fi_c * fh
        b.extrude_shapely(corner_slab, zb_s - 0.12, zb_s + 0.14, wall_mat=p["booth_roof"], top_mat=p["booth_roof"])
        if fi_c < n_brick_upper:
            for sq in sp_outer_quads:
                b.extrude_shapely(sq, zb_s - 0.14, zb_s + 0.24, wall_mat=p["tan_band"], top_mat=p["tan_band"])
            for sq in sp_quads:
                b.extrude_shapely(sq, zb_s + 0.24, zb_s + 0.28, wall_mat=p["cream_trim"], top_mat=p["booth_dark"])
        else:
            for sq in sp_outer_quads:
                b.extrude_shapely(sq, zb_s - 0.14, zb_s + 0.20, wall_mat=p["tan_band"], top_mat=p["tan_band"])
            for sq in sp_quads:
                b.extrude_shapely(sq, zb_s + 0.20, z_parapet - 0.22, wall_mat=p["yellow_brick"], top_mat=p["cream_trim"])
            # Articulated pale cream parapet band & drip coping (`浅色女儿墙`) around SW 4F terrace edge
            for sq in sp_quads:
                b.extrude_shapely(sq, z_parapet - 0.22, z_parapet - 0.08, wall_mat=p["portal_white"], top_mat=p["cream_trim"])
            for sq in sp_outer_quads:
                b.extrude_shapely(sq, z_parapet - 0.08, z_parapet + 0.04, wall_mat=p["cream_trim"], top_mat=p["portal_white"])

    tier_specs = [(0.48, z_1f - 0.14, False, p["corner_glass"])] + [
        (z_1f + fi * fh + 0.28, z_1f + (fi + 1) * fh - 0.14, True, p["corner_glass"])
        for fi in range(n_brick_upper)
    ]
    for z_g0, z_g1, has_rail, g_mat in tier_specs:
        z_gm = 0.5 * (z_g0 + z_g1)
        gh = z_g1 - z_g0
        z_transom = z_g1 - 0.72
        for idx_fc, ((ax, ay), (bx, by)) in enumerate(zip(c_pts, c_pts[1:])):
            f_yaw = math.atan2(by - ay, bx - ax)
            f_len = math.hypot(bx - ax, by - ay)
            fc = b.child((ax, ay, 0.0), f_yaw)
            fc.quad((0.02, 0.0, z_g0), (f_len - 0.02, 0.0, z_g0), (f_len - 0.02, 0.0, z_g1), (0.02, 0.0, z_g1), g_mat)
            # `1 + 2 + 1 = 4` panes: single wide pane on West (`idx_fc=0`) & South (`idx_fc=2`) returns; 2 panes on 45-deg chamfer (`idx_fc=1`)!
            mull_xs = (0.025, 0.5 * f_len, f_len - 0.025) if idx_fc == 1 else (0.025, f_len - 0.025)
            for xm_f in mull_xs:
                fc.box((xm_f, -0.018, z_gm), (0.060, 0.082, gh), p["booth_dark"])
            fc.box((0.5 * f_len, -0.020, z_transom), (f_len, 0.074, 0.052), p["booth_dark"])
            if not has_rail:
                # 1F lower horizontal transom bar (`z = 1.42 m`, `SD_detail_02` & `Q06-GL-R`)
                fc.box((0.5 * f_len, -0.020, 1.42), (f_len, 0.074, 0.048), p["booth_dark"])
            fc.box((0.5 * f_len, -0.018, z_g0 + 0.025), (f_len, 0.084, 0.054), p["booth_dark"])
            fc.box((0.5 * f_len, -0.018, z_g1 - 0.022), (f_len, 0.076, 0.046), p["booth_dark"])
            if has_rail and z_g0 > 8.0:
                fc.box((0.5 * f_len, 0.12, z_g1 - 0.28), (f_len - 0.18, 0.03, 0.48), p["blind_slat"])
        if has_rail:
            for idx_rl, ((rx0, ry0), (rx1, ry1)) in enumerate(zip(rail_pts, rail_pts[1:])):
                for dz_r in (0.16, 0.39, 0.62):
                    b.cylinder((rx0, ry0, z_g0 + dz_r), (rx1, ry1, z_g0 + dz_r), 0.019, p["trellis_white"], 6)
                b.cylinder((rx0, ry0, z_g0 + 0.01), (rx0, ry0, z_g0 + 0.66), 0.018, p["trellis_white"], 6)
                # Horizontal wall-anchor tie bracket connecting guardrail corner stanchions back to mullion (`SD_detail_02`)
                b.beam((rx0, ry0, z_g0 + 0.60), (c_pts[idx_rl][0], c_pts[idx_rl][1], z_g0 + 0.60), 0.022, 0.022, p["trellis_white"])
                if idx_rl == 1:
                    b.cylinder((0.5 * (rx0 + rx1), 0.5 * (ry0 + ry1), z_g0 + 0.01), (0.5 * (rx0 + rx1), 0.5 * (ry0 + ry1), z_g0 + 0.66), 0.015, p["trellis_white"], 6)
            b.cylinder((rail_pts[-1][0], rail_pts[-1][1], z_g0 + 0.01), (rail_pts[-1][0], rail_pts[-1][1], z_g0 + 0.66), 0.018, p["trellis_white"], 6)
            b.beam((rail_pts[-1][0], rail_pts[-1][1], z_g0 + 0.60), (c_pts[-1][0], c_pts[-1][1], z_g0 + 0.60), 0.022, 0.022, p["trellis_white"])

    terrace_rail_pts = [(0.02, 3.55), (0.02, 1.47), (1.47, 0.01), (4.40, 0.01)]
    for (rx0, ry0), (rx1, ry1) in zip(terrace_rail_pts, terrace_rail_pts[1:]):
        for dz_tr in (0.24, 0.50, 0.76):
            b.cylinder((rx0, ry0, z_parapet + dz_tr), (rx1, ry1, z_parapet + dz_tr), 0.018, p["trellis_white"], 6)
        b.cylinder((rx0, ry0, z_parapet), (rx0, ry0, z_parapet + 0.80), 0.018, p["trellis_white"], 6)
    b.cylinder((4.40, 0.01, z_parapet), (4.40, 0.01, z_parapet + 0.80), 0.018, p["trellis_white"], 6)

    # 4. South Facade (`1` transition bay `x = 3.55..7.75` + `4` wide colonnade spans `x = 7.75..38.95, pitch = 7.80 m`)!
    blind_drops = (0.0, 0.42, 0.0, 0.64, 0.0, 0.34, 0.75, 0.0, 0.50, 0.0, 0.38)

    def _emit_punched_south_span(x_left: float, x_right: float, windows: list[tuple[float, float, int]], span_seed: int = 0) -> None:
        """Emit upper 2F-4F brick spandrels with subtle course tones & punched windows with casement sash + blind variation."""
        span_w = x_right - x_left
        span_cx = 0.5 * (x_left + x_right)
        b.box((span_cx, 0.171, z_4f_top + 0.08), (span_w, 0.378, 0.22), p["tan_band"])
        b.box((span_cx, 0.18, z_4f_top + 0.23), (span_w, 0.36, 0.10), p["yellow_brick_warm"])
        # Pale cream parapet frieze + projecting stone coping (`浅色女儿墙`, `z = 16.83..17.06 m`)
        b.box((span_cx, 0.172, z_parapet - 0.12), (span_w, 0.376, 0.18), p["portal_white"])
        b.box((span_cx, 0.152, z_parapet + 0.005), (span_w, 0.425, 0.085), p["cream_trim"])
        for fi in range(n_brick_upper):
            zf0 = z_1f + fi * fh
            wz0 = zf0 + 0.96
            wz1 = zf0 + fh - 0.86
            wh = wz1 - wz0
            wzm = 0.5 * (wz0 + wz1)
            z_tr_bar = wz1 - 0.58
            b_low = brick_tones[(fi + span_seed) % 3]
            b_mid = brick_tones[(fi + span_seed + 1) % 3]
            b_top = brick_tones[(fi + span_seed + 2) % 3]
            b.box((span_cx, 0.171, zf0 + 0.05), (span_w, 0.378, 0.38), p["tan_band"])
            b.box((span_cx, 0.18, 0.5 * (zf0 + 0.24 + wz0)), (span_w, 0.36, wz0 - (zf0 + 0.24)), b_low)
            b.box((span_cx, 0.18, 0.5 * (wz1 + zf0 + fh - 0.14)), (span_w, 0.36, (zf0 + fh - 0.14) - wz1), b_top)
            cur_x = x_left
            for wi, (w_cx, w_w, n_p) in enumerate(windows):
                w_l, w_r = w_cx - 0.5 * w_w, w_cx + 0.5 * w_w
                if w_l - cur_x > 0.03:
                    b.box((0.5 * (cur_x + w_l), 0.18, wzm), (w_l - cur_x, 0.36, wh), b_mid if wi % 2 == 0 else p["yellow_brick"])
                cur_x = w_r
                b.box((w_cx, 0.105, wz0 - 0.035), (w_w + 0.10, 0.25, 0.07), p["cream_trim"])
                b.box((w_cx, 0.09, wz0 - 0.08), (w_w + 0.06, 0.20, 0.02), p["tan_band"])
                pw = w_w / n_p
                for kp in range(n_p):
                    px0 = w_l + kp * pw
                    px1 = px0 + pw
                    pcx = 0.5 * (px0 + px1)
                    drop = blind_drops[(fi * 7 + span_seed * 5 + wi * 3 + kp * 2) % len(blind_drops)]
                    # Upper transom glass pane (`z_tr_bar .. wz1`)
                    g_upper = p["office_glass_blind"] if drop > 0.0 else p["office_glass"]
                    b.quad((px0, 0.22, z_tr_bar), (px1, 0.22, z_tr_bar), (px1, 0.22, wz1), (px0, 0.22, wz1), g_upper)
                    if drop > 0.0:
                        zb_split = max(wz0 + 0.22, z_tr_bar - drop * (z_tr_bar - wz0))
                        b.quad((px0, 0.22, zb_split), (px1, 0.22, zb_split), (px1, 0.22, z_tr_bar), (px0, 0.22, z_tr_bar), p["office_glass_blind"])
                        b.quad((px0, 0.22, wz0), (px1, 0.22, wz0), (px1, 0.22, zb_split), (px0, 0.22, zb_split), p["office_glass"])
                        b.box((pcx, 0.212, zb_split), (pw - 0.05, 0.02, 0.028), p["win_frame_w"])
                        b.box((pcx, 0.27, 0.5 * (zb_split + wz1)), (pw - 0.06, 0.02, wz1 - zb_split - 0.04), p["blind_slat"])
                    else:
                        b.quad((px0, 0.22, wz0), (px1, 0.22, wz0), (px1, 0.22, z_tr_bar), (px0, 0.22, z_tr_bar), p["office_glass"])
                    # Inner operable casement sash sub-frame on center pane (`kp == 1`)
                    if kp == 1 or n_p == 1:
                        cs_h = z_tr_bar - wz0 - 0.06
                        cs_zm = 0.5 * (wz0 + z_tr_bar)
                        for sx_in in (px0 + 0.045, px1 - 0.045):
                            b.box((sx_in, 0.19, cs_zm), (0.036, 0.06, cs_h), p["win_frame_w"])
                        for sz_in in (wz0 + 0.055, z_tr_bar - 0.045):
                            b.box((pcx, 0.19, sz_in), (pw - 0.06, 0.06, 0.036), p["win_frame_w"])
                for sx_f in (-0.5 * w_w + 0.03, 0.5 * w_w - 0.03):
                    b.box((w_cx + sx_f, 0.16, wzm), (0.060, 0.12, wh), p["win_frame_w"])
                for sz_f in (wz0 + 0.03, wz1 - 0.03, z_tr_bar):
                    b.box((w_cx, 0.16, sz_f), (w_w, 0.12, 0.056), p["win_frame_w"])
                for kp in range(1, n_p):
                    xm_p = w_l + kp * pw
                    b.box((xm_p, 0.17, wzm), (0.052, 0.095, wh), p["win_frame_w"])
            if x_right - cur_x > 0.03:
                b.box((0.5 * (cur_x + x_right), 0.18, wzm), (x_right - cur_x, 0.36, wh), b_mid)

    def _emit_1f_office_window_wall(x0_w: float, x1_w: float, n_panes: int, y_wall: float = 2.02, seed_1f: int = 0) -> None:
        w_span = x1_w - x0_w
        cx_w = 0.5 * (x0_w + x1_w)
        z_sill = 0.52
        z_low_bar = z_sill + 0.62
        z_up_bar = z_1f - 1.06
        z_head = z_1f - 0.30
        wh1 = z_head - z_sill
        zm1 = 0.5 * (z_sill + z_head)
        b.box((cx_w, y_wall + 0.10, 0.5 * z_sill), (w_span + 0.08, 0.34, z_sill), p["rustic_granite"])
        b.box((cx_w, y_wall + 0.02, z_sill + 0.02), (w_span + 0.10, 0.22, 0.05), p["cream_trim"])
        b.box((cx_w, y_wall + 0.36, 0.5 * z_1f), (w_span, 0.12, z_1f), dark_cavity)
        pw1 = w_span / n_panes
        for kp1 in range(n_panes):
            xa1 = x0_w + kp1 * pw1
            xb1 = xa1 + pw1
            # Frosted/spandrel lower kick-pane (`z_sill+0.04 .. z_low_bar`) + varied blind on select tall panes
            b.quad((xa1, y_wall, z_sill + 0.04), (xb1, y_wall, z_sill + 0.04),
                   (xb1, y_wall, z_low_bar), (xa1, y_wall, z_low_bar), p["office_glass_blind"])
            has_b1 = ((kp1 + seed_1f) % 4 == 1)
            if has_b1:
                zb_m1 = z_up_bar - 0.78
                b.quad((xa1, y_wall, zb_m1), (xb1, y_wall, zb_m1), (xb1, y_wall, z_head), (xa1, y_wall, z_head), p["office_glass_blind"])
                b.quad((xa1, y_wall, z_low_bar), (xb1, y_wall, z_low_bar), (xb1, y_wall, zb_m1), (xa1, y_wall, zb_m1), p["shop_glass"])
                b.box((0.5 * (xa1 + xb1), y_wall - 0.01, zb_m1), (pw1 - 0.06, 0.02, 0.028), p["win_frame_w"])
                b.box((0.5 * (xa1 + xb1), y_wall + 0.06, 0.5 * (zb_m1 + z_head)), (pw1 - 0.08, 0.02, z_head - zb_m1 - 0.05), p["blind_slat"])
            else:
                b.quad((xa1, y_wall, z_low_bar), (xb1, y_wall, z_low_bar), (xb1, y_wall, z_head), (xa1, y_wall, z_head), p["shop_glass"])
        for km in range(n_panes + 1):
            xm = x0_w + km * pw1
            mw = 0.078 if (km % 2 == 0) else 0.054
            b.box((xm, y_wall - 0.04, zm1), (mw, 0.11, wh1), p["win_frame_w"])
        for z_bar in (z_sill + 0.06, z_low_bar, z_up_bar, z_head - 0.03):
            b.box((cx_w, y_wall - 0.04, z_bar), (w_span, 0.11, 0.070), p["win_frame_w"])

    def _emit_1f_recessed_vestibule(x0_v: float, x1_v: float) -> None:
        """Deep recessed office main entrance lobby (`入门退台与台阶接地`: `y = -0.46 -> 2.02 -> 3.20 m`, grounded granite fore-stair, white portal & double glass doors)."""
        vw = x1_v - x0_v
        vcx = 0.5 * (x0_v + x1_v)
        z_head = z_1f - 0.30
        z_portal = z_head - 0.76
        z_door = 2.52
        # Grounded 2-riser granite entrance approach stair (`台阶接地`: embedded `z_local = -0.030 m` into courtyard asphalt, `Q06-GL-R` & `SD_03_facade`!)
        b.box((vcx, -0.22, 0.0175), (vw + 0.96, 0.48, 0.095), p["rustic_granite"])
        b.box((vcx, 0.95, 0.0525), (vw + 0.64, 2.18, 0.165), p["rustic_granite"])
        b.box((vcx, 0.98, 0.142), (vw + 0.52, 2.08, 0.016), p["cream_trim"])
        b.box((vcx, 2.61, 0.0825), (vw + 0.28, 1.26, 0.225), p["cream_trim"])
        # Bold outer white/silver architectural portal surround at colonnade window plane (`y = 1.90..2.08`)
        for x_j in (x0_v + 0.10, x1_v - 0.10):
            b.box((x_j, 1.96, 0.5 * (0.20 + z_head)), (0.26, 0.26, z_head - 0.20), p["portal_white"])
            b.box((x_j, 1.86, 0.5 * (0.20 + z_portal)), (0.12, 0.09, z_portal - 0.20), p["inox"])
            # Contrasting dark granite recessed vestibule cheek walls (`y = 2.04..3.20`) so the 1.18 m entrance setback depth reads crisply!
            b.box((x_j + (0.06 if x_j < vcx else -0.06), 2.62, 0.5 * (0.24 + z_portal)), (0.16, 1.18, z_portal - 0.24), p["haohai_base"])
        b.box((vcx, 1.92, z_portal + 0.03), (vw + 0.16, 0.28, 0.18), p["portal_white"])
        # Continuous 3-pane white-framed upper transom glass at `y = 2.02` (`z = z_portal .. z_head`)
        b.quad((x0_v + 0.14, 2.02, z_portal + 0.06), (x1_v - 0.14, 2.02, z_portal + 0.06),
               (x1_v - 0.14, 2.02, z_head), (x0_v + 0.14, 2.02, z_head), p["shop_glass"])
        for ktr in range(4):
            xtr = x0_v + 0.14 + ktr * ((vw - 0.28) / 3.0)
            b.box((xtr, 1.98, 0.5 * (z_portal + z_head)), (0.072, 0.11, z_head - z_portal), p["win_frame_w"])
        b.box((vcx, 1.98, z_head - 0.03), (vw, 0.11, 0.075), p["win_frame_w"])
        # Vestibule recessed ceiling soffit, linear downlight & warm reception backwall
        b.box((vcx, 2.62, z_portal + 0.06), (vw, 1.22, 0.10), p["portal_white"])
        b.box((vcx, 2.62, z_portal + 0.005), (vw - 0.68, 0.44, 0.03), p["interior_light"])
        b.box((vcx, 3.78, 1.66), (vw - 0.20, 0.14, 3.08), p["tan_band"])
        b.box((vcx, 3.68, 2.58), (1.95, 0.06, 0.38), p["interior_light"])
        # Recessed stainless-framed glazed entrance screen & double glass doors (`y = 3.16`)
        door_half = 0.98
        b.quad((x0_v + 0.16, 3.16, 0.26), (x1_v - 0.16, 3.16, 0.26),
               (x1_v - 0.16, 3.16, z_portal), (x0_v + 0.16, 3.16, z_portal), p["shop_glass"])
        b.box((vcx, 3.13, z_door + 0.03), (vw - 0.28, 0.09, 0.075), p["inox"])
        for sgn in (-1.0, 1.0):
            b.box((vcx + sgn * door_half, 3.13, 0.5 * (0.26 + z_portal)), (0.078, 0.09, z_portal - 0.26), p["inox"])
            b.box((vcx + sgn * 0.038, 3.12, 0.5 * (0.26 + z_door)), (0.060, 0.08, z_door - 0.26), p["inox"])
            b.box((vcx + sgn * 0.49, 3.12, 0.34), (door_half - 0.08, 0.07, 0.15), p["alu_silver"])
            b.cylinder((vcx + sgn * 0.16, 3.04, 1.04), (vcx + sgn * 0.16, 3.04, 1.66), 0.020, p["inox"], 8)

    # Pier #0 (`x = 3.55`) & Transition Bay 0 (`x = 3.55 .. 7.75`, 1 upper 3-pane window + 1F 3-pane tall window)
    # Grounded grey granite pier plinth (`z = -0.03..0.44 m` + `0.03 m` cap) sitting flush on courtyard asphalt (`SD_detail_02`!)
    b.box((3.56, 0.36, 0.205), (0.62, 0.80, 0.47), p["rustic_granite"])
    b.box((3.56, 0.36, 0.455), (0.64, 0.82, 0.03), p["cream_trim"])
    b.box((3.56, 0.36, 0.5 * (0.47 + z_1f)), (0.56, 0.74, z_1f - 0.47), p["yellow_brick_warm"])
    b.box((3.56, 0.165, 0.5 * (z_1f + z_parapet)), (0.52, 0.39, z_parapet - z_1f), p["yellow_brick"])
    _emit_punched_south_span(3.82, 7.38, [(5.55, 2.08, 3)], span_seed=0)
    _emit_1f_office_window_wall(3.92, 7.32, n_panes=3, seed_1f=0)

    # 4 Wide Structural Colonnade Spans (`x = 7.75 .. 38.95`, `pitch = 7.80 m`, verified on `Q06-GL-R`!)
    bay_x0 = 7.75
    n_wide_bays = 4
    pitch = 7.80
    for bi in range(n_wide_bays + 1):
        px = bay_x0 + bi * pitch
        # Grounded square 1F brick colonnade pier + grounded grey granite base plinth (`z = -0.03..0.47 m`) + transverse ceiling beam
        b.box((px, 0.38, 0.205), (0.84, 0.86, 0.47), p["rustic_granite"])
        b.box((px, 0.38, 0.455), (0.86, 0.88, 0.03), p["cream_trim"])
        b.box((px, 0.38, 0.5 * (0.47 + z_1f)), (0.76, 0.80, z_1f - 0.47), brick_tones[bi % 2])
        b.box((px, 1.06, z_1f - 0.18), (0.68, 2.06, 0.34), p["tan_band"])
        b.box((px, 0.165, 0.5 * (z_1f + z_parapet)), (0.72, 0.39, z_parapet - z_1f), p["yellow_brick"])
        if bi < n_wide_bays:
            cx = px + 0.5 * pitch
            # TWO recessed 3-pane white-framed windows per wide structural span on 2F-4F (with flat yellow brick between them!)
            _emit_punched_south_span(
                px + 0.36,
                px + pitch - 0.36,
                [(cx - 1.84, 2.22, 3), (cx + 1.84, 2.22, 3)],
                span_seed=bi + 1,
            )
            # Soffit recessed downlight fixture inside the colonnade ceiling bay
            b.box((cx, 1.08, z_1f - 0.28), (1.40, 0.28, 0.03), p["interior_light"])
            if bi == 2:
                # Main Bay 3 (`x = 23.35 .. 31.15`): Recessed Main Building Entrance Vestibule (`width 4.02 m`) + east 3-pane window!
                _emit_1f_recessed_vestibule(px + 0.46, px + 4.48)
                _emit_1f_office_window_wall(px + 4.58, px + pitch - 0.44, n_panes=3, seed_1f=bi + 1)
            else:
                # Continuous wide 6-pane white-framed tall office window spanning the entire `7.80 m` colonnade bay!
                _emit_1f_office_window_wall(px + 0.44, px + pitch - 0.44, n_panes=6, seed_1f=bi + 1)

    b.box((39.20, 0.18, 0.5 * z_parapet), (0.42, 0.36, z_parapet), p["yellow_brick"])

    # 5. West Gable Wall (`y = 3.36 .. dep_y = 27.50 m`): Strictly FLUSH yellow-brick skin (`x_outer = 0.06 m`, ZERO vertical fins!)
    #    with TRUE 3D carved recessed window openings (`3 rows x 2 columns` at `wy_c = 10.60, 16.20 m`), SW 5F terrace return jamb & pale parapet!
    w_y0 = 3.36
    w_len = dep_y - w_y0
    w_cy_mid = w_y0 + 0.5 * w_len
    wy_cols = (10.60, 16.20)
    ww_half = 0.48
    # Upper 5F west gable wall (`y = 3.44..dep_y`, `z = z_4f_top .. z_west_parapet`) + clean south return jamb facing SW terrace + pale cream parapet (`浅色女儿墙`)
    w5_y0 = 3.44
    w5_len = dep_y - w5_y0
    w5_cy = w5_y0 + 0.5 * w5_len
    b.box((0.202, w5_cy, z_4f_top + 0.05), (0.32, w5_len, 0.36), p["tan_band"])
    b.box((0.28, w5_cy, 0.5 * (z_4f_top + 0.23 + z_west_parapet - 0.28)), (0.44, w5_len, (z_west_parapet - 0.28) - (z_4f_top + 0.23)), p["yellow_brick_warm"])
    # Brick & stone south-facing return jamb closing the 5F west wall onto the 5F setback penthouse (`x = 0.06..1.66, y = 3.44..3.88`)
    b.box((0.86, 3.66, 0.5 * (z_parapet + z_west_parapet - 0.28)), (1.60, 0.44, (z_west_parapet - 0.28) - z_parapet), p["yellow_brick_warm"])
    b.box((0.86, 3.65, z_west_parapet - 0.18), (1.62, 0.46, 0.20), p["portal_white"])
    b.box((0.85, 3.64, z_west_parapet - 0.03), (1.68, 0.52, 0.10), p["cream_trim"])
    # Pale cream parapet frieze (`0.20 m`) + projecting stone coping (`0.10 m`) along full west gable roofline (`浅色女儿墙`)
    b.box((0.265, w5_cy, z_west_parapet - 0.18), (0.45, w5_len, 0.20), p["portal_white"])
    b.box((0.240, w5_cy, z_west_parapet - 0.03), (0.51, w5_len + 0.08, 0.10), p["cream_trim"])
    for fi_w in range(n_brick_upper):
        zbw = z_1f + fi_w * fh
        wzw = zbw + 1.95
        wz0_w, wz1_w = wzw - 0.78, wzw + 0.78
        wh_w = wz1_w - wz0_w
        b_mat_w = brick_tones[fi_w % 3]
        # Horizontal belt course + spandrel strips below & above the punched west windows (`x_outer = 0.06 m`)
        b.box((0.202, w_cy_mid, zbw + 0.05), (0.32, w_len, 0.38), p["tan_band"])
        b.box((0.28, w_cy_mid, 0.5 * (zbw + 0.24 + wz0_w)), (0.44, w_len, wz0_w - (zbw + 0.24)), b_mat_w)
        b.box((0.28, w_cy_mid, 0.5 * (wz1_w + zbw + fh - 0.14)), (0.44, w_len, (zbw + fh - 0.14) - wz1_w), brick_tones[(fi_w + 1) % 3])
        # Vertical brick wall panels around the two carved window openings (`[w_y0..wy0-ww_half]`, `[wy0+ww_half..wy1-ww_half]`, `[wy1+ww_half..dep_y]`)
        y_segs = [
            (w_y0, wy_cols[0] - ww_half),
            (wy_cols[0] + ww_half, wy_cols[1] - ww_half),
            (wy_cols[1] + ww_half, dep_y),
        ]
        for k_ys, (ya_s, yb_s) in enumerate(y_segs):
            b.box((0.28, 0.5 * (ya_s + yb_s), wzw), (0.44, yb_s - ya_s, wh_w), brick_tones[(fi_w + k_ys) % 3])
        # Recessed `14 cm` window reveals, white outer & inner casement sashes, sill trim & subtle blind variation
        for k_wc, wy_c in enumerate(wy_cols):
            b.box((0.36, wy_c, wzw), (0.14, 2.0 * ww_half + 0.08, wh_w + 0.08), dark_cavity)
            z_tr_w = wz1_w - 0.46
            use_blind_w = ((fi_w + k_wc) % 3 == 1)
            if use_blind_w:
                zb_sw = wz0_w + 0.54
                b.quad((0.20, wy_c + 0.43, zb_sw), (0.20, wy_c - 0.43, zb_sw),
                       (0.20, wy_c - 0.43, wz1_w - 0.03), (0.20, wy_c + 0.43, wz1_w - 0.03), p["office_glass_blind"])
                b.quad((0.20, wy_c + 0.43, wz0_w + 0.03), (0.20, wy_c - 0.43, wz0_w + 0.03),
                       (0.20, wy_c - 0.43, zb_sw), (0.20, wy_c + 0.43, zb_sw), p["office_glass"])
                b.box((0.19, wy_c, zb_sw), (0.02, 0.84, 0.026), p["win_frame_w"])
                b.box((0.25, wy_c, 0.5 * (zb_sw + wz1_w)), (0.02, 0.82, wz1_w - zb_sw - 0.06), p["blind_slat"])
            else:
                b.quad((0.20, wy_c + 0.43, wz0_w + 0.03), (0.20, wy_c - 0.43, wz0_w + 0.03),
                       (0.20, wy_c - 0.43, wz1_w - 0.03), (0.20, wy_c + 0.43, wz1_w - 0.03), p["office_glass"])
            # Outer white window perimeter frame & upper transom + inner operable sash frame
            for sy_wf in (-ww_half + 0.035, ww_half - 0.035):
                b.box((0.145, wy_c + sy_wf, wzw), (0.09, 0.065, wh_w), p["win_frame_w"])
            for sz_wf in (wz0_w + 0.035, wz1_w - 0.035, z_tr_w):
                b.box((0.145, wy_c, sz_wf), (0.09, 2.0 * ww_half, 0.058), p["win_frame_w"])
            for sy_in in (-ww_half + 0.085, ww_half - 0.085):
                b.box((0.175, wy_c + sy_in, 0.5 * (wz0_w + z_tr_w)), (0.04, 0.034, z_tr_w - wz0_w - 0.06), p["win_frame_w"])
            b.box((0.095, wy_c, wz0_w - 0.032), (0.12, 2.0 * ww_half + 0.08, 0.065), p["cream_trim"])

    # 6. 5F Recessed Rooftop Setback & Horizontal Clerestory Ribbon Window (`体块退台、条窗`, `z = 17.00 .. 19.68 m`)
    pent_x0, pent_x1 = 1.62, len_x - 0.48
    pent_w = pent_x1 - pent_x0
    pent_cx = 0.5 * (pent_x0 + pent_x1)
    # 5F terrace floor paving (`y = 0.36..1.62`) + setback penthouse mass (`y = 1.62..dep_y-0.36`)
    b.box((0.5 * (0.42 + len_x - 0.42), 0.98, z_parapet - 0.04), (len_x - 0.84, 1.28, 0.08), p["booth_roof"])
    b.box((pent_cx, 0.5 * (1.80 + dep_y - 0.36), 0.5 * (z_parapet + z_5f_top)), (pent_w - 0.20, dep_y - 2.16, z_5f_top - z_parapet), p["interior_wall"])
    # Pale lower sill spandrel (`z = 17.00..17.58 m`) & upper parapet frieze + stone coping (`z = 19.16..19.68 m`)
    b.box((pent_cx, 1.70, 0.5 * (z_parapet + 17.58)), (pent_w, 0.22, 17.58 - z_parapet), p["portal_white"])
    b.box((pent_cx, 1.63, 17.59), (pent_w + 0.08, 0.26, 0.06), p["cream_trim"])
    b.box((pent_cx, 1.70, 0.5 * (19.16 + z_5f_top - 0.08)), (pent_w, 0.22, (z_5f_top - 0.08) - 19.16), p["portal_white"])
    b.box((pent_cx, 1.62, z_5f_top - 0.04), (pent_w + 0.16, 0.30, 0.09), p["cream_trim"])
    # Continuous recessed 5F horizontal ribbon window (`条窗`, `z = 17.60..19.16 m`) with structural bay pilasters & upper transom bar
    b.quad((pent_x0 + 0.18, 1.74, 17.60), (pent_x1 - 0.18, 1.74, 17.60),
           (pent_x1 - 0.18, 1.74, 19.16), (pent_x0 + 0.18, 1.74, 19.16), p["sky_curtain"])
    b.box((pent_cx, 1.70, 18.72), (pent_w - 0.32, 0.08, 0.055), p["win_frame_w"])
    for px_5 in ([pent_x0 + 0.10, 3.56] + [bay_x0 + bi * pitch for bi in range(n_wide_bays + 1)]):
        if pent_x0 <= px_5 <= pent_x1:
            b.box((px_5, 1.68, 0.5 * (17.58 + 19.18)), (0.34, 0.20, 1.60), p["portal_white"])
    n_cm = 20
    for kcm in range(1, n_cm):
        xcm = pent_x0 + 0.18 + kcm * ((pent_w - 0.36) / n_cm)
        b.box((xcm, 1.71, 0.5 * (17.60 + 19.16)), (0.058, 0.09, 1.56), p["win_frame_w"])
    # West terrace return ribbon window (`y = 1.66..3.46` at `x = 1.62`, visible in `SD_03_facade` & `N02-GL-F`!)
    b.box((1.70, 2.58, 0.5 * (z_parapet + 17.58)), (0.20, 1.88, 17.58 - z_parapet), p["portal_white"])
    b.box((1.70, 2.58, 0.5 * (19.16 + z_5f_top)), (0.20, 1.88, z_5f_top - 19.16), p["portal_white"])
    b.quad((1.66, 3.42, 17.60), (1.66, 1.74, 17.60), (1.66, 1.74, 19.16), (1.66, 3.42, 19.16), p["sky_curtain"])
    b.box((1.63, 2.58, 18.72), (0.07, 1.68, 0.055), p["win_frame_w"])
    b.box((1.63, 2.58, 0.5 * (17.60 + 19.16)), (0.07, 0.06, 1.56), p["win_frame_w"])
    # North & East 5F setback outer walls closing back face cleanly
    b.box((pent_cx, dep_y - 0.32, 0.5 * (z_parapet + z_5f_top)), (pent_w, 0.44, z_5f_top - z_parapet), p["portal_white"])
    b.box((pent_x1 - 0.16, 0.5 * (1.66 + dep_y - 0.28), 0.5 * (z_parapet + z_5f_top)), (0.32, dep_y - 1.94, z_5f_top - z_parapet), p["portal_white"])

    # 7. Cantilevered White Roof Lattice Pergola & Eave Grille (`檐口格栅、屋顶构架与支座`, `z_tr = 20.12 m`, verified across Far/Mid/Near!)
    z_tr = 20.12
    out_w = 1.42
    out_s = 1.42
    out_e = 1.05
    # Outer fascia & inner structural ring beams (`open square-bay sky openings between fascia and column beam as in Q06-GL-R!`)
    b.beam((-out_w, -out_s, z_tr), (len_x + out_e, -out_s, z_tr), 0.15, 0.22, p["trellis_white"])
    b.beam((-out_w, -out_s, z_tr), (-out_w, dep_y + 0.38, z_tr), 0.15, 0.22, p["trellis_white"])
    b.beam((len_x + out_e, -out_s, z_tr), (len_x + out_e, 1.72, z_tr), 0.15, 0.20, p["trellis_white"])
    b.beam((0.20, 0.16, z_tr), (len_x + 0.15, 0.16, z_tr), 0.16, 0.20, p["trellis_white"])
    b.beam((0.20, 0.16, z_tr), (0.20, dep_y + 0.18, z_tr), 0.16, 0.20, p["trellis_white"])
    # 5F Recessed Penthouse Eave Louver Grille (`檐口格栅` at `y = 1.50..1.58`, keeping cantilevered pergola bays 87% open to sky!)
    for dz_eg in (19.26, 19.38, 19.50):
        b.box((pent_cx, 1.52, dz_eg), (pent_w - 0.10, 0.12, 0.036), p["trellis_white"])

    # South pergola columns with articulated masonry/steel support pedestals (`支座`), top knee collars & tie struts back to 5F penthouse!
    post_xs = [0.20, 3.56] + [bay_x0 + bi * pitch for bi in range(n_wide_bays + 1)]
    for px_p in post_xs:
        # Pedestal plinth + steel anchor baseplate (`支座`) on 4F parapet coping (`z = 17.04..17.28 m`)
        b.box((px_p, 0.16, z_parapet + 0.11), (0.42, 0.40, 0.18), p["cream_trim"])
        b.box((px_p, 0.16, z_parapet + 0.225), (0.31, 0.30, 0.055), p["alu_silver"])
        b.box((px_p, 0.16, 0.5 * (z_parapet + 0.24 + z_tr)), (0.18, 0.18, z_tr - (z_parapet + 0.24)), p["trellis_white"])
        b.box((px_p, 0.16, z_tr - 0.14), (0.27, 0.27, 0.09), p["trellis_white"])
        # Horizontal tie strut connecting south pergola column back to 5F penthouse frieze (`visible in Q06-GL-R`!)
        if px_p >= 3.50:
            b.beam((px_p, 0.16, z_5f_top - 0.16), (px_p, 1.66, z_5f_top - 0.16), 0.12, 0.15, p["trellis_white"])

    # Structural-grid-aligned South Transverse Rafters (`屋顶格栅`: directly aligned with every column in `post_xs`,
    # 2 sub-bays over narrow SW/transition bays + 3 sub-bays `pitch = 2.60 m` over each `7.80 m` wide bay, verified in `SD_03_facade` & `Q06-GL-R`!)
    south_rafter_xs = [0.20, 1.88, 3.56, 5.655]
    for bi_rf in range(n_wide_bays):
        px_rf = bay_x0 + bi_rf * pitch
        south_rafter_xs.extend([px_rf, px_rf + pitch / 3.0, px_rf + 2.0 * pitch / 3.0])
    south_rafter_xs.append(bay_x0 + n_wide_bays * pitch)
    for xr in south_rafter_xs:
        is_col_axis = any(abs(xr - px_c) < 0.05 for px_c in post_xs)
        rw_s = 0.13 if is_col_axis else 0.10
        rh_s = 0.19 if is_col_axis else 0.16
        b.beam((xr, -out_s - 0.08, z_tr + 0.02), (xr, 1.74, z_tr + 0.02), rw_s, rh_s, p["trellis_white"])

    # West Gable Engaged 5F Vertical White Pilasters + 7 Cantilevered Transverse Pergola Beams (`SD_03_facade` & `Q06-GL-F` `7` bays!)
    west_post_ys = (0.16, 4.10, 8.00, 11.90, 15.80, 19.70, 23.60, dep_y - 0.18)
    for idx_wy, yr_p in enumerate(west_post_ys):
        b.beam((-out_w - 0.08, yr_p, z_tr + 0.02), (1.66, yr_p, z_tr + 0.02), 0.12, 0.19, p["trellis_white"])
        if idx_wy >= 1:
            # Engaged white vertical pilaster rising from 4F top belt (`z = 16.78`) up to pergola beam (`z_tr = 20.12`), visible on west 5F zone!
            b.box((0.06, yr_p, 0.5 * (z_4f_top + 0.24 + z_west_parapet)), (0.14, 0.20, z_west_parapet - (z_4f_top + 0.24)), p["trellis_white"])
            b.box((0.20, yr_p, z_west_parapet + 0.07), (0.36, 0.36, 0.10), p["cream_trim"])
            b.box((0.20, yr_p, z_west_parapet + 0.14), (0.27, 0.27, 0.045), p["alu_silver"])
            b.box((0.20, yr_p, 0.5 * (z_west_parapet + 0.16 + z_tr)), (0.18, 0.18, z_tr - (z_west_parapet + 0.16)), p["trellis_white"])
            b.box((0.20, yr_p, z_tr - 0.13), (0.26, 0.26, 0.08), p["trellis_white"])


def _scissor_gate(
    scope,
    p: dict,
    x0: float,
    x1: float,
    y: float,
    height: float = 1.44,
    curved_top: bool = False,
    has_motor_head: bool = True,
) -> None:
    """High-density double-rhombus stainless retractable gate with folded storage stack (`收纳段`), guide track & wheel bogies (`轮组`)."""
    sgn = 1.0 if x1 > x0 else -1.0
    # 1. Stationary Folded Storage Stack (`伸缩门收纳段` at `x0 .. x0 + sgn*0.24 m`) + anchor mounting post
    fold_span = 0.24
    n_fold = 5
    x_active0 = x0 + sgn * fold_span
    span = abs(x1 - x0)
    xc_mid = 0.5 * (x0 + x1)
    # Ground stainless guide rail & dark track channel (`地面导轨`)
    scope.box((xc_mid, y, 0.007), (span + 0.30, 0.088, 0.013), p["manhole_iron"])
    scope.box((xc_mid, y, 0.015), (span + 0.26, 0.030, 0.007), p["inox_dark"])
    # Stationary anchor stanchion frame bolted beside wall/pier at `x0 - sgn*0.03`
    scope.box((x0 - sgn * 0.03, y, 0.5 * height), (0.055, 0.30, height - 0.02), p["inox_dark"])
    scope.box((x0 - sgn * 0.03, y, 0.025), (0.10, 0.34, 0.045), p["booth_dark"])
    z_mid = 0.52 * height
    for kf in range(n_fold + 1):
        xf = x0 + sgn * (kf * (fold_span / n_fold))
        for dy_g in (-0.118, 0.118):
            scope.cylinder((xf, y + dy_g, 0.050), (xf, y + dy_g, height - 0.012), 0.013, p["inox"] if kf % 2 == 0 else p["inox_dark"], 6)
        scope.beam((xf, y - 0.118, 0.095), (xf, y + 0.118, 0.095), 0.016, 0.016, p["inox_dark"])
        if curved_top:
            scope.beam((xf, y - 0.108, height - 0.012), (xf, y, height + 0.045), 0.014, 0.014, p["inox"])
            scope.beam((xf, y, height + 0.045), (xf, y + 0.108, height - 0.012), 0.014, 0.014, p["inox"])
        else:
            scope.beam((xf, y - 0.118, height - 0.028), (xf, y + 0.118, height - 0.028), 0.015, 0.015, p["inox_dark"])
    # Bogie wheels under folded storage stack
    for xf_w in (x0 + sgn * 0.05, x0 + sgn * 0.19):
        scope.box((xf_w, y, 0.054), (0.038, 0.32, 0.026), p["inox_dark"])
        for dy_w in (-0.160, 0.160):
            scope.cylinder((xf_w, y + dy_w - 0.015, 0.036), (xf_w, y + dy_w + 0.015, 0.036), 0.035, p["cone_black"], 10)
            scope.cylinder((xf_w, y + dy_w - 0.017, 0.036), (xf_w, y + dy_w + 0.017, 0.036), 0.013, p["inox"], 6)

    # 2. Active Extended Double-Rhombus Scissor Lattice (`x_active0 .. x1`)
    act_span = abs(x1 - x_active0)
    n_seg = max(6, int(round(act_span / 0.195)))
    dx = (x1 - x_active0) / n_seg
    for dy_g in (-0.115, 0.115):
        scope.beam((x0, y + dy_g, height - 0.045), (x1, y + dy_g, height - 0.045), 0.018, 0.022, p["inox"])
        scope.beam((x0, y + dy_g, z_mid), (x1, y + dy_g, z_mid), 0.014, 0.016, p["inox_dark"])
        scope.beam((x0, y + dy_g, 0.085), (x1, y + dy_g, 0.085), 0.020, 0.022, p["inox_dark"])
    for i in range(n_seg + 1):
        xa = x_active0 + i * dx
        for dy_g in (-0.115, 0.115):
            scope.cylinder((xa, y + dy_g, 0.055), (xa, y + dy_g, height - 0.01), 0.013, p["inox"] if i % 2 == 0 else p["inox_dark"], 6)
            scope.box((xa, y + dy_g, height + 0.005), (0.026, 0.026, 0.020), p["booth_dark"] if not curved_top else p["inox"])
        scope.beam((xa, y - 0.115, 0.10), (xa, y + 0.115, 0.10), 0.016, 0.016, p["inox_dark"])
        if curved_top:
            scope.beam((xa, y - 0.105, height - 0.01), (xa, y, height + 0.045), 0.015, 0.015, p["inox"])
            scope.beam((xa, y, height + 0.045), (xa, y + 0.105, height - 0.01), 0.015, 0.015, p["inox"])
        else:
            scope.beam((xa, y - 0.115, height - 0.03), (xa, y + 0.115, height - 0.03), 0.015, 0.015, p["inox_dark"])
        # Twin rubber roller wheel bogies with stainless U-fork caster brackets (`轮组`)
        if i % 2 == 0 or i == n_seg:
            scope.box((xa, y, 0.056), (0.038, 0.32, 0.024), p["inox_dark"])
            for dy_w in (-0.158, 0.158):
                scope.box((xa, y + dy_w, 0.048), (0.034, 0.040, 0.024), p["inox"])
                scope.cylinder((xa, y + dy_w - 0.015, 0.036), (xa, y + dy_w + 0.015, 0.036), 0.035, p["cone_black"], 10)
                scope.cylinder((xa, y + dy_w - 0.017, 0.036), (xa, y + dy_w + 0.017, 0.036), 0.014, p["inox"], 6)
        if i < n_seg:
            xb = x_active0 + (i + 1) * dx
            for dy_g in (-0.115, 0.115):
                scope.beam((xa, y + dy_g, 0.09), (xb, y + dy_g, z_mid), 0.013, 0.016, p["inox"])
                scope.beam((xa, y + dy_g, z_mid), (xb, y + dy_g, 0.09), 0.013, 0.016, p["inox"])
                scope.beam((xa, y + dy_g, z_mid), (xb, y + dy_g, height - 0.055), 0.013, 0.016, p["inox"])
                scope.beam((xa, y + dy_g, height - 0.055), (xb, y + dy_g, z_mid), 0.013, 0.016, p["inox"])

    # 3. Drive Head Cabinet (`has_motor_head=True` on main west gate) vs Clean Rounded End-Frame (`has_motor_head=False` on low barrier!)
    if has_motor_head:
        hx = x1 + sgn * 0.21
        scope.box((hx, y, 0.5 * (height + 0.04)), (0.38, 0.46, height + 0.02), p["inox_dark"])
        scope.box((hx, y, height + 0.032), (0.41, 0.49, 0.032), p["inox"])
        scope.box((hx, y, 0.075), (0.40, 0.48, 0.05), p["booth_dark"])
        # Brushed stainless front accent strips & dark recessed LED display window (`SD_detail_02` `x = 272..312`!)
        scope.box((hx, y - 0.236, height - 0.24), (0.28, 0.018, 0.16), p["booth_dark"])
        scope.box((hx, y - 0.240, height - 0.24), (0.23, 0.010, 0.045), p["boom_red"])
        for z_rib in (0.32, 0.58, 0.84):
            scope.box((hx, y - 0.234, z_rib), (0.30, 0.014, 0.032), p["inox"])
        scope.box((hx + sgn * 0.195, y, height - 0.24), (0.018, 0.32, 0.14), p["booth_dark"])
        for dy_hw in (-0.21, 0.21):
            scope.cylinder((hx, y + dy_hw - 0.018, 0.042), (hx, y + dy_hw + 0.018, 0.042), 0.042, p["cone_black"], 10)
            scope.cylinder((hx, y + dy_hw - 0.020, 0.042), (hx, y + dy_hw + 0.020, 0.042), 0.016, p["inox"], 6)
    else:
        ex = x1 + sgn * 0.05
        scope.box((ex, y, 0.5 * height), (0.07, 0.28, height - 0.02), p["inox"])
        scope.box((ex, y, height + 0.02), (0.09, 0.30, 0.035), p["inox"])


def _build_campus_gate_complex(root, p: dict) -> None:
    """Verified Campus Gate Complex (`SD_detail_02`, `SD_03_facade`, `N02-GL-F/R` & `Q06-GL-F/R`).

    Reconciled elements & clearances:
      1. West `昊海大厦` wrought-iron fence (`s = 17.5..39.2, v = 9.35`) + small pitched-roof bicycle shed (`s = 38.4, v = 12.1`).
      2. Black granite gate sign wall (`s = 39.35..45.20, v = 10.65`), replacing conflicting `"高立二千大厦"` text with
         verified `"昊海大厦 / HAOHAI BUILDING"` on the east-center panel (`Q06-GL-F` & `SD_03_facade` left edge).
      3. Main stainless scissor gate (`s = 45.35..51.80, v = 10.95, h = 1.46 m`) clear of `sp_post` at `(45.8, 12.2)`.
      4. Composite Guard Booth (`s = 52.30..55.15, v = 11.45..14.30`):
         - Front-west black granite/metal monolith pier (`嵌暗铜门牌`) + granite apron divider curb (`s = 53.68, v = 5.34..11.45`),
         - Light-grey aluminum-framed multi-window guard cabin (`#adb2b7`) + wide cantilevered bullnose slab roof + rooftop split AC.
      5. East curved-top low scissor barrier (`s = 55.15..57.55, h = 1.12 m`), parcel boxes, `5.1 m` unobstructed vehicle
         entry throat (`s = 57.6..62.7`), east-side card-reader & red-white boom-gate island (`v = 14.5`, clear of parked cars!),
         and continuous east perimeter wrought-iron fence (`s >= 64.2, v = 9.40`).
    """
    ox, oy, _ = ORIGIN
    g = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)
    bz = 0.14

    # 1. West Wrought-Iron Courtyard Fence (`昊海大厦` frontage `s = 18.20..36.85, v = 9.38`, clear of sidewalk `v <= 8.80`)
    west_pier_s = (18.20, 23.10, 28.00, 32.90, 36.85)
    for kw_f, sw_p in enumerate(west_pier_s):
        g.box((sw_p, 9.38, bz + 0.86), (0.50, 0.50, 1.72), p["rustic_granite"])
        g.box((sw_p, 9.38, bz + 1.76), (0.58, 0.58, 0.08), p["booth_roof"])
        if kw_f < len(west_pier_s) - 1:
            sw_n = west_pier_s[kw_f + 1]
            seg_l = sw_n - sw_p - 0.46
            seg_c = 0.5 * (sw_p + sw_n)
            g.box((seg_c, 9.38, bz + 0.18), (seg_l, 0.28, 0.36), p["haohai_base"])
            g.box((seg_c, 9.38, bz + 1.48), (seg_l, 0.05, 0.05), p["iron_fence"])
            g.box((seg_c, 9.38, bz + 0.44), (seg_l, 0.05, 0.05), p["iron_fence"])
            n_pk = max(4, int(round(seg_l / 0.62)))
            for rf_w in range(n_pk):
                sp_k = sw_p + 0.46 + rf_w * ((seg_l - 0.44) / max(1, n_pk - 1))
                g.box((sp_k, 9.38, bz + 0.96), (0.038, 0.038, 1.08), p["iron_fence"])

    # 1b. Independent `昊海小门` (Haohai Pedestrian Side Gate, `s = 36.85..39.28, v = 9.38..10.65`, verified in `N02-GL-F` & `Q06-GL-F`!)
    #     Distinct property entrance belonging to Haohai (west of `昊海大厦` black stone wall, separate from main campus scissor gate!):
    #     - Recessed stone gate piers (`s = 37.02, 39.18, v = 10.02`), open granite pedestrian threshold walkway (`v = 8.84..13.20`),
    #     - Double-leaf wrought-iron pedestrian gate + grey dual-pitched protective gatehouse canopy (`双坡顶小门棚`, `z = 2.24..2.62 m`),
    #     - Blue waste bin tucked inside the fence corner (`s = 36.25, v = 9.95`, visible in `N02-GL-F`!).
    g.box((38.10, 10.85, bz + 0.012), (2.06, 4.00, 0.024), p["paver_perm"])
    g.box((36.92, 9.70, bz + 0.84), (0.34, 0.72, 1.68), p["rustic_granite"])
    for sg_hp in (37.04, 39.16):
        g.box((sg_hp, 10.04, bz + 1.06), (0.44, 0.46, 2.12), p["rustic_granite"])
        g.box((sg_hp, 10.04, bz + 2.15), (0.52, 0.54, 0.07), p["booth_roof"])
    # Wrought-iron double pedestrian gate leaves (`s = 37.28..38.92, v = 10.04`, open threshold underneath!)
    for s_lf0, s_lf1 in ((37.30, 38.07), (38.13, 38.90)):
        lf_c, lf_w = 0.5 * (s_lf0 + s_lf1), s_lf1 - s_lf0
        for z_lr in (0.18, 0.88, 1.62):
            g.box((lf_c, 10.04, bz + z_lr), (lf_w, 0.042, 0.042), p["iron_fence"])
        for x_st in (s_lf0 + 0.02, s_lf1 - 0.02):
            g.box((x_st, 10.04, bz + 0.92), (0.045, 0.045, 1.56), p["iron_fence"])
        for kp_l in range(1, 4):
            g.box((s_lf0 + kp_l * (lf_w / 4.0), 10.04, bz + 0.92), (0.030, 0.030, 1.50), p["iron_fence"])
    # Dual-pitched grey metal/slate pedestrian gate canopy (`双坡顶昊海小门棚`, centered over `s = 38.10, v = 10.08`)
    hgate_can = g.child((38.10, 10.08, bz), 0.0)
    for sx_hc in (-1.08, 1.08):
        hgate_can.box((sx_hc, 0.0, 2.22), (0.12, 1.32, 0.10), p["booth_dark"])
    # Sloped south & north roof planes (`ridge at z = 2.60, eaves at y = ±0.88, z = 2.28`)
    for sgn_rp in (-1.0, 1.0):
        yc_rp = sgn_rp * 0.45
        p_rp = [
            (-1.38, 0.0, 2.60), (1.38, 0.0, 2.60), (1.38, sgn_rp * 0.90, 2.28), (-1.38, sgn_rp * 0.90, 2.28),
            (-1.38, 0.0, 2.53), (1.38, 0.0, 2.53), (1.38, sgn_rp * 0.90, 2.22), (-1.38, sgn_rp * 0.90, 2.22),
        ]
        faces_rp = ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)) if sgn_rp < 0 else (
            (0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (3, 7, 6, 2), (0, 4, 7, 3)
        )
        hgate_can.mesh(p_rp, faces_rp, p["booth_cabin"])
        hgate_can.box((0.0, yc_rp, 2.24), (2.62, 0.06, 0.06), p["booth_dark"])
    hgate_can.box((0.0, 0.0, 2.61), (2.78, 0.16, 0.06), p["booth_dark"])
    # Gable triangle tympanums at west & east ends of pitched canopy
    for sx_gb in (-1.34, 1.34):
        hgate_can.poly3d(((sx_gb, -0.88, 2.26), (sx_gb, 0.88, 2.26), (sx_gb, 0.0, 2.58)), p["booth_dark"])
        hgate_can.poly3d(((sx_gb, 0.88, 2.26), (sx_gb, -0.88, 2.26), (sx_gb, 0.0, 2.58)), p["booth_dark"])
    # Blue recycling bin inside fence corner (`N02-GL-F` `x/W = 0.275`)
    g.box((36.25, 9.95, bz + 0.42), (0.44, 0.48, 0.84), p["tone0"])
    g.box((36.25, 9.95, bz + 0.86), (0.48, 0.52, 0.05), p["booth_dark"])

    # 2. West Black Granite Sign Wall (`s = 39.32..45.20, v = 10.65`, verified `昊海大厦 / HAOHAI BUILDING` + front verge bed & property divider curb!)
    g.box((42.05, 9.58, bz + 0.06), (5.40, 1.44, 0.12), p["tan_band"])  # winter planted verge strip in front of black stone wall (`N02-GL-F`!)
    g.box((45.02, 18.55, bz + 0.09), (0.24, 15.20, 0.18), p["rustic_granite"])  # internal property boundary curb separating Haohai yard (`s < 45`) from main campus throat!
    bw_cx = 42.15
    bw_len = 5.60
    g.box((bw_cx, 10.65, bz + 0.08), (bw_len + 0.16, 0.64, 0.16), p["haohai_base"])
    g.box((bw_cx, 10.65, bz + 0.98), (bw_len, 0.54, 1.84), p["gate_granite"])
    g.box((bw_cx, 10.65, bz + 1.94), (bw_len + 0.18, 0.64, 0.08), p["booth_dark"])
    # Taller east end pier at driveway mouth (`s = 45.02`) + vertical granite panel seams
    g.box((45.02, 10.65, bz + 1.04), (0.58, 0.64, 2.08), p["gate_granite"])
    g.box((45.02, 10.65, bz + 2.11), (0.68, 0.72, 0.07), p["booth_roof"])
    for s_seam in (40.75, 42.15, 43.55):
        g.box((s_seam, 10.37, bz + 0.98), (0.03, 0.03, 1.78), p["haohai_base"])
    # Verified understated brushed-metal relief lettering on east-center panel (`Q06-GL-F` & `SD_03_facade` left border!)
    g.text_3d("昊海大厦", (43.55, 10.36, bz + 1.18), 0.25, p["inox"], local_yaw=0.0, max_width=2.15, bold=True, depth=0.025)
    g.text_3d("HAOHAI BUILDING", (43.55, 10.36, bz + 0.84), 0.11, p["alu_silver"], local_yaw=0.0, max_width=2.15, bold=True, depth=0.018)

    # 3. Main West Stainless Retractable Scissor Gate (`s = 45.35 .. 51.75, v = 10.95`)
    _scissor_gate(g.child((0.0, 0.0, bz + 0.008)), p, 45.35, 51.75, 10.95, height=1.46)

    # 3b. Non-Z-Fighting Forecourt Paving, Slope Mouth (`坡口`) & Ribbed Circular Manhole Covers (`SD_detail_02` & `SD_03_facade`)
    # (`street.py` ramp `v = 5.22..11.52` slopes linearly `z = 0.024 -> 0.140`; courtyard `v >= 11.52` is flat `z = 0.140`.
    #  All overlay slabs/collars sit >= +6..13 mm above `street.py` with zero coplanar faces!)
    def _z_apron(vv: float) -> float:
        if vv <= 5.22:
            return 0.024
        if vv >= 11.52:
            return 0.140
        return 0.024 + ((vv - 5.22) / (11.52 - 5.22)) * (0.140 - 0.024)

    def _sloped_slab(s_a: float, s_b: float, v_a: float, v_b: float, dz_bot: float, dz_top: float, mat_id: int) -> None:
        za0, zb0 = _z_apron(v_a) + dz_bot, _z_apron(v_b) + dz_bot
        za1, zb1 = _z_apron(v_a) + dz_top, _z_apron(v_b) + dz_top
        pts_sl = [
            (s_a, v_a, za1), (s_b, v_a, za1), (s_b, v_b, zb1), (s_a, v_b, zb1),
            (s_a, v_a, za0), (s_b, v_a, za0), (s_b, v_b, zb0), (s_a, v_b, zb0),
        ]
        g.mesh(pts_sl, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), mat_id)

    # Flush granite slope-mouth curb blocks (`坡口收边平缘石`, `v = 5.23..5.51`), transverse drainage grate (`v = 5.53..5.66`) & ramp-top transition bar (`院内坡脚 v = 11.45..11.60`)
    n_curb_bl = 18
    cb_step = (62.58 - 45.02) / n_curb_bl
    for k_cb in range(n_curb_bl):
        sa_c = 45.02 + k_cb * cb_step
        _sloped_slab(sa_c + 0.015, sa_c + cb_step - 0.015, 5.23, 5.51, 0.002, 0.010, p["rustic_granite"])
    _sloped_slab(45.02, 52.34, 5.53, 5.66, 0.002, 0.008, p["paver_joint"])
    _sloped_slab(52.54, 62.58, 5.53, 5.66, 0.002, 0.008, p["manhole_iron"])
    g.box((53.80, 11.52, bz + 0.0045), (17.56, 0.16, 0.008), p["rustic_granite"])

    # West pedestrian/gate permeable-brick zone (`s = 45.04..52.34, v = 5.68..11.43`, aligned to west base of black monolith `s = 52.44` per `SD_detail_02` & `Q36-GA-R`!)
    _sloped_slab(45.04, 52.34, 5.68, 11.43, 0.002, 0.0055, p["paver_joint"])
    n_ps, n_pv = 15, 13
    ds_p = (52.30 - 45.08) / n_ps
    dv_p = (11.39 - 5.72) / n_pv
    for kis in range(n_ps):
        sa_p = 45.08 + kis * ds_p
        for kiv in range(n_pv):
            va_p = 5.72 + kiv * dv_p
            p_mat = p["paver_perm"] if (kis + 2 * kiv) % 3 != 0 else p["paver_perm_alt"]
            _sloped_slab(sa_p + 0.012, sa_p + ds_p - 0.012, va_p + 0.012, va_p + dv_p - 0.012, 0.0055, 0.0080, p_mat)
    g.box((48.65, 12.02, bz + 0.004), (6.95, 1.06, 0.007), p["paver_perm"])

    # East vehicle driveway darker asphaltic-concrete surface (`s = 52.54..62.58, v = 5.68..11.44` + throat `v = 11.60..14.60`)
    _sloped_slab(52.54, 62.58, 5.68, 11.44, 0.002, 0.0055, p["driveway_asph"])
    for vj_e in (7.85, 10.15):
        _sloped_slab(52.56, 62.56, vj_e - 0.020, vj_e + 0.020, 0.0055, 0.0070, p["manhole_iron"])
    g.box((58.35, 13.05, bz + 0.003), (8.45, 2.90, 0.005), p["driveway_asph"])

    # West & East Sloped Retaining Cheek-Curb Endpoints (`挡墙端点`: tying ramp edges `s = 44.90` & `s = 62.72` seamlessly into west black wall & east fence!)
    w_chk_pts = [
        (44.78, 5.26, 0.160), (45.02, 5.26, 0.160), (45.02, 10.42, 0.235), (44.78, 10.42, 0.235),
        (44.78, 5.26, 0.026), (45.02, 5.26, 0.026), (45.02, 10.42, 0.122), (44.78, 10.42, 0.122),
    ]
    g.mesh(w_chk_pts, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), p["rustic_granite"])
    e_chk_pts = [
        (62.60, 5.26, 0.160), (62.86, 5.26, 0.160), (62.86, 13.56, 0.245), (62.60, 13.56, 0.245),
        (62.60, 5.26, 0.026), (62.86, 5.26, 0.026), (62.86, 13.56, 0.142), (62.60, 13.56, 0.142),
    ]
    g.mesh(e_chk_pts, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), p["rustic_granite"])

    # Ribbed circular cast-iron manhole covers + stone/concrete collar rings (`+12 mm` above `street.py` ramp -> zero z-fighting!)
    for mh_s, mh_v in ((48.20, 9.60), (57.20, 6.20), (57.80, 7.30), (58.65, 12.85)):
        zm_base = _z_apron(mh_v) + 0.008
        g.cylinder((mh_s, mh_v, zm_base), (mh_s, mh_v, zm_base + 0.0045), 0.44, p["rustic_granite"], 18)
        g.cylinder((mh_s, mh_v, zm_base + 0.0045), (mh_s, mh_v, zm_base + 0.0085), 0.34, p["manhole_iron"], 18)
        g.cylinder((mh_s, mh_v, zm_base + 0.0085), (mh_s, mh_v, zm_base + 0.0105), 0.23, p["booth_dark"], 16)
        g.cylinder((mh_s, mh_v, zm_base + 0.0105), (mh_s, mh_v, zm_base + 0.0120), 0.14, p["manhole_iron"], 14)

    # 4. Composite Guard Booth (`前黑石材方墩 + 后暗灰铝合金大窗值班亭 + 圆角挑檐顶 + 后侧入亭台阶`)
    #    - Granite apron divider curb aligned directly to the WEST bottom foot of the black monolith (`s = 52.44`, `SD_detail_02` & `Q36-GA-R`!)
    div_pts = [
        (52.35, 5.34, 0.058), (52.53, 5.34, 0.058), (52.53, 11.48, 0.200), (52.35, 11.48, 0.200),
        (52.35, 5.34, 0.026), (52.53, 5.34, 0.026), (52.53, 11.48, 0.142), (52.35, 11.48, 0.142),
    ]
    g.mesh(div_pts, ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (3, 2, 6, 7), (0, 3, 7, 4)), p["rustic_granite"])
    # Transverse granite curb along south plinth of black monolith & parcel bay (`s = 52.44..54.92, v = 11.38`)
    g.box((53.68, 11.38, bz + 0.032), (2.50, 0.16, 0.064), p["rustic_granite"])

    # Booth concrete plinth & dark weathered slate-grey aluminum guard cabin (`#5f6368`, chamfered corner posts & double-track windows!)
    g.box((53.72, 12.88, bz + 0.065), (2.84, 2.88, 0.13), p["haohai_base"])
    g.box((53.72, 13.05, bz + 0.52), (2.66, 2.42, 0.80), p["booth_cabin"])
    g.box((53.72, 13.05, bz + 0.93), (2.72, 2.48, 0.045), p["booth_dark"])
    g.box((53.72, 13.05, bz + 2.28), (2.66, 2.42, 0.28), p["booth_cabin"])
    # Chamfered/rounded corner aluminum pilasters & interior dark booth desk/wall
    g.box((53.72, 13.15, bz + 1.25), (2.06, 1.82, 2.20), p["interior_wall"])
    g.box((54.25, 12.45, bz + 0.82), (1.15, 0.55, 0.05), p["tan_band"])
    for bx_c in (52.44, 55.00):
        for by_c in (11.88, 14.22):
            g.cylinder((bx_c, by_c, bz + 0.13), (bx_c, by_c, bz + 2.41), 0.095, p["booth_cabin"], 10)
    for by_m in (11.88, 14.22):
        g.box((53.85, by_m, bz + 1.27), (0.13, 0.13, 2.28), p["booth_cabin"])
    g.box((55.00, 13.05, bz + 1.27), (0.12, 0.12, 2.28), p["booth_cabin"])
    # Cabin dark-tinted double-track horizontal sliding windows (`岗亭玻璃`: recessed aluminum track channels, sash stiles & latch bars!)
    g.quad((53.78, 11.84, bz + 0.95), (54.94, 11.84, bz + 0.95), (54.94, 11.84, bz + 2.14), (53.78, 11.84, bz + 2.14), p["office_glass"])
    for sx_bw in (53.81, 54.36, 54.91):
        g.box((sx_bw, 11.825, bz + 1.545), (0.044, 0.046, 1.19), p["alu_silver"])
    g.box((54.40, 11.832, bz + 1.545), (0.028, 0.036, 1.14), p["inox_dark"])
    for sz_bw in (0.97, 2.12):
        g.box((54.36, 11.825, bz + sz_bw), (1.16, 0.050, 0.042), p["alu_silver"])
    g.quad((55.05, 11.94, bz + 0.95), (55.05, 14.16, bz + 0.95), (55.05, 14.16, bz + 2.14), (55.05, 11.94, bz + 2.14), p["office_glass"])
    for sy_ew in (11.98, 13.05, 14.12):
        g.box((55.06, sy_ew, bz + 1.545), (0.046, 0.044, 1.19), p["alu_silver"])
    g.box((55.055, 12.52, bz + 1.545), (0.034, 0.028, 1.14), p["inox_dark"])
    for sz_ew in (0.97, 2.12):
        g.box((55.06, 13.05, bz + sz_ew), (0.050, 2.20, 0.042), p["alu_silver"])
    g.quad((52.39, 14.16, bz + 0.95), (52.39, 12.60, bz + 0.95), (52.39, 12.60, bz + 2.14), (52.39, 14.16, bz + 2.14), p["office_glass"])
    g.box((52.38, 13.38, bz + 1.545), (0.046, 0.044, 1.19), p["alu_silver"])
    # Notice board sheets on front-east cabin pilaster (`SD_detail_02` `x = 465..495`)
    g.box((54.82, 11.805, bz + 1.72), (0.21, 0.018, 0.26), p["tone2"])
    g.box((54.82, 11.805, bz + 1.42), (0.19, 0.018, 0.21), p["tone0"])
    g.box((54.62, 11.815, bz + 1.52), (0.17, 0.015, 0.22), p["portal_white"])

    # Guard Booth Courtyard Door & 2-Tier Granite Step (`岗亭台阶`, north side `s = 54.42, v = 14.28..14.76`)
    g.box((54.42, 14.52, bz + 0.032), (0.98, 0.52, 0.064), p["rustic_granite"])
    g.box((54.42, 14.38, bz + 0.082), (0.86, 0.28, 0.045), p["cream_trim"])
    g.box((54.42, 14.24, bz + 1.16), (0.80, 0.08, 2.04), p["alu_silver"])
    g.quad((54.76, 14.29, bz + 1.05), (54.08, 14.29, bz + 1.05), (54.08, 14.29, bz + 2.10), (54.76, 14.29, bz + 2.10), p["office_glass"])

    # Prominent Front-West Black Granite/Metal Monolith Pier (`s = 52.34..53.76, v = 11.44..12.56, z = 0..2.38 m`)!
    g.box((53.05, 12.00, bz + 1.19), (1.42, 1.12, 2.38), p["gate_granite"])
    g.box((53.05, 12.00, bz + 0.07), (1.46, 1.16, 0.14), p["booth_dark"])
    # Recessed neutral bronze plaque on south face of black monolith — STRICTLY BLANK (`无法确认的铭牌留白`, zero text!)
    g.box((53.12, 11.428, bz + 1.54), (0.50, 0.026, 0.36), p["booth_dark"])
    g.box((53.12, 11.416, bz + 1.54), (0.45, 0.014, 0.31), p["booth_plaque"])
    # Black waste bin tucked between scissor gate head & booth west face (`SD_detail_02` `x = 318..348`)
    g.box((52.14, 11.58, bz + 0.52), (0.34, 0.40, 1.04), p["cone_black"])

    # True Rounded-Corner Bullnose Roof Canopy (`消除岗亭尖角`: `R = 0.36 m` rounded Shapely slab + perimeter drip-edge soffit!)
    roof_sc = g.child((53.74, 12.90, bz), 0.0)
    roof_outer = orient(sbox(-1.58, -1.54, 1.58, 1.54).buffer(0.36, quad_segs=8), sign=1.0)
    roof_inner = orient(sbox(-1.58, -1.54, 1.58, 1.54).buffer(0.22, quad_segs=8), sign=1.0)
    roof_drip_ring = _orient_ccw(roof_outer.difference(roof_inner))
    roof_cap = orient(sbox(-1.58, -1.54, 1.58, 1.54).buffer(0.29, quad_segs=8), sign=1.0)
    roof_sc.extrude_shapely(roof_inner, 2.40, 2.49, wall_mat=p["booth_soffit"], top_mat=p["booth_soffit"])
    roof_sc.extrude_shapely(roof_drip_ring, 2.445, 2.495, wall_mat=p["booth_soffit"], top_mat=p["booth_soffit"])
    roof_sc.extrude_shapely(roof_outer, 2.495, 2.615, wall_mat=p["booth_roof"], top_mat=p["booth_roof"])
    roof_sc.extrude_shapely(roof_cap, 2.615, 2.650, wall_mat=p["haohai_stone_alt"], top_mat=p["haohai_stone_alt"])
    g.box((54.35, 11.52, bz + 2.392), (0.38, 0.14, 0.022), p["interior_light"])
    # Weathered Off-Grey Rooftop Split-AC Condenser Unit + mounting feet, fan grille & connected coolant conduit (`SD_detail_02`!)
    for dx_ac in (-0.30, 0.30):
        g.box((53.88 + dx_ac, 12.25, bz + 2.67), (0.08, 0.38, 0.05), p["booth_dark"])
    g.box((53.88, 12.25, bz + 2.94), (0.80, 0.34, 0.50), p["haohai_stone"])
    g.cylinder((54.02, 12.065, bz + 2.94), (54.02, 12.095, bz + 2.94), 0.165, p["booth_dark"], 12)
    g.cylinder((53.50, 12.25, bz + 2.79), (53.36, 12.28, bz + 2.64), 0.024, p["booth_dark"], 8)

    # 5. Parcel Delivery Boxes, Curved-Top East Low Scissor Gate (`s = 54.88..57.46`, clean rounded end without fake motor box!) & East Cabinets (`机箱`)!
    g.box((54.48, 11.42, bz + 0.24), (0.62, 0.48, 0.48), p["cardboard"])
    g.box((54.52, 11.42, bz + 0.58), (0.42, 0.36, 0.22), p["cardboard"])
    g.box((54.88, 11.46, bz + 0.54), (0.32, 0.30, 0.18), p["portal_white"])
    _scissor_gate(g.child((0.0, 0.0, bz + 0.004)), p, 54.92, 57.46, 12.05, height=1.12, curved_top=True, has_motor_head=False)
    # Red-white warning cone tucked right beside east end of low scissor gate (`SD_detail_02` `x = 674..696`!)
    g.box((57.64, 12.02, bz + 0.018), (0.28, 0.28, 0.032), p["cone_black"])
    g.cylinder((57.64, 12.02, bz + 0.034), (57.64, 12.02, bz + 0.52), 0.105, p["boom_red"], 10, r2=0.028)
    g.cylinder((57.64, 12.02, bz + 0.24), (57.64, 12.02, bz + 0.34), 0.072, p["win_frame_w"], 10, r2=0.056)

    # Internal Vehicle Throat (`s = 57.75..62.45` completely clear!) + Articulated East LPR, Boom-Barrier & Electrical Control Cabinets (`机箱`)!
    g.box((62.98, 14.32, bz + 0.62), (0.38, 1.56, 1.24), p["cream_trim"])
    g.cylinder((62.98, 13.54, bz + 1.22), (62.98, 15.10, bz + 1.22), 0.19, p["cream_trim"], 12)
    # Outdoor grey steel electrical distribution cabinet on twin angle legs (`立式配电机箱`, `SD_detail_02` `x = 875..920`!)
    for dy_leg in (-0.20, 0.20):
        g.box((63.36, 14.12 + dy_leg, bz + 0.26), (0.07, 0.07, 0.52), p["booth_dark"])
    g.box((63.36, 14.12, bz + 0.92), (0.44, 0.56, 0.84), p["booth_cabin"])
    g.box((63.36, 14.12, bz + 1.36), (0.48, 0.60, 0.045), p["booth_roof"])
    g.box((63.135, 14.12, bz + 0.92), (0.015, 0.02, 0.76), p["booth_dark"])
    # Two LPR license-plate camera & card-reader stanchions (`车牌识别一体机箱`)
    for vy_cam in (13.65, 14.88):
        g.box((62.52, vy_cam, bz + 0.06), (0.28, 0.28, 0.12), p["tone2"])
        g.box((62.52, vy_cam, bz + 0.66), (0.20, 0.22, 1.12), p["booth_dark"])
        g.box((62.52, vy_cam, bz + 1.30), (0.30, 0.26, 0.20), p["gate_granite"])
        g.box((62.38, vy_cam, bz + 0.92), (0.02, 0.16, 0.22), p["office_glass"])
        g.cylinder((62.36, vy_cam, bz + 1.30), (62.39, vy_cam, bz + 1.30), 0.048, p["office_glass"], 10)
    # Boom-barrier drive cabinet (`道闸主机箱`) with chamfered dark cap, grey body & pivot hub
    g.box((62.62, 14.26, bz + 0.05), (0.38, 0.40, 0.10), p["haohai_base"])
    g.box((62.62, 14.26, bz + 0.54), (0.32, 0.35, 0.90), p["booth_cabin"])
    g.box((62.62, 14.26, bz + 1.07), (0.35, 0.38, 0.18), p["booth_dark"])
    g.cylinder((62.45, 14.26, bz + 0.96), (62.49, 14.26, bz + 0.96), 0.09, p["booth_dark"], 12)
    for seg_i in range(6):
        ax_c = 62.35 - (seg_i + 0.5) * 0.72
        g.box((ax_c, 14.26, bz + 0.96), (0.72, 0.055, 0.082), p["boom_red"] if seg_i % 2 == 0 else p["win_frame_w"])

    # East Pedestrian Side Opening (`围栏开口`: `s = 62.86..64.45 m, v = 9.40..12.60 m` open pedestrian throat beside East LPR/boom island!),
    # Winter Dry-Grass Outer Verge (`s = 63.2..131.4 m, v = 8.84..9.35 m`), and Terracotta-Red White-Capped Fence Piers (`SD_detail_02`, `SD_03_facade`, `Q06-GL-R`)!
    g.box((97.30, 9.09, bz + 0.03), (68.20, 0.52, 0.06), p["tan_band"])
    g.box((63.65, 10.95, bz + 0.008), (1.42, 3.30, 0.016), p["paver_perm"])
    east_fp_step = (131.40 - 64.44) / 12.0
    for kp_f in range(13):
        fp_s = 64.44 + kp_f * east_fp_step
        # Terracotta-red brick pier shaft + white stone cap + subtle white vertical accent strip (`Q06-GL-R` & `SD_03_facade`!)
        g.box((fp_s, 9.40, bz + 0.18), (0.52, 0.52, 0.36), p["rustic_granite"])
        g.box((fp_s, 9.40, bz + 1.01), (0.48, 0.48, 1.32), p["campus_terra"])
        g.box((fp_s, 9.15, bz + 1.12), (0.12, 0.03, 0.86), p["portal_white"])
        g.box((fp_s, 9.40, bz + 1.72), (0.58, 0.58, 0.10), p["portal_white"])
        if kp_f < 12:
            seg_mid = fp_s + 0.5 * east_fp_step
            seg_span = east_fp_step - 0.48
            g.box((seg_mid, 9.40, bz + 0.18), (seg_span, 0.28, 0.36), p["campus_terra"])
            g.box((seg_mid, 9.40, bz + 0.38), (seg_span + 0.02, 0.32, 0.05), p["cream_trim"])
            g.box((seg_mid, 9.40, bz + 1.46), (seg_span, 0.055, 0.055), p["iron_fence"])
            g.box((seg_mid, 9.40, bz + 0.48), (seg_span, 0.050, 0.050), p["iron_fence"])
            for rf in range(8):
                g.box((fp_s + 0.58 + rf * ((seg_span - 0.68) / 7.0), 9.40, bz + 0.96), (0.038, 0.038, 1.00), p["iron_fence"])
            if kp_f == 2:
                g.box((seg_mid, 9.35, bz + 0.90), (3.60, 0.04, 0.82), p["tone0"])
    # Trimmed winter hedge inside Gaoli 2000 front lawn (`starting at s = 64.6 m` so pedestrian side opening `s = 62.86..64.44` stays clear!)
    g.box((68.20, 10.15, bz + 0.38), (7.10, 0.82, 0.76), p["hedge_green"])

    g.box((59.6, 4.65, 0.025), (0.38, 0.38, 0.05), p["cone_black"])
    g.cylinder((59.6, 4.65, 0.05), (59.6, 4.65, 0.72), 0.14, p["cone_black"], 10, r2=0.035)

    # Campus Vehicle Gate Stations linking 4th -> 5th -> 6th St along Information Rd & Chuangye Rd (`园区车口逐段衔接`)
    _secondary_gate_station(root, p, -13012.5, 14337.4, -65.5, "上地科技园")
    _secondary_gate_station(root, p, -13083.0, 14506.9, -65.5, "自主创新园")
    _secondary_gate_station(root, p, -13107.0, 14201.5, 24.5, "信息产业园")
    _secondary_gate_station(root, p, -13179.0, 14223.8, -155.5, "华胜研发园")
    _secondary_gate_station(root, p, -13269.0, 14411.8, -155.5, "开拓科技园")
    _secondary_gate_station(root, p, -13233.0, 14480.4, 24.5, "自主创新西院")

    # Continuous Campus Perimeter Fences & Trimmed Hedges linking 5th St -> Campus Vehicle Gates -> 6th St!
    # West side of Information Rd (`5th St NW` -> `开拓科技园` gate at `Y ~ 14415` -> `6th St SW`):
    w_5a = (x_on_polyline_at_y(INFO_WEST_PTS, 14340.0) - 13.45 / W_COS, 14340.0)
    w_5b = (x_on_polyline_at_y(INFO_WEST_PTS, 14407.0) - 13.45 / W_COS, 14407.0)
    w_5c = (x_on_polyline_at_y(INFO_WEST_PTS, 14424.0) - 13.45 / W_COS, 14424.0)
    w_5d = (x_on_polyline_at_y(INFO_WEST_PTS, 14554.0) - 13.45 / W_COS, 14554.0)
    _fence_run_world(root, p, w_5a[0], w_5a[1], w_5b[0], w_5b[1])
    _fence_run_world(root, p, w_5c[0], w_5c[1], w_5d[0], w_5d[1])
    _fence_run_world(root, p, w_5d[0], w_5d[1], w_5d[0] - 22.0, w_5d[1] - 10.0)

    # East side of Information Rd (`5th St NE rotunda` -> `自主创新西院` gate at `Y ~ 14476` -> transitions cleanly to 6th St SE grass-setback fence at `Y = 14496`):
    e_5a = (x_on_polyline_at_y(INFO_EAST_PTS, 14376.0) + 13.45 / E_COS, 14376.0)
    e_5b = (x_on_polyline_at_y(INFO_EAST_PTS, 14468.0) + 13.45 / E_COS, 14468.0)
    e_5c = (x_on_polyline_at_y(INFO_EAST_PTS, 14486.0) + 13.45 / E_COS, 14486.0)
    e_5d = (x_on_polyline_at_y(INFO_EAST_PTS, 14496.0) + 13.45 / E_COS, 14496.0)
    e_5e = (x_on_polyline_at_y(INFO_EAST_PTS, 14502.0) + 18.95 / E_COS, 14502.0)
    _fence_run_world(root, p, e_5a[0], e_5a[1], e_5b[0], e_5b[1])
    _fence_run_world(root, p, e_5c[0], e_5c[1], e_5d[0], e_5d[1])
    _fence_run_world(root, p, e_5d[0], e_5d[1], e_5e[0], e_5e[1])
    east_link_hedge = unary_union([
        LineString([e_5a, e_5b]).buffer(0.36, cap_style=2),
        LineString([e_5c, e_5d, e_5e]).buffer(0.36, cap_style=2),
    ])
    _emit_poly(root, east_link_hedge, 0.142, 0.86, p["hedge_green"])


def _build_south_4th_st_tech_complex(root, p: dict) -> None:
    ox, oy, _ = ORIGIN
    safe_clip = sbox(-13999.5, 14001.5, -13001.2, 14999.5)
    info_keep = LineString(INFO_EAST_PTS).buffer(13.45)

    raw_bldg = (
        Polygon([pt4(16.5, -29.5), pt4(47.5, -29.5), pt4(47.5, -15.6), pt4(16.5, -15.6)])
        .difference(SHICHUANG_KEEP_OUT)
        .difference(info_keep)
    )

    _emit_poly(root, raw_bldg, 0.14, 7.45, p["rustic_granite"], clip_box=safe_clip)
    for zr_c in (1.25, 3.85, 7.25):
        _emit_poly(root, raw_bldg.buffer(0.08), zr_c, zr_c + 0.22, p["cream_trim"], clip_box=safe_clip)
    for z_w1 in (1.55, 4.45):
        _emit_poly(root, raw_bldg.buffer(-0.18), z_w1, z_w1 + 1.85, p["office_glass"], clip_box=safe_clip)

    fh_tc = 3.20
    for fi_t in range(6):
        zf0 = 7.45 + fi_t * fh_tc
        is_top_glass = fi_t >= 4
        _emit_poly(root, raw_bldg, zf0, zf0 + 1.15, p["tech_red_brick"], clip_box=safe_clip)
        _emit_poly(
            root,
            raw_bldg.buffer(-0.16 if is_top_glass else -0.20),
            zf0 + 1.15,
            zf0 + fh_tc - 0.18,
            p["cyl_glass"] if is_top_glass else p["office_glass"],
            clip_box=safe_clip,
        )
        _emit_poly(root, raw_bldg, zf0 + fh_tc - 0.18, zf0 + fh_tc, p["tech_red_brick"], clip_box=safe_clip)
    _emit_poly(root, raw_bldg.buffer(0.14), 26.65, 27.15, p["rustic_granite"], clip_box=safe_clip)

    s4_sc = root.child((P4_0[0] - ox, P4_0[1] - oy, 0.0), YAW4)
    for d_pier in (17.5, 20.8, 28.0, 31.4, 34.8, 38.2, 41.6, 44.8):
        px_w, _ = pt4(d_pier, -15.55)
        if px_w <= -13003.5:
            s4_sc.box((d_pier, -15.55, 4.10), (1.15, 0.36, 6.70), p["rustic_granite"])
            s4_sc.box((d_pier, -15.55, 17.05), (1.18, 0.36, 19.20), p["tech_red_brick"])

    cx_cyl, cy_cyl = pt4(24.4, -15.3)
    cyl_poly = Point(cx_cyl, cy_cyl).buffer(2.55, quad_segs=12).difference(SHICHUANG_KEEP_OUT)
    _emit_poly(root, cyl_poly, 7.15, 7.48, p["booth_dark"], clip_box=safe_clip)
    _emit_poly(root, cyl_poly, 7.48, 26.85, p["cyl_glass"], clip_box=safe_clip)
    for fi_c in range(7):
        zc_r = 7.45 + fi_c * fh_tc
        _emit_poly(root, cyl_poly.buffer(0.05), zc_r - 0.06, zc_r + 0.06, p["alu_silver"], clip_box=safe_clip)

    s4_sc.box((34.2, -15.1, 2.05), (8.6, 1.4, 3.80), p["shop_glass"])
    s4_sc.box((34.2, -13.65, 4.08), (9.4, 3.85, 0.22), p["booth_dark"])
    s4_sc.box((34.2, -13.65, 4.22), (9.5, 3.92, 0.08), p["alu_silver"])
    for d_rod in (30.4, 32.9, 35.5, 38.0):
        s4_sc.beam((d_rod, -15.45, 5.75), (d_rod, -12.15, 4.22), 0.05, 0.05, p["inox"])
    s4_sc.box((34.2, -14.8, 3.92), (7.6, 2.0, 0.06), p["interior_light"])

    west_hedge = unary_union([
        LineString([pt4(15.2, -8.92), pt4(29.4, -8.92)]).buffer(0.42, cap_style=2),
        LineString([pt4(29.4, -8.92), pt4(29.4, -12.55)]).buffer(0.42, cap_style=2),
    ]).difference(info_keep)
    east_hedge = unary_union([
        LineString([pt4(38.0, -12.55), pt4(38.0, -8.92)]).buffer(0.42, cap_style=2),
        LineString([pt4(38.0, -8.92), pt4(57.2, -8.92)]).buffer(0.42, cap_style=2),
    ]).difference(SHICHUANG_KEEP_OUT)
    _emit_poly(root, west_hedge, 0.142, 0.92, p["hedge_green"], clip_box=safe_clip)
    _emit_poly(root, east_hedge, 0.142, 0.92, p["hedge_green"], clip_box=safe_clip)

    mon = s4_sc.child((40.5, -10.45, 0.142), 0.18)
    mon.box((0.0, 0.0, 0.16), (2.90, 0.85, 0.32), p["rustic_granite"])
    mon.box((0.0, 0.0, 0.72), (2.65, 0.56, 0.84), p["monument_white"])
    mon.text_3d("上地科技综合楼", (0.0, 0.30, 0.76), 0.25, p["gate_granite"], local_yaw=math.pi, max_width=2.35, bold=True, depth=0.025)
    mon.text_3d("上地科技综合楼", (0.0, -0.30, 0.76), 0.25, p["gate_granite"], local_yaw=0.0, max_width=2.35, bold=True, depth=0.025)

    for d_gate in (30.6, 36.8):
        s4_sc.box((d_gate, -11.35, 0.72), (0.34, 0.38, 1.16), p["gate_granite"])
        s4_sc.box((d_gate, -10.55, 0.98), (0.18, 0.18, 1.68), p["booth_dark"])
        s4_sc.box((d_gate, -10.55, 1.84), (0.32, 0.36, 0.16), p["booth_dark"])
    for ks_b in range(6):
        db_c = 31.1 + (ks_b + 0.5) * 0.86
        s4_sc.box((db_c, -11.35, 1.04), (0.86, 0.06, 0.08), p["boom_red"] if ks_b % 2 == 0 else p["win_frame_w"])


def _build_inno_tower_and_4th_st_green_mesh_courtyard(root, p: dict) -> None:
    ox, oy, _ = ORIGIN
    ix, iy = INNO_CENTER
    inno = root.child((ix - ox, iy - oy, 0.14), math.radians(INNO_YAW_DEG))

    # --- Group 6 Verified 5-Story Pearl-White Aluminum-Panel & Deep-Window R&D Building (`BD_007 H02-CX-F/R` & `H02-TC-R`!) ---
    # Preserves exact `28.0 x 10.0 m` XY footprint (`0` impact on `sd4_fixed` or vehicles), refining Round 04 hard black-and-white blocks:
    #   - Matte pearl off-white aluminum panels (`inno_panel` `#d6dade`) with subtle hairline grey joints (`inno_seam` `#989fa7`) & slate-grey 1F-2F band (`inno_slate_band`),
    #   - True `0.26 m`-deep 3D carved window cavities (`白楼深窗`) with 4-sided light-grey reveals (`inno_reveal`) across South, North, East & West elevations,
    #   - Narrowed SE Vertical Dark-Glass End Band (`端部暗带`: `2.15 m` south x `1.95 m` east return, `x = 11.85..14.00, y = -5.00..-3.05`),
    #     exposing 2 columns of deep-recessed windows + tilted sky-reflecting awning sashes along the receding East elevation (`H02-CX-R` `x/W = 0.72..0.78`!),
    #   - Courtyard east green lawn border (`verge_lawn`) between `inno` east gable and white-lined parking stalls (`Car #09` untouched).
    inno_w, inno_d = 28.0, 10.0
    # Recessed dark interior window core (`0.28 m` inset behind all 4 outer walls so every window opening has true `0.26 m` 3D depth!)
    inno.box((-0.10, 0.0, 7.28), (inno_w - 0.56, inno_d - 0.56, 14.56), p["interior_wall"])

    def _emit_inno_deep_window_y(xc_w: float, xw_w: float, sgn_y: float, z0_w: float, z1_w: float, glass_m: int) -> None:
        zm_w, zh_w = 0.5 * (z0_w + z1_w), z1_w - z0_w
        xa_w, xb_w = xc_w - 0.5 * xw_w, xc_w + 0.5 * xw_w
        # 4-sided `0.24 m`-deep 3D light-grey window reveal jambs, top soffit & bottom sloped sill (`白楼深窗`)
        for x_jb in (xa_w + 0.018, xb_w - 0.018):
            inno.box((x_jb, sgn_y * 4.87, zm_w), (0.036, 0.24, zh_w), p["inno_reveal"])
        inno.box((xc_w, sgn_y * 4.87, z1_w - 0.018), (xw_w, 0.24, 0.036), p["inno_reveal"])
        inno.box((xc_w, sgn_y * 4.88, z0_w + 0.020), (xw_w + 0.04, 0.26, 0.042), p["inno_reveal"])
        # Deeply recessed window glass at `|y| = 4.74` (`0.26 m` deep!) + slender inner metallic sash frame
        inno.quad((xa_w if sgn_y < 0 else xb_w, sgn_y * 4.74, z0_w + 0.03),
                  (xb_w if sgn_y < 0 else xa_w, sgn_y * 4.74, z0_w + 0.03),
                  (xb_w if sgn_y < 0 else xa_w, sgn_y * 4.74, z1_w - 0.03),
                  (xa_w if sgn_y < 0 else xb_w, sgn_y * 4.74, z1_w - 0.03), glass_m)
        inno.box((xc_w, sgn_y * 4.765, z1_w - 0.48), (xw_w - 0.06, 0.03, 0.032), p["inno_seam"])

    def _emit_inno_deep_window_x(yc_w: float, yw_w: float, sgn_x: float, z0_w: float, z1_w: float, glass_m: int) -> None:
        zm_w, zh_w = 0.5 * (z0_w + z1_w), z1_w - z0_w
        ya_w, yb_w = yc_w - 0.5 * yw_w, yc_w + 0.5 * yw_w
        for y_jb in (ya_w + 0.018, yb_w - 0.018):
            inno.box((sgn_x * 13.87, y_jb, zm_w), (0.24, 0.036, zh_w), p["inno_reveal"])
        inno.box((sgn_x * 13.87, yc_w, z1_w - 0.018), (0.24, yw_w, 0.036), p["inno_reveal"])
        inno.box((sgn_x * 13.88, yc_w, z0_w + 0.020), (0.26, yw_w + 0.04, 0.042), p["inno_reveal"])
        inno.quad((sgn_x * 13.74, ya_w if sgn_x > 0 else yb_w, z0_w + 0.03),
                  (sgn_x * 13.74, yb_w if sgn_x > 0 else ya_w, z0_w + 0.03),
                  (sgn_x * 13.74, yb_w if sgn_x > 0 else ya_w, z1_w - 0.03),
                  (sgn_x * 13.74, ya_w if sgn_x > 0 else yb_w, z1_w - 0.03), glass_m)
        inno.box((sgn_x * 13.765, yc_w, z1_w - 0.48), (0.03, yw_w - 0.06, 0.032), p["inno_seam"])

    # SE Narrowed Vertical Dark-Glass End Band (`端部暗带`: `x in [11.85, 14.00], y in [-5.00, -3.05], z = 0.30..14.56 m`, `H02-CX-R` `0.675..0.735`!)
    inno.box((12.91, -4.01, 0.15), (2.20, 2.00, 0.30), p["rustic_granite"])
    inno.box((12.90, -4.00, 7.43), (2.10, 1.90, 14.26), p["office_glass"])
    for zm_se in (2.85, 3.68, 7.32, 10.94, 14.54):
        inno.box((12.92, -4.02, zm_se), (2.16, 1.96, 0.055), p["inno_slate_band"])
    for xm_se in (11.87, 12.93, 13.97):
        inno.box((xm_se, -4.98, 7.43), (0.045, 0.045, 14.26), p["inno_seam"])
    for ym_se in (-4.97, -4.02, -3.07):
        inno.box((13.98, ym_se, 7.43), (0.045, 0.045, 14.26), p["inno_seam"])

    # East Gable Facade (`x = +14.00, y in [-3.05, +5.00]`): Pearl off-white panels + 2 columns of `0.26 m`-deep square windows (`y_c = -1.25, +2.10`)!
    east_y_Span = 5.00 - (-3.05)
    east_y_mid = 0.5 * (-3.05 + 5.00)
    inno.box((13.86, east_y_mid, 0.15), (0.30, east_y_Span + 0.04, 0.30), p["rustic_granite"])
    inno.box((13.88, east_y_mid, 3.265), (0.22, east_y_Span, 0.83), p["inno_slate_band"])
    east_y_edges = [-3.05, -2.02, -0.48, 1.33, 2.87, 5.00]
    east_win_ys = (-1.25, 2.10)
    for idx_ey in range(len(east_y_edges) - 1):
        ya_e, yb_e = east_y_edges[idx_ey], east_y_edges[idx_ey + 1]
        yc_e, yw_e = 0.5 * (ya_e + yb_e), yb_e - ya_e
        is_ew = any(abs(yc_e - wy_e) < 0.20 for wy_e in east_win_ys)
        if not is_ew:
            inno.box((13.87, yc_e, 1.575), (0.26, yw_e, 2.55), p["inno_panel"])
            inno.box((13.87, yc_e, 9.12), (0.26, yw_e, 10.88), p["inno_panel"])
            inno.box((14.002, ya_e, 9.12), (0.006, 0.014, 10.88), p["inno_seam"])
        else:
            inno.box((13.87, yc_e, 0.48), (0.26, yw_e, 0.36), p["inno_panel"])
            inno.box((13.87, yc_e, 2.645), (0.26, yw_e, 0.41), p["inno_panel"])
            _emit_inno_deep_window_x(yc_e, yw_e, 1.0, 0.66, 2.44, p["office_glass"])
            for fi_ei in range(3):
                z_fle = 3.68 + fi_ei * 3.62
                zw0_e, zw1_e = z_fle + 0.94, z_fle + 2.60
                inno.box((13.87, yc_e, 0.5 * (z_fle + zw0_e)), (0.26, yw_e, zw0_e - z_fle), p["inno_panel"])
                inno.box((13.87, yc_e, 0.5 * (zw1_e + z_fle + 3.62)), (0.26, yw_e, (z_fle + 3.62) - zw1_e), p["inno_panel"])
                _emit_inno_deep_window_x(yc_e, yw_e, 1.0, zw0_e, zw1_e, p["office_glass"])
    for zs_ne in (4.62, 6.28, 7.30, 8.24, 9.90, 10.92, 11.86, 13.52):
        inno.box((14.002, east_y_mid, zs_ne), (0.006, east_y_Span - 0.04, 0.014), p["inno_seam"])

    # 1F grounded stone plinth (`z = -0.02..0.30`), 1F-2F medium slate-grey spandrel band (`z = 2.85..3.68 m`) & 7 Deep-Window Columns!
    inno.box((-1.08, 0.0, 0.14), (25.86, inno_d + 0.04, 0.32), p["rustic_granite"])
    inno.box((-1.08, 0.0, 3.265), (25.82, inno_d - 0.04, 0.83), p["inno_slate_band"])
    win_cols_x = (-11.75, -8.65, -5.55, -2.45, 0.65, 6.25, 9.45)
    # Vertical piers between deep-carved window columns + Narrowed East-Mid Vertical Dark-Glass Stair Slot (`x in [2.75, 4.55]`)!
    x_edges = [-14.00, -12.53, -10.97, -9.43, -7.87, -6.33, -4.77, -3.23, -1.67, -0.13, 1.43, 2.75, 4.55, 5.47, 7.03, 8.67, 10.23, 11.85]
    for idx_xe in range(0, len(x_edges) - 1):
        xa_i, xb_i = x_edges[idx_xe], x_edges[idx_xe + 1]
        xc_i, xw_i = 0.5 * (xa_i + xb_i), xb_i - xa_i
        is_win_col = any(abs(xc_i - wx_i) < 0.25 for wx_i in win_cols_x)
        is_stair_slot = abs(xc_i - 3.65) < 0.25
        for sgn_yi in (-1.0, 1.0):
            if sgn_yi > 0 and xa_i >= 11.84:
                continue
            if is_stair_slot:
                for x_sj in (xa_i + 0.02, xb_i - 0.02):
                    inno.box((x_sj, sgn_yi * 4.91, 7.43), (0.04, 0.16, 14.26), p["inno_reveal"])
                inno.quad((xa_i if sgn_yi < 0 else xb_i, sgn_yi * 4.82, 0.30),
                          (xb_i if sgn_yi < 0 else xa_i, sgn_yi * 4.82, 0.30),
                          (xb_i if sgn_yi < 0 else xa_i, sgn_yi * 4.82, 14.56),
                          (xa_i if sgn_yi < 0 else xb_i, sgn_yi * 4.82, 14.56), p["office_glass"])
                inno.box((xc_i, sgn_yi * 4.84, 7.43), (0.045, 0.04, 14.26), p["inno_seam"])
                for zs_st in (3.68, 7.30, 10.92):
                    inno.box((xc_i, sgn_yi * 4.84, zs_st), (xw_i, 0.04, 0.05), p["inno_slate_band"])
            elif not is_win_col:
                # Full-height matte pearl-white aluminum pier (`0.26 m` deep) with subtle grey vertical joint
                inno.box((xc_i, sgn_yi * 4.87, 1.575), (xw_i, 0.26, 2.55), p["inno_panel"])
                inno.box((xc_i, sgn_yi * 4.87, 9.12), (xw_i, 0.26, 10.88), p["inno_panel"])
                inno.box((xa_i, sgn_yi * 5.002, 9.12), (0.014, 0.006, 10.88), p["inno_seam"])
            else:
                # True `0.26 m`-deep punched square window column (`1F` + `2F, 3F, 4F`)
                inno.box((xc_i, sgn_yi * 4.87, 0.48), (xw_i, 0.26, 0.36), p["inno_panel"])
                inno.box((xc_i, sgn_yi * 4.87, 2.645), (xw_i, 0.26, 0.41), p["inno_panel"])
                _emit_inno_deep_window_y(xc_i, xw_i, sgn_yi, 0.66, 2.44, p["office_glass"])
                for fi_in in range(3):
                    z_fl = 3.68 + fi_in * 3.62
                    zw0_i, zw1_i = z_fl + 0.94, z_fl + 2.60
                    inno.box((xc_i, sgn_yi * 4.87, 0.5 * (z_fl + zw0_i)), (xw_i, 0.26, zw0_i - z_fl), p["inno_panel"])
                    inno.box((xc_i, sgn_yi * 4.87, 0.5 * (zw1_i + z_fl + 3.62)), (xw_i, 0.26, (z_fl + 3.62) - zw1_i), p["inno_panel"])
                    _emit_inno_deep_window_y(xc_i, xw_i, sgn_yi, zw0_i, zw1_i, p["office_glass"])
    # North-East strip (`x = 11.85..14.00, y = +4.87`) closing NE corner cleanly
    inno.box((12.925, 4.87, 1.575), (2.15, 0.26, 2.55), p["inno_panel"])
    inno.box((12.925, 4.87, 9.12), (2.15, 0.26, 10.88), p["inno_panel"])

    # Hairline grey horizontal panel joints (`inno_seam`) + West Gable (`x = -14.00`) `0.26 m`-deep punched windows
    for zs_in in (4.62, 6.28, 7.30, 8.24, 9.90, 10.92, 11.86, 13.52):
        inno.box((-1.08, -5.002, zs_in), (25.84, 0.006, 0.014), p["inno_seam"])
        inno.box((0.0, 5.002, zs_in), (27.96, 0.006, 0.014), p["inno_seam"])
    west_y_edges = [-5.00, -3.08, -1.52, 1.52, 3.08, 5.00]
    for idx_wy2 in range(len(west_y_edges) - 1):
        ya_w2, yb_w2 = west_y_edges[idx_wy2], west_y_edges[idx_wy2 + 1]
        yc_w2, yw_w2 = 0.5 * (ya_w2 + yb_w2), yb_w2 - ya_w2
        if abs(abs(yc_w2) - 2.30) > 0.25:
            inno.box((-13.87, yc_w2, 1.575), (0.26, yw_w2, 2.55), p["inno_panel"])
            inno.box((-13.87, yc_w2, 9.12), (0.26, yw_w2, 10.88), p["inno_panel"])
        else:
            inno.box((-13.87, yc_w2, 1.575), (0.26, yw_w2, 2.55), p["inno_panel"])
            for fi_wi in range(3):
                z_flw = 3.68 + fi_wi * 3.62
                zw0_w, zw1_w = z_flw + 0.94, z_flw + 2.60
                inno.box((-13.87, yc_w2, 0.5 * (z_flw + zw0_w)), (0.26, yw_w2, zw0_w - z_flw), p["inno_panel"])
                inno.box((-13.87, yc_w2, 0.5 * (zw1_w + z_flw + 3.62)), (0.26, yw_w2, (z_flw + 3.62) - zw1_w), p["inno_panel"])
                _emit_inno_deep_window_x(yc_w2, yw_w2, -1.0, zw0_w, zw1_w, p["office_glass"])

    # Subtle tilted-out top-hung awning window sashes (`上悬外推开启窗扇`, South + East elevations per `H02-CX-R`!)
    for ax_aw, ay_aw, az_aw, ayaw_deg in (
        (6.25, -4.82, 8.82, 0.0),
        (9.45, -4.82, 8.82, 0.0),
        (12.92, -4.98, 8.82, 0.0),
        (13.84, -1.25, 8.82, 90.0),
        (13.84, 2.10, 8.82, 90.0),
        (-2.45, -4.82, 12.44, 0.0),
    ):
        aw_c = inno.child((ax_aw, ay_aw, az_aw), math.radians(ayaw_deg))
        aw_c.beam((0.0, -0.02, 0.58), (0.0, -0.24, -0.48), 1.42, 0.036, p["sky_curtain"])
        aw_c.beam((0.0, -0.24, -0.48), (0.0, -0.26, -0.50), 1.48, 0.045, p["alu_silver"])

    # Cantilevered 2F South Outdoor AC Platform Slab & 3 White Split-AC Units (`visible in BOTH H02-CX-F & H02-CX-R`!)
    inno.box((3.65, -5.66, 4.00), (4.40, 1.34, 0.14), p["inno_panel"])
    inno.box((3.65, -5.66, 3.91), (4.28, 1.24, 0.05), p["inno_slate_band"])
    for dx_aci in (-1.36, 0.0, 1.36):
        inno.box((3.65 + dx_aci, -5.56, 4.40), (0.84, 0.36, 0.60), p["portal_white"])
        inno.cylinder((3.77 + dx_aci, -5.75, 4.40), (3.77 + dx_aci, -5.72, 4.40), 0.17, p["booth_dark"], 10)

    # 5F Top Continuous Flush Reflective Glass Curtain Band (`z = 14.56..17.68 m`) with slender silver-grey mullions + Silver Coping (`18.02 m`)
    inno.box((0.0, 0.0, 16.12), (inno_w - 0.18, inno_d - 0.18, 3.12), p["sky_curtain"])
    for kx_5i in range(-7, 8):
        inno.box((kx_5i * 1.98, -4.93, 16.12), (0.045, 0.06, 3.12), p["inno_seam"])
        inno.box((kx_5i * 1.98, 4.93, 16.12), (0.045, 0.06, 3.12), p["inno_seam"])
    for ky_5e in (-3.0, -1.0, 1.0, 3.0):
        inno.box((13.93, ky_5e, 16.12), (0.06, 0.045, 3.12), p["inno_seam"])
    for z_5b in (14.59, 16.14, 17.64):
        inno.box((0.0, 0.0, z_5b), (inno_w - 0.08, inno_d - 0.08, 0.065), p["inno_slate_band"])
    inno.box((0.0, 0.0, 17.85), (inno_w + 0.16, inno_d + 0.16, 0.34), p["inno_panel"])
    inno.box((-0.8, 0.4, 19.12), (9.6, 5.2, 2.20), p["portal_white"])
    inno.box((-0.8, 0.4, 20.28), (9.8, 5.4, 0.14), p["inno_panel"])

    # 1F South-West Recessed Office Entrance Canopy
    inno.box((-5.55, -5.62, 0.04), (5.2, 1.44, 0.10), p["rustic_granite"])
    inno.box((-5.55, -5.18, 1.50), (4.5, 0.52, 2.90), p["inno_slate_band"])
    inno.box((-5.55, -5.76, 3.02), (5.0, 1.64, 0.16), p["inno_slate_band"])
    inno.box((-5.55, -5.76, 3.12), (4.85, 1.52, 0.05), p["inox"])
    for dx_g in (-6.75, -5.55, -4.35):
        inno.quad((dx_g - 0.52, -5.44, 0.10), (dx_g + 0.52, -5.44, 0.10),
                  (dx_g + 0.52, -5.44, 2.84), (dx_g - 0.52, -5.44, 2.84), p["shop_glass"])

    # 4th St North Continuous Concrete-Plinth + Dark-Green Wire-Mesh Low Wall (`H02-CX-F` left & `H02-CX-R` right `x/W = 0.50..1.00`!)
    # Group 6 verified (`H02-CX-R.png` & `04/agent6/notes/group5_H02_5th_reuses_CX.md`): `H02-CX` sits on Shangdi 4th St east section,
    # and the north-side concrete-plinth + green wire-mesh fence runs 100% CONTINUOUSLY past the east surface parking lot with ZERO vehicle gate on 4th St!
    _green_mesh_low_wall_world(
        root,
        p,
        [(-13068.6, 14106.5), (-13049.5, 14063.1), (-13000.25, 14084.10)],
    )
    cx_hedge = LineString([(-13067.8, 14106.2), (-13049.0, 14064.0), (-13022.5, 14075.3)]).buffer(0.32, cap_style=2)
    _emit_poly(root, cx_hedge, 0.142, 0.68, p["hedge_green"])
    # Enclosed east surface parking court pavement, east-gable green lawn border (`H02-CX-R` `x/W = 0.75..0.80`) & white stall lines!
    cx_east_lawn = Polygon([(-13022.4, 14080.8), (-13018.8, 14082.3), (-13024.0, 14095.2), (-13027.5, 14093.7)])
    _emit_poly(root, cx_east_lawn, 0.140, 0.175, p["verge_lawn"])
    _emit_poly(root, cx_east_lawn.exterior.buffer(0.08), 0.140, 0.185, p["rustic_granite"])
    cx_lot_poly = Polygon([(-13018.6, 14077.2), (-13000.4, 14085.0), (-13004.5, 14098.5), (-13023.8, 14090.3)])
    _emit_poly(root, cx_lot_poly, 0.140, 0.146, p["driveway_asph"])
    s4_lot_yaw = math.atan2(14084.10 - 14063.1, -13000.25 - (-13049.5))
    lot_sc = root.child((-13018.4 - ox, 14078.1 - oy, 0.147), s4_lot_yaw)
    for ks_st in range(6):
        lot_sc.box((2.0 + ks_st * 2.65, 2.55, 0.002), (0.11, 4.60, 0.004), p["portal_white"])
    lot_sc.box((8.65, 4.85, 0.002), (13.60, 0.11, 0.004), p["portal_white"])

    w915_poly = Polygon([
        (-13072.38, 14142.43), (-13060.92, 14119.17), (-13032.29, 14131.02), (-13017.17, 14096.14),
        (-12957.17, 14122.36), (-12967.71, 14145.85), (-12996.79, 14133.77), (-13011.91, 14168.65),
    ])
    _emit_poly(root, w915_poly, 0.14, 1.10, p["rustic_granite"])
    _emit_poly(root, w915_poly.buffer(-0.22), 1.10, 3.00, p["office_glass"])
    _emit_poly(root, w915_poly, 3.00, 4.10, p["inno_slate_band"])
    for fi_g in range(3):
        zfg = 4.10 + fi_g * 3.60
        _emit_poly(root, w915_poly, zfg, zfg + 1.12, p["inno_panel"])
        _emit_poly(root, w915_poly.buffer(-0.22), zfg + 1.12, zfg + 2.98, p["office_glass"])
        _emit_poly(root, w915_poly, zfg + 2.98, zfg + 3.60, p["inno_panel"])
    _emit_poly(root, w915_poly.buffer(-0.24), 14.90, 17.30, p["sky_curtain"])
    _emit_poly(root, w915_poly, 17.30, 17.68, p["inno_panel"])
    sw_corner_atr = Point(-13017.17, 14096.14).buffer(2.4).intersection(w915_poly.buffer(0.05))
    _emit_poly(root, sw_corner_atr, 0.14, 17.40, p["office_glass"])
    # Vertical window-pier pilasters across ALL visible west/south facades of `w915_poly` (eliminating horizontal zebra bands in `Test03_H02_CX_R` & `Eval_CY_Road`!)
    w915_edges = list(w915_poly.exterior.coords)
    for (wx0, wy0), (wx1, wy1) in zip(w915_edges, w915_edges[1:]):
        elen = math.hypot(wx1 - wx0, wy1 - wy0)
        if elen < 6.0:
            continue
        eyaw = math.atan2(wy1 - wy0, wx1 - wx0)
        esc = root.child((wx0 - ox, wy0 - oy, 0.14), eyaw)
        np_w = max(2, int(round(elen / 3.90)))
        stp_w = elen / np_w
        for kp_w in range(1, np_w):
            sx_p = kp_w * stp_w
            px_w = wx0 + (sx_p / elen) * (wx1 - wx0)
            if px_w <= -13000.45:
                esc.box((sx_p, 0.11, 7.60), (1.16, 0.24, 14.65), p["inno_panel"])
                esc.box((sx_p - 0.5 * stp_w, 0.18, 9.40), (0.06, 0.08, 13.60), p["inno_seam"])
    s4_yaw = math.atan2(14122.36 - 14096.14, -12957.17 - (-13017.17))
    w_sc = root.child((-13017.17 - ox, 14096.14 - oy, 0.14), s4_yaw)
    w_sc.box((7.5, -0.95, 3.85), (5.2, 1.85, 0.14), p["inno_panel"])

    _build_south_4th_st_tech_complex(root, p)

    # Chuangye Rd x Shangdi 5th St West/East Street Corners, Fence Terminal End-Piers & Campus Entrances (`P14`: `Route_01` & `Test03_Chuangye_Gate`)
    _fence_run_world(root, p, -13000.5, 14259.5, -13037.5, 14341.0, gate_t=(21.0, 29.0), gate_title="创业研发园")
    # Connect 5th St North-East fence end `pt5(131.4, 9.40)` & South-East fence end `pt5(134.4, -15.0)` cleanly to Chuangye Rd corner piers!
    ne_5c = pt5(131.4, 9.40)
    _fence_run_world(root, p, ne_5c[0], ne_5c[1], -13054.8, 14394.2)
    _fence_run_world(root, p, -13054.8, 14394.2, -13066.5, 14420.5)
    se_5c = pt5(134.4, -15.00)
    _fence_run_world(root, p, se_5c[0], se_5c[1], -13037.5, 14341.0)
    cy_west_hedge = unary_union([
        LineString([ne_5c, (-13054.8, 14394.2), (-13066.5, 14420.5)]).buffer(0.36, cap_style=2),
        LineString([se_5c, (-13037.5, 14341.0), (-13028.0, 14320.0)]).buffer(0.36, cap_style=2),
    ])
    _emit_poly(root, cy_west_hedge, 0.142, 0.86, p["hedge_green"])
    _lobby_entrance_canopy(root, p, -13004.8, 14201.8, -65.5, width=5.8)
    _lobby_entrance_canopy(root, p, -13026.5, 14249.8, -65.5, width=5.8)
    _lobby_entrance_canopy(root, p, -13015.0, 14409.5, -156.9, width=6.4)
    _lobby_entrance_canopy(root, p, -13001.5, 14364.5, 114.5, width=6.0)


def _build_6th_st_corner_fences_and_buildings(root, p: dict, keepout) -> None:
    """`BD_010 H02-LJ-F/R`: Articulated North-Side Glass Corner Towers (`弘源首著大厦`, `上地研华科技大厦`) + SE `自主创新大厦`."""
    ox, oy, _ = ORIGIN
    sd6_yaw = math.atan2(14597.5 - 14557.2, -13352.0 - (-13440.7))

    # 1. NW Corner Glass Curtain-Wall Landmark `弘源首著大厦` (`w910718286`, `P12` calibrated on `H02-LJ-F` / `Q36-GL-F`!)
    #    - Open pedestrian bollard plaza (`zero perimeter fence on NW corner!`),
    #    - 8F bright-white outer architectural portal frame + projecting SE white vertical signage wing (`弘源首著大厦` + 4 open top parapet slots + white Info Rd facade with recessed horizontal dark-blue ribbon windows),
    #    - Deeply recessed (`1.55 m`) sky-blue reflective glass curtain wall (`z = 4.65..27.8 m`) above 1F dark colonnade (`z = 0..4.60 m`) & festive red columns!
    hy_core = Polygon([
        (-13448.0, 14580.0), (-13438.5, 14560.0), (-13360.0, 14595.8),
        (-13370.5, 14620.5), (-13437.0, 14590.5),
    ]).difference(keepout)
    _emit_poly(root, hy_core, 0.14, 4.60, p["interior_wall"])
    _emit_poly(root, hy_core, 4.60, 27.90, p["portal_white"])
    _emit_poly(root, hy_core.buffer(0.12), 27.90, 28.90, p["portal_white"])

    # Local frame anchored at SE corner `(-13351.5, 14597.6)` (`+X` = ENE toward Info Rd, `+Y` = NNW along Info Rd, `-Y` = SSE toward 6th St!)
    hy_sc = root.child((-13351.5 - ox, 14597.6 - oy, 0.14), sd6_yaw)
    # A) Projecting SE White Vertical Signage Wing (`x in [-7.6, 0.0], y in [0.0, 25.6], z = 0..29.4 m`)
    hy_sc.box((-3.80, 12.80, 2.30), (7.30, 25.20, 4.60), p["dark_band"])
    hy_sc.box((-3.80, 12.80, 16.20), (7.60, 25.60, 23.20), p["portal_white"])
    # Top parapet crown (`z = 27.8..29.5 m`) with 4 true 3D open sky-slots along east Information Rd edge (`H02-LJ-F` upper-left!)
    hy_sc.box((-3.80, 12.80, 28.05), (7.64, 25.64, 0.50), p["portal_white"])
    hy_sc.box((-3.80, 12.80, 29.32), (7.72, 25.72, 0.36), p["portal_white"])
    hy_sc.box((-3.80, 0.55, 28.72), (7.64, 1.10, 0.90), p["portal_white"])
    hy_sc.box((-7.10, 12.80, 28.72), (1.00, 25.60, 0.90), p["portal_white"])
    for yp_sl in (1.40, 7.20, 13.00, 18.80, 24.60):
        hy_sc.box((-0.38, yp_sl, 28.72), (0.76, 1.80, 0.90), p["portal_white"])
    # East Information Rd elevation of SE white wing (`x = +0.03`: white spandrels + 5 recessed dark-blue horizontal window bands!)
    for fi_he in range(5):
        z0_e = 5.45 + fi_he * 4.25
        hy_sc.quad((0.03, 2.10, z0_e), (0.03, 23.80, z0_e), (0.03, 23.80, z0_e + 2.25), (0.03, 2.10, z0_e + 2.25), p["sky_curtain"])
        hy_sc.box((0.05, 12.95, z0_e + 1.55), (0.06, 21.70, 0.07), p["alu_silver"])
        for ym_he in range(5, 23, 4):
            hy_sc.box((0.05, float(ym_he), z0_e + 1.12), (0.06, 0.08, 2.25), p["alu_silver"])
    # Vertical building signage `弘源首著大厦` on south face of SE white pier (`y = -0.04, x = -5.35, z = 25.6 -> 18.8 m`)
    for idx_ch, ch in enumerate("弘源首著大厦"):
        hy_sc.text_3d(ch, (-5.35, -0.06, 25.6 - idx_ch * 1.32), 0.76, p["booth_dark"], local_yaw=0.0, max_width=1.25, bold=True, depth=0.05)

    # B) Bold White Outer Portal Frame (`West Pier x = -50.5..-44.8 + Top Beam z = 27.8..29.5`) & 1.55 m Recessed Sky-Blue Curtain Wall!
    hy_sc.box((-47.65, 2.10, 14.75), (5.70, 4.40, 29.50), p["portal_white"])
    hy_sc.box((-26.20, 0.85, 28.65), (37.60, 1.90, 1.70), p["portal_white"])
    y_cw = 1.55
    for kx_m in range(10):
        xm = -44.6 + kx_m * 4.10
        hy_sc.box((xm, y_cw - 0.06, 16.20), (0.14, 0.16, 23.10), p["alu_silver"])
    for fi_hg in range(7):
        z0_g = 4.65 + fi_hg * 3.28
        z1_g = z0_g + 2.92
        hy_sc.box((-26.20, y_cw - 0.06, z1_g + 0.18), (37.40, 0.18, 0.34), p["alu_silver"])
        hy_sc.box((-26.20, y_cw - 0.05, z0_g + 2.15), (37.40, 0.10, 0.07), p["alu_silver"])
        hy_sc.quad((-44.8, y_cw, z0_g), (-7.6, y_cw, z0_g), (-7.6, y_cw, z1_g), (-44.8, y_cw, z1_g), p["sky_curtain"])

    # C) 1F Recessed Dark Glass Colonnade (`z = 0..4.60 m`), Sealed Colonnade Ceiling Soffit, Projecting Canopy & Grounded Red Column Wraps!
    hy_sc.quad((-44.6, 2.45, 0.15), (-7.6, 2.45, 0.15), (-7.6, 2.45, 4.40), (-44.6, 2.45, 4.40), p["office_glass"])
    hy_sc.box((-26.20, 1.65, 4.44), (37.80, 2.10, 0.16), p["booth_soffit"])
    hy_sc.box((-26.20, 0.45, 4.48), (37.80, 2.40, 0.24), p["booth_dark"])
    hy_sc.box((-26.20, 0.45, 4.62), (38.00, 2.48, 0.08), p["alu_silver"])
    for kx_col in range(6):
        xc_c = -42.4 + kx_col * 6.50
        hy_sc.cylinder((xc_c, 0.65, 0.00), (xc_c, 0.65, 0.18), 0.39, p["haohai_base"], 12)
        hy_sc.cylinder((xc_c, 0.65, 0.18), (xc_c, 0.65, 4.40), 0.32, p["tone1"], 12)

    # 2. NE Corner Stepped White & Mint-Glass Landmark `上地研华科技大厦` (`w910718288`, `P12` calibrated on `H02-LJ-F` & `H02-LJ-R`!)
    yh_poly = Polygon([
        (-13302.0, 14668.0), (-13290.3, 14665.2), (-13278.0, 14626.5),
        (-13245.0, 14641.0), (-13262.0, 14682.0),
    ]).difference(keepout)
    # 1F recessed dark granite & glass plinth (`基座高度 z = 0.14..4.34 m`, not solid white wall!)
    _emit_poly(root, yh_poly.buffer(-0.35), 0.14, 4.34, p["haohai_base"])
    _emit_poly(root, yh_poly.buffer(-0.18), 0.60, 3.95, p["office_glass"])
    _emit_poly(root, yh_poly, 3.95, 4.34, p["portal_white"])
    for fi_y in range(6):
        zfy = 4.34 + fi_y * 3.50
        _emit_poly(root, yh_poly, zfy, zfy + 1.12, p["portal_white"])
        _emit_poly(root, yh_poly.buffer(-0.22), zfy + 1.12, zfy + 3.24, p["mint_curtain"])
        _emit_poly(root, yh_poly, zfy + 3.24, zfy + 3.50, p["portal_white"])
    _emit_poly(root, yh_poly, 25.34, 26.20, p["portal_white"])

    # Prominent SW Corner Vertical Glass Curtain-Wall Tower Shaft (`z = 0..30.6 m`, clean white portal crown with ZERO fake black top box!)
    yh_sc = root.child((-13279.0 - ox, 14627.5 - oy, 0.14), sd6_yaw)
    yh_sc.box((4.20, 5.20, 2.10), (10.60, 10.00, 4.20), p["haohai_base"])
    yh_sc.box((4.20, 5.20, 17.30), (11.20, 10.60, 26.20), p["portal_white"])
    # Clean white architectural portal frame top (`z = 28.6..30.8 m`) with recessed pale-mint curtain glass rising to `z = 28.6 m`!
    yh_sc.quad((0.30, -0.14, 4.20), (8.10, -0.14, 4.20), (8.10, -0.14, 28.60), (0.30, -0.14, 28.60), p["mint_curtain"])
    yh_sc.quad((-1.42, 9.00, 4.20), (-1.42, 1.20, 4.20), (-1.42, 1.20, 28.60), (-1.42, 9.00, 28.60), p["mint_curtain"])
    for xm_yv in (0.35, 2.92, 5.48, 8.05):
        yh_sc.box((xm_yv, -0.18, 16.40), (0.20, 0.12, 24.40), p["portal_white"])
    for ym_yv in (1.25, 3.82, 6.38, 8.95):
        yh_sc.box((-1.46, ym_yv, 16.40), (0.12, 0.20, 24.40), p["portal_white"])
    for kz_ym in range(7):
        zm_y = 4.20 + kz_ym * 4.06
        yh_sc.box((4.20, -0.17, zm_y), (7.90, 0.10, 0.18), p["alu_silver"])
        yh_sc.box((-1.45, 5.10, zm_y), (0.10, 7.80, 0.18), p["alu_silver"])
    # Curved/faceted West Curtain-Wall Wing along Information Rd (`visible on left of reverse H02-LJ-R` `x/W = 0.15..0.38`!)
    yh_arc = Point(-13290.5, 14651.5).buffer(7.2, quad_segs=10).intersection(yh_poly.buffer(2.4)).difference(keepout)
    _emit_poly(root, yh_arc.buffer(-0.30), 0.14, 4.30, p["haohai_base"])
    _emit_poly(root, yh_arc, 4.30, 24.60, p["sky_curtain"])
    for kz_ya in range(6):
        _emit_poly(root, yh_arc.buffer(0.06), 4.30 + kz_ya * 3.40, 4.52 + kz_ya * 3.40, p["alu_silver"])
    _emit_poly(root, yh_arc.buffer(0.10), 24.60, 25.40, p["portal_white"])
    _lobby_entrance_canopy(root, p, -13274.5, 14624.0, math.degrees(sd6_yaw), width=6.8)

    # 3. SE Corner White-Framed & Curved Deep-Blue Louvered Curtain-Wall Building `自主创新大厦` / CPECC (`Q36-LT-F/R` verified!)
    #    Stage 2B (`g02_curtain02`): Complete architectural articulation after Stage 2A (`g02_mass01`) silhouette verification:
    #      - `5.7 m` outer roadside grass verge (`u = 13.18..18.85 m`) + `19-21 m` SE corner triangular pine grove,
    #      - NW semi-cylindrical deep-blue glass drum (`R = 7.60 m`) with radial mullions, horizontal louver rings & curved white stone parapet crown,
    #      - North 6th-St white-stone-framed wing with 4 recessed horizontal blue window bands + West white stone pier with narrow vertical blue-glass slot,
    #      - West 5F deep-blue curtain-wall wing + `R = 4.80 m` 14-segment curved SW corner wrapped by 20 continuous horizontal silver-blue sunshade louvers,
    #      - Tall stepped white stone 6F rooftop crown (`Z = 19.9..25.1 m`),
    #      - Low-stone-plinth white vertical-picket fence, square white-capped end-pier, curved white stone entrance wall, oblique throat hedge,
    #        sky-blue steel portal canopy, dark-blue glass guardhouse, boom barrier, and 5F white punched-window SE courtyard annex.
    p6_ox, p6_oy = -13301.50, 14592.70
    ne6_x, ne6_y = 0.91160, 0.41108
    ss6_x, ss6_y = 0.41108, -0.91160
    yaw6_s = math.atan2(ss6_y, ss6_x)   # SSE along Information Rd
    yaw6_e = math.atan2(ne6_y, ne6_x)   # ENE along Shangdi 6th St

    def _w6(u_e: float, s_s: float) -> tuple[float, float]:
        return (p6_ox + u_e * ne6_x + s_s * ss6_x, p6_oy + u_e * ne6_y + s_s * ss6_y)

    # A) Outer Roadside Grass Verge (`u = 13.18..18.85 m`, `5.67 m` wide between frozen red-brick sidewalk `u=13.10` and white fence `u=18.95`)
    se_grass_poly = Polygon([_w6(13.18, 15.5), _w6(18.85, 15.5), _w6(18.85, 76.5), _w6(13.18, 76.5)]).difference(keepout)
    _emit_poly(root, se_grass_poly, 0.140, 0.146, p["verge_lawn"])

    # B1) North Wing along Shangdi 6th St (`u = 33.8..54.6 m, s = 22.5..38.8 m`): White Stone Frame + 4 Recessed Dark-Blue Window Bands (`Q36-LT-R` left-of-drum!)
    zz_north_poly = Polygon([_w6(33.8, 22.5), _w6(54.6, 22.5), _w6(54.6, 38.8), _w6(33.8, 38.8)]).difference(keepout)
    _emit_poly(root, zz_north_poly, 0.14, 0.72, p["rustic_granite"])
    _emit_poly(root, zz_north_poly.buffer(-0.24), 0.72, 4.05, p["office_glass"])
    _emit_poly(root, zz_north_poly, 4.05, 5.15, p["portal_white"])
    for fi_zn in range(4):
        z0_zn = 5.15 + fi_zn * 3.65
        _emit_poly(root, zz_north_poly.buffer(-0.24), z0_zn, z0_zn + 2.26, p["cpe_deep_blue"])
        _emit_poly(root, zz_north_poly, z0_zn + 2.26, z0_zn + 3.65, p["portal_white"])
    _emit_poly(root, zz_north_poly, 19.75, 23.42, p["portal_white"])
    _emit_poly(root, zz_north_poly.buffer(0.12), 23.42, 23.70, p["cream_trim"])
    # Vertical mullions & dry-hung stone piers on North Wing (`u = 33.8..54.6, s = 22.5`)
    nw_sc = root.child((_w6(35.8, 22.5)[0] - ox, _w6(35.8, 22.5)[1] - oy, 0.14), yaw6_e)
    for ku_nm in range(5):
        nw_sc.box((2.8 + ku_nm * 3.35, -0.10, 12.30), (0.11, 0.14, 14.40), p["cpe_louver_blue"])
    for ua_np, ub_np in ((32.4, 36.2), (51.8, 54.6)):
        np_poly = Polygon([_w6(ua_np, 22.32), _w6(ub_np, 22.32), _w6(ub_np, 26.0), _w6(ua_np, 26.0)]).difference(keepout)
        _emit_poly(root, np_poly, 0.14, 23.70, p["portal_white"])

    # B2) NW Semi-Cylindrical Corner Drum (`center = _w6(31.55, 30.65), R = 8.15 m`, smooth tangent junction to North Wing `s=22.50`
    #     and proud `0.85 m` west of White Transition Pier `u=24.25` so full `8-9%` curved drum exposes in BOTH `Q36-LT-F` & `Q36-LT-R`!)
    r_nw = 8.15
    dc_x, dc_y = _w6(31.55, 30.65)
    drum_sc = root.child((dc_x - ox, dc_y - oy, 0.14), yaw6_e)
    zz_drum_poly = Point(dc_x, dc_y).buffer(r_nw, quad_segs=28).difference(keepout)
    _emit_poly(root, zz_drum_poly, 0.14, 0.68, p["rustic_granite"])
    _emit_poly(root, zz_drum_poly.buffer(-0.26), 0.68, 4.02, p["office_glass"])
    _emit_poly(root, zz_drum_poly, 4.02, 4.32, p["cpe_louver_blue"])
    _emit_poly(root, zz_drum_poly.buffer(-0.08), 4.32, 19.82, p["cpe_deep_blue"])
    # True 3D structural division on NW Drum (`4` floor spandrel bands + `16` horizontal louver rings + `15` radial vertical mullions — zero saturation hack!)
    for kz_dr in range(20):
        z_dr = 4.55 + kz_dr * 0.78
        is_fl = (kz_dr % 5 == 0)
        _emit_poly(root, zz_drum_poly.buffer(0.06 if is_fl else 0.025), z_dr, z_dr + (0.18 if is_fl else 0.070),
                   p["dark_band"] if is_fl else p["cpe_louver_blue"])
    for ka_dm in range(15):
        ang_dm = math.radians(82.0 + ka_dm * 8.6)
        dm_c = drum_sc.child(((r_nw - 0.04) * math.cos(ang_dm), (r_nw - 0.04) * math.sin(ang_dm), 0.0), ang_dm)
        dm_c.box((0.0, 0.0, 10.15), (0.13, 0.085, 19.15), p["cpe_louver_blue"])
        if ka_dm % 3 == 0:
            dm_c.box((-0.24, 0.0, 2.00), (0.36, 0.36, 3.85), p["haohai_base"])
    # Curved White Stone Top Parapet Crown (`z = 19.82..23.70 m`) with stepped drip moldings & dry-hung stone vertical joints
    _emit_poly(root, zz_drum_poly.buffer(0.11), 19.82, 23.52, p["portal_white"])
    _emit_poly(root, zz_drum_poly.buffer(0.19), 19.82, 20.10, p["cream_trim"])
    _emit_poly(root, zz_drum_poly.buffer(0.20), 23.45, 23.72, p["cream_trim"])
    for ka_st in range(11):
        ang_st = math.radians(85.0 + ka_st * 11.5)
        st_c = drum_sc.child(((r_nw + 0.12) * math.cos(ang_st), (r_nw + 0.12) * math.sin(ang_st), 0.0), ang_st)
        st_c.box((0.0, 0.0, 21.78), (0.03, 0.03, 3.30), p["cream_trim"])
    for ka_tx in range(7):
        ang_tx = math.radians(114.0 + ka_tx * 8.0)
        tx_c = drum_sc.child(((r_nw + 0.14) * math.cos(ang_tx), (r_nw + 0.14) * math.sin(ang_tx), 0.0), ang_tx)
        tx_c.box((0.0, 0.0, 21.82), (0.06, 0.58, 0.52), p["booth_dark"])
        tx_c.box((0.0, 0.0, 21.12), (0.04, 0.64, 0.16), p["campus_grey"])

    # B3) West White Stone Transition Pier (`u = 24.25..28.30, s = 34.1..40.0 m`, beveled north shoulder so it never pinches the curved drum!)
    wp_north_pier = Polygon([
        _w6(24.75, 33.85), _w6(28.35, 33.85), _w6(28.35, 36.15), _w6(24.22, 36.15), _w6(24.22, 34.65),
    ]).difference(keepout)
    wp_south_pier = Polygon([
        _w6(24.22, 37.95), _w6(28.35, 37.95), _w6(28.35, 40.05), _w6(24.22, 40.05),
    ]).difference(keepout)
    for wp_p in (wp_north_pier, wp_south_pier):
        _emit_poly(root, wp_p, 0.14, 0.68, p["rustic_granite"])
        _emit_poly(root, wp_p, 0.68, 23.68, p["portal_white"])
        _emit_poly(root, wp_p.buffer(0.06), 23.45, 23.72, p["cream_trim"])
    wp_top_bridge = Polygon([_w6(24.22, 36.05), _w6(28.35, 36.05), _w6(28.35, 38.05), _w6(24.22, 38.05)]).difference(keepout)
    _emit_poly(root, wp_top_bridge, 0.14, 0.68, p["rustic_granite"])
    _emit_poly(root, wp_top_bridge, 20.30, 23.68, p["portal_white"])
    slot_poly = Polygon([_w6(24.58, 36.12), _w6(27.95, 36.12), _w6(27.95, 37.98), _w6(24.58, 37.98)]).difference(keepout)
    _emit_poly(root, slot_poly, 0.68, 20.30, p["cpe_deep_blue"])
    for kz_sl in range(12):
        z_sl = 2.10 + kz_sl * 1.52
        _emit_poly(root, Polygon([_w6(24.46, 36.18), _w6(24.68, 36.18), _w6(24.68, 37.92), _w6(24.46, 37.92)]), z_sl, z_sl + 0.085, p["cpe_louver_blue"])

    # B4) West 5F Deep-Blue Curtain-Wall Wing (`u = 24.20..54.00 m, s = 39.95..78.10 m`) + Smooth 18-Segment `R = 5.40 m` Curved SW Corner
    #     & Full South Return Louver Side-Elevation (`横向百叶侧面`, `u = 29.60..48.60 m` at `s = 78.10 m` + white stone SE end pilaster!)
    r_sw = 5.40
    sw_cx_u, sw_cy_s = 29.60, 72.70
    sw_arc_pts = [
        _w6(sw_cx_u - r_sw * math.cos(math.radians(a_deg)), sw_cy_s + r_sw * math.sin(math.radians(a_deg)))
        for a_deg in range(0, 95, 5)
    ]
    zz_west_poly = Polygon(
        [_w6(28.1, 38.8), _w6(54.0, 38.8), _w6(54.0, 78.10), _w6(sw_cx_u, 78.10)]
        + list(reversed(sw_arc_pts))
        + [_w6(24.20, 39.95), _w6(28.1, 39.95)]
    ).difference(keepout)
    _emit_poly(root, zz_west_poly, 0.14, 0.68, p["rustic_granite"])
    _emit_poly(root, zz_west_poly.buffer(-0.56), 0.68, 19.85, p["interior_wall"])
    _emit_poly(root, zz_west_poly.buffer(-0.24), 0.68, 4.00, p["office_glass"])
    _emit_poly(root, zz_west_poly.buffer(-0.04), 4.00, 19.85, p["cpe_deep_blue"])
    # Curved 5F White Stone Eave Fascia Band (`白框顶冠下檐 z = 19.85..20.52 m`, matching exact `R = 5.40 m` SW curve!)
    _emit_poly(root, zz_west_poly.buffer(0.10), 19.85, 20.44, p["portal_white"])
    _emit_poly(root, zz_west_poly.buffer(0.17), 20.44, 20.56, p["cream_trim"])
    # White stone south-east return end-pilaster closing the south louver return cleanly (`u = 48.6..54.1, s = 74.6..78.22 m`)
    se_ret_pier = Polygon([_w6(48.6, 74.6), _w6(54.1, 74.6), _w6(54.1, 78.22), _w6(48.6, 78.22)]).difference(keepout)
    _emit_poly(root, se_ret_pier, 0.14, 23.68, p["portal_white"])

    # 24 Continuous Horizontal Sunshade Louver Blades (`深蓝横百叶 + 横向百叶侧面支架`, `z = 4.18..19.59 m`, wrapping West -> Curved SW -> South return!)
    louver_trace = LineString(
        [_w6(24.16, 40.02)] + [
            _w6(sw_cx_u - (r_sw + 0.07) * math.cos(math.radians(a_deg)), sw_cy_s + (r_sw + 0.07) * math.sin(math.radians(a_deg)))
            for a_deg in range(0, 95, 5)
        ] + [_w6(48.55, 78.17)]
    )
    louver_ribbon = louver_trace.buffer(0.125, cap_style=2, join_style=1).difference(keepout)
    spandrel_ribbon = louver_trace.buffer(0.075, cap_style=2, join_style=1).difference(keepout)
    for kz_lv in range(24):
        z_lv = 4.18 + kz_lv * 0.67
        if kz_lv % 6 == 0:
            _emit_poly(root, spandrel_ribbon, z_lv - 0.10, z_lv + 0.18, p["dark_band"])
        _emit_poly(root, louver_ribbon, z_lv, z_lv + 0.072, p["cpe_louver_blue"])
    # Vertical curtain-wall mullions + louver outrigger side-brackets along West face (`s = 42.4..70.4`), Curved SW Arc, AND South Side Return!
    for km_w in range(10):
        sm_w = 42.2 + km_w * 3.30
        mx_w, my_w = _w6(24.18, sm_w)
        msc = root.child((mx_w - ox, my_w - oy, 0.14), yaw6_s)
        msc.box((0.0, 0.0, 10.15), (0.09, 0.15, 19.15), p["booth_dark"])
        msc.box((0.0, 0.09, 11.85), (0.05, 0.14, 15.60), p["cpe_louver_blue"])
        if km_w % 2 == 0:
            msc.box((0.0, -0.38, 1.98), (0.48, 0.48, 3.85), p["haohai_base"])
    for a_deg_m in (15, 30, 45, 60, 75):
        mx_a, my_a = _w6(sw_cx_u - (r_sw + 0.02) * math.cos(math.radians(a_deg_m)), sw_cy_s + (r_sw + 0.02) * math.sin(math.radians(a_deg_m)))
        asc = root.child((mx_a - ox, my_a - oy, 0.14), yaw6_s + math.radians(a_deg_m))
        asc.box((0.0, 0.0, 10.15), (0.085, 0.15, 19.15), p["booth_dark"])
        asc.box((0.0, 0.09, 11.85), (0.05, 0.14, 15.60), p["cpe_louver_blue"])
    for km_sr in range(5):
        um_sr = 31.8 + km_sr * 3.60
        mx_s, my_s = _w6(um_sr, 78.12)
        ssc = root.child((mx_s - ox, my_s - oy, 0.14), yaw6_e)
        ssc.box((0.0, 0.0, 10.15), (0.09, 0.15, 19.15), p["booth_dark"])
        ssc.box((0.0, -0.09, 11.85), (0.05, 0.14, 15.60), p["cpe_louver_blue"])

    # B5) Tall Stepped White Stone 6F Rooftop Crown (`退台白石顶冠`, `Z = 20.52..25.18 m`, with matching `R = 3.60 m` rounded SW corner & stone panel joints!)
    r_cr = 3.60
    cr_arc_pts = [
        _w6(29.80 - r_cr * math.cos(math.radians(a_deg)), 71.80 + r_cr * math.sin(math.radians(a_deg)))
        for a_deg in range(0, 96, 12)
    ]
    zz_crown = Polygon(
        [_w6(26.4, 26.0), _w6(52.0, 26.0), _w6(52.0, 75.40), _w6(29.80, 75.40)]
        + list(reversed(cr_arc_pts))
        + [_w6(26.20, 34.0)]
    ).difference(keepout)
    _emit_poly(root, zz_crown, 20.52, 24.88, p["portal_white"])
    _emit_poly(root, zz_crown.buffer(0.14), 24.88, 25.18, p["cream_trim"])
    _emit_poly(root, zz_crown.buffer(0.035), 22.70, 22.76, p["cream_trim"])
    for km_cr in range(8):
        sc_cr = 40.5 + km_cr * 4.30
        cx_cr, cy_cr = _w6(26.18, sc_cr)
        cr_p = root.child((cx_cr - ox, cy_cr - oy, 0.14), yaw6_s)
        cr_p.box((0.0, 0.0, 22.70), (0.06, 0.06, 4.25), p["cream_trim"])

    # C) SE Corner Courtyard Pine Belt Coordinates Handed Off to Agent 1 Public Greenery Layer (`树和信号杆均交 1 号`, zero building-layer cone trees!)
    #    (Removed 7 artificial cylinder-cone trees from `landmark.py`; exact ENU endpoints & stations documented in `requests.md`.)

    # D) NE Corner `上地研华科技大厦` Black Wrought-Iron Fence (`100%` preserved!) + SE Corner `0.78 m` Coursed-Stone-Plinth Dense White Picket Fence!
    for (fx0, fy0), (fx1, fy1) in (((-13314.0, 14648.0), (-13292.0, 14603.5)), ((-13292.0, 14603.5), (-13254.0, 14620.5))):
        f_dx, f_dy = fx1 - fx0, fy1 - fy0
        f_ln = math.hypot(f_dx, f_dy)
        f_sc = root.child((fx0 - ox, fy0 - oy, 0.14), math.atan2(f_dy, f_dx))
        n_bf = max(1, int(round(f_ln / 3.40)))
        st_bf = f_ln / n_bf
        f_sc.box((0.5 * f_ln, 0.0, 0.12), (f_ln, 0.22, 0.24), p["haohai_base"])
        f_sc.box((0.5 * f_ln, 0.0, 1.62), (f_ln, 0.048, 0.048), p["iron_fence"])
        f_sc.box((0.5 * f_ln, 0.0, 0.34), (f_ln, 0.048, 0.048), p["iron_fence"])
        for k_bf in range(n_bf + 1):
            f_sc.box((k_bf * st_bf, 0.0, 0.88), (0.09, 0.09, 1.76), p["iron_fence"])
            if k_bf < n_bf:
                for kp_b in range(1, 8):
                    f_sc.box((k_bf * st_bf + kp_b * (st_bf / 8.0), 0.0, 0.98), (0.032, 0.032, 1.32), p["iron_fence"])
    ne6_hedge = LineString([(-13313.2, 14647.5), (-13291.4, 14604.3), (-13254.5, 14621.2)]).buffer(0.38, cap_style=2).difference(keepout)
    _emit_poly(root, ne6_hedge, 0.145, 0.88, p["hedge_green"])

    # SE Corner `0.78 m` 3-Course Grey-Stone Masonry Plinth + Dense White Spear-Picket Fence (`Q36-LT-F` `x/W = 0.00..0.592`, screening 1F lower edge!)
    se_wall_pts = [_w6(46.0, 10.6), _w6(23.2, 10.6), _w6(18.95, 16.8), _w6(18.95, 74.2)]
    for (sx0, sy0), (sx1, sy1) in zip(se_wall_pts, se_wall_pts[1:]):
        s_dx, s_dy = sx1 - sx0, sy1 - sy0
        s_ln = math.hypot(s_dx, s_dy)
        sw_sc = root.child((sx0 - ox, sy0 - oy, 0.14), math.atan2(s_dy, s_dx))
        n_wb = max(1, int(round(s_ln / 3.85)))
        st_wb = s_ln / n_wb
        # 3-course rusticated grey-stone masonry plinth (`z = 0.0..0.76 m`) + projecting white stone coping (`z = 0.76..0.82 m`)
        sw_sc.box((0.5 * s_ln, 0.0, 0.38), (s_ln, 0.38, 0.76), p["plinth_stone"])
        for zc_pl in (0.25, 0.50):
            sw_sc.box((0.5 * s_ln, 0.0, zc_pl), (s_ln + 0.01, 0.395, 0.025), p["rustic_granite"])
        sw_sc.box((0.5 * s_ln, 0.0, 0.79), (s_ln + 0.04, 0.44, 0.06), p["cream_trim"])
        # Twin upper & lower horizontal white rails + dense `0.18 m`-spaced vertical white iron pickets (`20` bars/bay!)
        sw_sc.box((0.5 * s_ln, 0.0, 1.72), (s_ln, 0.055, 0.055), p["portal_white"])
        sw_sc.box((0.5 * s_ln, 0.0, 1.56), (s_ln, 0.045, 0.045), p["portal_white"])
        sw_sc.box((0.5 * s_ln, 0.0, 0.90), (s_ln, 0.055, 0.055), p["portal_white"])
        for k_wp in range(n_wb + 1):
            sw_sc.box((k_wp * st_wb, 0.0, 0.96), (0.50, 0.50, 1.92), p["portal_white"])
            sw_sc.box((k_wp * st_wb, 0.0, 1.95), (0.60, 0.60, 0.08), p["cream_trim"])
            if k_wp < n_wb:
                n_pk6 = max(12, int(round((st_wb - 0.52) / 0.18)))
                for kp_w in range(1, n_pk6):
                    xp_w = k_wp * st_wb + 0.26 + kp_w * ((st_wb - 0.52) / n_pk6)
                    sw_sc.box((xp_w, 0.0, 1.32), (0.040, 0.040, 0.98), p["portal_white"])

    # Stout Square Stone-Capped Fence End-Pier (`_w6(18.95, 74.2)`) + Curved White Stone Entrance Sign Wall + Oblique Throat Curb Hedge (`Q36-LT-F` `x/W=0.58..0.82`)!
    ep_wx, ep_wy = _w6(18.95, 74.2)
    ep_s = root.child((ep_wx - ox, ep_wy - oy, 0.14), yaw6_s)
    ep_s.box((0.0, 0.0, 0.20), (0.94, 0.94, 0.40), p["rustic_granite"])
    ep_s.box((0.0, 0.0, 1.08), (0.86, 0.86, 2.16), p["portal_white"])
    ep_s.box((0.0, 0.0, 2.21), (0.98, 0.98, 0.11), p["cream_trim"])
    cw_pts = [_w6(19.15 + 0.82 * k_cw, 74.55 + 0.98 * k_cw) for k_cw in range(9)]
    cw_wall = LineString(cw_pts).buffer(0.34, cap_style=2)
    _emit_poly(root, cw_wall, 0.14, 0.42, p["rustic_granite"])
    _emit_poly(root, cw_wall, 0.42, 1.82, p["portal_white"])
    _emit_poly(root, cw_wall.buffer(0.06), 1.82, 1.91, p["cream_trim"])
    throat_hedge = LineString([_w6(13.6, 78.2), _w6(22.2, 82.6)]).buffer(0.46, cap_style=2).difference(keepout)
    _emit_poly(root, throat_hedge, 0.144, 0.98, p["hedge_green"])

    # E) Calibrated West Campus Driveway Throat (`s = 80.5..102.8 m`) + Forward-Seated Sky-Blue Steel Portal (`_w6(21.9, 95.8)`, `Q36-LT-F` `x/W = 0.846..1.000`!)
    #    Eliminates Round 04 excess empty apron & aligns blue portal directly in front of the 5F white courtyard wing!
    wgate_apron = Polygon([_w6(13.18, 80.5), _w6(36.0, 80.5), _w6(36.0, 102.8), _w6(13.18, 102.8)]).difference(keepout)
    _emit_poly(root, wgate_apron, 0.140, 0.145, p["driveway_asph"])
    gt_wx, gt_wy = _w6(21.9, 95.8)
    gt_sc = root.child((gt_wx - ox, gt_wy - oy, 0.145), yaw6_s)
    # Sky-blue steel portal canopy frame (`13.6 x 3.8 m`, white soffit, middle H-column & yellow-black column safety bases!)
    gt_sc.box((0.0, 0.0, 5.06), (13.6, 3.85, 0.50), p["cpe_gate_blue"])
    gt_sc.box((0.0, 0.0, 4.78), (13.0, 3.35, 0.09), p["portal_white"])
    gt_sc.box((0.0, 0.0, 5.34), (13.85, 4.02, 0.08), p["cpe_louver_blue"])
    for sx_gp in (-5.95, -0.35, 5.95):
        for sy_gp in (-1.48, 1.48):
            if abs(sx_gp + 0.35) < 0.1 and sy_gp > 0:
                continue
            gt_sc.box((sx_gp, sy_gp, 0.30), (0.52, 0.52, 0.60), p["tone2"])
            gt_sc.box((sx_gp, sy_gp, 0.14), (0.54, 0.54, 0.15), p["cone_black"])
            gt_sc.box((sx_gp, sy_gp, 2.66), (0.42, 0.42, 4.28), p["cpe_gate_blue"])
    # Guardhouse with `0.86 m` white stone lower sill wall, wraparound dark-blue glass & thick `0.56 m` white roof fascia (`Q36-LT-F` `x/W = 0.878..1.000`!)
    gt_sc.box((2.35, 0.15, 0.43), (4.85, 2.86, 0.86), p["portal_white"])
    gt_sc.box((2.35, 0.15, 0.10), (4.95, 2.94, 0.20), p["rustic_granite"])
    gt_sc.box((2.35, 0.15, 1.94), (4.68, 2.70, 2.16), p["cpe_deep_blue"])
    gt_sc.box((2.35, 0.15, 3.30), (5.06, 3.08, 0.56), p["portal_white"])
    gt_sc.box((2.35, 0.15, 3.60), (5.16, 3.16, 0.08), p["cream_trim"])
    for x_bm in (0.12, 2.35, 4.58):
        gt_sc.box((x_bm, -1.22, 1.94), (0.09, 0.07, 2.16), p["portal_white"])
    # Blue card-reader cabinet, white/red boom barrier across north entry lane & yellow-black safety cone (`Q36-LT-F` `x/W = 0.76..0.95`)
    gt_sc.box((-0.72, -1.38, 0.58), (0.40, 0.42, 1.16), p["cpe_gate_blue"])
    for ks_bg in range(7):
        gt_sc.box((-1.02 - (ks_bg + 0.5) * 0.68, -1.38, 0.96), (0.68, 0.06, 0.085), p["portal_white"] if ks_bg % 2 == 0 else p["boom_red"])
    gt_sc.cylinder((4.95, -2.20, 0.0), (4.95, -2.20, 0.58), 0.15, p["cone_black"], 10, r2=0.04)
    gt_sc.cylinder((4.95, -2.20, 0.22), (4.95, -2.20, 0.36), 0.10, p["tone2"], 10, r2=0.08)
    # South gate terminal stone pier (`_w6(18.95, 102.9)`) + fence link southward to `Y = 14502.0`
    sp6_wx, sp6_wy = _w6(18.95, 102.9)
    sp6_s = root.child((sp6_wx - ox, sp6_wy - oy, 0.14), yaw6_s)
    sp6_s.box((0.0, 0.0, 1.02), (0.72, 0.72, 2.04), p["portal_white"])
    sp6_s.box((0.0, 0.0, 2.08), (0.82, 0.82, 0.09), p["cream_trim"])
    _fence_run_world(root, p, sp6_wx, sp6_wy, x_on_polyline_at_y(INFO_EAST_PTS, 14502.0) + 18.95 / E_COS, 14502.0)

    # F) SE Courtyard 5-Story Bright-White Punched-Window Wing (`白翼`: shifted north to `_w6(26.8, 100.4).._w6(114.0, 89.0)` so it overlaps
    #    directly behind the sky-blue gate portal in `Q36-LT-F` `x/W = 0.718..1.000` and closes the SE background gap!)
    cpe_annex_pts = [_w6(26.8, 100.4), _w6(29.6, 116.2), _w6(116.8, 104.8), _w6(114.0, 89.0)]
    cpe_annex_poly = Polygon(cpe_annex_pts).difference(keepout)
    _emit_poly(root, cpe_annex_poly, 0.14, 1.02, p["rustic_granite"])
    _emit_poly(root, cpe_annex_poly.buffer(0.05), 1.02, 1.12, p["cream_trim"])
    _emit_poly(root, cpe_annex_poly.buffer(-0.24), 1.12, 18.52, p["interior_wall"])
    _emit_poly(root, cpe_annex_poly, 3.68, 4.18, p["portal_white"])
    _emit_poly(root, cpe_annex_poly.buffer(0.06), 3.92, 4.04, p["cream_trim"])
    _emit_poly(root, cpe_annex_poly, 18.10, 18.72, p["portal_white"])
    _emit_poly(root, cpe_annex_poly.buffer(0.12), 18.72, 19.02, p["cream_trim"])
    # True `0.22 m`-deep 3D punched window grid + 1F courtyard canopy along NNW (`pts[3]->pts[0]`) & WSW (`pts[0]->pts[1]`) faces!
    for idx_af, ((ax0, ay0), (ax1, ay1)) in enumerate(((cpe_annex_pts[3], cpe_annex_pts[0]), (cpe_annex_pts[0], cpe_annex_pts[1]))):
        adx, ady = ax1 - ax0, ay1 - ay0
        aln = math.hypot(adx, ady)
        asc_w = root.child((ax0 - ox, ay0 - oy, 0.14), math.atan2(ady, adx))
        nw_col = max(3, int(round(aln / 4.35)))
        ast_w = aln / nw_col
        # Corner end pilasters
        for x_ec in (0.45, aln - 0.45):
            asc_w.box((x_ec, 0.12, 9.40), (0.90, 0.26, 17.00), p["portal_white"])
        for fi_an in range(5):
            zf_an = 0.96 + fi_an * 3.48
            wh_an = 1.82 if fi_an > 0 else 2.02
            sp_h = 3.48 - wh_an
            # Horizontal white spandrel band above window row (creating real 0.22 m 3D recess!)
            asc_w.box((0.5 * aln, 0.12, zf_an + wh_an + 0.5 * sp_h), (aln, 0.26, sp_h), p["portal_white"])
            for kw_an in range(nw_col):
                xw_an = (kw_an + 0.5) * ast_w
                pier_w = ast_w - 2.34
                # Vertical white pier between recessed window openings
                if kw_an < nw_col - 1:
                    asc_w.box(((kw_an + 1) * ast_w, 0.12, zf_an + 0.5 * wh_an), (pier_w, 0.26, wh_an), p["portal_white"])
                if fi_an == 0 and idx_af == 0 and kw_an == nw_col - 3:
                    # 1F Courtyard Entrance Lobby Portal & Projecting Dark-Trim/White Canopy (`白翼首层入口`, near west gate!)
                    asc_w.quad((xw_an - 1.16, 0.22, 0.08), (xw_an + 1.16, 0.22, 0.08),
                               (xw_an + 1.16, 0.22, zf_an + wh_an), (xw_an - 1.16, 0.22, zf_an + wh_an), p["shop_glass"])
                    asc_w.box((xw_an, -0.92, 3.12), (3.40, 2.15, 0.22), p["booth_dark"])
                    asc_w.box((xw_an, -0.92, 3.26), (3.56, 2.28, 0.08), p["portal_white"])
                    asc_w.box((xw_an, -0.85, 0.06), (3.50, 2.00, 0.12), p["rustic_granite"])
                    continue
                asc_w.quad((xw_an - 1.16, 0.20, zf_an), (xw_an + 1.16, 0.20, zf_an),
                           (xw_an + 1.16, 0.20, zf_an + wh_an), (xw_an - 1.16, 0.20, zf_an + wh_an), p["office_glass"])
                asc_w.box((xw_an, -0.02, zf_an - 0.03), (2.44, 0.12, 0.07), p["cream_trim"])
                for dx_am in (-0.39, 0.39):
                    asc_w.box((xw_an + dx_am, 0.16, zf_an + 0.5 * wh_an), (0.065, 0.08, wh_an), p["portal_white"])
                asc_w.box((xw_an, 0.16, zf_an + wh_an - 0.54), (2.32, 0.08, 0.065), p["portal_white"])
        # Seal back faces (`pts[1]->pts[2]` and `pts[2]->pts[3]`) cleanly in white stone
    for (bx0, by0), (bx1, by1) in ((cpe_annex_pts[1], cpe_annex_pts[2]), (cpe_annex_pts[2], cpe_annex_pts[3])):
        bdx, bdy = bx1 - bx0, by1 - by0
        bln = math.hypot(bdx, bdy)
        bsc_w = root.child((bx0 - ox, by0 - oy, 0.14), math.atan2(bdy, bdx))
        bsc_w.box((0.5 * bln, 0.14, 9.50), (bln, 0.28, 17.20), p["portal_white"])


def _build_south_and_surrounding_campus_blocks(root, p: dict) -> None:
    ox, oy, _ = ORIGIN
    g = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)
    bz = 0.14

    # --- Shangdi 5th St South-Side 5-Story Red-Brick R&D Complex (`Group 4`: calibrated via `Q36-RC-F/R`, `SD_03_axis`, `Q06-GL-F/R`, `N02-GL-R`) ---
    # Verified Round 05 refinements:
    #   - Main 5F red-brick wing calibrated to `vn_s = -26.20 .. vs_s = -38.80 m` (`dep_sr = 12.60 m`) so the West Gable 2F-5F vertical
    #     white-framed stairwell tall window (`v = -36.15 m`) sits at `x/W = 0.905..0.928` in `Test03_Q36_RC_F` AND exposes the stepped
    #     4F SW red-brick wing (`s = 15.20..27.35, v = -38.75..-50.60 m`) at `x/W = 0.932..1.000` just like `Q36-RC-F.png`!
    #   - True `0.22 m`-deep 3D brick window reveals (`窗洞深凹`) on all punched windows (dark core recessed behind real brick spandrels & piers),
    #   - Zero building-layer cone trees (`14` cylinder-cone trees removed; tree belt coordinates handed off to Agent 1 in `requests.md`),
    #   - South perimeter fence with `0.56 m` outer verge strip, `2.3 m` west-mouth corner setback turn (`院墙转折` at `s = 29.2 -> 24.6 -> 11.2 m`),
    #     `0.62 m` coursed grey-stone plinth (`灰白矮墙`), `4.20 m` white pier rhythm (`白柱节奏`) & `0.16 m` dense white vertical spear-pickets (`透栏`).
    vn_s = -26.20
    vs_s = -38.80
    dep_sr = vn_s - vs_s  # 12.60 m
    vm_sr = 0.5 * (vn_s + vs_s)
    fh_sr = 3.38
    z_sr_top = 17.42

    def _emit_south_red_segment(s_a: float, s_b: float, n_win: int, curtain_45: bool = False) -> None:
        seg_w = s_b - s_a
        seg_cx = 0.5 * (s_a + s_b)
        # Grounded stone apron, 1F rusticated stone-coursed plinth & recessed dark interior window core (`vn_s - 0.24 .. vs_s`)
        g.box((seg_cx, vn_s + 0.20, bz + 0.025), (seg_w + 0.28, 0.44, 0.05), p["rustic_granite"])
        g.box((seg_cx, vm_sr, bz + 0.32), (seg_w, dep_sr, 0.64), p["rustic_granite"])
        z_brick_max = (bz + 3.0 * fh_sr + 0.22) if curtain_45 else (bz + z_sr_top)
        # Recessed dark core (`0.24 m` behind north face `vn_s` so every punched window opening has true `22 cm` 3D brick jamb/lintel depth!)
        g.box((seg_cx, vm_sr - 0.12, 0.5 * (bz + 0.64 + z_brick_max)), (seg_w - 0.08, dep_sr - 0.24, z_brick_max - (bz + 0.64)), p["interior_wall"])
        # Solid south & side envelope behind core
        g.box((seg_cx, vs_s + 0.22, 0.5 * (bz + 0.64 + bz + z_sr_top)), (seg_w, 0.44, z_sr_top - 0.64), p["red_brick"])
        if curtain_45:
            g.box((seg_cx, vm_sr - 0.18, 0.5 * (z_brick_max + bz + z_sr_top)), (seg_w, dep_sr - 0.36, (bz + z_sr_top) - z_brick_max), p["red_brick"])
        for z_rust in (1.16, 2.28):
            g.box((seg_cx, vn_s + 0.06, bz + z_rust), (seg_w + 0.06, 0.16, 0.10), p["rustic_granite"])
        # Bold projecting white stone belt courses (`檐带`: above 1F `z = bz + 3.48` & below 5F `z = bz + 13.80`) + bay border pilasters
        g.box((seg_cx, vn_s + 0.11, bz + 3.48), (seg_w + 0.12, 0.26, 0.26), p["portal_white"])
        g.box((seg_cx, vn_s + 0.14, bz + 3.60), (seg_w + 0.16, 0.32, 0.07), p["cream_trim"])
        if not curtain_45:
            g.box((seg_cx, vn_s + 0.09, bz + 13.80), (seg_w + 0.08, 0.22, 0.18), p["cream_trim"])
        for s_pil in (s_a + 0.22, s_b - 0.22):
            g.box((s_pil, vn_s - 0.04, bz + 0.5 * z_sr_top), (0.44, 0.32, z_sr_top), p["red_brick"] if not curtain_45 else p["portal_white"])
        # True `0.22 m`-deep 3D carved brick spandrels, brick window piers & recessed white-framed office windows (`窗洞`)
        n_fl_p = 3 if curtain_45 else 5
        step_w = seg_w / n_win
        win_w = 1.76
        for fi_s in range(n_fl_p):
            zf_b0 = bz + fi_s * fh_sr
            wz0_s = zf_b0 + 0.72
            wz1_s = zf_b0 + 2.54
            wh_s = wz1_s - wz0_s
            wzm_s = 0.5 * (wz0_s + wz1_s)
            # Horizontal outer red-brick spandrel bands below & above window row (`v = vn_s - 0.24 .. vn_s + 0.02`)
            if wz0_s > bz + 0.64:
                g.box((seg_cx, vn_s - 0.11, 0.5 * (max(bz + 0.64, zf_b0) + wz0_s)), (seg_w, 0.26, wz0_s - max(bz + 0.64, zf_b0)), p["red_brick"])
            z_top_band = min(z_brick_max, zf_b0 + fh_sr)
            if z_top_band > wz1_s:
                g.box((seg_cx, vn_s - 0.11, 0.5 * (wz1_s + z_top_band)), (seg_w, 0.26, z_top_band - wz1_s), p["red_brick"])
            cur_s = s_a
            for kw_s in range(n_win):
                wx_s = s_a + (kw_s + 0.5) * step_w
                wl_s, wr_s = wx_s - 0.5 * win_w, wx_s + 0.5 * win_w
                if wl_s > cur_s + 0.02:
                    g.box((0.5 * (cur_s + wl_s), vn_s - 0.11, wzm_s), (wl_s - cur_s, 0.26, wh_s), p["red_brick"])
                cur_s = wr_s
                if fi_s == 0 and (abs(wx_s - 57.6) < 3.0 or abs(wx_s - 85.0) < 3.2):
                    continue
                # Recessed window glass at `vn_s - 0.18` + recessed white casement sash at `vn_s - 0.13` + projecting stone sill!
                g.quad((wr_s, vn_s - 0.18, wz0_s), (wl_s, vn_s - 0.18, wz0_s),
                       (wl_s, vn_s - 0.18, wz1_s), (wr_s, vn_s - 0.18, wz1_s), p["office_glass"])
                for dx_sf in (-0.5 * win_w + 0.04, 0.0, 0.5 * win_w - 0.04):
                    g.box((wx_s + dx_sf, vn_s - 0.13, wzm_s), (0.075, 0.09, wh_s), p["portal_white"])
                for dz_sf in (wz0_s + 0.04, wz1_s - 0.54, wz1_s - 0.04):
                    g.box((wx_s, vn_s - 0.13, dz_sf), (win_w, 0.09, 0.075), p["portal_white"])
                g.box((wx_s, vn_s - 0.04, wz0_s - 0.045), (win_w + 0.20, 0.26, 0.09), p["cream_trim"])
            if s_b > cur_s + 0.02:
                g.box((0.5 * (cur_s + s_b), vn_s - 0.11, wzm_s), (s_b - cur_s, 0.26, wh_s), p["red_brick"])

        if curtain_45:
            # Embedded 4F-5F Pale Blue-Grey Reflective Glass Curtain-Wall Bay with Bold White Picture-Frame Border (`边框`, `Q36-RC-R` `x/W = 0.082..0.212`!)
            zc0, zc1 = bz + 3.0 * fh_sr + 0.24, bz + z_sr_top - 0.14
            zcm = 0.5 * (zc0 + zc1)
            ch = zc1 - zc0
            g.box((seg_cx, vn_s + 0.16, zc0 - 0.10), (seg_w + 0.28, 0.36, 0.24), p["portal_white"])
            g.box((seg_cx, vn_s + 0.20, zc1 + 0.24), (seg_w + 0.36, 0.44, 0.48), p["portal_white"])
            g.box((seg_cx, vn_s + 0.24, zc1 + 0.52), (seg_w + 0.44, 0.52, 0.10), p["cream_trim"])
            for s_jb in (s_a + 0.22, s_b - 0.22):
                g.box((s_jb, vn_s + 0.16, zcm), (0.44, 0.36, ch + 0.20), p["portal_white"])
            g.quad((s_b - 0.36, vn_s + 0.14, zc0), (s_a + 0.36, vn_s + 0.14, zc0),
                   (s_a + 0.36, vn_s + 0.14, zc1), (s_b - 0.36, vn_s + 0.14, zc1), p["sky_curtain"])
            n_cg = 8
            for kcg in range(n_cg + 1):
                xcg = s_a + 0.36 + kcg * ((seg_w - 0.72) / n_cg)
                g.box((xcg, vn_s + 0.18, zcm), (0.085, 0.10, ch), p["alu_silver"])
            for z_cb in (zc0 + 0.04, zc0 + 0.33 * ch, zc0 + 0.50 * ch, zc0 + 0.83 * ch, zc1 - 0.04):
                g.box((seg_cx, vn_s + 0.18, z_cb), (seg_w - 0.60, 0.10, 0.085), p["alu_silver"])
        else:
            # Signature Crenellated / Dentil White Cornice Parapet (`垛口式白石檐带`, `SD_03_axis`, `Q36-RC-F/R`, `Q06-GL-R`!)
            g.box((seg_cx, vn_s + 0.14, bz + z_sr_top - 0.16), (seg_w + 0.14, 0.34, 0.32), p["cream_trim"])
            g.box((seg_cx, vm_sr + 0.04, bz + z_sr_top + 0.12), (seg_w + 0.22, dep_sr + 0.34, 0.26), p["portal_white"])
            n_mer = max(3, int(round(seg_w / 1.85)))
            dm_s = seg_w / n_mer
            for km_c in range(n_mer):
                xm_c = s_a + (km_c + 0.5) * dm_s
                g.box((xm_c, vn_s + 0.12, bz + z_sr_top + 0.38), (0.60 * dm_s, 0.34, 0.32), p["cream_trim"])
                g.box((xm_c, vn_s + 0.14, bz + z_sr_top + 0.56), (0.66 * dm_s, 0.38, 0.08), p["portal_white"])

    # Emit segmented 5F red-brick massing with East-Central 4-5F Glass Bay (`s = 93.2..108.6`), Recessed Massing Gap (`体块间隙 s = 108.6..112.2`) & East Wing (`112.2..128.2`)!
    _emit_south_red_segment(27.50, 49.40, n_win=4, curtain_45=False)
    _emit_south_red_segment(49.40, 71.30, n_win=4, curtain_45=False)
    _emit_south_red_segment(71.30, 93.20, n_win=4, curtain_45=False)
    _emit_south_red_segment(93.20, 108.60, n_win=3, curtain_45=True)
    # Recessed 4F glass/brick connector forming authentic massing gap (`体块间隙`, `s = 108.60..112.20, v_north = -28.90 m, Z = 14.8 m`)
    g.box((110.40, vm_sr - 1.35, bz + 7.25), (3.60, dep_sr - 2.70, 14.50), p["red_brick"])
    g.box((110.40, -28.80, bz + 14.62), (3.80, 0.34, 0.28), p["portal_white"])
    g.quad((111.75, -28.78, bz + 3.40), (109.05, -28.78, bz + 3.40),
           (109.05, -28.78, bz + 13.95), (111.75, -28.78, bz + 13.95), p["office_glass"])
    for kz_mg in range(4):
        g.box((110.40, -28.73, bz + 3.6 + kz_mg * 3.30), (2.72, 0.10, 0.10), p["portal_white"])
    _emit_south_red_segment(112.20, 128.20, n_win=3, curtain_45=False)

    # West Gable End-Wall (`端墙`: `s = 27.50, v = -26.20..-38.80 m`): Solid Red-Brick End Wall + Deep-Recessed White-Framed
    # 2F-5F Vertical Stairwell Window at `v = -36.15 m` (`Q36-RC-F` `x/W = 0.905..0.928`) + Stepped 4F SW Sub-Wing (`0.935..1.000`)!
    g.box((27.64, vm_sr, bz + 0.5 * z_sr_top), (0.30, dep_sr - 0.04, z_sr_top), p["red_brick"])
    g.box((27.42, vm_sr, bz + 3.48), (0.20, dep_sr + 0.16, 0.26), p["portal_white"])
    g.box((27.43, vm_sr, bz + 13.80), (0.18, dep_sr + 0.12, 0.18), p["cream_trim"])
    for z_wr in (1.16, 2.28):
        g.box((27.45, vm_sr, bz + z_wr), (0.12, dep_sr, 0.10), p["rustic_granite"])
    ws_vc, ws_vw = -36.15, 2.44
    # 3D white stone picture-frame jambs/lintel/sill around deep-recessed stairwell tall window
    for dv_jb in (-0.5 * ws_vw - 0.14, 0.5 * ws_vw + 0.14):
        g.box((27.40, ws_vc + dv_jb, bz + 10.22), (0.28, 0.28, 13.20), p["portal_white"])
    for z_wb in (3.76, 16.68):
        g.box((27.38, ws_vc, bz + z_wb), (0.30, ws_vw + 0.56, 0.28), p["portal_white"])
    g.box((27.62, ws_vc, bz + 10.22), (0.26, ws_vw, 12.68), p["interior_wall"])
    g.quad((27.44, ws_vc + 0.5 * ws_vw - 0.04, bz + 3.90), (27.44, ws_vc - 0.5 * ws_vw + 0.04, bz + 3.90),
           (27.44, ws_vc - 0.5 * ws_vw + 0.04, bz + 16.54), (27.44, ws_vc + 0.5 * ws_vw - 0.04, bz + 16.54), p["sky_curtain"])
    for kz_ws in range(5):
        g.box((27.38, ws_vc, bz + 3.96 + kz_ws * 3.14), (0.12, ws_vw, 0.10), p["portal_white"])
    g.box((27.38, ws_vc, bz + 10.22), (0.12, 0.10, 12.65), p["portal_white"])
    for kv_wm in range(6):
        vw_m = vn_s - 1.05 - kv_wm * 2.10
        g.box((27.42, vw_m, bz + z_sr_top + 0.38), (0.34, 1.16, 0.32), p["cream_trim"])
        g.box((27.40, vw_m, bz + z_sr_top + 0.56), (0.38, 1.22, 0.08), p["portal_white"])

    # Stepped 4-Story Southwest Red-Brick Sub-Wing (`s = 15.20..27.40, v = -38.75..-50.65 m, Z = 14.15 m`, now cleanly visible at
    # `Q36-RC-F` `x/W = 0.935..1.000` right behind the 5F West Stairwell Tall Window!)
    sw4_cx, sw4_cy = 21.30, -44.70
    sw4_w, sw4_d = 12.20, 11.90
    g.box((sw4_cx, sw4_cy, bz + 0.28), (sw4_w, sw4_d, 0.56), p["rustic_granite"])
    g.box((sw4_cx, sw4_cy, bz + 6.95), (sw4_w, sw4_d, 13.34), p["red_brick"])
    g.box((sw4_cx, sw4_cy, bz + 3.45), (sw4_w + 0.14, sw4_d + 0.14, 0.22), p["portal_white"])
    g.box((sw4_cx, sw4_cy, bz + 13.78), (sw4_w + 0.24, sw4_d + 0.24, 0.28), p["portal_white"])
    for km_sw4 in range(6):
        g.box((16.2 + km_sw4 * 2.04, -38.72, bz + 14.08), (1.16, 0.32, 0.28), p["cream_trim"])
    for fi_sw4 in range(4):
        zf_4 = bz + 0.62 + fi_sw4 * 3.24
        for wx_4 in (17.4, 21.3, 25.2):
            g.box((wx_4, -38.86, zf_4 + 0.98), (1.64, 0.24, 1.78), p["interior_wall"])
            g.quad((wx_4 + 0.76, -38.88, zf_4 + 0.12), (wx_4 - 0.76, -38.88, zf_4 + 0.12),
                   (wx_4 - 0.76, -38.88, zf_4 + 1.82), (wx_4 + 0.76, -38.88, zf_4 + 1.82), p["office_glass"])
            g.box((wx_4, -38.82, zf_4 + 0.97), (0.07, 0.08, 1.70), p["portal_white"])
            g.box((wx_4, -38.82, zf_4 + 1.32), (1.52, 0.08, 0.07), p["portal_white"])
            g.box((wx_4, -38.72, zf_4 + 0.04), (1.72, 0.22, 0.08), p["cream_trim"])
        for wy_4w in (-41.8, -47.2):
            g.box((15.32, wy_4w, zf_4 + 0.98), (0.24, 1.64, 1.78), p["interior_wall"])
            g.quad((15.34, wy_4w + 0.76, zf_4 + 0.12), (15.34, wy_4w - 0.76, zf_4 + 0.12),
                   (15.34, wy_4w - 0.76, zf_4 + 1.82), (15.34, wy_4w + 0.76, zf_4 + 1.82), p["office_glass"])
            g.box((15.26, wy_4w, zf_4 + 0.04), (0.22, 1.72, 0.08), p["cream_trim"])

    # Deeply Projecting 1F Courtyard Office Entrance Canopies & Recessed Glazed Portals (`门头挑出 + 首层洞口`, `proj = 2.68 m`, zero retail!)
    for s_port, w_port, v_face in ((57.6, 5.2, vn_s), (85.0, 6.2, vn_s), (110.4, 3.6, -28.80)):
        # True recessed dark glazed 1F entrance lobby opening (`首层洞口`) + warm lobby light strip
        g.box((s_port, v_face - 0.65, bz + 1.70), (w_port - 0.30, 1.35, 3.30), p["interior_wall"])
        g.box((s_port, v_face - 1.18, bz + 2.65), (w_port - 1.20, 0.10, 0.32), p["interior_light"])
        g.box((s_port, v_face + 0.08, bz + 1.72), (w_port + 0.32, 0.24, 3.36), p["portal_white"])
        n_dr = 3 if w_port > 4.2 else 2
        dw_p = (w_port - 0.44) / n_dr
        for kd_p in range(n_dr):
            xd_c = s_port - 0.5 * (w_port - 0.44) + (kd_p + 0.5) * dw_p
            g.quad((xd_c + 0.46 * dw_p, v_face - 0.12, bz + 0.12), (xd_c - 0.46 * dw_p, v_face - 0.12, bz + 0.12),
                   (xd_c - 0.46 * dw_p, v_face - 0.12, bz + 3.16), (xd_c + 0.46 * dw_p, v_face - 0.12, bz + 3.16), p["shop_glass"])
            g.box((xd_c, v_face - 0.09, bz + 2.38), (dw_p - 0.06, 0.08, 0.07), p["alu_silver"])
        # 2-step granite entrance podium & twin front stone support columns + `2.68 m` projecting canopy fascia (`门头挑出`!)
        proj_d = 2.68 if v_face > -27.0 else 3.10
        g.box((s_port, v_face + 0.5 * proj_d, bz + 0.07), (w_port + 1.30, proj_d + 0.35, 0.14), p["rustic_granite"])
        g.box((s_port, v_face + 0.5 * proj_d, bz + 3.34), (w_port + 1.15, proj_d, 0.30), p["booth_dark"])
        g.box((s_port, v_face + 0.5 * proj_d, bz + 3.53), (w_port + 1.32, proj_d + 0.18, 0.10), p["portal_white"])
        g.box((s_port, v_face + 0.5 * proj_d, bz + 3.17), (w_port + 0.85, proj_d - 0.24, 0.05), p["cream_trim"])
        for sgn_cp in (-1.0, 1.0):
            xp_c = s_port + sgn_cp * (0.5 * w_port + 0.22)
            g.box((xp_c, v_face + proj_d - 0.28, bz + 1.62), (0.42, 0.42, 3.18), p["rustic_granite"])
            g.beam((xp_c, v_face + 0.05, bz + 4.45), (xp_c, v_face + proj_d - 0.25, bz + 3.58), 0.055, 0.055, p["inox"])

    # Courtyard Fence Inner Hedge Backing & Outer Roadside Verge Strip (`树归 1 号`: removed all 14 building-layer cylinder-cone trees!)
    g.box((81.20, -9.11, bz + 0.025), (94.80, 0.56, 0.05), p["verge_lawn"])
    g.box((20.40, -9.98, bz + 0.025), (18.40, 2.24, 0.05), p["verge_lawn"])
    for s_hg0, s_hg1, v_hg in ((11.4, 24.4, -11.88), (29.6, 44.0, -10.22), (48.6, 80.2, -10.22), (90.2, 128.4, -10.22)):
        g.box((0.5 * (s_hg0 + s_hg1), v_hg, bz + 0.42), (s_hg1 - s_hg0, 0.68, 0.84), p["hedge_green"])

    def _south_white_fence_segment(sa_f: float, va_f: float, sb_f: float, vb_f: float, end_pier: bool = True) -> None:
        """Coursed `0.62 m` grey-stone plinth (`灰白矮墙`) + `4.20 m` white pier rhythm (`白柱节奏`) + `0.16 m` dense white pickets (`透栏`)."""
        fdx, fdy = sb_f - sa_f, vb_f - va_f
        fln = math.hypot(fdx, fdy)
        if fln < 0.8:
            return
        fsc = g.child((sa_f, va_f, bz), math.atan2(fdy, fdx))
        nb_s = max(1, int(round(fln / 4.20)))
        stb = fln / nb_s
        fsc.box((0.5 * fln, 0.0, 0.30), (fln, 0.34, 0.60), p["plinth_stone"])
        fsc.box((0.5 * fln, 0.0, 0.31), (fln + 0.01, 0.355, 0.025), p["rustic_granite"])
        fsc.box((0.5 * fln, 0.0, 0.625), (fln + 0.04, 0.39, 0.05), p["cream_trim"])
        fsc.box((0.5 * fln, 0.0, 1.68), (fln, 0.05, 0.05), p["portal_white"])
        fsc.box((0.5 * fln, 0.0, 1.53), (fln, 0.04, 0.04), p["portal_white"])
        fsc.box((0.5 * fln, 0.0, 0.74), (fln, 0.05, 0.05), p["portal_white"])
        for kb_s in range(nb_s + (1 if end_pier else 0)):
            xs_p = kb_s * stb
            fsc.box((xs_p, 0.0, 0.94), (0.44, 0.44, 1.88), p["portal_white"])
            fsc.box((xs_p, 0.0, 1.91), (0.52, 0.52, 0.07), p["cream_trim"])
            if kb_s < nb_s:
                n_pk_s = max(10, int(round((stb - 0.46) / 0.16)))
                for kp_s in range(1, n_pk_s):
                    xp_k = xs_p + 0.23 + kp_s * ((stb - 0.46) / n_pk_s)
                    fsc.box((xp_k, 0.0, 1.22), (0.032, 0.032, 1.08), p["portal_white"])

    # West-Mouth Corner Setback Inflection (`院墙转折`, `Q36-RC-F` right foreground `x/W = 0.56..1.00`):
    # Steps south from `v = -9.42` (`s = 29.4`) -> `v = -11.15` (`s = 24.6 .. 11.2`) -> turns south along Info Rd (`s = 9.8, v = -15.6..-24.6`)!
    west_turn_pts = [(9.80, -24.60), (9.80, -15.60), (11.20, -11.15), (24.60, -11.15), (29.40, -9.42), (44.55, -9.42)]
    for idx_wt, ((wa_s, wa_v), (wb_s, wb_v)) in enumerate(zip(west_turn_pts, west_turn_pts[1:])):
        _south_white_fence_segment(wa_s, wa_v, wb_s, wb_v, end_pier=(idx_wt == len(west_turn_pts) - 2))

    # Entrance #1: West Gate Opening (`院墙开口`, `s = 44.55..48.15 m`) + Overhanging West Sentry Canopy (`门岗挑檐`)
    for sw_gp in (44.55, 48.15):
        g.box((sw_gp, -9.42, bz + 1.12), (0.68, 0.68, 2.24), p["portal_white"])
        g.box((sw_gp, -9.42, bz + 2.28), (0.80, 0.80, 0.10), p["cream_trim"])
        g.box((sw_gp, -10.85, bz + 0.86), (0.34, 2.30, 1.72), p["cream_trim"])
    g.box((46.35, -11.40, bz + 0.012), (3.30, 4.40, 0.024), p["paver_perm"])
    g.box((43.25, -11.35, bz + 1.16), (1.68, 1.85, 2.32), p["booth_cabin"])
    g.box((43.25, -11.35, bz + 2.40), (2.46, 2.62, 0.18), p["portal_white"])
    g.box((43.25, -11.35, bz + 2.29), (2.30, 2.46, 0.06), p["booth_soffit"])
    g.quad((44.11, -12.05, bz + 0.90), (44.11, -10.65, bz + 0.90), (44.11, -10.65, bz + 2.08), (44.11, -12.05, bz + 2.08), p["office_glass"])
    for sl_a, sl_b in ((44.95, 46.30), (46.40, 47.75)):
        sl_c, sl_w = 0.5 * (sl_a + sl_b), sl_b - sl_a
        for zl_g in (0.20, 1.00, 1.78):
            g.box((sl_c, -9.85, bz + zl_g), (sl_w, 0.05, 0.05), p["iron_fence"])
        for kp_sg in range(6):
            g.box((sl_a + 0.08 + kp_sg * ((sl_w - 0.16) / 5.0), -9.85, bz + 1.00), (0.034, 0.034, 1.62), p["iron_fence"])

    # Middle (`s = 48.15..80.65`) & East (`s = 89.85..128.80`) `4.20 m`-Rhythm Coursed-Plinth Dense White Picket Fence Runs!
    _south_white_fence_segment(48.15, -9.42, 80.65, -9.42, end_pier=False)
    _south_white_fence_segment(89.85, -9.42, 128.80, -9.42, end_pier=False)

    # Entrance #2: Central South Recessed Vehicle Gate Throat (`s = 80.65..89.85, v = -9.40..-13.60 m`) + Wide-Eave Guard Booth (`门岗挑檐`)!
    g.box((85.25, -17.60, bz + 0.008), (8.40, 16.40, 0.016), p["driveway_asph"])
    for sg_tp in (80.65, 89.85):
        g.box((sg_tp, -9.40, bz + 1.16), (0.76, 0.76, 2.32), p["portal_white"])
        g.box((sg_tp, -9.40, bz + 2.37), (0.90, 0.90, 0.11), p["cream_trim"])
        g.box((sg_tp, -13.35, bz + 1.08), (0.64, 0.64, 2.16), p["portal_white"])
        g.box((sg_tp, -13.35, bz + 2.20), (0.76, 0.76, 0.09), p["cream_trim"])
        g.box((sg_tp, -11.40, bz + 0.28), (0.34, 3.30, 0.56), p["cream_trim"])
        g.box((sg_tp, -11.40, bz + 1.66), (0.06, 3.30, 0.06), p["portal_white"])
        g.box((sg_tp, -11.40, bz + 0.56), (0.06, 3.30, 0.06), p["portal_white"])
        for kv_ck in range(5):
            g.box((sg_tp, -10.05 - kv_ck * 0.66, bz + 1.10), (0.042, 0.042, 1.12), p["portal_white"])
    # Prominent South Courtyard Guardhouse with Deep `0.55 m` Overhanging Slab Canopy (`门岗挑檐`, `s = 79.15, v = -11.75`)
    g.box((79.15, -11.75, bz + 0.08), (2.26, 2.56, 0.16), p["haohai_base"])
    g.box((79.15, -11.75, bz + 1.26), (2.10, 2.40, 2.36), p["booth_cabin"])
    g.box((79.15, -11.75, bz + 2.48), (3.16, 3.46, 0.12), p["booth_soffit"])
    g.box((79.15, -11.75, bz + 2.61), (3.28, 3.58, 0.16), p["portal_white"])
    g.box((79.40, -11.35, bz + 2.90), (0.76, 0.34, 0.46), p["cream_trim"])
    g.quad((80.22, -12.75, bz + 0.94), (80.22, -10.75, bz + 0.94), (80.22, -10.75, bz + 2.14), (80.22, -12.75, bz + 2.14), p["office_glass"])
    g.quad((78.30, -10.53, bz + 0.94), (80.00, -10.53, bz + 0.94), (80.00, -10.53, bz + 2.14), (78.30, -10.53, bz + 2.14), p["office_glass"])
    g.box((81.35, -12.65, bz + 0.62), (0.36, 0.38, 1.24), p["booth_dark"])
    g.box((89.15, -12.65, bz + 0.68), (0.28, 0.28, 1.36), p["booth_dark"])
    for ks_sb in range(6):
        g.box((81.70 + (ks_sb + 0.5) * 1.18, -12.65, bz + 1.02), (1.18, 0.06, 0.085), p["boom_red"] if ks_sb % 2 == 0 else p["win_frame_w"])

    # Entrance #3: East Secondary Gated Entrance & Chuangye Corner Return (`s = 128.80..134.40 m, v = -9.40 -> -15.60 m`)
    for sg_ep in (128.80, 134.40):
        g.box((sg_ep, -9.40, bz + 1.04), (0.60, 0.60, 2.08), p["portal_white"])
        g.box((sg_ep, -9.40, bz + 2.11), (0.70, 0.70, 0.08), p["cream_trim"])
    g.box((131.60, -11.50, bz + 0.010), (5.00, 4.20, 0.020), p["driveway_asph"])
    for se_a, se_b in ((129.18, 131.54), (131.66, 134.02)):
        se_c, se_w = 0.5 * (se_a + se_b), se_b - se_a
        for ze_g in (0.20, 0.98, 1.76):
            g.box((se_c, -9.40, bz + ze_g), (se_w, 0.05, 0.05), p["iron_fence"])
        for kp_eg in range(6):
            g.box((se_a + 0.12 + kp_eg * ((se_w - 0.24) / 5.0), -9.40, bz + 0.98), (0.036, 0.036, 1.60), p["iron_fence"])
    g.box((134.40, -15.00, bz + 0.92), (0.50, 0.50, 1.84), p["portal_white"])
    g.box((134.40, -15.00, bz + 1.87), (0.58, 0.58, 0.07), p["cream_trim"])
    g.box((134.40, -12.20, bz + 0.20), (0.28, 5.05, 0.40), p["cream_trim"])
    g.box((134.40, -12.20, bz + 1.62), (0.055, 5.05, 0.055), p["portal_white"])
    for kf_ec in range(7):
        g.box((134.40, -9.95 - kf_ec * 0.72, bz + 1.04), (0.038, 0.038, 1.16), p["portal_white"])

    # Shangdi 5th St East (`g5e`, `Route_01` & `Test03_Chuangye_Gate`): Articulated Corner End-Piers, Inner Hedges, Return Walls & Gate Portals!
    g5e = root.child((P5_1[0] - ox, P5_1[1] - oy, 0.0), YAW5E)
    for v_fe in (-9.3, 9.3):
        sgn_fe = 1.0 if v_fe > 0 else -1.0
        # Bold capped Chuangye Rd x 5th St East corner terminal end-pier (`sf_e = 12.0`) + return fence along Chuangye Rd east side!
        g5e.box((12.0, v_fe, bz + 1.04), (0.64, 0.64, 2.08), p["cream_trim"])
        g5e.box((12.0, v_fe, bz + 2.12), (0.76, 0.76, 0.09), p["booth_roof"])
        for kr_cy in range(1, 3):
            vr_cy = v_fe + sgn_fe * kr_cy * 4.8
            if P5_1[0] + 12.0 * math.cos(YAW5E) - vr_cy * math.sin(YAW5E) <= -13001.5:
                g5e.box((12.0, vr_cy, bz + 0.88), (0.46, 0.46, 1.76), p["cream_trim"])
                g5e.box((12.0, vr_cy, bz + 1.79), (0.54, 0.54, 0.07), p["booth_roof"])
                vm_cy = vr_cy - 0.5 * sgn_fe * 4.8
                g5e.box((12.0, vm_cy, bz + 0.20), (0.28, 4.35, 0.40), p["tan_band"])
                g5e.box((12.0, vm_cy, bz + 1.46), (0.05, 4.35, 0.05), p["iron_fence"])
                g5e.box((12.0, vm_cy, bz + 0.44), (0.05, 4.35, 0.05), p["iron_fence"])
                for kp_cy in range(6):
                    g5e.box((12.0, vm_cy - 1.65 + kp_cy * 0.66, bz + 0.95), (0.036, 0.036, 1.04), p["iron_fence"])
        # Inner evergreen hedge backing along 5th St East north & south fences
        g5e.box((17.4, v_fe + sgn_fe * 0.55, bz + 0.38), (10.4, 0.68, 0.76), p["hedge_green"])
        g5e.box((36.3, v_fe + sgn_fe * 0.55, bz + 0.38), (7.6, 0.68, 0.76), p["hedge_green"])
        for kf_e in range(6):
            sf_e = 12.0 + kf_e * 5.4
            if kf_e == 3:
                # Articulated Campus Gate Portal (`sf_e = 22.8 .. 33.6`, replacing empty fence gap in `Route_01`!)
                for sg_5e in (23.1, 33.3):
                    if P5_1[0] + sg_5e * math.cos(YAW5E) - v_fe * math.sin(YAW5E) <= -13001.2:
                        g5e.box((sg_5e, v_fe, bz + 1.06), (0.62, 0.62, 2.12), p["gate_granite"])
                        g5e.box((sg_5e, v_fe, bz + 2.16), (0.74, 0.74, 0.08), p["booth_roof"])
                        g5e.box((sg_5e, v_fe + sgn_fe * 1.45, bz + 0.88), (0.32, 2.40, 1.76), p["cream_trim"])
                if P5_1[0] + 28.2 * math.cos(YAW5E) - v_fe * math.sin(YAW5E) <= -13001.5:
                    g5e.box((28.2, v_fe + sgn_fe * 1.85, bz + 0.008), (9.4, 3.6, 0.016), p["driveway_asph"])
                    g5e.box((23.9, v_fe + sgn_fe * 2.15, bz + 0.56), (0.32, 0.34, 1.12), p["booth_dark"])
                    for ks_5e in range(6):
                        g5e.box((24.3 + (ks_5e + 0.5) * 1.32, v_fe + sgn_fe * 2.15, bz + 0.96), (1.32, 0.05, 0.075),
                                p["boom_red"] if ks_5e % 2 == 0 else p["win_frame_w"])
                continue
            if kf_e > 0 and P5_1[0] + sf_e * math.cos(YAW5E) - v_fe * math.sin(YAW5E) <= -13001.5:
                g5e.box((sf_e, v_fe, bz + 0.88), (0.44, 0.44, 1.76), p["cream_trim"])
                g5e.box((sf_e, v_fe, bz + 1.79), (0.52, 0.52, 0.07), p["booth_roof"])
            if kf_e < 5 and kf_e not in (2, 3):
                if P5_1[0] + (sf_e + 2.7) * math.cos(YAW5E) - v_fe * math.sin(YAW5E) <= -13001.8:
                    g5e.box((sf_e + 2.7, v_fe, bz + 0.20), (4.95, 0.28, 0.40), p["tan_band"])
                    g5e.box((sf_e + 2.7, v_fe, bz + 1.46), (4.95, 0.05, 0.05), p["iron_fence"])
                    g5e.box((sf_e + 2.7, v_fe, bz + 0.44), (4.95, 0.05, 0.05), p["iron_fence"])
                    for rf_e in range(7):
                        g5e.box((sf_e + 0.6 + rf_e * 0.70, v_fe, bz + 0.95), (0.035, 0.035, 1.05), p["iron_fence"])

    # --- Neighbor B: Far 6-Story Off-White Courtyard Building + East Curved Blue-Teal Roof Wing (`Group 6`: `0.22 m` deep windows & end dark slot) ---
    # Triangulated from `SD_03_facade` (`x = 98..247, y_top = 31.2%`) & `N02-GL-F` (`x = 302..358`):
    # sits deep inside courtyard (`s = 54.4..65.2, v = 59.8..75.4`, exact `10.8 x 15.6 m` footprint preserved)!
    bb_cx, bb_cy = 59.8, 67.6
    bb_w, bb_d = 10.8, 15.6
    b_far = g.child((bb_cx, bb_cy, 0.14), 0.0)
    # Recessed dark core (`0.24 m` inset behind South & West faces for true `0.22 m` 3D punched window cavities!)
    b_far.box((0.12, 0.12, 9.80), (bb_w - 0.26, bb_d - 0.26, 19.56), p["interior_wall"])
    b_far.box((0.0, 0.5 * bb_d - 0.14, 9.80), (bb_w, 0.28, 19.56), p["white_wall"])
    b_far.box((0.5 * bb_w - 0.14, 0.0, 9.80), (0.28, bb_d, 19.56), p["white_wall"])
    b_far.box((0.0, 0.0, 19.68), (bb_w + 0.24, bb_d + 0.24, 0.18), p["cream_trim"])
    # South face (`y = -0.5*bb_d .. -0.5*bb_d + 0.24`): 1F grey plinth + 5 upper white floors with `0.22 m`-deep carved windows + East vertical dark stairwell slot!
    ys_bf = -0.5 * bb_d
    bf_x_edges = [-5.40, -3.98, -2.82, -0.58, 0.58, 2.52, 3.68, 4.16, 5.10, 5.40]
    bf_win_xs = (-3.40, 0.00, 3.10)
    for idx_bfx in range(len(bf_x_edges) - 1):
        xa_bf, xb_bf = bf_x_edges[idx_bfx], bf_x_edges[idx_bfx + 1]
        xc_bf, xw_bf = 0.5 * (xa_bf + xb_bf), xb_bf - xa_bf
        is_bf_win = any(abs(xc_bf - wx_b) < 0.20 for wx_b in bf_win_xs)
        is_bf_slot = abs(xc_bf - 4.63) < 0.20
        if is_bf_slot:
            # East end vertical dark-glass stairwell shadow slot (`端部暗带`, `x = 4.16..5.10`) adjoining the blue-teal wing!
            b_far.box((xc_bf, ys_bf + 0.12, 0.42), (xw_bf, 0.24, 0.84), p["campus_grey"])
            b_far.quad((xa_bf, ys_bf + 0.20, 0.84), (xb_bf, ys_bf + 0.20, 0.84),
                       (xb_bf, ys_bf + 0.20, 19.10), (xa_bf, ys_bf + 0.20, 19.10), p["office_glass"])
            b_far.box((xc_bf, ys_bf + 0.12, 19.35), (xw_bf, 0.24, 0.50), p["white_wall"])
            for fi_bs in range(6):
                b_far.box((xc_bf, ys_bf + 0.17, 3.30 + fi_bs * 3.10), (xw_bf, 0.08, 0.10), p["campus_grey"])
        elif not is_bf_win:
            b_far.box((xc_bf, ys_bf + 0.12, 1.65), (xw_bf, 0.24, 3.30), p["campus_grey"])
            b_far.box((xc_bf, ys_bf + 0.12, 11.45), (xw_bf, 0.24, 16.30), p["white_wall"])
        else:
            for fi_b in range(6):
                zf_b = 0.85 + fi_b * 3.10
                mat_sp = p["campus_grey"] if fi_b == 0 else p["white_wall"]
                z_sp0 = 0.0 if fi_b == 0 else (0.85 + (fi_b - 1) * 3.10 + 1.38)
                b_far.box((xc_bf, ys_bf + 0.12, 0.5 * (z_sp0 + zf_b)), (xw_bf, 0.24, zf_b - z_sp0), mat_sp)
                if fi_b == 5:
                    b_far.box((xc_bf, ys_bf + 0.12, 0.5 * (zf_b + 1.38 + 19.60)), (xw_bf, 0.24, 19.60 - (zf_b + 1.38)), p["white_wall"])
                b_far.box((xc_bf, ys_bf + 0.11, zf_b + 0.02), (xw_bf + 0.06, 0.24, 0.05), p["cream_trim"])
                b_far.quad((xa_bf, ys_bf + 0.22, zf_b + 0.04), (xb_bf, ys_bf + 0.22, zf_b + 0.04),
                           (xb_bf, ys_bf + 0.22, zf_b + 1.36), (xa_bf, ys_bf + 0.22, zf_b + 1.36), p["office_glass"])
                b_far.box((xc_bf, ys_bf + 0.18, zf_b + 0.70), (0.045, 0.06, 1.32), p["win_frame_w"])
                if fi_b >= 1 and (fi_b + int(round(xc_bf))) % 2 == 0:
                    b_far.box((xc_bf + 0.22, ys_bf - 0.16, zf_b - 0.24), (0.56, 0.30, 0.38), p["campus_grey"])
    # West return wall (`x = -0.5*bb_w`, visible obliquely in `Test_N02_GL_F`!) with 2 columns of recessed windows
    xw_bf = -0.5 * bb_w
    bf_y_edges = [-7.80, -4.40, -3.20, 2.60, 3.80, 7.80]
    for idx_bfy in range(len(bf_y_edges) - 1):
        ya_bf, yb_bf = bf_y_edges[idx_bfy], bf_y_edges[idx_bfy + 1]
        yc_bf, yw_bf = 0.5 * (ya_bf + yb_bf), yb_bf - ya_bf
        if abs(yc_bf - (-3.80)) > 0.2 and abs(yc_bf - 3.20) > 0.2:
            b_far.box((xw_bf + 0.12, yc_bf, 1.65), (0.24, yw_bf, 3.30), p["campus_grey"])
            b_far.box((xw_bf + 0.12, yc_bf, 11.45), (0.24, yw_bf, 16.30), p["white_wall"])
        else:
            b_far.box((xw_bf + 0.12, yc_bf, 1.65), (0.24, yw_bf, 3.30), p["campus_grey"])
            for fi_bw in range(1, 6):
                zf_bw = 0.85 + fi_bw * 3.10
                z_spw = 3.30 if fi_bw == 1 else (0.85 + (fi_bw - 1) * 3.10 + 1.38)
                b_far.box((xw_bf + 0.12, yc_bf, 0.5 * (z_spw + zf_bw)), (0.24, yw_bf, zf_bw - z_spw), p["white_wall"])
                if fi_bw == 5:
                    b_far.box((xw_bf + 0.12, yc_bf, 0.5 * (zf_bw + 1.38 + 19.60)), (0.24, yw_bf, 19.60 - (zf_bw + 1.38)), p["white_wall"])
                b_far.quad((xw_bf + 0.22, yb_bf, zf_bw + 0.04), (xw_bf + 0.22, ya_bf, zf_bw + 0.04),
                           (xw_bf + 0.22, ya_bf, zf_bw + 1.36), (xw_bf + 0.22, yb_bf, zf_bw + 1.36), p["office_glass"])
    # 5-story East Wing with Curved Blue-Teal Barrel/Mansard Roof (`SD_03_facade` `x = 220..247`)
    b_far.box((0.5 * bb_w + 2.55, 0.3, 7.60), (5.10, bb_d - 1.2, 15.20), p["white_wall"])
    b_far.cylinder((0.5 * bb_w - 0.1, -0.5 * bb_d + 0.7, 15.10), (0.5 * bb_w + 5.05, -0.5 * bb_d + 0.7, 15.10), 2.55, p["teal_roof"], 16)
    b_far.box((0.5 * bb_w + 2.55, 0.55, 16.35), (5.05, bb_d - 2.2, 2.50), p["teal_roof"])

    # --- Neighbor A: L-Shaped Stepped Grey-Stone `昊海大厦` & 2F Curved Cylindrical Rotunda (`海淀留学人员发展园`) ---
    # Multi-station triangulated (`Q06-GL-F`, `N02-GL-F/R`, `Q06-GL-R`, `N02-WJ-F/R`, `SD_03_facade`, `Test03_SD5_Lane_S20/S54/S88`):
    #   - 2F Curved Rotunda (`昊海灰色弧窗`) sits in the L-shaped SW pocket (`center s=28.35, v=31.65, R=5.85 m, v_south=25.80 m`),
    #     leaving the real `16.4 m` fenced front parking + aisle yard (`Q06-GL-F`) while tightening reverse exposure (`反向露边`)
    #     past Haohai 6F's SW corner (`s=33.30, v=26.45`) in `Test_N02_GL_R` to `~2.8%` (`N02-GL-R` true `2.4%`, `x/W=0.518..0.542`)!
    #   - 6F SE Front Wing (`s=33.30..46.35, v=26.45..81.45, Z=20.14 m`) keeps exact `12.15 m` N-S / `5.99 m` E-W courtyard gap to guard booth,
    #   - Central 6F+Stair Core (`s=27.10..33.40, v=33.80..56.00`) & West 4F Info Rd Wing (`s=17.80..27.10, v=36.20..64.00, Z=15.14 m`).
    ir_stone = p["haohai_stone"]
    ir_stone_alt = p["haohai_stone_alt"]
    hh_glass = p["haohai_frame_glass"]

    # 1) 2F Curved Cylindrical Corner Rotunda (`昊海灰色弧窗`, Group 5 calibrated setback & reverse exposure, deep 1F colonnade & curved ribbon glass)
    rot_wx, rot_wy = pt5(28.35, 31.65)
    rot_sc = root.child((rot_wx - ox, rot_wy - oy, 0.14), YAW5)
    rot_r = 5.85
    # Grounded granite apron ring + deep 1F shadow cavity (`r_inner = rot_r - 1.42 = 4.43 m`) behind outer colonnade piers
    rot_sc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 0.05), rot_r + 0.18, p["rustic_granite"], 28)
    rot_sc.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, 3.60), rot_r - 1.66, p["interior_wall"], 24)
    rot_sc.cylinder((0.0, 0.0, 0.05), (0.0, 0.0, 0.44), rot_r - 1.32, p["haohai_base"], 24)
    rot_sc.cylinder((0.0, 0.0, 0.44), (0.0, 0.0, 3.56), rot_r - 1.40, hh_glass, 24)
    # Deep dark curved 1F colonnade ceiling soffit (`z = 3.56..3.84 m`) casting authentic shadow over 1F piers
    rot_sc.cylinder((0.0, 0.0, 3.56), (0.0, 0.0, 3.66), rot_r - 0.14, p["booth_soffit"], 28)
    rot_sc.cylinder((0.0, 0.0, 3.66), (0.0, 0.0, 3.84), rot_r - 0.04, p["haohai_base"], 28)
    # 1F radial granite colonnade piers, radial ceiling beams & recessed SW curved lobby entrance frame (`ang = -112 deg`)
    for ka_r in range(10):
        ang_deg_r = -172.0 + ka_r * 19.6
        ang_r = math.radians(ang_deg_r)
        pr_sc = rot_sc.child(((rot_r - 0.34) * math.cos(ang_r), (rot_r - 0.34) * math.sin(ang_r), 0.05), ang_r)
        pr_sc.box((0.0, 0.0, 1.78), (0.48, 0.44, 3.56), p["rustic_granite"])
        pr_sc.box((0.0, 0.0, 0.20), (0.54, 0.50, 0.40), p["haohai_base"])
        pr_sc.box((-0.52, 0.0, 3.44), (1.14, 0.32, 0.20), p["booth_dark"])
    ent_ang = math.radians(-114.0)
    ent_sc = rot_sc.child(((rot_r - 1.34) * math.cos(ent_ang), (rot_r - 1.34) * math.sin(ent_ang), 0.05), ent_ang)
    ent_sc.box((0.0, 0.0, 1.32), (0.14, 2.04, 2.64), p["alu_silver"])
    ent_sc.quad((0.08, -0.92, 0.04), (0.08, 0.92, 0.04), (0.08, 0.92, 2.50), (0.08, -0.92, 2.50), p["shop_glass"])
    for sgn_ed in (-0.16, 0.16):
        ent_sc.cylinder((0.12, sgn_ed, 0.88), (0.12, sgn_ed, 1.42), 0.016, p["inox"], 6)
    # 2F lower curved stone spandrel (`z = 3.84..4.88 m`), recessed horizontal curved ribbon window (`z = 4.88..7.08 m`) & upper parapet (`z = 7.08..8.68 m`)
    rot_sc.cylinder((0.0, 0.0, 3.84), (0.0, 0.0, 4.88), rot_r, ir_stone, 32)
    rot_sc.cylinder((0.0, 0.0, 4.82), (0.0, 0.0, 4.92), rot_r + 0.045, ir_stone_alt, 32)
    rot_sc.cylinder((0.0, 0.0, 4.88), (0.0, 0.0, 4.94), rot_r - 0.10, p["alu_silver"], 32)
    rot_sc.cylinder((0.0, 0.0, 4.94), (0.0, 0.0, 7.02), rot_r - 0.20, hh_glass, 32)
    rot_sc.cylinder((0.0, 0.0, 6.44), (0.0, 0.0, 6.51), rot_r - 0.14, p["alu_silver"], 32)
    rot_sc.cylinder((0.0, 0.0, 7.02), (0.0, 0.0, 7.08), rot_r - 0.10, p["alu_silver"], 32)
    for km_r in range(16):
        ang_m = math.radians(-176.0 + km_r * 13.0)
        mr_sc = rot_sc.child(((rot_r - 0.15) * math.cos(ang_m), (rot_r - 0.15) * math.sin(ang_m), 0.0), ang_m)
        mr_sc.box((0.0, 0.0, 5.98), (0.08, 0.055, 2.12), p["dark_band"])
        mr_sc.box((0.04, 0.0, 5.98), (0.02, 0.036, 2.10), p["alu_silver"])
        if km_r % 2 == 0:
            mr_sc.box((0.155, 0.0, 4.35), (0.025, 0.022, 0.98), ir_stone_alt)
            mr_sc.box((0.155, 0.0, 7.82), (0.025, 0.022, 1.32), ir_stone_alt)
    rot_sc.cylinder((0.0, 0.0, 7.08), (0.0, 0.0, 7.18), rot_r + 0.045, ir_stone_alt, 32)
    rot_sc.cylinder((0.0, 0.0, 7.16), (0.0, 0.0, 8.50), rot_r, ir_stone, 32)
    rot_sc.cylinder((0.0, 0.0, 8.50), (0.0, 0.0, 8.68), rot_r + 0.08, ir_stone_alt, 32)
    # Non-penetrating 2F stone & glass-corner transition neck (`s = 27.20..33.30, v = 27.60..33.80, z = 0..8.68 m`)
    # Meets `b_near` west wall (`s = 33.30`) & `c6_sc` south wall (`v = 33.80`) cleanly inside the L-pocket!
    nk_cx, nk_cy = 0.5 * (27.20 + 33.30), 0.5 * (27.60 + 33.80)
    nk_w, nk_d = 33.30 - 27.20, 33.80 - 27.60
    g.box((nk_cx, nk_cy, 0.14 + 1.92), (nk_w, nk_d, 3.84), p["haohai_base"])
    g.box((nk_cx, nk_cy, 0.14 + 4.36), (nk_w, nk_d, 1.04), ir_stone)
    g.box((nk_cx, nk_cy + 0.10, 0.14 + 5.98), (nk_w - 0.24, nk_d - 0.20, 2.20), hh_glass)
    g.quad((32.10, 27.58, 0.14 + 4.94), (33.28, 27.58, 0.14 + 4.94),
           (33.28, 27.58, 0.14 + 7.02), (32.10, 27.58, 0.14 + 7.02), hh_glass)
    g.box((32.72, 27.56, 0.14 + 5.98), (0.06, 0.06, 2.12), p["alu_silver"])
    g.box((nk_cx, nk_cy, 0.14 + 7.80), (nk_w, nk_d, 1.44), ir_stone)
    g.box((nk_cx, nk_cy, 0.14 + 8.59), (nk_w + 0.12, nk_d + 0.12, 0.18), ir_stone_alt)
    # Courtyard flagpole (`Q06-GL-F` left foreground)
    g.box((20.8, 13.5, 0.14 + 0.22), (0.76, 0.76, 0.44), p["rustic_granite"])
    g.cylinder((20.8, 13.5, 0.58), (20.8, 13.5, 11.8), 0.065, p["inox"], 8, r2=0.028)
    # Chamfered SW corner wrought-iron fence link (`(18.2, 9.38) -> (13.45, 13.65)`) closing Information Rd x 5th St corner
    _fence_run_world(root, p, pt5(18.2, 9.38)[0], pt5(18.2, 9.38)[1], pt5(13.45, 13.65)[0], pt5(13.45, 13.65)[1])

    # 2) West 4-Story Wing along Information Rd (`s = 17.80..27.10, v = 36.20..64.00, Z_local = 15.00 m`, `N02-WJ-F/R` & `N02-GL-R`!)
    w4_sc = g.child((22.45, 50.10, 0.14), 0.0)
    w4_w, w4_d = 9.30, 27.80
    # 1F dark granite base with pilasters & recessed dark windows on west & north faces (`反向可见背面`)
    w4_sc.box((0.0, 0.0, 1.90), (w4_w - 0.36, w4_d - 0.36, 3.80), p["interior_wall"])
    w4_sc.box((0.0, 0.0, 0.22), (w4_w - 0.08, w4_d - 0.08, 0.44), p["haohai_base"])
    w4_sc.box((0.0, 0.0, 3.62), (w4_w - 0.04, w4_d - 0.04, 0.36), p["haohai_base"])
    for ky_w4p in range(-5, 6):
        w4_sc.box((-0.5 * w4_w + 0.18, ky_w4p * 3.05, 1.90), (0.44, 0.54, 3.80), p["haohai_base"])
    w4_sc.quad((-0.5 * w4_w + 0.22, 0.5 * w4_d - 1.2, 0.48), (-0.5 * w4_w + 0.22, -0.5 * w4_d + 1.2, 0.48),
               (-0.5 * w4_w + 0.22, -0.5 * w4_d + 1.2, 3.40), (-0.5 * w4_w + 0.22, 0.5 * w4_d - 1.2, 3.40), hh_glass)
    for kx_n4p in (-3.6, -1.2, 1.2, 3.6):
        w4_sc.box((kx_n4p, 0.5 * w4_d - 0.18, 1.90), (0.54, 0.44, 3.80), p["haohai_base"])
    w4_sc.quad((0.5 * w4_w - 0.9, 0.5 * w4_d - 0.22, 0.48), (-0.5 * w4_w + 0.9, 0.5 * w4_d - 0.22, 0.48),
               (-0.5 * w4_w + 0.9, 0.5 * w4_d - 0.22, 3.40), (0.5 * w4_w - 0.9, 0.5 * w4_d - 0.22, 3.40), hh_glass)
    # 2F-4F recessed dark window core + protruding stone spandrel bands (`true 16 cm window reveal on all 4 sides!`)
    w4_sc.box((0.0, 0.0, 9.40), (w4_w - 0.36, w4_d - 0.36, 11.20), p["interior_wall"])
    w4_sc.box((0.0, 0.0, 4.14), (w4_w, w4_d, 0.68), ir_stone)
    w4_sc.box((0.0, 0.0, 14.54), (w4_w, w4_d, 0.92), ir_stone)
    w4_sc.box((0.0, 0.0, 15.08), (w4_w + 0.18, w4_d + 0.18, 0.16), ir_stone_alt)
    for sx_c4 in (-1.0, 1.0):
        for sy_c4 in (-1.0, 1.0):
            w4_sc.box((sx_c4 * (0.5 * w4_w - 0.55), sy_c4 * (0.5 * w4_d - 0.55), 9.40), (1.10, 1.10, 11.20), ir_stone)
    for fi_w4 in range(3):
        zw4 = 4.48 + fi_w4 * 3.32
        wh4 = 1.78
        if fi_w4 < 2:
            w4_sc.box((0.0, 0.0, zw4 + wh4 + 0.77), (w4_w, w4_d, 1.54), ir_stone)
        w4_sc.box((0.0, 0.0, zw4 - 0.03), (w4_w + 0.06, w4_d + 0.06, 0.07), ir_stone_alt)
        # South, West, North (reverse-visible!), and East-North (`v > 56`) recessed ribbon windows + upper transom bars
        w4_sc.quad((-0.5 * w4_w + 1.10, -0.5 * w4_d + 0.14, zw4), (0.5 * w4_w - 1.10, -0.5 * w4_d + 0.14, zw4),
                   (0.5 * w4_w - 1.10, -0.5 * w4_d + 0.14, zw4 + wh4), (-0.5 * w4_w + 1.10, -0.5 * w4_d + 0.14, zw4 + wh4), hh_glass)
        w4_sc.box((0.0, -0.5 * w4_d + 0.11, zw4 + wh4 - 0.52), (w4_w - 2.20, 0.05, 0.05), p["alu_silver"])
        w4_sc.quad((-0.5 * w4_w + 0.14, 0.5 * w4_d - 1.10, zw4), (-0.5 * w4_w + 0.14, -0.5 * w4_d + 1.10, zw4),
                   (-0.5 * w4_w + 0.14, -0.5 * w4_d + 1.10, zw4 + wh4), (-0.5 * w4_w + 0.14, 0.5 * w4_d - 1.10, zw4 + wh4), hh_glass)
        w4_sc.box((-0.5 * w4_w + 0.11, 0.0, zw4 + wh4 - 0.52), (0.05, w4_d - 2.20, 0.05), p["alu_silver"])
        for ym_w4 in range(-12, 14, 4):
            w4_sc.box((-0.5 * w4_w + 0.11, float(ym_w4), zw4 + 0.5 * wh4), (0.05, 0.06, wh4), p["alu_silver"])
        # North rear elevation window band (`Test03_N02_WJ_R` & north holdout views!)
        w4_sc.quad((0.5 * w4_w - 1.10, 0.5 * w4_d - 0.14, zw4), (-0.5 * w4_w + 1.10, 0.5 * w4_d - 0.14, zw4),
                   (-0.5 * w4_w + 1.10, 0.5 * w4_d - 0.14, zw4 + wh4), (0.5 * w4_w - 1.10, 0.5 * w4_d - 0.14, zw4 + wh4), hh_glass)
        w4_sc.box((0.0, 0.5 * w4_d - 0.11, zw4 + wh4 - 0.52), (w4_w - 2.20, 0.05, 0.05), p["alu_silver"])
        for xm_n4 in (-1.6, 1.6):
            w4_sc.box((xm_n4, 0.5 * w4_d - 0.11, zw4 + 0.5 * wh4), (0.06, 0.05, wh4), p["alu_silver"])
        # East return window on north projection (`v = 56..64`, north of `c6_sc`)
        w4_sc.quad((0.5 * w4_w - 0.14, 9.2, zw4), (0.5 * w4_w - 0.14, 0.5 * w4_d - 1.10, zw4),
                   (0.5 * w4_w - 0.14, 0.5 * w4_d - 1.10, zw4 + wh4), (0.5 * w4_w - 0.14, 9.2, zw4 + wh4), hh_glass)

    # 3) Central Stepped 6F + Stair/Elevator Tower Core (`s = 27.1..33.4, v = 33.8..56.0, Z_local = 20.16 m`)
    c6_sc = g.child((30.25, 44.90, 0.14), 0.0)
    c6_w, c6_d = 6.30, 22.20
    c6_sc.box((-0.85, 0.0, 10.08), (4.60, c6_d, 20.16), ir_stone)
    c6_sc.box((-0.85, 0.0, 20.24), (4.76, c6_d + 0.16, 0.16), ir_stone_alt)
    # Recessed lower neck link (`s = 31.4..33.4, Z_local = 18.72 m`) forming the real roof step notch seen in `Q06-GL-F`!
    c6_sc.box((2.15, 0.0, 9.36), (2.00, c6_d - 0.4, 18.72), ir_stone_alt)
    for fi_c6 in range(5):
        zc6 = 4.44 + fi_c6 * 3.04
        # South stair-core recessed windows (`true 14 cm recess + upper transom`)
        c6_sc.box((-0.85, -0.5 * c6_d + 0.07, zc6 + 0.84), (3.44, 0.16, 1.70), p["interior_wall"])
        c6_sc.quad((-2.52, -0.5 * c6_d + 0.12, zc6), (0.82, -0.5 * c6_d + 0.12, zc6),
                   (0.82, -0.5 * c6_d + 0.12, zc6 + 1.68), (-2.52, -0.5 * c6_d + 0.12, zc6 + 1.68), hh_glass)
        c6_sc.box((-0.85, -0.5 * c6_d + 0.09, zc6 + 0.84), (0.07, 0.06, 1.68), p["alu_silver"])
        c6_sc.box((-0.85, -0.5 * c6_d + 0.09, zc6 + 1.18), (3.34, 0.05, 0.05), p["alu_silver"])
        # North & upper-west (`fi_c6 >= 4`) rear windows visible from reverse north-west views
        c6_sc.quad((0.82, 0.5 * c6_d + 0.02, zc6), (-2.52, 0.5 * c6_d + 0.02, zc6),
                   (-2.52, 0.5 * c6_d + 0.02, zc6 + 1.68), (0.82, 0.5 * c6_d + 0.02, zc6 + 1.68), hh_glass)
        if fi_c6 >= 3:
            c6_sc.quad((-3.17, 7.5, zc6), (-3.17, -7.5, zc6), (-3.17, -7.5, zc6 + 1.68), (-3.17, 7.5, zc6 + 1.68), hh_glass)
    c6_sc.quad((-2.20, -0.5 * c6_d - 0.02, 18.98), (0.10, -0.5 * c6_d - 0.02, 18.98),
               (0.10, -0.5 * c6_d - 0.02, 19.74), (-2.20, -0.5 * c6_d - 0.02, 19.74), hh_glass)

    # 4) South-East 6-Story Main Wing (`P02 OptC + P04 window proportions, deep east recesses, stone joints, 1F canopies & north rear facade`)
    ba_w, ba_d = 13.05, 55.00
    ba_cx, ba_cy = 39.825, 53.95
    b_near = g.child((ba_cx, ba_cy, 0.14), 0.0)
    xe_outer = 0.5 * ba_w
    xw_outer = -0.5 * ba_w
    ys_outer = -0.5 * ba_d
    yn_outer = 0.5 * ba_d
    ys_recess = ys_outer + 0.18

    # 1F Dark Granite Plinth, Recessed Glazed Base (`z = 0..3.88 m`), South & East Entrance Canopies & Door Frames (`入口雨棚与门框`)
    b_near.box((0.0, 0.0, 1.94), (ba_w - 0.44, ba_d - 0.44, 3.88), p["haohai_base"])
    b_near.box((0.0, ys_outer + 0.12, 0.24), (ba_w - 0.12, 0.40, 0.48), p["haohai_base"])
    for xp_s in (xw_outer + 0.40, -3.90, -1.30, 1.30, 3.90, xe_outer - 0.40):
        b_near.box((xp_s, ys_outer + 0.18, 1.94), (0.68, 0.46, 3.88), p["haohai_base"])
        b_near.box((xp_s, yn_outer - 0.18, 1.94), (0.68, 0.46, 3.88), p["haohai_base"])
    b_near.quad((xw_outer + 0.85, ys_outer + 0.20, 0.52), (xe_outer - 0.85, ys_outer + 0.20, 0.52),
                (xe_outer - 0.85, ys_outer + 0.20, 3.42), (xw_outer + 0.85, ys_outer + 0.20, 3.42), hh_glass)
    b_near.quad((xe_outer - 0.85, yn_outer - 0.20, 0.52), (xw_outer + 0.85, yn_outer - 0.20, 0.52),
                (xw_outer + 0.85, yn_outer - 0.20, 3.42), (xe_outer - 0.85, yn_outer - 0.20, 3.42), hh_glass)
    for ky_col in range(-3, 4):
        b_near.box((xe_outer - 0.22, ky_col * 7.6, 1.94), (0.52, 0.64, 3.88), p["rustic_granite"])
    b_near.quad((xe_outer - 0.20, ys_outer + 1.2, 0.48), (xe_outer - 0.20, yn_outer - 1.2, 0.48),
                (xe_outer - 0.20, yn_outer - 1.2, 3.42), (xe_outer - 0.20, ys_outer + 1.2, 3.42), hh_glass)
    # 1F South Front Secondary Canopy & Silver Door Frame (`x = 0.0, y = ys_outer`)
    b_near.box((0.0, ys_outer - 0.55, 0.04), (3.10, 1.25, 0.08), p["rustic_granite"])
    b_near.box((0.0, ys_outer + 0.08, 1.38), (2.30, 0.14, 2.68), p["alu_silver"])
    b_near.quad((-1.02, ys_outer + 0.02, 0.08), (1.02, ys_outer + 0.02, 0.08),
                (1.02, ys_outer + 0.02, 2.58), (-1.02, ys_outer + 0.02, 2.58), p["shop_glass"])
    b_near.box((0.0, ys_outer - 0.68, 3.24), (3.30, 1.50, 0.14), p["booth_dark"])
    b_near.box((0.0, ys_outer - 0.68, 3.33), (3.16, 1.38, 0.04), p["inox"])
    for sgn_tr in (-1.25, 1.25):
        b_near.beam((sgn_tr, ys_outer + 0.04, 3.92), (sgn_tr, ys_outer - 1.26, 3.32), 0.035, 0.035, p["inox"])
    # 1F East Courtyard Side Entrance Canopy & Framed Double Doors (`y = -11.4 m`, directly visible in reverse `Test_N02_GL_R`!)
    ye_door = -11.40
    b_near.box((xe_outer + 0.58, ye_door, 0.04), (1.35, 3.60, 0.08), p["rustic_granite"])
    b_near.box((xe_outer - 0.06, ye_door, 1.44), (0.16, 2.64, 2.80), p["alu_silver"])
    b_near.quad((xe_outer + 0.01, ye_door - 1.18, 0.08), (xe_outer + 0.01, ye_door + 1.18, 0.08),
                (xe_outer + 0.01, ye_door + 1.18, 2.68), (xe_outer + 0.01, ye_door - 1.18, 2.68), p["shop_glass"])
    b_near.box((xe_outer + 0.02, ye_door, 1.38), (0.06, 0.08, 2.60), p["alu_silver"])
    for sgn_eh in (-0.18, 0.18):
        b_near.cylinder((xe_outer + 0.07, ye_door + sgn_eh, 0.94), (xe_outer + 0.07, ye_door + sgn_eh, 1.48), 0.016, p["inox"], 6)
    b_near.box((xe_outer + 0.72, ye_door, 3.30), (1.62, 3.85, 0.15), p["booth_dark"])
    b_near.box((xe_outer + 0.72, ye_door, 3.40), (1.50, 3.70, 0.04), p["inox"])
    b_near.box((xe_outer + 0.55, ye_door, 3.21), (1.10, 2.40, 0.03), p["interior_light"])
    for sgn_er in (-1.45, 1.45):
        b_near.beam((xe_outer - 0.02, ye_door + sgn_er, 3.98), (xe_outer + 1.38, ye_door + sgn_er, 3.38), 0.038, 0.038, p["inox"])

    # Upper 2F-6F Recessed Core (`recessed 0.20 m on East, South & North so ALL side slots & ribbon windows have TRUE 3D depth!`)
    b_near.box((-0.10, 0.0, 11.86), (ba_w - 0.22, ba_d - 0.36, 15.96), p["interior_wall"])
    b_near.box((0.0, 0.0, 3.96), (ba_w + 0.12, ba_d + 0.12, 0.16), ir_stone_alt)
    b_near.box((0.0, 0.0, 19.92), (ba_w + 0.20, ba_d + 0.20, 0.16), ir_stone_alt)
    # West upper grey-stone wall (`x = xw_outer..xw_outer+0.24`), with north-west rear windows (`v = 56..81, y_local = +2.5..+26.0`)
    b_near.box((xw_outer + 0.12, 0.0, 11.94), (0.24, ba_d, 15.80), ir_stone)

    pf_x0, pf_x1 = -1.95, xe_outer - 0.72
    pf_cx = 0.5 * (pf_x0 + pf_x1)
    pf_w = pf_x1 - pf_x0
    b_near.box((0.5 * (pf_x0 + xe_outer), ys_outer + 0.09, 0.5 * (16.92 + 19.84)), (xe_outer - pf_x0, 0.18, 19.84 - 16.92), ir_stone)
    b_near.box((0.5 * (pf_x0 + xe_outer), ys_outer + 0.09, 0.5 * (4.04 + 4.42)), (xe_outer - pf_x0, 0.18, 0.38), ir_stone)
    b_near.box((0.5 * (pf_x1 + xe_outer), ys_outer + 0.09, 0.5 * (4.42 + 16.92)), (0.72, 0.18, 12.50), ir_stone)
    b_near.box((0.5 * (xw_outer + pf_x0), ys_outer + 0.09, 0.5 * (4.04 + 19.84)), (pf_x0 - xw_outer, 0.18, 19.84 - 4.04), ir_stone)

    # Recessed 2F-5F Dark-Glass Picture-Frame (`pf_x0 .. pf_x1, z = 4.42 .. 16.92`) + Proud Central Grey Stone Panel!
    b_near.quad((pf_x0, ys_recess, 4.42), (pf_x1, ys_recess, 4.42),
                (pf_x1, ys_recess, 16.92), (pf_x0, ys_recess, 16.92), hh_glass)
    b_near.box((pf_cx, ys_outer + 0.07, 10.67), (pf_w - 1.80, 0.24, 10.70), ir_stone)
    for zm_pf in (4.44, 7.55, 10.67, 13.79, 16.90):
        b_near.box((pf_cx, ys_recess - 0.02, zm_pf), (pf_w, 0.06, 0.07), p["dark_band"])
    for xm_pf in (pf_x0 + 0.03, pf_x0 + 0.90, pf_x1 - 0.90, pf_x1 - 0.03):
        b_near.box((xm_pf, ys_recess - 0.02, 10.67), (0.06, 0.06, 12.50), p["dark_band"])
    # Dry-hung granite panel joint grid (`石材分格`) across south central panel, 6F frieze & west pier
    for xj_st in (pf_cx - 1.95, pf_cx - 0.65, pf_cx + 0.65, pf_cx + 1.95):
        b_near.box((xj_st, ys_outer - 0.052, 10.67), (0.022, 0.014, 10.66), ir_stone_alt)
        b_near.box((xj_st, ys_outer - 0.008, 18.38), (0.022, 0.014, 2.86), ir_stone_alt)
    for zj_st in (6.10, 7.55, 9.10, 10.67, 12.22, 13.79, 15.35, 16.92, 18.38):
        if zj_st <= 16.92:
            b_near.box((pf_cx, ys_outer - 0.052, zj_st), (pf_w - 1.82, 0.014, 0.022), ir_stone_alt)
        else:
            b_near.box((0.5 * (pf_x0 + xe_outer), ys_outer - 0.008, zj_st), (xe_outer - pf_x0 - 0.1, 0.014, 0.022), ir_stone_alt)

    # East Facade True 3D Carved Architecture (`侧墙深凹`, verified on `N02-GL-R` & `Q06-GL-R`!):
    #   - SE corner stone return pier (`y = -27.50..-26.78`) + DEEP 2F-5F vertical dark-glass recess (`y = -26.78..-24.88, depth = 0.20 m`)
    #   - Pier (`y = -24.88..-23.95`) + South ribbon window zone (`y = -23.95..-14.20`)
    #   - Stair/service stone bay (`y = -14.20..-8.60`) with TWO narrow recessed paired windows per floor (`y = -12.75, -10.05`)!
    #   - North ribbon window zone (`y = -8.60..+25.80`) + NE corner stone pier (`y = +25.80..+27.50`)
    b_near.box((xe_outer - 0.10, 0.5 * (-27.50 - 26.78), 11.94), (0.20, 0.72, 15.80), ir_stone)
    b_near.box((xe_outer - 0.10, 0.5 * (-26.78 - 24.88), 0.5 * (16.92 + 19.84)), (0.20, 1.90, 19.84 - 16.92), ir_stone)
    b_near.box((xe_outer - 0.10, 0.5 * (-26.78 - 24.88), 0.5 * (4.04 + 4.42)), (0.20, 1.90, 0.38), ir_stone)
    b_near.quad((xe_outer - 0.18, -26.76, 4.42), (xe_outer - 0.18, -24.90, 4.42),
                (xe_outer - 0.18, -24.90, 16.92), (xe_outer - 0.18, -26.76, 16.92), hh_glass)
    for zm_es in (7.55, 10.67, 13.79):
        b_near.box((xe_outer - 0.16, -25.83, zm_es), (0.05, 1.86, 0.07), p["dark_band"])
    b_near.box((xe_outer - 0.10, 0.5 * (-24.88 - 23.95), 11.94), (0.20, 0.93, 15.80), ir_stone)
    b_near.box((xe_outer - 0.10, 0.5 * (25.80 + 27.50), 11.94), (0.20, 1.70, 15.80), ir_stone)
    # Stair/core vertical stone piers framing the two narrow paired service windows (`y = -14.20..-8.60`)
    for ya_st, yb_st in ((-14.20, -13.30), (-12.20, -10.60), (-9.50, -8.60)):
        b_near.box((xe_outer - 0.10, 0.5 * (ya_st + yb_st), 11.94), (0.20, yb_st - ya_st, 15.80), ir_stone)
    # North rear wall (`y = yn_outer`, visible from north-west reverse views!)
    b_near.box((0.0, yn_outer - 0.09, 4.24), (ba_w, 0.18, 0.40), ir_stone)
    b_near.box((0.0, yn_outer - 0.09, 19.34), (ba_w, 0.18, 1.00), ir_stone)
    for x_np in (xw_outer + 0.55, xe_outer - 0.55):
        b_near.box((x_np, yn_outer - 0.09, 11.94), (1.10, 0.18, 15.80), ir_stone)

    # 2F-6F Window Proportions (`1.80 m` height with 3-pane mullions & upper transom bar) across South, East, North & NW faces!
    sw_win_x0, sw_win_x1 = xw_outer + 0.85, pf_x0 - 0.75
    sw_win_cx, sw_win_w = 0.5 * (sw_win_x0 + sw_win_x1), sw_win_x1 - sw_win_x0
    for kz_ba in range(5):
        zm_ba = 4.46 + kz_ba * 3.10
        wh_ba = 1.80
        zt_ba = zm_ba + wh_ba
        # 1) South-west single window column (`2F-6F`, 3 vertical panes + upper horizontal transom at `zt_ba - 0.54`)
        b_near.box((sw_win_cx, ys_outer + 0.07, zm_ba + 0.5 * wh_ba), (sw_win_w + 0.10, 0.20, wh_ba + 0.04), p["interior_wall"])
        b_near.quad((sw_win_x0, ys_outer + 0.14, zm_ba), (sw_win_x1, ys_outer + 0.14, zm_ba),
                    (sw_win_x1, ys_outer + 0.14, zt_ba), (sw_win_x0, ys_outer + 0.14, zt_ba), hh_glass)
        b_near.box((sw_win_cx, ys_outer - 0.02, zm_ba - 0.03), (sw_win_w + 0.18, 0.09, 0.07), ir_stone_alt)
        b_near.box((sw_win_cx, ys_outer + 0.11, zt_ba - 0.54), (sw_win_w, 0.05, 0.05), p["alu_silver"])
        for f_swm in (-1.0 / 6.0, 1.0 / 6.0):
            b_near.box((sw_win_cx + f_swm * sw_win_w, ys_outer + 0.11, zm_ba + 0.5 * wh_ba), (0.055, 0.05, wh_ba), p["alu_silver"])

        # 2) East facade spandrel bands + recessed ribbon windows (`x = xe_outer - 0.16`) + paired narrow stair windows!
        sp_z0 = 4.04 if kz_ba == 0 else (4.46 + (kz_ba - 1) * 3.10 + wh_ba)
        b_near.box((xe_outer - 0.10, 0.92, 0.5 * (sp_z0 + zm_ba)), (0.20, 25.80 - (-23.95), zm_ba - sp_z0), ir_stone)
        b_near.box((xe_outer + 0.01, 0.92, zm_ba - 0.03), (0.06, 25.80 - (-23.95), 0.07), ir_stone_alt)
        b_near.box((xe_outer + 0.01, 0.92, 0.5 * (sp_z0 + zm_ba)), (0.015, 25.80 - (-23.95), 0.022), ir_stone_alt)
        if kz_ba == 4:
            b_near.box((xe_outer - 0.10, 0.92, 0.5 * (zt_ba + 19.84)), (0.20, 25.80 - (-23.95), 19.84 - zt_ba), ir_stone)
        # South ribbon segment (`y = -23.95..-14.20`), two narrow paired stair windows (`-13.30..-12.20`, `-10.60..-9.50`), north ribbon (`-8.60..+25.80`)
        for ya_ew, yb_ew, step_m in ((-23.95, -14.20, 2.45), (-13.30, -12.20, 1.20), (-10.60, -9.50, 1.20), (-8.60, 25.80, 2.85)):
            b_near.quad((xe_outer - 0.16, ya_ew, zm_ba), (xe_outer - 0.16, yb_ew, zm_ba),
                        (xe_outer - 0.16, yb_ew, zt_ba), (xe_outer - 0.16, ya_ew, zt_ba), hh_glass)
            b_near.box((xe_outer - 0.13, 0.5 * (ya_ew + yb_ew), zt_ba - 0.54), (0.05, yb_ew - ya_ew, 0.05), p["alu_silver"])
            n_em = max(1, int(round((yb_ew - ya_ew) / step_m)))
            for kem in range(1, n_em):
                ym_e = ya_ew + kem * ((yb_ew - ya_ew) / n_em)
                b_near.box((xe_outer - 0.13, ym_e, zm_ba + 0.5 * wh_ba), (0.05, 0.055, wh_ba), p["alu_silver"])

        # 3) North rear facade & NW upper rear windows (`修只在反向能看到的背面`)
        b_near.box((0.0, yn_outer - 0.09, 0.5 * (sp_z0 + zm_ba)), (ba_w - 2.20, 0.18, zm_ba - sp_z0), ir_stone)
        b_near.quad((xe_outer - 1.10, yn_outer - 0.15, zm_ba), (xw_outer + 1.10, yn_outer - 0.15, zm_ba),
                    (xw_outer + 1.10, yn_outer - 0.15, zt_ba), (xe_outer - 1.10, yn_outer - 0.15, zt_ba), hh_glass)
        b_near.box((0.0, yn_outer - 0.12, zt_ba - 0.54), (ba_w - 2.20, 0.05, 0.05), p["alu_silver"])
        for xm_nr in (-2.7, 0.0, 2.7):
            b_near.box((xm_nr, yn_outer - 0.12, zm_ba + 0.5 * wh_ba), (0.06, 0.05, wh_ba), p["alu_silver"])
        # West wall north of `c6_sc` (`y_local = 3.2..25.8`)
        b_near.quad((xw_outer - 0.01, 25.6, zm_ba), (xw_outer - 0.01, 3.2, zm_ba),
                    (xw_outer - 0.01, 3.2, zt_ba), (xw_outer - 0.01, 25.6, zt_ba), hh_glass)
        b_near.box((xw_outer - 0.03, 14.4, zt_ba - 0.54), (0.04, 22.4, 0.05), p["alu_silver"])

    # Recessed rooftop elevator overrun on east-north mid-roof (`visible in Q06-GL-R` & `N02-GL-R` without exceeding front parapet)
    b_near.box((1.20, -11.4, 20.85), (5.80, 9.20, 1.70), ir_stone_alt)

    _build_inno_tower_and_4th_st_green_mesh_courtyard(root, p)

    keepout = _road_sidewalk_keepout()
    _build_6th_st_corner_fences_and_buildings(root, p, keepout)

    # Background skyline towers north of 7th St (`H02-LJ-F` center-horizon twin residential/office high-rises!)
    osm_blocks = [
        ([(-13005.21, 14372.73), (-12995.75, 14351.62), (-12966.96, 14289.50), (-12904.85, 14318.05), (-12922.53, 14410.58)], 28.8, 8, "campus_terra"),
        ([(-13038.0, 14416.0), (-13029.0, 14397.5), (-12980.0, 14419.5), (-12989.0, 14438.5)], 22.4, 6, "campus_beige"),
        ([(-13128.9, 14640.1), (-13059.7, 14485.6), (-13032.9, 14482.7), (-12980.5, 14498.4), (-13048.0, 14656.0)], 29.0, 8, "campus_grey"),
        ([(-13155.68, 14439.82), (-13148.20, 14424.27), (-13098.79, 14447.84), (-13106.26, 14463.37)], 19.0, 5, "campus_beige"),
        ([(-13113.37, 14231.12), (-13095.05, 14190.99), (-13054.73, 14208.09), (-13072.15, 14248.00)], 22.0, 6, "campus_beige"),
        ([(-13037.3, 14201.9), (-13029.8, 14184.2), (-12997.3, 14198.7), (-13005.7, 14216.1)], 21.5, 6, "campus_terra"),
        ([(-13059.0, 14250.3), (-13051.4, 14232.5), (-13018.9, 14247.1), (-13027.4, 14264.4)], 21.5, 6, "campus_beige"),
        ([(-13233.37, 14070.34), (-13212.50, 14022.80), (-13145.15, 14052.10), (-13131.00, 14097.39), (-13165.0, 14112.0)], 23.0, 6, "campus_grey"),
        ([(-13256.82, 14127.70), (-13242.84, 14097.05), (-13180.85, 14125.07), (-13158.16, 14137.80), (-13185.04, 14196.71)], 22.5, 6, "campus_beige"),
        ([(-13239.80, 14249.92), (-13215.19, 14198.38), (-13189.81, 14210.76), (-13207.58, 14254.97)], 21.0, 6, "campus_grey"),
        ([(-13311.23, 14345.90), (-13292.83, 14303.33), (-13256.16, 14320.25), (-13246.51, 14347.54), (-13262.84, 14383.67), (-13303.08, 14367.44)], 22.0, 6, "campus_beige"),
        ([(-13191.6, 14474.7), (-13184.7, 14457.4), (-13142.1, 14476.0), (-13150.5, 14492.5)], 21.5, 6, "campus_terra"),
        ([(-13364.0, 14786.0), (-13344.0, 14742.0), (-13242.0, 14786.0), (-13262.0, 14830.0)], 28.0, 8, "campus_grey"),
        ([(-13448.0, 14956.0), (-13426.0, 14908.0), (-13328.0, 14950.0), (-13348.0, 14996.0)], 38.0, 11, "campus_beige"),
        ([(-13331.4, 14463.2), (-13296.7, 14389.8), (-13271.6, 14401.3), (-13307.5, 14475.1)], 22.0, 6, "campus_grey"),
        ([(-13394.4, 14430.3), (-13381.6, 14404.9), (-13317.1, 14433.0), (-13329.2, 14459.3)], 19.0, 5, "campus_beige"),
        ([(-13361.7, 14538.6), (-13341.6, 14492.5), (-13328.5, 14497.5), (-13348.4, 14544.9)], 22.0, 6, "campus_terra"),
        ([(-13444.3, 14713.3), (-13416.4, 14654.2), (-13382.0, 14670.0), (-13410.0, 14728.0)], 28.5, 8, "campus_grey"),
        ([(-13544.7, 14772.9), (-13524.1, 14724.3), (-13434.3, 14755.8), (-13452.0, 14802.0)], 21.0, 6, "campus_beige"),
        ([(-13548.0, 14986.0), (-13524.0, 14932.0), (-13478.0, 14952.0), (-13502.0, 14998.0)], 44.0, 13, "campus_grey"),
        ([(-13612.0, 14976.0), (-13588.0, 14924.0), (-13554.0, 14940.0), (-13578.0, 14992.0)], 45.0, 13, "portal_white"),
        ([(-13098.0, 14000.05), (-13084.5, 14000.05), (-13091.18, 14002.56)], 8.15, 2, "tan_band"),
    ]
    for pts, z_h, n_fl, col_k in osm_blocks:
        poly = Polygon(pts)
        if z_h > 10.0:
            poly = poly.difference(keepout)
        if poly.is_empty:
            continue
        base_m = p["rustic_granite"] if z_h > 10.0 else p["tan_band"]
        _emit_poly(root, poly, 0.14, 1.05, base_m)
        if z_h > 10.0:
            _emit_poly(root, poly.buffer(-0.22), 1.05, 2.95, p["office_glass"])
            _emit_poly(root, poly, 2.95, 3.60, base_m)
        else:
            _emit_poly(root, poly, 1.05, 3.60, base_m)
        fh_b = (z_h - 3.6) / max(1, n_fl - 1)
        for fi in range(max(1, n_fl - 1)):
            zf = 3.6 + fi * fh_b
            _emit_poly(root, poly, zf, zf + 1.12, p[col_k])
            _emit_poly(root, poly.buffer(-0.22), zf + 1.12, zf + fh_b - 0.22, p["office_glass"])
            _emit_poly(root, poly, zf + fh_b - 0.22, zf + fh_b, p["cream_trim"])
        _emit_poly(root, poly.buffer(0.12), z_h, z_h + 0.65, p["cream_trim"], clip_box=sbox(-13999.6, 14000.1, -13000.15, 14999.7))
        # Group 6: Articulate 3D vertical structural window-piers (`~4.1 m` bay rhythm), 1F granite pilasters & end vertical dark stairwell slot
        # on existing campus R&D blocks (`100%` identical footprints/heights, eliminating flat horizontal zebra bands in `Eval_CY_Road` & `Route_01`!)
        if 10.0 < z_h <= 30.0 and isinstance(poly, Polygon):
            ext_pts = list(orient(poly, sign=1.0).exterior.coords)
            for (ex0, ey0), (ex1, ey1) in zip(ext_pts, ext_pts[1:]):
                el = math.hypot(ex1 - ex0, ey1 - ey0)
                if el < 7.5:
                    continue
                if min(ex0, ex1) > -13000.5:
                    continue
                eyw = math.atan2(ey1 - ey0, ex1 - ex0)
                esc_b = root.child((ex0 - ox, ey0 - oy, 0.14), eyw)
                nb_o = max(2, int(round(el / 4.10)))
                st_o = el / nb_o
                # Corner pilasters (`x = 0.48, el - 0.48`)
                for xc_ep in (0.48, el - 0.48):
                    wx_ep = ex0 + (xc_ep / el) * (ex1 - ex0)
                    if -13998.0 <= wx_ep <= -13000.65:
                        esc_b.box((xc_ep, 0.11, 1.70), (0.92, 0.22, 3.40), base_m)
                        esc_b.box((xc_ep, 0.11, 3.46 + 0.5 * (z_h - 3.60)), (0.92, 0.22, z_h - 3.60), p[col_k])
                for kb_o in range(1, nb_o):
                    xp_o = kb_o * st_o
                    wx_o = ex0 + (xp_o / el) * (ex1 - ex0)
                    if not (-13998.0 <= wx_o <= -13000.65):
                        continue
                    # End vertical dark-glass stairwell shadow band (`端部暗带`) on the last bay of long street elevations (`el >= 18 m`)
                    if el >= 18.0 and kb_o == nb_o - 1:
                        xs_m = xp_o - 0.5 * st_o
                        wxs_m = ex0 + (xs_m / el) * (ex1 - ex0)
                        if -13998.0 <= wxs_m <= -13000.85:
                            esc_b.box((xs_m, 0.08, 0.5 * (z_h - 0.4)), (min(2.10, st_o - 0.9), 0.14, z_h - 1.10), p["corner_glass"])
                    esc_b.box((xp_o, 0.11, 1.70), (1.06, 0.22, 3.40), base_m)
                    esc_b.box((xp_o, 0.11, 3.46 + 0.5 * (z_h - 3.60)), (1.06, 0.22, z_h - 3.60), p[col_k])
                    xm_win = xp_o - 0.5 * st_o
                    wx_mw = ex0 + (xm_win / el) * (ex1 - ex0)
                    if -13998.0 <= wx_mw <= -13000.65 and not (el >= 18.0 and kb_o == nb_o - 1):
                        esc_b.box((xm_win, 0.18, 3.46 + 0.5 * (z_h - 3.60)), (0.055, 0.07, z_h - 3.60), p["cream_trim"])


def build_landmark(ir, root) -> None:
    p = landmark_palette(ir)
    _build_gaoli_2000_building(root, p)
    _build_campus_gate_complex(root, p)
    _build_south_and_surrounding_campus_blocks(root, p)
