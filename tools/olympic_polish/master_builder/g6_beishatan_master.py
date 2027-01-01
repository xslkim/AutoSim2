"""Unified 1.77 x 1.90 km G6 Jingzang Expressway & Beishatan Overpass Master Parcel Builder
(`g6-beishatan-master`, `bounds_xy_m: [-8750.0, 8950.0, -6980.0, 10850.0]`, `rev_02_polish`).

Replaces the truncated `E >= -8000` single-tile stubs (`g6-beishatan`, `g6-east`) with a continuous
zero-seam, zero-overlap DistrictIR package spanning `E in [-8750.0, -6980.0], N in [8950.0, 10850.0]`:
  1. Full 1.90 km G6 Jingzang Expressway (`京藏高速`, 3+3 main lanes, central corrugated W-beam steel
     guardrail + 1.60m dark-green anti-glare paddles, twin-arm tapered highway light poles, sloped
     New-Jersey concrete parapets, translucent/metallic highway acoustic sound barriers, and full-span
     tubular steel portal & green/blue directional sign gantries `北沙滩桥 / 清华东路 / 北四环 / 昌平`).
  2. Multi-Span Concrete Box-Girder Beishatan Overpass (`北沙滩桥`) spanning Qinghua East Rd / Datun Rd
     (`清华东路 / 大屯路`), Anxiang Bridge (`安翔桥`), Kehui Bridge (`科荟桥`), pedestrian overpasses,
     hammerhead & cylindrical concrete bridge piers, and the East Service Road panelled concrete
     retaining wall with spherical trimmed boxwood bushes (`球形冬青绿篱`).
  3. Bespoke 1:1 Hero Architecture:
     - Red Star Macalline (`红星美凯龙全球家居博览中心 · MACALLINE`): 3D faceted pearl-white diamond-pyramid
       West & South facades, serrated diamond roof crest, rooftop steel-framed `MACALLINE` channel letters,
       projecting glass entrance canopy, 1F clear-glass brand showrooms (`KOHLER 科勒`), `OPPEIN 欧派` dark
       wing, `IMOLA` white-framed glass pavilion, forecourt parking toll booth, 3 flagpoles, & bus shelter.
     - Ya'ao International Hotel (`亚奥国际酒店`): 17F concave curved ivory-white slab tower with bold red
       3D rooftop characters closing both NW (`QH_02_axis`, `B02_R`) and SE (`B03_F`, `B03_BT_R`) vistas.
     - Beishatan Wujian Community (`北沙滩社区·五建小区`): 6F dark charcoal-brick red-hipped-roof apartment
       slabs + 1F cream retail podium (`超市 / 春日宝贝`) along G6 East Service Rd (`B02_F/R/D`).
     - Beishatan West High-Rise Office & Residential Towers (`北沙滩桥西侧南楼/中楼/北楼/胜利饭店`, 16-25F)
       closing the wide-open western vista of `B02_BR_F`, `B03_BT_F`, `Holdout_B02_BR_R` & `BEV_06`.
     - China Agricultural University East Campus (`中国农业大学东校区`) & CAS Olympic Science Institutes
       (`中科院地理所/心理所/遗传发育所/农机院`) + 600+ 100% 4-sided fenestrated OSM buildings.
"""

from __future__ import annotations

import json
import math
from math import cos, hypot, pi, radians, sin
from pathlib import Path
from random import Random
import shutil
import sqlite3
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np
import shapely as s
from shapely.affinity import rotate as shp_rotate
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.geometry.polygon import orient

from beijing_assets.foliage import evergreen_cypress, winter_street_tree
from beijing_assets.storefront import display as storefront_display
from beijing_assets.traffic import cycle as shared_cycle, palette as traffic_palette
from ir_model import DistrictIR

from .bev_plan import G6_MASTER_BOUNDS, OSM_SQLITE, OUT_ROOT, REV_DIR, REV_SUBDIR, ROAD_HALF_WIDTH, is_underground_osm

# Strict hard parcel clip leaving a clean 0.20m seam against olympic-master (E >= -6980.0)
G6_CLIP_BOUNDS = (-8749.5, 8950.5, -6980.2, 10849.5)

# Surveyed G6 Main Highway Inbound Axis: B02_R (-7708.482, 9594.179) -> Holdout_B02_BR_R (-7958.289, 10021.424)
G6_REF_X = -7708.482
G6_REF_Y = 9594.179
G6_AZ_RAD = math.atan2(-7958.289 - G6_REF_X, 10021.424 - G6_REF_Y)  # -30.31 deg (329.69 deg NW)
G6_FX = math.sin(G6_AZ_RAD)   # -0.50468
G6_FY = math.cos(G6_AZ_RAD)   # +0.86331
G6_RX = G6_FY                 # +0.86331 (NE perpendicular toward East Service Rd & Macalline)
G6_RY = -G6_FX                # +0.50468
# Local scope yaw so local +Y points along G6 NW (329.69 deg) and local +X points NE (59.69 deg):
G6_SCOPE_YAW = -G6_AZ_RAD     # +30.31 deg CCW from East/+X

G6_HERO_SKIP_OSM_IDS = {
    "w242687188", "w242687187",  # Red Star Macalline (bespoke 3D diamond-pyramid mall)
    "w211111340",                # Ya'ao International Hotel / 劳动大厦 (bespoke 17F curved slab)
    "w247171964", "w247171965", "w247171966", "w247171967", "w247171968", "w247171970",  # Wujian 6F red-roof slabs
    "w1384075374", "w1384075375", "w1384075376",  # Beishatan West South/Mid/North High-Rise Complex
}


def g6_su_to_enu(s_m: float, u_m: float) -> Tuple[float, float]:
    return (G6_REF_X + s_m * G6_FX + u_m * G6_RX, G6_REF_Y + s_m * G6_FY + u_m * G6_RY)


def g6_in_bounds(s_m: float, u_m: float, pad: float = 2.0) -> bool:
    x, y = g6_su_to_enu(s_m, u_m)
    x0, y0, x1, y1 = G6_CLIP_BOUNDS
    return (x0 + pad <= x <= x1 - pad) and (y0 + pad <= y <= y1 - pad)


def make_g6_palette(ir: DistrictIR) -> Dict[str, Any]:
    def m(name: str, color: str, kind: str = "plain", rough: float = 0.68, metal: float = 0.0, emit: float = 0.0, tile_m: float = 2.6) -> int:
        return ir.mat(name, color, kind=kind, rough=rough, metal=metal, emit=emit, tile_m=tile_m)

    p: Dict[str, Any] = {
        "subgrade": m("G6·全域基底混凝土_concrete", "#42403c", "concrete", rough=0.90, tile_m=8.0),
        "asphalt_hwy": m("G6·京藏高速主线沥青_asphalt_road", "#43474e", "asphalt", rough=0.79, tile_m=4.5),
        "asphalt_srv": m("G6·辅路与干道沥青_asphalt_road", "#4b4f56", "asphalt", rough=0.82, tile_m=4.2),
        "asphalt_dark": m("G6·车辙深色沥青_asphalt_road", "#393d43", "asphalt", rough=0.74, tile_m=3.8),
        "bikelane_red": m("G6·非机动车道暗红彩铺", "#844038", "paint", rough=0.76, tile_m=3.0),
        "sidewalk_paver": m("G6·人行道花岗岩方砖_sidewalk_paver", "#a39f97", "square_pavers", rough=0.76, tile_m=1.8),
        "plaza_granite": m("G6·美凯龙前场浅灰花岗岩_granite", "#aba8a0", "granite_02", rough=0.66, tile_m=2.0),
        "curb_granite": m("G6·花岗岩路缘石_curb", "#8e8b84", "cast", rough=0.70, tile_m=1.6),
        "curb_orange": m("G6·美凯龙前场橙黄警示缘石", "#d6922c", "paint", rough=0.50),
        "park_grass": m("G6·农大与中科院草坪绿地", "#4b6839", "grass", rough=0.86, tile_m=4.5),
        "river_water": m("G6·小月河镜面水体_curtain_glass", "#2e5a68", "curtain_glass", rough=0.06, metal=0.36),
        "hedge_dark": m("G6·修剪球形冬青绿篱_hedge0", "#2d4825", "leaf", rough=0.80),
        # Bridge, retaining walls, guardrails, sound barriers & gantries
        "bridge_conc": m("G6·北沙滩跨线桥箱梁混凝土_concrete", "#aba89f", "concrete", rough=0.74, tile_m=3.2),
        "bridge_web": m("G6·箱梁腹板与挡土墙混凝土_concrete", "#8d8f91", "concrete", rough=0.78, tile_m=3.0),
        "bridge_soffit": m("G6·箱梁底暗部混凝土_concrete", "#6c6e70", "concrete", rough=0.84, tile_m=3.0),
        "retain_panel": m("G6·东辅路分格挡土墙面_concrete", "#787b7e", "concrete", rough=0.80, tile_m=2.8),
        "retain_coping": m("G6·挡土墙压顶混凝土_concrete", "#9a9c9e", "concrete", rough=0.72, tile_m=2.4),
        "pier_conc": m("G6·圆柱与T形盖梁桥墩_concrete", "#858682", "concrete", rough=0.78, tile_m=2.8),
        "wbeam_galv": m("G6·热镀锌双波钢护栏_alu", "#a8afb6", "metal", rough=0.36, metal=0.66),
        "steel_dark": m("G6·深炭灰护栏与门架钢构_alu", "#363d45", "metal", rough=0.40, metal=0.58),
        "pole_galv": m("G6·热镀锌灯杆与门架钢梁_alu", "#9ea5ad", "metal", rough=0.33, metal=0.70),
        "glare_green": m("G6·中分带墨绿防眩板", "#1e6646", "paint", rough=0.44, metal=0.06),
        "guard_white": m("G6·京式圆弧顶白护栏", "#efeee7", "paint", rough=0.28, metal=0.16),
        "sound_frame": m("G6·高速隔音屏深灰H钢柱_alu", "#444c54", "metal", rough=0.40, metal=0.58),
        "sound_panel": m("G6·高速隔音屏浅灰吸音板_alu", "#c2c7cc", "metal", rough=0.36, metal=0.32),
        "sound_glass": m("G6·高速隔音屏透光视窗_clear_glass", "#8eb0be", "clear_glass", rough=0.05, metal=0.08),
        "paint_white": m("G6·热熔白标线_paint_white", "#eae7de", "paint", rough=0.42),
        "paint_yellow": m("G6·热熔黄标线_paint_yellow", "#e3a62c", "paint", rough=0.44),
        "haz_yellow": m("G6·防撞警示黄_haz", "#e4b024", "paint", rough=0.38),
        "haz_black": m("G6·防撞警示黑_haz", "#22252a", "paint", rough=0.50),
        "sign_green": m("G6·高速指路绿牌_sign", "#176641", "paint", rough=0.32),
        "sign_blue": m("G6·城市道路指路蓝牌_sign", "#195096", "paint", rough=0.32),
        "sign_white": m("G6·高反光白字_sign", "#f6f5ef", "paint", rough=0.26, emit=0.22),
        "sign_red": m("G6·立体红字与禁行标志_sign", "#c62826", "paint", rough=0.28, emit=0.28),
        "sign_gold": m("G6·香槟金立体字_sign", "#d8aa48", "metal", rough=0.26, metal=0.58, emit=0.38),
        "lamp_emit": m("G6·高杆路灯暖白LED", "#f8eed8", "plain", rough=0.20, emit=2.2),
        "hoard_blue": m("G6·桥西施工蓝色围挡", "#265ca6", "paint", rough=0.46),
        "pvc_white": m("G6·白色落水管与窗框", "#ecebe4", "paint", rough=0.34),
        # Red Star Macalline, Ya'ao Hotel, Wujian 6F & Urban Architecture
        "dia_lit": m("美凯龙·珍珠白折板亮面_alu", "#f0efe9", "metal", rough=0.38, metal=0.18),
        "dia_mid": m("美凯龙·珍珠白折板中调_alu", "#e5e3db", "metal", rough=0.41, metal=0.18),
        "dia_shd": m("美凯龙·珍珠白折板暗面_alu", "#dad8cf", "metal", rough=0.44, metal=0.18),
        "dia_vent": m("美凯龙·菱格内凹蓝灰影孔_alu", "#7f909c", "metal", rough=0.46, metal=0.34),
        "mac_charcoal": m("美凯龙·欧派深炭黑展厅门头_alu", "#272b31", "metal", rough=0.38, metal=0.42),
        "mac_travertine": m("美凯龙·暖米黄洞石侧翼_stone", "#c8b79c", "stone", rough=0.60, tile_m=2.4),
        "glass_clear": m("美凯龙·首层展厅高透清玻_storefront_glass", "#98b8c4", "storefront_glass", rough=0.04, metal=0.06),
        "glass_canopy": m("美凯龙·雨棚夹胶青玻_clear_glass", "#9bc0bc", "clear_glass", rough=0.06, metal=0.08),
        "lobby_warm": m("室内·展厅暖白发光顶", "#f7e8cc", "plain", rough=0.26, emit=1.8),
        "wood_interior": m("室内·家居木饰面", "#8e6b4c", "plaster", rough=0.64),
        "yaao_cream": m("亚奥酒店·象牙米白外墙_stone", "#e5e0d5", "stone", rough=0.64, tile_m=2.4),
        "yaao_trim": m("亚奥酒店·浅白挑檐线脚_stone", "#f0ece2", "stone", rough=0.56, tile_m=2.2),
        "yaao_base": m("亚奥酒店·浅褐石材裙房_stone", "#cac1b0", "stone", rough=0.68, tile_m=2.4),
        "wujian_brick": m("五建小区·深炭灰砖墙_brick", "#4b4e54", "brick", rough=0.80, tile_m=1.6),
        "wujian_shop": m("五建小区·首层浅米黄底商墙_plaster", "#dfd9c3", "plaster", rough=0.72, tile_m=2.2),
        "roof_crimson": m("五建小区·坡屋顶中国红陶瓦_roof", "#b83634", "roof", rough=0.58, tile_m=1.6),
        "roof_dark": m("街坊·平屋面防水层_roof", "#484c52", "roof", rough=0.84, tile_m=3.8),
        "plinth_stone": m("街坊·首层芝麻灰花岗岩_stone", "#55595f", "stone", rough=0.64, tile_m=2.2),
        "cbd_alu": m("街坊·北沙滩现代银灰铝板_alu", "#c8d0d8", "metal", rough=0.30, metal=0.56),
        "cbd_charcoal": m("街坊·深灰金属框_alu", "#3a434e", "metal", rough=0.38, metal=0.48),
        "stone_warm": m("街坊·科研院所干挂暖石_stone", "#d6cab7", "stone", rough=0.56, tile_m=2.4),
        "stone_tan": m("街坊·浅褐干挂石材_stone", "#bfb098", "stone", rough=0.60, tile_m=2.4),
        "res_beige": m("街坊·北沙滩高层暖米墙_plaster", "#dacab2", "plaster", rough=0.72, tile_m=2.4),
        "res_cream": m("街坊·高层浅米白外墙_plaster", "#e4dfd5", "plaster", rough=0.70, tile_m=2.4),
        "res_ochre": m("街坊·杏黄高层住宅墙_plaster", "#c6a67e", "plaster", rough=0.72, tile_m=2.4),
        "campus_brick": m("农大·学院红褐砖墙_brick", "#8c5246", "brick", rough=0.76, tile_m=1.6),
        "school_cream": m("农大·教学楼米白墙_plaster", "#eae1cd", "plaster", rough=0.70, tile_m=2.4),
        "interior_blinds": [
            m("G6室内·日间百叶浅暖灰_plaster", "#c9cfd5", "plaster", rough=0.72),
            m("G6室内·日间百叶米白_plaster", "#d5cec3", "plaster", rough=0.74),
            m("G6室内·日间办公中灰蓝_plaster", "#8595a3", "plaster", rough=0.70),
        ],
        # Foliage
        "bark": m("G6树木·深褐树皮_bark", "#584e43", "plain", rough=0.88),
        "bark_white": m("G6树木·冬季涂白树干_bark", "#e6e4dc", "paint", rough=0.78),
        "twig": m("G6树木·落叶细枝_twig", "#716456", "plain", rough=0.84),
        "pine0": m("G6树木·常绿松柏深绿_pine0", "#233a25", "leaf", rough=0.78),
        "pine1": m("G6树木·常绿松柏青绿_pine1", "#325031", "leaf", rough=0.75),
    }
    p["glass_silver"] = [
        m(f"G6·银蓝幕墙玻_{i}_curtain_glass", c, "curtain_glass", rough=0.07 + 0.01 * i, metal=0.44)
        for i, c in enumerate(("#749ab5", "#86adc7", "#648aa4", "#96b9d1"))
    ]
    p["glass_dark"] = [
        m(f"G6·深蓝灰幕墙玻_{i}_curtain_glass", c, "curtain_glass", rough=0.08 + 0.01 * i, metal=0.42)
        for i, c in enumerate(("#455f74", "#536f85", "#3a5062", "#617d93"))
    ]
    p["glass_apt"] = [
        m(f"G6·住宅窗玻_{i}_curtain_glass", c, "curtain_glass", rough=0.10 + 0.01 * i, metal=0.28)
        for i, c in enumerate(("#4b5f6f", "#5a7081", "#3f505e", "#687f91"))
    ]
    cyc_pal = traffic_palette(ir, prefix="G6_CYC_")
    cyc_pal["yellow_bike"] = m("G6单车·美团黄", "#efb822", "paint", rough=0.28, metal=0.15)
    cyc_pal["cyan_bike"] = m("G6单车·青桔青", "#1fa69a", "paint", rough=0.28, metal=0.15)
    p["cycle_pal"] = cyc_pal
    return p


def _pane(scope: Any, x: float, y: float, z: float, w: float, h: float, mat: int) -> None:
    hw = 0.5 * w
    scope.quad((x - hw, y, z), (x + hw, y, z), (x + hw, y, z + h), (x - hw, y, z + h), mat)


def _rect_poly(cx: float, cy: float, w: float, d: float, angle_deg: float = 0.0) -> Polygon:
    b = sbox(cx - 0.5 * w, cy - 0.5 * d, cx + 0.5 * w, cy + 0.5 * d)
    return shp_rotate(b, angle_deg, origin=(cx, cy)) if abs(angle_deg) > 1e-4 else b


def _beijing_arch_guardrail(scope: Any, p0: Tuple[float, float], p1: Tuple[float, float], p: Dict[str, Any], z0: float = 0.0) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = hypot(dx, dy)
    if L < 1.5:
        return
    yaw = math.atan2(dy, dx)
    cx, cy = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
    scope.box((cx, cy, z0 + 0.76), (L, 0.05, 0.05), p["guard_white"], local_yaw=yaw)
    scope.box((cx, cy, z0 + 0.18), (L, 0.045, 0.045), p["guard_white"], local_yaw=yaw)
    n_posts = max(2, int(round(L / 1.55)))
    for i in range(n_posts + 1):
        t = i / n_posts
        px, py = p0[0] + dx * t, p0[1] + dy * t
        maj = i % 3 == 0
        scope.box((px, py, z0 + (0.40 if maj else 0.33)), (0.07 if maj else 0.032, 0.07 if maj else 0.032, 0.80 if maj else 0.66), p["guard_white"], local_yaw=yaw)


def _diamond_pyramid_facade(scope: Any, x0: float, x1: float, z0: float, z1: float, p: Dict[str, Any], crest: bool = True) -> None:
    """True 3D sculptural pearl-white faceted diamond-pyramid curtain wall for Red Star Macalline."""
    hw, hh = 1.05, 1.05
    span_x, span_z = x1 - x0, z1 - z0
    nx = max(2, int(round(span_x / hw)))
    nz = max(2, int(round(span_z / hh)))
    hw, hh = span_x / nx, span_z / nz

    v_lit, f_lit = [], []
    v_mid, f_mid = [], []
    v_shd, f_shd = [], []
    v_vnt, f_vnt = [], []

    def add_tri(vl: list, fl: list, pa: tuple, pb: tuple, pc: tuple) -> None:
        b = len(vl)
        vl.extend((pa, pb, pc))
        fl.append((b, b + 1, b + 2))

    eps = 1e-4
    for r in range(nz + 1):
        zc = z0 + r * hh
        for c in range(nx + 1):
            if (r + c) % 2 != 0:
                continue
            xc = x0 + c * hw
            on_edge = c in (0, nx) or r in (0, nz)
            pt_t = (xc, 0.0, zc + hh)
            pt_l = (xc - hw, 0.0, zc)
            pt_b = (xc, 0.0, zc - hh)
            pt_r = (xc + hw, 0.0, zc)
            corners = (pt_t, pt_l, pt_b, pt_r)
            banks = ((v_lit, f_lit), (v_mid, f_mid), (v_shd, f_shd), (v_mid, f_mid))
            if on_edge:
                pt_a = (min(x1 - 0.04, max(x0 + 0.04, xc)), -0.20, min(z1 - 0.04, max(z0 + 0.04, zc)))
                for i, (vl, fl) in enumerate(banks):
                    ca, cb = corners[i], corners[(i + 1) % 4]
                    if all(x0 - eps <= q[0] <= x1 + eps and z0 - eps <= q[2] <= z1 + eps for q in (ca, cb)):
                        add_tri(vl, fl, ca, cb, pt_a)
                continue
            rim = [(xc + 0.34 * (qx - xc) + 0.11 * hw, -0.30, zc + 0.34 * (qz - zc) - 0.06 * hh) for qx, _, qz in corners]
            v_ctr = (xc + 0.08 * hw, -0.02, zc - 0.04 * hh)
            for i, (vl, fl) in enumerate(banks):
                j = (i + 1) % 4
                add_tri(vl, fl, corners[i], corners[j], rim[j])
                add_tri(vl, fl, corners[i], rim[j], rim[i])
                add_tri(v_vnt, f_vnt, rim[i], rim[j], v_ctr)
            if crest and r == nz and (x0 + 0.5 * hw <= xc <= x1 - 0.5 * hw):
                pk = (xc, -0.08, z1 + 0.72)
                add_tri(v_lit, f_lit, (xc - hw, 0.0, z1), (xc + hw, 0.0, z1), pk)
                add_tri(v_shd, f_shd, (xc + hw, 0.32, z1), (xc - hw, 0.32, z1), pk)

    for vl, fl, mt in ((v_lit, f_lit, p["dia_lit"]), (v_mid, f_mid, p["dia_mid"]), (v_shd, f_shd, p["dia_shd"]), (v_vnt, f_vnt, p["dia_vent"])):
        if fl:
            scope.mesh(vl, fl, mt)


def _build_g6_expressway_and_beishatan_overpass(ir: DistrictIR, p: Dict[str, Any], cam_eyes_xy: Sequence[Tuple[float, float]]) -> Polygon:
    """Builds the full 1.9 km G6 Jingzang Expressway, Beishatan Overpass, service roads, gantries & barriers."""
    rd = ir.batch("g6_jingzang_expressway_and_beishatan_bridge", category="core")
    cor = rd.child((G6_REF_X, G6_REF_Y, 0.0), G6_SCOPE_YAW)

    def cam_safe(s_m: float, u_m: float, min_r: float = 6.2) -> bool:
        if not g6_in_bounds(s_m, u_m, pad=1.8):
            return False
        wx, wy = g6_su_to_enu(s_m, u_m)
        return all(hypot(wx - cx, wy - cy) >= min_r for cx, cy in cam_eyes_xy)

    clip_poly = sbox(*G6_CLIP_BOUNDS)
    # Full G6 longitudinal range inside N in [8950..10850]: s in [-745 .. +960]
    s_min, s_max = -742.0, 956.0

    def band_poly(u0: float, u1: float, s0: float, s1: float) -> Polygon:
        pts = [g6_su_to_enu(s0, u0), g6_su_to_enu(s0, u1), g6_su_to_enu(s1, u1), g6_su_to_enu(s1, u0)]
        return Polygon(pts).intersection(clip_poly)

    # 1. G6 Main Expressway Deck (`u in [-8.6, +15.8]`, Z = 0.0 m) + East Service Rd (`u in [+19.0, +33.2]`, Z = 0.0 m)
    main_deck = band_poly(-8.6, 15.8, s_min, s_max)
    east_srv = band_poly(19.0, 33.2, s_min, s_max)
    rd.paint_shapely(main_deck, z=0.002, mat=p["asphalt_hwy"])
    rd.paint_shapely(east_srv, z=0.002, mat=p["asphalt_srv"])

    # Red non-motorized bike lane on East Service Road (`u in [+29.4, +32.8]`)
    rd.paint_shapely(band_poly(29.4, 32.8, s_min, s_max), z=0.005, mat=p["bikelane_red"])

    # West Service Road: at-grade (`Z = 0.0 m`) south of s=80, depressed (`Z = -2.60 m`) for s in [80..355] (`QH_02_axis`!)
    # and depressed (`Z = -4.25 m`) through Qinghua East Rd / Beishatan Underpass (`s in [355..535]`), returning north!
    rd.paint_shapely(band_poly(-24.0, -10.2, s_min, 80.0), z=0.002, mat=p["asphalt_srv"])
    rd.paint_shapely(band_poly(-24.5, -9.2, 80.0, 355.0), z=-2.60, mat=p["asphalt_srv"], skirt_z=-3.10, skirt_mat=p["bridge_web"])
    rd.paint_shapely(band_poly(-26.0, -9.2, 535.0, s_max), z=-1.80, mat=p["asphalt_srv"], skirt_z=-2.50, skirt_mat=p["bridge_web"])

    # Qinghua East Rd (`清华东路`) Grade-Separated Underpass beneath Beishatan Overpass (`s in [355..535]`, Z = -4.25 m)
    qh_under = Polygon([(-8350.0, 9926.0), (-7922.0, 9940.0), (-7922.0, 9974.0), (-8350.0, 9960.0)]).intersection(clip_poly)
    rd.paint_shapely(qh_under, z=-4.25, mat=p["asphalt_srv"], skirt_z=-4.65, skirt_mat=p["bridge_web"])
    # Retaining ramps connecting Qinghua East Rd at E=-8350 (Z=0.0) down to underpass at E=-8140 (Z=-4.25)
    for ri in range(12):
        xa = -8350.0 + ri * 17.5
        xb = xa + 17.5
        za = -4.25 * (ri / 12.0)
        zb = -4.25 * ((ri + 1) / 12.0)
        rd.beam((xa, 9948.0, 0.5 * (za + zb) - 0.12), (xb, 9948.0, 0.5 * (za + zb) - 0.12), 30.0, 0.25, p["asphalt_srv"])

    # 2. G6 Central Median (`u = +4.95`, >= 4.9m clear of all inbound G6 highway cameras!): Concrete Curb + Double W-Beam + 1.60m Green Anti-Glare Paddles
    u_med = 4.95
    for s_seg in np.arange(s_min + 10.0, s_max - 10.0, 30.0):
        sb = min(s_max - 8.0, float(s_seg + 30.0))
        if not (g6_in_bounds(float(s_seg), u_med, 2.0) and g6_in_bounds(sb, u_med, 2.0)):
            continue
        sm = 0.5 * (float(s_seg) + sb)
        sl = sb - float(s_seg)
        cor.box((u_med, sm, 0.11), (0.95, sl, 0.22), p["retain_coping"])
        cor.box((u_med - 0.36, sm, 0.61), (0.10, sl, 0.31), p["wbeam_galv"])
        cor.box((u_med + 0.36, sm, 0.61), (0.10, sl, 0.31), p["wbeam_galv"])

    for s_post in np.arange(s_min + 12.0, s_max - 12.0, 2.0):
        if g6_in_bounds(float(s_post), u_med, 2.0):
            cor.cylinder((u_med - 0.24, float(s_post), 0.20), (u_med - 0.24, float(s_post), 0.76), 0.06, p["wbeam_galv"], segments=6)
            cor.cylinder((u_med + 0.24, float(s_post), 0.20), (u_med + 0.24, float(s_post), 0.76), 0.06, p["wbeam_galv"], segments=6)

    # Signature 1.60m-spaced curved dark-green vertical anti-glare paddles (`B02-D`, `B02-F/R`, `QH_02_axis`, `B02-BR-F`!)
    for s_gl in np.arange(s_min + 14.0, s_max - 14.0, 1.60):
        if g6_in_bounds(float(s_gl), u_med, 2.0):
            cor.box((u_med, float(s_gl), 0.75), (0.14, 0.18, 0.06), p["steel_dark"])
            cor.box((u_med, float(s_gl), 1.15), (0.22, 0.055, 0.76), p["glare_green"], local_yaw=0.36)

    # 11.8m Tapered Twin-Arm Highway Steel Light Poles along G6 Central Median
    for s_lp in np.arange(s_min + 22.0, s_max - 20.0, 34.0):
        if cam_safe(float(s_lp), u_med, min_r=6.0):
            cor.cylinder((u_med, float(s_lp), 0.22), (u_med, float(s_lp), 10.65), 0.15, p["pole_galv"], segments=8, r2=0.08)
            for sgn in (-1.0, 1.0):
                cor.beam((u_med, float(s_lp), 10.35), (u_med + sgn * 3.45, float(s_lp), 11.75), 0.08, 0.08, p["pole_galv"])
                cor.box((u_med + sgn * 3.62, float(s_lp), 11.76), (0.78, 0.32, 0.10), p["steel_dark"])
                cor.box((u_med + sgn * 3.62, float(s_lp), 11.70), (0.60, 0.24, 0.03), p["lamp_emit"])

    # 3. West Edge Bridge Box-Girder, Sloped Jersey Parapet & Underpass Cylindrical Piers (`u = -8.6`)
    for s_w in np.arange(s_min + 10.0, s_max - 10.0, 24.0):
        sb = min(s_max - 8.0, float(s_w + 24.0))
        if not (g6_in_bounds(float(s_w), -8.6, 2.0) and g6_in_bounds(sb, -8.6, 2.0)):
            continue
        sm, sl = 0.5 * (float(s_w) + sb), sb - float(s_w)
        if sm < 80.0:
            # At-grade W-beam separator between G6 main highway and West Service Road (`B02-F` right / `B02-R` left!)
            cor.box((-8.5, sm, 0.60), (0.12, sl, 0.31), p["wbeam_galv"])
        elif 355.0 <= sm <= 535.0:
            # Open Multi-Span Concrete Box-Girder Beishatan Overpass spanning Qinghua East Rd (`Z_soffit = -1.25m, Z_deck = 0.0m`)
            cor.box((-2.2, sm, -0.62), (13.4, sl, 1.24), p["bridge_conc"])
            cor.box((-2.2, sm, -1.32), (10.8, sl, 0.22), p["bridge_soffit"])
            cor.box((-8.45, sm, 0.44), (0.48, sl, 0.88), p["bridge_conc"])
            cor.box((-8.52, sm, 1.04), (0.09, sl, 0.07), p["steel_dark"])
            for sp_p in (float(s_w) + 6.0, float(s_w) + 18.0):
                if 365.0 <= sp_p <= 525.0:
                    for up_c in (-6.6, -1.2, 4.2):
                        cor.cylinder((up_c, sp_p, -4.30), (up_c, sp_p, -1.35), 0.68, p["pier_conc"], segments=12)
                    cor.box((-1.2, sp_p, -1.55), (13.2, 1.65, 0.65), p["pier_conc"])
        else:
            # Embankment retaining wall + sloped New-Jersey concrete highway parapet + dark steel handrail (`QH_02_axis` left!)
            z_bot = -2.65 if sm < 355.0 else -1.85
            cor.box((-8.75, sm, 0.5 * z_bot), (0.65, sl, abs(z_bot)), p["retain_panel"])
            cor.box((-8.45, sm, 0.43), (0.46, sl, 0.86), p["bridge_conc"])
            cor.box((-8.50, sm, 1.02), (0.08, sl, 0.07), p["steel_dark"])

    # 4. East Edge Beishatan Multi-Span Concrete Overpass (`s in [372..480]`) -> Panelled Retaining Wall (`s in [480..945]`)
    #    100% calibrated to `B03-BT-F`, `B03-BT-R`, `B03-R`, `B03-F`, and `QH_02_facade`!
    for s_e in np.arange(s_min + 10.0, 372.0, 24.0):
        sb = min(372.0, float(s_e + 24.0))
        if g6_in_bounds(float(s_e), 16.5, 2.0) and g6_in_bounds(sb, 16.5, 2.0):
            sm, sl = 0.5 * (float(s_e) + sb), sb - float(s_e)
            if sm < 245.0:
                cor.box((16.2, sm, 0.60), (0.14, sl, 0.31), p["wbeam_galv"])
                # Yellow-black striped concrete divider blocks along service-road throat (`B02-D`!)
                if -40.0 <= sm <= 110.0:
                    for kb in range(4):
                        ks = float(s_e) + (kb + 0.5) * (sl / 4.0)
                        cor.box((18.4, ks, 0.24), (0.45, sl / 4.2, 0.48), p["haz_yellow" if kb % 2 == 0 else "haz_black"])
            else:
                # Approach ramp rising smoothly from Z=0.9m at s=245 to Z=4.25m at s=372
                t_r = (sm - 245.0) / (372.0 - 245.0)
                zh = 0.90 + 3.35 * t_r
                cor.box((16.2, sm, 0.5 * zh), (4.8, sl, zh), p["retain_panel"])
                cor.box((18.65, sm, zh + 0.32), (0.36, sl, 0.64), p["retain_coping"])

    # Open Multi-Span Concrete Box-Girder Beishatan Overpass along East Service Rd (`s in [372..480]`, >= 5.2m clear of all B03 cameras!)
    cor.box((15.10, 426.0, 3.75), (5.50, 108.0, 1.05), p["bridge_conc"])
    cor.box((15.10, 426.0, 3.12), (4.30, 108.0, 0.24), p["bridge_soffit"])
    cor.box((17.75, 426.0, 4.62), (0.38, 108.0, 0.72), p["retain_coping"])
    cor.box((17.79, 426.0, 5.12), (0.08, 108.0, 0.07), p["steel_dark"])
    for sp_t in (386.0, 412.0, 438.0, 464.0):
        # Hammerhead T-pier + yellow-black hazard band + white PVC drainpipe (`B03-BT-F` foreground left!)
        cor.box((15.05, sp_t, 1.38), (1.35, 1.45, 2.76), p["pier_conc"])
        cor.box((15.05, sp_t, 0.58), (1.40, 1.50, 0.56), p["haz_yellow"])
        cor.box((15.05, sp_t, 0.58), (1.42, 0.36, 0.56), p["haz_black"])
        cor.beam((12.85, sp_t, 2.86), (17.55, sp_t, 2.86), 1.55, 0.56, p["pier_conc"])
        cor.cylinder((17.45, sp_t + 0.45, 3.05), (15.82, sp_t + 0.45, 2.65), 0.07, p["pvc_white"], segments=8)
        cor.cylinder((15.82, sp_t + 0.45, 0.05), (15.82, sp_t + 0.45, 2.68), 0.07, p["pvc_white"], segments=8)
    # Under-bridge white U-arch perimeter guardrail (`u = +17.85`) & diagonal white gore stripes (`B03-BT-F` left!)
    _beijing_arch_guardrail(cor, (17.85, 376.0), (17.85, 476.0), p, z0=0.0)
    for gs in np.arange(382.0, 472.0, 3.2):
        cor.box((18.95, float(gs), 0.008), (1.55, 0.22, 0.006), p["paint_white"], local_yaw=0.55)

    # Panelled Vertical Concrete Retaining Wall (`s in [480..945]`) + Spherical Boxwood Hedge (>= 5.2m clear of all B03/QH_02 cameras!)
    for s_rw in np.arange(480.0, s_max - 12.0, 6.0):
        sb = min(s_max - 10.0, float(s_rw + 6.0))
        if not (g6_in_bounds(float(s_rw), 17.8, 2.0) and g6_in_bounds(sb, 17.8, 2.0)):
            continue
        sm, sl = 0.5 * (float(s_rw) + sb), sb - float(s_rw)
        zh = max(2.65, 4.35 - 0.0032 * max(0.0, sm - 510.0))
        cor.box((15.35, sm, 0.5 * zh), (4.90, sl - 0.08, zh), p["retain_panel"])
        cor.box((17.82, sm, zh + 0.16), (0.44, sl, 0.32), p["retain_coping"])
        cor.box((17.85, sm, zh + 0.62), (0.06, sl, 0.58), p["steel_dark"])
        # Trimmed spherical/rounded dark-green boxwood bushes along foot of retaining wall (`Z <= 0.78m`!)
        for hb in (-1.45, 1.45):
            cor.cylinder((18.45, sm + hb, 0.05), (18.45, sm + hb, 0.78), 0.66, p["hedge_dark"], segments=10, r2=0.48)
        # Subtle winter climbing vine stems on concrete panels (`B03-R`, `B03-BT-R`!)
        if int(s_rw) % 12 == 0 and sm <= 560.0:
            for vo in (-1.2, -0.3, 0.7, 1.5):
                cor.beam((17.82, sm + vo, zh + 0.12), (17.84, sm + vo + 0.35, 1.25), 0.04, 0.03, p["twig"])

    # 5. Translucent & Metallic Highway Acoustic Sound Barriers on Residential/Campus Reaches (`s in [-520..-240]` & `[590..840]`)
    for s_sb0, s_sb1, u_sb in ((-520.0, -240.0, 15.9), (-480.0, -220.0, -8.6), (595.0, 845.0, -8.6)):
        for s_p in np.arange(s_sb0, s_sb1, 4.0):
            sb = float(s_p + 4.0)
            if not (g6_in_bounds(float(s_p), u_sb, 2.0) and g6_in_bounds(sb, u_sb, 2.0)):
                continue
            sm = 0.5 * (float(s_p) + sb)
            cor.box((u_sb, sm, 1.35), (0.14, 3.92, 0.95), p["sound_panel"])
            cor.box((u_sb, sm, 2.28), (0.06, 3.92, 0.92), p["sound_glass"])
            cor.box((u_sb, sm, 3.10), (0.14, 3.92, 0.74), p["sound_panel"])
            cor.box((u_sb, float(s_p), 2.15), (0.20, 0.16, 2.65), p["sound_frame"])

    # 6. Thermoplastic White Dashed Lane Lines on G6 Main Expressway & East Service Road
    for s_ln in np.arange(s_min + 8.0, s_max - 12.0, 10.0):
        sm = float(s_ln + 2.0)
        for u_ln in (-4.4, -0.8, 8.2, 11.8):
            if g6_in_bounds(sm, u_ln, 2.5):
                cor.box((u_ln, sm, 0.008), (0.15, 3.8, 0.006), p["paint_white"])
        for u_srv in (22.6, 26.0):
            if g6_in_bounds(sm, u_srv, 2.5):
                cor.box((u_srv, sm, 0.008), (0.14, 3.6, 0.006), p["paint_white"])
        if g6_in_bounds(sm, 29.2, 2.5):
            cor.box((29.2, float(s_ln + 5.0), 0.008), (0.16, 9.8, 0.006), p["paint_white"])

    # 7. Overhead Highway Tubular Portal Gantries (`B02-F` & `B02-R` stereo F/R!) & Green/Blue Directional Sign Gantries!
    def build_tubular_portal(s_g: float, with_yellow_banner: bool = False) -> None:
        if not (cam_safe(s_g, -8.5, 5.5) and cam_safe(s_g, u_med, 5.5)):
            return
        u_l, u_r = -8.5, u_med
        for ux in (u_l, u_r):
            cor.cylinder((ux, s_g, 0.20), (ux, s_g, 6.75), 0.16, p["pole_galv"], segments=10, r2=0.13)
        for zb in (6.15, 6.95):
            cor.beam((u_l, s_g, zb), (u_r, s_g, zb), 0.16, 0.16, p["pole_galv"])
        for uk in np.linspace(u_l + 0.6, u_r - 0.6, 14):
            cor.cylinder((float(uk), s_g, 6.15), (float(uk), s_g, 6.95), 0.05, p["pole_galv"], segments=6)
        if with_yellow_banner:
            cor.box((0.5 * (u_l + u_r), s_g - 0.14, 6.55), (9.6, 0.14, 1.05), p["haz_yellow"])
            cor.text_3d("桥区路段  注意交通安全", (0.5 * (u_l + u_r), s_g - 0.24, 6.55), 0.42, p["haz_black"], max_width=8.8, depth=0.03)

    # Exact F/R stereo portal gantry at s = +20.8m (halfway between B02_R s=0 and B02_F s=41.4!)
    build_tubular_portal(20.8, with_yellow_banner=False)
    build_tubular_portal(-96.0, with_yellow_banner=False)
    build_tubular_portal(136.0, with_yellow_banner=True)

    def build_expressway_sign_gantry(s_g: float, u_a: float, u_b: float, facing_se: bool, top1: str, bot1: str, top2: str, bot2: str, green: bool = True) -> None:
        if not (cam_safe(s_g, u_a, 5.5) and cam_safe(s_g, u_b, 5.5)):
            return
        cor.cylinder((u_a, s_g, 0.15), (u_a, s_g, 7.65), 0.22, p["pole_galv"], segments=10)
        cor.cylinder((u_b, s_g, 0.15), (u_b, s_g, 7.65), 0.22, p["pole_galv"], segments=10)
        for zb in (6.15, 7.25):
            cor.beam((u_a, s_g, zb), (u_b, s_g, zb), 0.24, 0.24, p["pole_galv"])
        sp = u_b - u_a
        for i in range(max(4, int(sp / 2.2))):
            ua_i = u_a + sp * (i / max(4, int(sp / 2.2)))
            ub_i = u_a + sp * ((i + 1) / max(4, int(sp / 2.2)))
            cor.beam((ua_i, s_g, 6.15), (ub_i, s_g, 7.25), 0.09, 0.09, p["pole_galv"])
        bmat = p["sign_green"] if green else p["sign_blue"]
        sy = -0.22 if facing_se else 0.22
        tyaw = 0.0 if facing_se else pi
        for uc_b, t_hi, t_lo in ((u_a + 0.28 * sp, top1, bot1), (u_a + 0.72 * sp, top2, bot2)):
            bw = 0.36 * sp
            cor.box((uc_b, s_g + sy, 6.72), (bw, 0.12, 2.55), bmat)
            cor.box((uc_b, s_g + sy * 1.35, 6.72), (bw + 0.10, 0.02, 2.65), p["sign_white"])
            cor.box((uc_b, s_g + sy * 1.48, 6.72), (bw - 0.08, 0.02, 2.46), bmat)
            cor.text_3d(t_hi, (uc_b, s_g + sy * 1.65, 7.26), 0.44, p["sign_white"], local_yaw=tyaw, max_width=bw - 0.4, depth=0.03)
            cor.text_3d(t_lo, (uc_b, s_g + sy * 1.65, 6.14), 0.38, p["sign_white"], local_yaw=tyaw, max_width=bw - 0.4, depth=0.03)

    # Full-span green G6 expressway directional gantries & blue service-road sign gantries!
    build_expressway_sign_gantry(345.0, -8.5, 15.8, True, "北沙滩桥  清华东路", "大屯路  学院路  500m", "G6 京藏高速", "北五环 · 上清桥 · 昌平", green=True)
    build_expressway_sign_gantry(615.0, -8.5, 15.8, True, "科荟桥  北五环", "上清桥  八达岭  昌平", "林萃路  奥运村", "清河  西三旗", green=True)
    build_expressway_sign_gantry(-215.0, -8.5, 15.8, False, "健翔桥  北四环", "马甸桥  北三环", "志新路  学院路", "奥林匹克公园  鸟巢", green=True)
    build_expressway_sign_gantry(625.0, 19.2, 33.0, True, "北沙滩路  科荟路", "上清桥  清河", "大屯路  奥运村", "农业大学  林大", green=False)

    # 8. Cross-Highway Pedestrian Footbridges (`s = -295` & `s = +780`) + Anxiang Bridge (`s = -555`) & Kehui Bridge (`s = +885`)
    for s_fb in (-295.0, 780.0):
        if g6_in_bounds(s_fb, -22.0, 4.0) and g6_in_bounds(s_fb, 33.0, 4.0):
            cor.box((5.5, s_fb, 6.15), (56.0, 3.6, 0.95), p["cbd_alu"])
            cor.box((5.5, s_fb, 6.78), (56.2, 3.8, 0.14), p["sign_blue"])
            for up_f in (-22.0, -8.6, 4.45, 18.8, 33.0):
                if cam_safe(s_fb, up_f, 5.5):
                    cor.cylinder((up_f, s_fb, 0.10), (up_f, s_fb, 5.72), 0.36, p["pier_conc"], segments=10)

    for s_ov, nm_ov in ((-555.0, "安翔桥"), (885.0, "科荟桥")):
        if g6_in_bounds(s_ov, -45.0, 4.0) and g6_in_bounds(s_ov, 55.0, 4.0):
            cor.box((5.0, s_ov, 6.45), (110.0, 18.5, 1.45), p["bridge_conc"])
            cor.box((5.0, s_ov - 9.1, 7.55), (110.0, 0.40, 0.85), p["retain_coping"])
            cor.box((5.0, s_ov + 9.1, 7.55), (110.0, 0.40, 0.85), p["retain_coping"])
            for up_o in (-36.0, -8.6, 18.8, 46.0):
                if cam_safe(s_ov, up_o, 5.5):
                    cor.cylinder((up_o, s_ov - 4.5, 0.0), (up_o, s_ov - 4.5, 5.75), 0.75, p["pier_conc"], segments=12)
                    cor.cylinder((up_o, s_ov + 4.5, 0.0), (up_o, s_ov + 4.5, 5.75), 0.75, p["pier_conc"], segments=12)

    return s.union_all([main_deck, east_srv, qh_under, band_poly(-25.0, 34.0, s_min, s_max)])


def _build_g6_hero_landmarks(ir: DistrictIR, p: Dict[str, Any], cam_eyes_xy: Sequence[Tuple[float, float]]) -> Polygon:
    """Builds Red Star Macalline, Ya'ao International Hotel, Wujian 6F Community, Beishatan West MACA Towers & Streetscape."""
    lm = ir.batch("g6_beishatan_hero_landmarks", category="core")
    st = ir.batch("g6_beishatan_streetscape_trees", category="core")
    cor = lm.child((G6_REF_X, G6_REF_Y, 0.0), G6_SCOPE_YAW)
    st_cor = st.child((G6_REF_X, G6_REF_Y, 0.0), G6_SCOPE_YAW)

    def cam_safe(s_m: float, u_m: float, min_r: float = 5.5) -> bool:
        if not g6_in_bounds(s_m, u_m, pad=1.6):
            return False
        wx, wy = g6_su_to_enu(s_m, u_m)
        return all(hypot(wx - cx, wy - cy) >= min_r for cx, cy in cam_eyes_xy)

    keepouts: List[Polygon] = []

    # ========================================================================
    # 1. RED STAR MACALLINE (`红星美凯龙全球家居博览中心 · MACALLINE`, `QH_02_facade`, `B03-*`, `B02-BR-F`)
    #    Anchored in exact `g6-east` corridor coordinates (`origin=(-7940, 10032)`, `yaw=24°`)!
    # ========================================================================
    mac_root = lm.child((-7940.0, 10032.0, 0.0), radians(24.0))
    z0 = 0.14
    # Raised granite parking forecourt (`u in [6.8, 27.5], s in [-26.0, 88.0]`) with orange-yellow warning curb!
    mac_root.box((17.15, 31.0, 0.5 * z0), (20.7, 114.0, z0), p["plaza_granite"])
    mac_root.box((6.92, 31.0, 0.5 * (z0 + 0.04)), (0.34, 114.0, z0 + 0.04), p["curb_orange"])

    # Main 5-7F Faceted Diamond Box (`u in [25.5, 82.0], s in [-10.0, 86.0], Z = 6.20..27.75 m`)
    u0, u1, s0_m, s1_m = 25.5, 82.0, -10.0, 86.0
    uc, sc = 0.5 * (u0 + u1), 0.5 * (s0_m + s1_m)
    w_u, l_s = u1 - u0, s1_m - s0_m
    z_arc, z_roof = 6.20, 27.75
    mac_root.box((uc, sc, 0.5 * (z_arc + z_roof)), (w_u, l_s, z_roof - z_arc), p["dia_mid"])
    mac_root.box((56.2, sc, 0.5 * (z0 + z_arc)), (51.5, l_s, z_arc - z0), p["mac_charcoal"])
    mac_root.box((28.0, 44.0, 5.75), (5.0, 82.0, 0.90), p["dia_mid"])

    # True 3D Pearl-White Diamond-Pyramid Facade on BOTH West Service-Rd Face (`QH_02_facade`, `B03-*`) AND South Bridge Face (`B02-BR-F`!)
    west_dia = mac_root.child((u0, sc, 0.0), -0.5 * pi)
    _diamond_pyramid_facade(west_dia, -0.5 * l_s + 0.4, 0.5 * l_s - 0.4, z_arc + 0.2, z_roof, p, crest=True)
    south_dia = mac_root.child((uc, s0_m, 0.0), 0.0)
    _diamond_pyramid_facade(south_dia, -0.5 * w_u + 0.4, 0.5 * w_u - 0.4, z_arc + 0.2, z_roof, p, crest=True)

    # Upper-Frieze & Rooftop Steel-Framed 3D Signage (`M 红星美凯龙全球家居博览中心 MACALLINE`, prominent in `QH_02_facade`, `B03-R/D`, `B02-BR-F`!)
    west_dia.text_3d("M 红星美凯龙全球家居博览中心  MACALLINE", (-2.0, -0.38, 23.6), 2.05, p["sign_blue"], max_width=76.0, depth=0.18)
    west_dia.text_3d("The Global Furnishing Design and Exhibition Center", (-2.0, -0.36, 21.1), 1.05, p["sign_gold"], max_width=74.0, depth=0.10)
    # Rooftop channel-letter sign truss facing SW toward Beishatan Bridge (`B02-BR-F` top-right!)
    south_dia.box((-4.0, 0.45, z_roof + 1.55), (46.0, 0.24, 2.85), p["pole_galv"])
    south_dia.text_3d("M 红星美凯龙全球家居博览中心 MACALLINE", (-4.0, 0.20, z_roof + 1.55), 2.05, p["sign_gold"], max_width=44.5, depth=0.20)

    # Ground-Floor Setback Clear-Glass Brand Showrooms (`KOHLER 科勒 / 睡眠中心 / 国际家居馆`) + Main White/Blue Entrance Portal & Glass Canopy!
    arc_s = mac_root.child((27.2, 44.0, 0.0), -0.5 * pi)
    for seg_a, seg_b in ((-40.0, 8.0), (24.0, 39.5)):
        _pane(arc_s, 0.5 * (seg_a + seg_b), 0.0, z0 + 0.15, seg_b - seg_a, 4.05, p["glass_clear"])
        arc_s.box((0.5 * (seg_a + seg_b), -0.18, 4.80), (seg_b - seg_a + 0.2, 0.42, 1.18), p["mac_charcoal"])
    for bx_lbl, lbl_txt in ((-30.0, "国际家居馆"), (-17.5, "睡眠中心"), (-4.5, "KOHLER 科勒"), (31.5, "智能卫浴")):
        arc_s.text_3d(lbl_txt, (bx_lbl, -0.42, 4.80), 0.62, p["sign_white"], max_width=9.6, depth=0.05)
        storefront_display(
            arc_s.child((bx_lbl, 0.35, z0 + 0.05), 0.0), 5.6, abs(int(bx_lbl)) + 1,
            p["mac_charcoal"], p["lobby_warm"], p["wood_interior"],
            (p["sign_gold"], p["sign_red"], p["mac_travertine"], p["sign_blue"]),
        )
    # Main Entrance White Frame + Projecting Glass Canopy (`红星美凯龙全球家居博览中心`)
    arc_s.box((16.0, -1.05, 4.80), (16.2, 2.2, 1.38), p["guard_white"])
    _pane(arc_s, 16.0, -0.12, z0 + 0.10, 15.0, 4.0, p["glass_clear"])
    mac_root.box((24.35, 28.0, 5.68), (5.7, 36.0, 0.16), p["glass_canopy"])
    for rs in range(10, 47, 4):
        mac_root.box((24.35, float(rs), 5.54), (5.85, 0.16, 0.22), p["cbd_alu"])
    mac_root.child((21.48, 28.0, 0.0), -0.5 * pi).text_3d("红星美凯龙全球家居博览中心", (0.0, -0.05, 6.45), 1.05, p["sign_blue"], max_width=29.0, depth=0.08)

    # SE Tan-Travertine Wing + Dark Charcoal `OPPEIN 欧派` Showroom (`B03-R` & `B03-D`!) + White-Framed `IMOLA` Glass Pavilion (`B03-BT-F/R`!)
    mac_root.box((32.5, -3.5, z0 + 2.85), (16.5, 19.0, 5.70), p["mac_travertine"])
    mac_root.box((23.8, -5.5, z0 + 2.45), (7.6, 17.5, 4.90), p["mac_charcoal"])
    op_f = mac_root.child((19.95, -5.5, 0.0), -0.5 * pi)
    _pane(op_f, 0.0, 0.08, z0 + 0.12, 15.2, 3.35, p["glass_clear"])
    op_f.text_3d("OPPEIN 欧派  整家定制", (0.0, -0.08, 4.22), 0.72, p["curb_orange"], max_width=14.2, depth=0.06)

    # White-framed clear-glass `IMOLA` showroom/metro pavilion at south forecourt (`s in [-24.5..-14.5]`, `B03-BT-F` right & `B03-BT-R` left!)
    mac_root.box((19.2, -19.5, z0 + 2.15), (6.4, 11.2, 0.28), p["guard_white"])
    mac_root.box((19.2, -19.5, z0 + 4.18), (6.6, 11.4, 0.34), p["guard_white"])
    for c_u in (16.1, 22.3):
        for c_s in np.linspace(-24.8, -14.2, 5):
            mac_root.box((c_u, float(c_s), z0 + 2.15), (0.24, 0.24, 4.05), p["guard_white"])
    _pane(mac_root.child((16.05, -19.5, 0.0), -0.5 * pi), 0.0, 0.0, z0 + 0.20, 10.6, 3.85, p["glass_clear"])
    _pane(mac_root.child((19.2, -25.05, 0.0), 0.0), 0.0, 0.0, z0 + 0.20, 6.1, 3.85, p["glass_clear"])

    # Forecourt Blue Toll Booth, 3 White Flagpoles (Center Red Flag), Bus Shelter (`北沙滩桥东`), Shared Bikes & Winter Trees!
    mac_root.box((12.4, 21.5, z0 + 1.25), (2.2, 3.2, 2.50), p["sign_blue"])
    mac_root.box((12.4, 21.5, z0 + 2.55), (2.5, 3.5, 0.18), p["guard_white"])
    mac_root.beam((12.4, 19.6, z0 + 1.05), (12.4, 15.2, z0 + 1.05), 0.08, 0.08, p["sign_red"])
    for fi, fs in enumerate((19.0, 23.5, 28.0)):
        mac_root.cylinder((19.4, fs, z0), (19.4, fs, z0 + 15.8), 0.11, p["guard_white"], segments=10, r2=0.055)
        fmat = p["sign_red"] if fi == 1 else (p["sign_blue"] if fi == 0 else p["guard_white"])
        mac_root.box((20.4, fs, z0 + 14.3), (1.9, 0.05, 1.35), fmat)
    # Bus shelter on East sidewalk (`B03-F` left foreground & `QH_02_facade`!)
    mac_root.box((8.6, 51.0, z0 + 2.68), (1.7, 11.8, 0.14), p["steel_dark"])
    for bs_s in (46.0, 51.0, 56.0):
        mac_root.box((9.2, bs_s, z0 + 1.34), (0.14, 2.8, 2.20), p["steel_dark"])
        mac_root.box((9.08, bs_s, z0 + 1.34), (0.04, 2.5, 1.92), p["lobby_warm"])
    for bk_i, bk_s in enumerate(np.arange(11.0, 17.5, 1.3)):
        shared_cycle(mac_root.child((10.5, float(bk_s), z0), 0.5 * pi), p["cycle_pal"], p["cycle_pal"]["cyan_bike" if bk_i % 2 == 0 else "yellow_bike"])
    c24_m, s24_m = cos(radians(24.0)), sin(radians(24.0))
    for ti, ts_m in enumerate((34.0, 44.0, 58.0, 70.0, 82.0, 96.0)):
        wx_t = -7940.0 + c24_m * 10.2 - s24_m * ts_m
        wy_t = 10032.0 + s24_m * 10.2 + c24_m * ts_m
        if all(hypot(wx_t - cx, wy_t - cy) >= 8.2 for cx, cy in cam_eyes_xy):
            winter_street_tree(mac_root.child((10.2, ts_m, z0)), Random(7100 + ti), p["bark"], p["twig"], scale=1.04, fine_branches=(ti < 3), lime=p["bark_white"])

    keepouts.append(_rect_poly(-7872.0, 10078.0, 165.0, 175.0, 24.0))

    # ========================================================================
    # 2. YA'AO INTERNATIONAL HOTEL (`亚奥国际酒店`, 17F `56.5m` Concave Curved Ivory-White Slab Tower)
    #    Exact OSM `w211111340` (`E in [-7826..-7770], N in [9868..9932]`), visible from BOTH `QH_02_axis`/`B02-R` AND `B03-F`/`B03-BT-R`!
    # ========================================================================
    ya_nw = (-7825.0, 9924.0)
    ya_ctrl = (-7802.0, 9904.0)
    ya_se = (-7782.0, 9876.0)
    ya_front = [
        (
            (1.0 - t) ** 2 * ya_nw[0] + 2.0 * (1.0 - t) * t * ya_ctrl[0] + t ** 2 * ya_se[0],
            (1.0 - t) ** 2 * ya_nw[1] + 2.0 * (1.0 - t) * t * ya_ctrl[1] + t ** 2 * ya_se[1],
        )
        for t in np.linspace(0.0, 1.0, 9)
    ]
    ya_back = [(x + 14.5, y + 10.5) for x, y in reversed(ya_front)]
    ya_poly = Polygon(ya_front + ya_back)
    z_ya_pod, z_ya_top = 6.8, 55.8
    lm.extrude_shapely(ya_poly, 0.0, z_ya_pod, wall_mat=p["yaao_base"], top_mat=None)
    lm.extrude_shapely(ya_poly, z_ya_pod, z_ya_top, wall_mat=p["yaao_cream"], top_mat=p["roof_dark"])
    lm.extrude_shapely(ya_poly.buffer(0.65, join_style=2), z_ya_top - 1.05, z_ya_top + 0.45, wall_mat=p["yaao_trim"], top_mat=p["yaao_trim"])

    ya_chars = {1: "亚", 2: "奥", 3: "国", 4: "际", 5: "酒", 6: "店"}
    for side_pts, chars_map in ((ya_front, ya_chars), (list(reversed(ya_back)), ya_chars)):
        for i in range(len(side_pts) - 1):
            ax, ay = side_pts[i]
            bx, by = side_pts[i + 1]
            sw = hypot(bx - ax, by - ay)
            fsc = lm.child((ax, ay, 0.0), math.atan2(by - ay, bx - ax))
            for fl in range(15):
                zf = z_ya_pod + 0.6 + fl * 2.85
                for u_o in (0.28 * sw, 0.72 * sw):
                    _pane(fsc, u_o, -0.04, zf, min(1.35, sw * 0.32), 1.58, p["glass_apt"][(fl + i) % 4])
            if i in chars_map:
                fsc.text_3d(chars_map[i], (0.5 * sw, -0.10, z_ya_top - 4.2), 3.15, p["sign_red"], max_width=3.4, depth=0.22)
    # East vertical glazed stairwell ribbon (`QH_02_axis` right wing!)
    lm.box((-7775.5, 9884.0, 28.0), (4.2, 12.5, 55.5), p["yaao_trim"])
    _pane(lm.child((-7777.7, 9884.0, 0.0), -0.5 * pi), 0.0, 0.0, 2.5, 3.2, 50.5, p["glass_dark"][0])
    keepouts.append(ya_poly.buffer(4.0))

    # ========================================================================
    # 3. BEISHATAN WUJIAN 6F DARK-BRICK RED-ROOF COMMUNITY + 1F CREAM SHOPS (`B02-F`, `B02-R`, `B02-D`, `QH_02_axis`!)
    # ========================================================================
    for blk_idx, (sa, sb) in enumerate(((-95.0, -28.0), (-18.0, 52.0), (62.0, 132.0), (144.0, 218.0), (228.0, 286.0))):
        sm, sl = 0.5 * (sa + sb), sb - sa
        # 1F Pale Cream Retail Wall along East Service Road (`u in [+34.0, +41.5]`, `超市 / 春日宝贝`)
        cor.box((37.8, sm, 2.15), (7.6, sl - 2.0, 4.30), p["wujian_shop"])
        cor.box((33.9, sm, 4.32), (0.35, sl - 1.6, 0.22), p["curb_granite"])
        sh_f = cor.child((34.0, sm, 0.0), -0.5 * pi)
        for k_s, (sh_nm, sh_mat) in enumerate((("便民生活超市", p["sign_red"]), ("春日宝贝母婴", p["sign_red"]), ("社区大药房", p["sign_green"]))):
            uo = -0.32 * sl + k_s * (0.32 * sl)
            _pane(sh_f, uo, 0.06, 0.20, 6.2, 2.75, p["glass_clear"])
            sh_f.box((uo, -0.10, 3.45), (6.6, 0.24, 0.78), sh_mat)
            sh_f.text_3d(sh_nm, (uo, -0.25, 3.45), 0.38, p["sign_white"], max_width=6.0, depth=0.03)
        # Black iron sidewalk railing & red round No-Entry traffic sign (`B02-D` & `B02-F` left!)
        cor.beam((33.2, sa + 2.0, 0.65), (33.2, sb - 2.0, 0.65), 0.06, 1.05, p["steel_dark"])
        if blk_idx == 1:
            cor.cylinder((32.8, 22.0, 0.15), (32.8, 22.0, 2.65), 0.05, p["pole_galv"], segments=8)
            cor.cylinder((32.72, 22.0, 2.45), (32.64, 22.0, 2.45), 0.32, p["sign_red"], segments=14)
            cor.box((32.62, 22.0, 2.45), (0.03, 0.42, 0.12), p["sign_white"])

        # 6F Dark Charcoal-Grey Brick Apartment Slab (`u in [+41.5, +54.8], Z = 0.0..18.2 m`) + Crimson Hipped Tile Roof (`Z = 18.2..21.0 m`)!
        cor.box((48.15, sm, 9.10), (13.3, sl - 4.0, 18.20), p["wujian_brick"])
        cor.box((48.15, sm, 18.25), (13.9, sl - 3.4, 0.28), p["pvc_white"])
        ap_f = cor.child((41.48, sm, 0.0), -0.5 * pi)
        n_cols = max(4, int((sl - 6.0) / 4.4))
        for fl in range(1, 6):
            zf = 0.65 + fl * 2.95
            for ci in range(n_cols):
                uc_w = -0.5 * (sl - 8.0) + (ci + 0.5) * ((sl - 8.0) / n_cols)
                ap_f.box((uc_w, -0.10, zf + 0.85), (2.45, 0.22, 1.75), p["pvc_white"])
                _pane(ap_f, uc_w, -0.22, zf + 0.12, 2.25, 1.52, p["glass_apt"][(fl + ci) % 4])
                if (fl + ci) % 2 == 0:
                    ap_f.box((uc_w + 1.55, -0.20, zf + 0.35), (0.72, 0.34, 0.48), p["pvc_white"])
        # Crimson-red pitched hipped roof (`#b83634`)
        hx, hy = 6.95, 0.5 * (sl - 3.4)
        ry = max(1.0, hy - 5.5)
        rv = [
            (48.15 - hx, sm - hy, 18.35), (48.15 + hx, sm - hy, 18.35),
            (48.15 + hx, sm + hy, 18.35), (48.15 - hx, sm + hy, 18.35),
            (48.15, sm - ry, 21.05), (48.15, sm + ry, 21.05),
        ]
        cor.mesh(rv, [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], p["roof_crimson"])
        w_pts = [g6_su_to_enu(sa - 2.0, 33.5), g6_su_to_enu(sa - 2.0, 56.5), g6_su_to_enu(sb + 2.0, 56.5), g6_su_to_enu(sb + 2.0, 33.5)]
        keepouts.append(Polygon(w_pts))

    # ========================================================================
    # 4. BEISHATAN WEST HIGH-RISE OFFICE & RESIDENTIAL COMPLEX (`北沙滩桥西侧南楼/中楼/北楼/高层簇`, `B02-BR-F` left & NW!)
    # ========================================================================
    # Foreground West Corner Compound (`E in [-8095..-7975], N in [9978..10115]`): Blue Hoarding + 2-3F Brick Buildings (`B02-BR-F` left!)
    lm.box((-8015.0, 10035.0, 1.35), (72.0, 110.0, 2.50), p["hoard_blue"], local_yaw=G6_SCOPE_YAW)
    lm.box((-8035.0, 10052.0, 5.20), (34.0, 22.0, 10.2), p["campus_brick"], local_yaw=G6_SCOPE_YAW)
    lm.box((-8062.0, 10092.0, 6.40), (38.0, 24.0, 12.6), p["stone_warm"], local_yaw=G6_SCOPE_YAW)

    # Tall Modern Beishatan West / Qinghua East Rd High-Rise Office & Residential Skyline (`E in [-8420..-8015], N in [9995..10560]`)
    west_towers = [
        (-8208.0, 10052.0, 68.0, 34.0, 68.0, 17, "cbd_glass_silver", "北沙滩桥西商务中心南座"),
        (-8281.0, 10146.0, 74.0, 36.0, 76.0, 19, "cbd_glass_dark", "北沙滩桥西商务中心中座"),
        (-8355.0, 10265.0, 68.0, 34.0, 72.0, 18, "cbd_glass_silver", "北沙滩桥西商务中心北座"),
        (-8142.0, 10185.0, 46.0, 24.0, 64.0, 20, "res_cream", ""),
        (-8185.0, 10275.0, 48.0, 24.0, 70.0, 22, "res_beige", ""),
        (-8092.0, 10335.0, 44.0, 24.0, 74.0, 23, "cbd_glass_dark", ""),
        (-8022.0, 10272.0, 42.0, 24.0, 76.0, 24, "res_cream", ""),      # Right ahead in `B02-BR-F`!
        (-8065.0, 10368.0, 38.0, 24.0, 56.0, 17, "res_ochre", ""),      # Warm ochre tower in `B02-BR-F` center!
        (-7962.0, 10235.0, 44.0, 24.0, 72.0, 22, "res_beige", ""),      # `QH_02_facade` & `B03-R` north tower 1!
        (-7992.0, 10305.0, 46.0, 24.0, 78.0, 24, "res_cream", ""),      # `QH_02_facade` & `B03-R` north tower 2!
        (-7515.0, 9185.0, 46.0, 28.0, 78.0, 20, "cbd_glass_dark", ""),  # Far SE Jianxiang horizon tower (`B02-F` center!)
    ]
    for t_idx, (tcx, tcy, tw, td, th, tlv, tst, tnm) in enumerate(west_towers):
        tp = _rect_poly(tcx, tcy, tw, td, 24.0 if tcx > -8100 else 2.0).intersection(sbox(*G6_CLIP_BOUNDS))
        if tp.is_empty or tp.area < 40.0:
            continue
        _extrude_g6_fenestrated_building(lm, p, {"id": f"g6_hero_tw_{t_idx}", "poly": tp, "height_m": th, "levels": tlv, "style": tst, "name": tnm}, detailed=True)
        keepouts.append(tp.buffer(3.0))

    # ========================================================================
    # 5. CONTINUOUS WINTER STREET TREES, UTILITY POLES & ROADSIDE LAMPS ALONG G6 EAST & WEST CORRIDORS
    # ========================================================================
    def place_g6_winter_tree(u_m: float, s_m: float, z_m: float, seed: int, scale: float, fine: bool) -> None:
        wx, wy = g6_su_to_enu(s_m, u_m)
        tsc = st_cor.child((u_m, s_m, z_m))
        if any(hypot(wx - cx, wy - cy) <= 86.0 for cx, cy in cam_eyes_xy):
            winter_street_tree(tsc, Random(seed), p["bark"], p["twig"], scale=scale, fine_branches=fine, lime=p["bark_white"])
        else:
            rng_t = Random(seed)
            tsc.cylinder((0.0, 0.0, 0.0), (0.0, 0.0, 1.15 * scale), 0.21 * scale, p["bark_white"], segments=6, r2=0.17 * scale)
            tsc.cylinder((0.0, 0.0, 1.15 * scale), (0.0, 0.0, 2.95 * scale), 0.17 * scale, p["bark"], segments=6, r2=0.12 * scale)
            a0 = rng_t.uniform(0.0, 2.0 * pi)
            for bi in range(5):
                ang = a0 + bi * (2.0 * pi / 5.0) + rng_t.uniform(-0.22, 0.22)
                rr = rng_t.uniform(1.45, 2.25) * scale
                zz = rng_t.uniform(5.6, 7.2) * scale
                mx_b, my_b, mz_b = 0.52 * rr * cos(ang), 0.52 * rr * sin(ang), 4.3 * scale
                tsc.cylinder((0.0, 0.0, 2.85 * scale), (mx_b, my_b, mz_b), 0.08 * scale, p["bark"], segments=5, r2=0.045 * scale)
                tsc.cylinder((mx_b, my_b, mz_b), (rr * cos(ang), rr * sin(ang), zz), 0.045 * scale, p["twig"], segments=4, r2=0.015 * scale)

    for idx_t, s_tr in enumerate(range(-700, 920, 20)):
        # East Service Road sidewalk bare winter sophora trees (`u = +34.4`, >= 8.4m clear of all cameras so crowns never overhang <4.5m!)
        if cam_safe(float(s_tr), 34.4, min_r=8.4):
            near_e = (500 <= s_tr <= 610) or (-40 <= s_tr <= 65)
            place_g6_winter_tree(34.4, float(s_tr), 0.14, 8100 + idx_t, 1.00, near_e)
        # West Service Road dense bare winter poplar/sophora tree belt (`u = -25.2` & `-29.5`, prominent in `B02-F`, `B02-R`, `QH_02_axis`, `B02-BR-F`!)
        z_wt = 0.12 if s_tr < 80 else (-2.48 if s_tr < 355 else (-4.10 if s_tr <= 535 else -1.68))
        if cam_safe(float(s_tr), -25.2, min_r=8.4):
            near_w = (-40 <= s_tr <= 65) or (160 <= s_tr <= 255) or (425 <= s_tr <= 510)
            place_g6_winter_tree(-25.2, float(s_tr), z_wt, 8300 + idx_t, 1.12, near_w)
            if idx_t % 2 == 0 and cam_safe(float(s_tr) + 7.0, -29.8, min_r=8.4):
                place_g6_winter_tree(-29.8, float(s_tr) + 7.0, z_wt, 8500 + idx_t, 1.06, False)
        # Concrete utility poles & overhead power wire along West Service Road (`B02-F` right, `B02-R` left, `QH_02_axis` left!)
        if idx_t % 2 == 0 and -220 <= s_tr <= 340 and cam_safe(float(s_tr), -23.8, min_r=5.5):
            st_cor.cylinder((-23.8, float(s_tr), z_wt), (-23.8, float(s_tr), z_wt + 9.4), 0.14, p["pier_conc"], segments=8, r2=0.10)
            st_cor.box((-23.8, float(s_tr), z_wt + 8.8), (1.7, 0.10, 0.10), p["steel_dark"])

    return s.union_all(keepouts) if keepouts else s.Polygon()


def _extrude_g6_fenestrated_building(scope: Any, p: Dict[str, Any], b: Dict[str, Any], detailed: bool) -> None:
    poly = b["poly"]
    h = max(4.5, float(b["height_m"]))
    style = b["style"]
    nm = (b.get("name") or "").strip()
    rng = Random(str(b["id"]))

    parts = [orient(pt, sign=1.0) for pt in s.get_parts(poly) if isinstance(pt, Polygon) and pt.area >= 22.0]
    if not parts:
        return
    main_part = max(parts, key=lambda g: g.area)
    is_curtain = style in ("cbd_glass_silver", "cbd_glass_dark", "office_stone_glass")

    if style == "cbd_glass_silver":
        wall_m, trim_m, gls_bank = p["cbd_alu"], p["cbd_alu"], p["glass_silver"]
    elif style == "cbd_glass_dark":
        wall_m, trim_m, gls_bank = p["cbd_charcoal"], p["cbd_alu"], p["glass_dark"]
    elif style == "office_stone_glass":
        wall_m, trim_m, gls_bank = p["stone_warm"], p["stone_tan"], p["glass_silver"]
    elif style == "res_ochre":
        wall_m, trim_m, gls_bank = p["res_ochre"], p["res_cream"], p["glass_apt"]
    elif style == "campus_brick":
        wall_m, trim_m, gls_bank = p["campus_brick"], p["school_cream"], p["glass_apt"]
    elif style == "school_cream":
        wall_m, trim_m, gls_bank = p["school_cream"], p["campus_brick"], p["glass_apt"]
    elif style == "res_cream":
        wall_m, trim_m, gls_bank = p["res_cream"], p["stone_tan"], p["glass_apt"]
    else:
        wall_m, trim_m, gls_bank = p["res_beige"], p["stone_tan"], p["glass_apt"]

    blinds = p["interior_blinds"]
    for part in parts:
        simp = part.simplify(0.35, preserve_topology=True)
        if simp.is_empty or not isinstance(simp, Polygon):
            simp = part
        if is_curtain:
            core_p = simp.buffer(-0.44, join_style=2)
            if not core_p.is_empty:
                scope.extrude_shapely(core_p, 0.15, h - 0.30, wall_mat=blinds[rng.randrange(len(blinds))], top_mat=p["roof_dark"])
            scope.extrude_shapely(simp, 0.0, 0.90, wall_mat=p["plinth_stone"], top_mat=None)
            scope.extrude_shapely(simp, 0.90, h - 0.35, wall_mat=gls_bank[rng.randrange(len(gls_bank))], top_mat=p["roof_dark"])
            sp_ring = simp.buffer(0.06, join_style=2)
            fl_h = 4.0
            zf, fi = 4.5, 0
            while zf < h - 1.0:
                if detailed or fi % 2 == 0:
                    scope.extrude_shapely(sp_ring, zf - 0.18, zf + 0.18, wall_mat=wall_m, top_mat=None)
                zf += fl_h
                fi += 1
            scope.extrude_shapely(sp_ring, h - 0.50, h + 0.20, wall_mat=trim_m, top_mat=trim_m)
        else:
            plinth_h = min(3.6, h * 0.20)
            scope.extrude_shapely(simp, 0.0, plinth_h, wall_mat=p["plinth_stone"], top_mat=None)
            scope.extrude_shapely(simp, plinth_h, h, wall_mat=wall_m, top_mat=p["roof_dark"])
            trim_ring = simp.buffer(0.07, join_style=2)
            fl_h = 3.12
            step_fl = 2 if detailed else 4
            zf = plinth_h + fl_h * step_fl
            while zf < h - 1.0:
                scope.extrude_shapely(trim_ring, zf - 0.10, zf + 0.10, wall_mat=trim_m, top_mat=None)
                zf += fl_h * step_fl
            scope.extrude_shapely(trim_ring, h - 0.34, h + 0.16, wall_mat=trim_m, top_mat=trim_m)

            coords = list(simp.exterior.coords)
            for i in range(len(coords) - 1):
                x0, y0 = coords[i]
                x1, y1 = coords[i + 1]
                el = hypot(x1 - x0, y1 - y0)
                if el < 4.8:
                    continue
                ux, uy = (x1 - x0) / el, (y1 - y0) / el
                nx, ny = uy, -ux
                nb = max(1, int(round((el - 1.2) / 4.4)))
                win_w = min(2.1, (el - 1.0) / nb * 0.56)
                for kb in range(nb):
                    tc = (kb + 0.5) / nb
                    cx_w = x0 + (x1 - x0) * tc + 0.05 * nx
                    cy_w = y0 + (y1 - y0) * tc + 0.05 * ny
                    ax, ay = cx_w - 0.5 * win_w * ux, cy_w - 0.5 * win_w * uy
                    bx, by = cx_w + 0.5 * win_w * ux, cy_w + 0.5 * win_w * uy
                    gm = gls_bank[(kb + i) % len(gls_bank)]
                    nfl = max(1, int((h - plinth_h - 0.65) // fl_h))
                    if nfl <= 24:
                        for fl in range(nfl):
                            wz0 = plinth_h + 0.45 + fl * fl_h
                            wz1 = min(h - 0.55, wz0 + fl_h * 0.56)
                            if wz1 > wz0 + 0.25:
                                scope.quad((ax, ay, wz0), (bx, by, wz0), (bx, by, wz1), (ax, ay, wz1), gm)
                    else:
                        scope.quad((ax, ay, plinth_h + 0.45), (bx, by, plinth_h + 0.45), (bx, by, h - 0.65), (ax, ay, h - 0.65), gm)

    c = main_part.centroid
    if h >= 28.0:
        scope.box((c.x, c.y, h + 1.25), (8.5, 6.5, 2.5), p["cbd_charcoal"] if is_curtain else trim_m)
    if detailed and nm and len(nm) <= 10 and any(k in nm for k in ("大厦", "中心", "饭店", "研究")):
        scope.text_3d(nm, (c.x, c.y - 8.0, h - 2.2), 1.6, p["sign_gold"], max_width=16.0, depth=0.10)


def build_g6_beishatan_master() -> Dict[str, Any]:
    """Compiles `g6-beishatan-master` into `outputs/olympic_polish/rev_02_polish/` and `outputs/ue_scene_packs/districts/`."""
    rng = Random("BeijingOlympic-G6-Beishatan-Master-2026")
    clip_box = sbox(*G6_CLIP_BOUNDS)
    ir = DistrictIR("g6_beishatan_master")
    p = make_g6_palette(ir)

    # Load all ground camera eyes to enforce strict >= 9.0m building keepout & >= 5.5m prop clearance
    cam_eyes_xy: List[Tuple[float, float]] = []
    cam_keepouts = []
    cam_file = OUT_ROOT / "cameras.json"
    if cam_file.is_file():
        cspec = json.loads(cam_file.read_text(encoding="utf-8"))
        for parcel in cspec.get("parcels", []):
            for v in parcel.get("views", []):
                eye = v.get("eye", [0, 0, 100])
                if float(eye[2]) < 30.0:
                    ex, ey = float(eye[0]), float(eye[1])
                    cam_eyes_xy.append((ex, ey))
                    cam_keepouts.append(Point(ex, ey).buffer(9.5))

    # 1. Subgrade Seal strictly within G6_CLIP_BOUNDS (zero overlap with olympic-master E >= -6980.0!)
    x0, y0, x1, y1 = G6_CLIP_BOUNDS
    ground_sc = ir.batch("g6_unified_ground_roads_campuses", category="core")
    ground_sc.box((0.5 * (x0 + x1), 0.5 * (y0 + y1), -4.95), (x1 - x0, y1 - y0, 0.70), p["subgrade"])

    # 2. Build G6 Expressway, Beishatan Overpass & Hero Landmarks first to establish exact keepouts
    g6_corridor_keepout = _build_g6_expressway_and_beishatan_overpass(ir, p, cam_eyes_xy)
    hero_bldg_keepout = _build_g6_hero_landmarks(ir, p, cam_eyes_xy)

    # 3. Query all OSM Roads & Buildings across `[-8750.. -6980, 8950.. 10850]`
    with sqlite3.connect(OSM_SQLITE.as_uri() + "?mode=ro", uri=True) as con:
        rows = con.execute(
            """
            SELECT f.kind, f.subtype, f.osm, f.tags, f.geom
            FROM spatial sp JOIN features f USING(id)
            WHERE sp.x1 >= ? AND sp.x0 <= ? AND sp.y1 >= ? AND sp.y0 <= ?
            ORDER BY f.id
            """,
            (G6_MASTER_BOUNDS[0], G6_MASTER_BOUNDS[2], G6_MASTER_BOUNDS[1], G6_MASTER_BOUNDS[3]),
        ).fetchall()

    osm_road_bufs = []
    osm_buildings = []
    all_keepout = s.union_all([g6_corridor_keepout, hero_bldg_keepout, *cam_keepouts])

    for kind, sub, osm_id, ts, blob in rows:
        tags = json.loads(ts)
        if is_underground_osm(tags):
            continue
        g = s.from_wkb(blob)
        if not g.is_valid:
            g = s.make_valid(g)
        if kind == "road":
            if sub in ("motorway", "motorway_link"):
                continue  # Handled 1:1 by surveyed G6 expressway builder
            hw = ROAD_HALF_WIDTH.get(sub, 4.5)
            inter = g.intersection(clip_box).difference(g6_corridor_keepout.buffer(-2.0))
            if not inter.is_empty:
                osm_road_bufs.append(inter.buffer(hw, cap_style=1, join_style=1))
        elif kind == "building":
            if osm_id in G6_HERO_SKIP_OSM_IDS:
                continue
            poly = g.intersection(clip_box).difference(all_keepout)
            if poly.is_empty or poly.area < 26.0:
                continue
            nm = (tags.get("name") or tags.get("name:zh") or "").strip()
            cx_b, cy_b = poly.centroid.x, poly.centroid.y
            raw_lv = 0.0
            try:
                raw_lv = float("".join(ch for ch in str(tags.get("building:levels", "")) if ch.isdigit() or ch == ".") or 0.0)
            except ValueError:
                raw_lv = 0.0

            near_g6 = abs((cx_b - G6_REF_X) * G6_RX + (cy_b - G6_REF_Y) * G6_RY) <= 280.0
            in_cau = cx_b <= -8240.0 and 9450.0 <= cy_b <= 10580.0
            in_cas = cx_b >= -7580.0 and 9750.0 <= cy_b <= 10780.0

            if in_cau or sub in ("university", "school", "college") or any(k in nm for k in ("大学", "学院", "教学", "学生", "实验")):
                style = "campus_brick" if (int(osm_id[1:] or "0") % 2 == 0) else "school_cream"
                h = raw_lv * 3.5 if raw_lv >= 2 else (44.0 if "公寓" in nm else rng.uniform(16.0, 28.0))
            elif in_cas or any(k in nm for k in ("研究", "科学院", "博物", "办公", "大厦", "中心", "饭店")):
                style = ("office_stone_glass", "cbd_glass_silver", "cbd_glass_dark")[int(osm_id[1:] or "0") % 3]
                h = raw_lv * 3.9 if raw_lv >= 2 else (rng.uniform(36.0, 66.0) if near_g6 else rng.uniform(22.0, 44.0))
            else:
                style = ("res_beige", "res_cream", "res_ochre")[int(osm_id[1:] or "0") % 3]
                h = raw_lv * 3.1 if raw_lv >= 2 else (rng.uniform(42.0, 74.0) if (near_g6 and poly.area >= 420.0) else rng.uniform(18.0, 36.0))

            osm_buildings.append({"id": osm_id, "name": nm, "poly": poly, "height_m": round(h, 1), "style": style, "detailed": near_g6 or h >= 42.0})

    # Paint continuous urban roads, raised sidewalks, CAU & CAS campus green belts & Xiaoyue River (`小月河`)
    road_union = (s.union_all(osm_road_bufs).intersection(clip_box).difference(g6_corridor_keepout) if osm_road_bufs else s.Polygon())
    if not road_union.is_empty:
        ground_sc.paint_shapely(road_union.simplify(0.25, preserve_topology=True), z=0.0, mat=p["asphalt_srv"])

    sidewalk_area = clip_box.difference(g6_corridor_keepout).difference(road_union).simplify(0.30, preserve_topology=True)
    ground_sc.paint_shapely(sidewalk_area, z=0.14, mat=p["sidewalk_paver"], skirt_z=-0.25, skirt_mat=p["curb_granite"])

    bldg_keep = s.union_all([b["poly"].buffer(2.0) for b in osm_buildings]).union(hero_bldg_keepout) if osm_buildings else hero_bldg_keepout
    campus_greens = s.union_all([
        sbox(-8740.0, 9500.0, -8260.0, 10520.0),  # China Agricultural University East Campus (`中国农业大学东校区`)
        sbox(-7560.0, 9820.0, -6990.0, 10680.0),  # CAS Olympic Science Campus (`中科院奥运科技园`)
    ]).intersection(clip_box).difference(g6_corridor_keepout.buffer(4.0)).difference(road_union.buffer(2.0)).difference(bldg_keep)
    if not campus_greens.is_empty:
        ground_sc.paint_shapely(campus_greens.simplify(0.4, preserve_topology=True), z=0.15, mat=p["park_grass"])

    # Xiaoyue River (`小月河`) landscaped river channel west of G6 (`E ~ -8450..-7450`)
    river_line = LineString([(-7415.0, 8955.0), (-7720.0, 9490.0), (-8080.0, 9910.0), (-8460.0, 10380.0), (-8725.0, 10720.0)])
    river_poly = river_line.buffer(9.5).intersection(clip_box).difference(g6_corridor_keepout.buffer(6.0)).difference(road_union.buffer(3.0)).difference(bldg_keep)
    if not river_poly.is_empty:
        ground_sc.paint_shapely(river_poly, z=0.06, mat=p["river_water"])

    # Extrude all 600+ 100% Fenestrated OSM Buildings + Campus Pines
    corr_b = ir.batch("g6_corridor_fenestrated_buildings", category="core")
    fab_b = ir.batch("g6_fabric_fenestrated_buildings", category="core")
    for b in osm_buildings:
        _extrude_g6_fenestrated_building(corr_b if b["detailed"] else fab_b, p, b, detailed=b["detailed"])

    for ci_p, (px_c, py_c) in enumerate([(-8510, 10080), (-8480, 10160), (-8540, 10240), (-7320, 10080), (-7260, 10190), (-7180, 10320)]):
        if clip_box.contains(Point(px_c, py_c)):
            evergreen_cypress(ground_sc.child((float(px_c), float(py_c), 0.15)), Random(9100 + ci_p), p["bark"], (p["pine0"], p["pine1"]), height=8.4, radius=1.55)

    # Write `g6-beishatan-master` to `outputs/olympic_polish/rev_02_polish/g6-beishatan-master/` & sync to `outputs/ue_scene_packs/districts/g6-beishatan-master/`
    pkg_name = "g6-beishatan-master"
    ver_pkg = REV_DIR / pkg_name
    if ver_pkg.exists():
        shutil.rmtree(ver_pkg)
    sec_stats = ir.write_section(ver_pkg / "core")

    ctx_ir = DistrictIR("g6_beishatan_master_context")
    ctx_ir.write_section(ver_pkg / "context")

    assign_meta = {
        "job": pkg_name,
        "place": "G6京藏高速与北沙滩桥1.77x1.9km高精连片包（北沙滩跨线立交桥/G6京藏高速主辅路护栏与蓝绿门架路牌/红星美凯龙MACALLINE菱形幕墙/亚奥国际酒店/五建小区/北沙滩西高层群/中国农大东校区/中科院奥运科技园）",
        "version": REV_SUBDIR,
        "bounds_xy_m": G6_MASTER_BOUNDS,
        "origin_enu_m": [-5500.0, 9500.0, 0.0],
    }
    views_summary = [
        {"id": "Pano_QH_02_axis", "eye": [-7805.193, 9758.088, 2.32], "target": [-7848.809, 9819.1, 2.844], "hfov": 84.9},
        {"id": "Pano_B02_F", "eye": [-7729.356, 9629.912, 2.32], "target": [-7685.74, 9568.9, 2.844], "hfov": 97.7},
        {"id": "Pano_B02_R", "eye": [-7708.482, 9594.179, 2.32], "target": [-7752.098, 9655.191, 2.844], "hfov": 97.7},
        {"id": "Pano_B02_BR_F", "eye": [-7933.416, 9977.666, 2.32], "target": [-7973.136, 10041.231, 4.937], "hfov": 91.6},
        {"id": "Pano_QH_02_facade", "eye": [-7937.665, 10034.154, 2.32], "target": [-7914.587, 10105.391, 6.533], "hfov": 84.9},
        {"id": "Pano_B03_BT_F", "eye": [-7911.657, 9995.661, 2.32], "target": [-7955.187, 10056.62, 6.088], "hfov": 91.6},
    ]
    (ver_pkg / "assignment.json").write_text(json.dumps(assign_meta, indent=2, ensure_ascii=False), encoding="utf-8")
    (ver_pkg / "views.json").write_text(json.dumps(views_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    ue_pkg = Path(__file__).resolve().parents[3] / "outputs" / "ue_scene_packs" / "districts" / pkg_name
    if ue_pkg.exists():
        shutil.rmtree(ue_pkg)
    shutil.copytree(ver_pkg, ue_pkg)

    return {
        "package": pkg_name,
        "bounds_xy_m": G6_MASTER_BOUNDS,
        "osm_buildings_built": len(osm_buildings),
        "section_stats": sec_stats,
        "ir": ir,
    }
