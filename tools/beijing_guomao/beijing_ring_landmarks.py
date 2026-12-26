"""
v5.0 City-Wide Beijing Ring-Road Landmarks, Royal Waterways & Multi-Ring Flyovers (`beijing_ring_landmarks.py`).

Anchored 1:1 to surveyed OpenStreetMap ENU coordinates (`beijing_tiled_osm.json`, 399 km²) and
newly captured Baidu Street-View references (`refs/BJ_CBD/streetview/sv_25..sv_30`):
  - Ring 2 Imperial Central Axis (`sv_25`, `sv_26`, `sv_27`):
      * Tiananmen Rostrum (`天安门城楼`), Jinshui Marble Bridges, Huabiao Pillars, Chang'an Golden Guardrails & 9-Globe Magnolia Lamps
      * Forbidden City (`故宫紫禁城`: 52m Moat `筒子河`, 4 Corner Towers `角楼`, Meridian Gate `午门`, Triple Marble Terrace & Three Great Halls `太和殿/中和殿/保和殿`, East/West Six Palaces, `神武门`)
      * Jingshan Hill & Wanchunting Pavilion (`景山公园万春亭`) + Beihai White Dagoba (`北海白塔`) + Drum & Bell Towers (`钟鼓楼`) + Deshengmen (`德胜门箭楼`)
      * Tiananmen Square, Monument to the People's Heroes, Great Hall of the People, National Museum
      * National Centre for the Performing Arts (`国家大剧院` Titanium Ellipsoid Dome & Reflecting Pool)
      * Qianmen Zhengyangmen Gate Tower & Arrow Tower (`正阳门城楼与箭楼`)
      * Temple of Heaven (`天坛祈年殿` Triple Cobalt-Blue Conical Glazed Roofs, Triple Marble Altar & `皇穹宇`)
  - Ring 3 Megastructures (`sv_28`):
      * 405m Central Radio & TV Tower (`中央广播电视塔` Lotus Base & Palace-Lantern Pod)
      * 200m Zaha Hadid Leeza SOHO (`丽泽 SOHO` Twisting Twin-Helix Atrium Tower)
      * Beijing South Railway Station (`北京南站`) & Beijing West Railway Station (`北京西站`)
  - Ring 4 & North Olympic / Sci-Tech Belt (`sv_29`, `sv_30`):
      * National Stadium "Bird's Nest" (`国家体育场“鸟巢”` Saddle-Curved 3D Interwoven Steel Box-Girder Lattice & Red Bowl)
      * National Aquatics Center "Water Cube" (`国家游泳中心“水立方”` Voronoi ETFE Blue Bubble Cube)
      * 246.8m Beijing Olympic Tower (`奥林匹克塔`)
      * Wangjing SOHO (`望京 SOHO` Zaha Hadid 3 Streamlined Pebble/Mountain Towers T1/T2/T3)
      * Zhongguancun Sci-Tech Core (`中关村e世界`, `中关村SOHO` & Golden DNA Double-Helix Sculpture)
  - 14 Ring-2 / Ring-3 / Ring-4 Elevated Flyover Bridges (`复兴门桥/西直门桥/东直门桥/三元桥/马甸桥/四通桥/航天桥/新兴桥/丽泽桥/四惠桥/望京桥/安慧桥/中关村一桥/五棵松桥`).
"""

from __future__ import annotations

import math
import random
from types import SimpleNamespace
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from shapely.geometry import Polygon, box

from bridges_and_streets import _extrude_viaduct_ribbon, _height_span_samples
from ir_model import DistrictIR, TransformScope
from siteplan_osm import GuomaoSitePlan


def _create_ring_palette(ir: DistrictIR, gfx: Dict[str, str]) -> SimpleNamespace:
    return SimpleNamespace(
        # Imperial Palace & Classical Beijing Architecture (`sv_25`, `sv_27`)
        palace_red=ir.mat("皇城·朱红宫墙", "#8e231f", kind="plaster", rough=0.64, tile_m=3.2),
        pillar_crimson=ir.mat("皇城·朱漆木柱梁枋", "#9c1e1a", kind="paint", rough=0.34, metal=0.06),
        arch_shadow=ir.mat("皇城·城门券洞深影", "#231212", kind="stone", rough=0.78),
        marble_white=ir.mat("皇城·汉白玉须弥座栏杆", "#ece8df", kind="granite_02", rough=0.44, tile_m=2.0),
        gold_imperial=ir.mat("皇城·鎏金宝顶与华灯金饰", "#dfb144", kind="metal", rough=0.22, metal=0.88),
        lantern_red=ir.mat("皇城·天安门红灯笼发光", "#ff2a1c", kind="lantern_glow", rough=0.22, emit=6.5),
        roof_yellow=ir.mat(
            "皇城·重檐黄琉璃筒瓦",
            "#ffffff",
            kind="authored_pbr",
            rough=0.20,
            metal=0.06,
            tile_m=1.8,
            authored_uv=True,
            world_uv_tile=True,
            bc_path=gfx["gfx_roof_imperial_yellow_bc"],
            nor_path=gfx["gfx_roof_imperial_yellow_n"],
            orm_path=gfx["gfx_roof_imperial_yellow_orm"],
        ),
        roof_blue=ir.mat(
            "天坛·祈年殿三重蓝琉璃瓦",
            "#ffffff",
            kind="authored_pbr",
            rough=0.20,
            metal=0.08,
            tile_m=1.8,
            authored_uv=True,
            world_uv_tile=True,
            bc_path=gfx["gfx_roof_imperial_blue_bc"],
            nor_path=gfx["gfx_roof_imperial_blue_n"],
            orm_path=gfx["gfx_roof_imperial_blue_orm"],
        ),
        roof_grey_tile=ir.mat(
            "古都·城楼青灰筒瓦",
            "#ffffff",
            kind="authored_pbr",
            rough=0.68,
            metal=0.04,
            tile_m=1.8,
            authored_uv=True,
            world_uv_tile=True,
            bc_path=gfx["gfx_roof_hutong_grey_bc"],
            nor_path=gfx["gfx_roof_hutong_grey_n"],
            orm_path=gfx["gfx_roof_hutong_grey_orm"],
        ),
        roof_green_trim=ir.mat("古都·正阳门绿琉璃剪边", "#1f6e43", kind="paint", rough=0.20, metal=0.10),
        fort_grey_brick=ir.mat("古都·正阳门城台青砖", "#5b5e62", kind="stone", rough=0.74, tile_m=2.4),
        stupa_white=ir.mat("北海·藏式白塔灰白抹灰", "#f2f0ea", kind="plaster", rough=0.52, tile_m=2.6),
        placard_L=ir.mat(
            "天安门·西侧横幅标语",
            "#ffffff",
            kind="authored_pbr",
            rough=0.38,
            metal=0.0,
            authored_uv=True,
            bc_path=gfx["gfx_tiananmen_placard_L"],
        ),
        placard_R=ir.mat(
            "天安门·东侧横幅标语",
            "#ffffff",
            kind="authored_pbr",
            rough=0.38,
            metal=0.0,
            authored_uv=True,
            bc_path=gfx["gfx_tiananmen_placard_R"],
        ),
        civic_stone=ir.mat("广场·大会堂暖米黄花岗岩", "#d5cab6", kind="granite_02", rough=0.50, tile_m=2.6),
        moat_emerald=ir.mat("皇城·筒子河翡翠水面", "#244744", kind="water", rough=0.035, metal=0.18),
        hill_grass=ir.mat("景山·松柏翠绿山体", "#3b5929", kind="grass", rough=0.84, tile_m=4.0),
        # NCPA Titanium Dome (`sv_26`)
        ncpa_titanium=ir.mat("大剧院·拉丝钛金属椭球壳", "#9da4ac", kind="metal", rough=0.27, metal=0.86),
        ncpa_seam=ir.mat("大剧院·钛板深灰横缝", "#4d535c", kind="metal", rough=0.38, metal=0.76),
        ncpa_glass=ir.mat("大剧院·中央双曲清玻幕墙", "#90b2c0", kind="storefront_glass", rough=0.03, metal=0.10),
        ncpa_crimson_drum=ir.mat("大剧院·内透歌剧院中国红壳体", "#a81f24", kind="crown_glow", rough=0.28, emit=1.9),
        ncpa_pool_coping=ir.mat("大剧院·浅灰花岗岩池岸压顶", "#bcb9b1", kind="granite_02", rough=0.52, tile_m=1.8),
        # Ring 3: CCTV Tower (`sv_28`), Leeza SOHO, Railway Stations
        tv_concrete=ir.mat("中央电视塔·浅灰双曲混凝土塔身", "#c9c7c0", kind="concrete", rough=0.62, tile_m=3.6),
        tv_pod_glass=ir.mat("中央电视塔·宫灯蓝银观景幕墙", "#355876", kind="curtain_glass", rough=0.07, metal=0.58),
        tv_mast_red=ir.mat("中央电视塔·发射桅杆航空红", "#c92525", kind="paint", rough=0.34),
        leeza_glass=ir.mat("丽泽SOHO·双螺旋流线蓝银幕墙", "#3a5c78", kind="curtain_glass", rough=0.06, metal=0.55),
        leeza_rib=ir.mat("丽泽SOHO·银白铝板流线肋", "#dfe3e6", kind="metal", rough=0.26, metal=0.74),
        station_silver=ir.mat("高铁站·银灰金属大跨度穹顶", "#bcc2c8", kind="metal", rough=0.30, metal=0.76),
        # Ring 4: Bird's Nest (`sv_29`), Water Cube, Olympic Tower, Wangjing SOHO (`sv_30`), Zhongguancun
        nest_steel=ir.mat("鸟巢·银灰编织箱型钢桁架", "#9ea3a8", kind="metal", rough=0.34, metal=0.78),
        nest_red_bowl=ir.mat("鸟巢·内透中国红看台碗", "#9e1c22", kind="crown_glow", rough=0.35, emit=1.45),
        nest_membrane=ir.mat("鸟巢·半透声学ETFE白膜", "#e6e9ec", kind="paint", rough=0.32, metal=0.10),
        water_cube_etfe=ir.mat(
            "水立方·蓝色Voronoi气泡ETFE膜",
            "#ffffff",
            kind="authored_emissive",
            rough=0.18,
            metal=0.05,
            emit=1.35,
            tile_m=24.0,
            authored_uv=True,
            world_uv_tile=True,
            bc_path=gfx["gfx_water_cube_etfe"],
        ),
        wj_white_band=ir.mat("望京SOHO·流线亮白铝板遮阳带", "#f2f2ee", kind="paint", rough=0.24, metal=0.22),
        wj_dark_glass=ir.mat("望京SOHO·深灰高反条形窗玻", "#232e38", kind="curtain_glass", rough=0.07, metal=0.50),
        zgc_sapphire=ir.mat("中关村·曲面科技蓝玻璃幕墙", "#2e5476", kind="curtain_glass", rough=0.07, metal=0.54),
        lamp_globe_glow=ir.mat("长安街·九球玉兰华灯乳白灯球", "#fff4da", kind="streetlamp", rough=0.18, emit=18.0),
    )


def _build_hip_gable_roof(
    scope: TransformScope,
    w: float,
    d: float,
    z_eave: float,
    roof_h: float,
    overhang: float,
    mat_tile: int,
    mat_ridge: int,
    trim_mat: Optional[int] = None,
) -> None:
    """Builds a curved Chinese hip-and-gable / hipped palace roof (`庑殿/歇山反宇曲线屋顶`) with ridge beams & eave trim."""
    W0, D0 = w * 0.5 + overhang, d * 0.5 + overhang
    # 3-tier concave Chinese curve (`举折`) from flared eave to main ridge
    ridge_half_x = max(1.2, W0 * 0.54)
    tiers = [
        (W0, D0, z_eave),
        (W0 * 0.80, D0 * 0.66, z_eave + roof_h * 0.34),
        (W0 * 0.64, D0 * 0.32, z_eave + roof_h * 0.70),
        (ridge_half_x, 0.25, z_eave + roof_h),
    ]
    for (wa, da, za), (wb, db, zb) in zip(tiers, tiers[1:]):
        ra = [(-wa, -da, za), (wa, -da, za), (wa, da, za), (-wa, da, za)]
        rb = [(-wb, -db, zb), (wb, -db, zb), (wb, db, zb), (-wb, db, zb)]
        verts = ra + rb
        faces = [(0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        scope.mesh(verts, faces, mat_tile, smooth=False)

    # Eave fascia / green glazed trim (`绿琉璃剪边`) + main horizontal ridge (`正脊`) & `鸱吻` finials
    eave_m = trim_mat if trim_mat is not None else mat_ridge
    scope.box((0.0, -D0, z_eave - 0.14), (W0 * 2.0, 0.34, 0.28), eave_m)
    scope.box((0.0, D0, z_eave - 0.14), (W0 * 2.0, 0.34, 0.28), eave_m)
    scope.box((-W0, 0.0, z_eave - 0.14), (0.34, D0 * 2.0, 0.28), eave_m)
    scope.box((W0, 0.0, z_eave - 0.14), (0.34, D0 * 2.0, 0.28), eave_m)
    scope.box((0.0, 0.0, z_eave + roof_h + 0.32), (ridge_half_x * 2.04, 0.65, 0.64), eave_m)
    for sx in (-1.0, 1.0):
        scope.box((sx * ridge_half_x, 0.0, z_eave + roof_h + 0.92), (0.75, 0.72, 0.95), eave_m)


def _build_conical_palace_roof(
    scope: TransformScope,
    r_eave: float,
    z_eave: float,
    roof_h: float,
    mat_tile: int,
    mat_finial: int,
    add_finial: bool = True,
    n_seg: int = 32,
) -> None:
    """Builds a concave conical glazed-tile roof (`祈年殿圆攒尖顶`) with upturned eaves."""
    angs = [2.0 * math.pi * k / n_seg for k in range(n_seg)]
    steps = [
        (r_eave, z_eave),
        (r_eave * 0.72, z_eave + roof_h * 0.28),
        (r_eave * 0.42, z_eave + roof_h * 0.62),
        (0.45, z_eave + roof_h),
    ]
    for (ra, za), (rb, zb) in zip(steps, steps[1:]):
        ring_a = [(math.cos(a) * ra, math.sin(a) * ra, za) for a in angs]
        ring_b = [(math.cos(a) * rb, math.sin(a) * rb, zb) for a in angs]
        f_quads = [(k, n_seg + k, n_seg + (k + 1) % n_seg, (k + 1) % n_seg) for k in range(n_seg)]
        scope.mesh(ring_a + ring_b, f_quads, mat_tile, smooth=True)
    if add_finial:
        scope.cylinder((0, 0, z_eave + roof_h - 0.2), (0, 0, z_eave + roof_h + 2.6), 0.78, mat_finial, segments=16, r2=0.18)


def _build_battered_rampart(
    scope: TransformScope,
    w_bot: float,
    d_bot: float,
    w_top: float,
    d_top: float,
    z0: float,
    z1: float,
    mat_wall: int,
    mat_top: int,
) -> None:
    hb0, hd0 = w_bot * 0.5, d_bot * 0.5
    hb1, hd1 = w_top * 0.5, d_top * 0.5
    v = [
        (-hb0, -hd0, z0), (hb0, -hd0, z0), (hb0, hd0, z0), (-hb0, hd0, z0),
        (-hb1, -hd1, z1), (hb1, -hd1, z1), (hb1, hd1, z1), (-hb1, hd1, z1),
    ]
    scope.mesh(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat_wall)
    scope.mesh(v[4:], [(0, 1, 2, 3)], mat_top)


def _build_zaha_pebble_mountain(
    scope: TransformScope,
    cx: float,
    cy: float,
    rx0: float,
    ry0: float,
    h_total: float,
    yaw: float,
    drift_x: float,
    drift_y: float,
    mat_band: int,
    mat_glass: int,
    floor_h: float = 4.1,
    n_seg: int = 32,
) -> None:
    """Sculpts Wangjing SOHO's asymmetric leaning curved pebble-mountain towers (`sv_30` 1:1!)."""
    tw = scope.child((cx, cy, 0.0), yaw)
    n_fl = max(3, int(round(h_total / floor_h)))
    actual_fh = h_total / n_fl
    angs = [2.0 * math.pi * k / n_seg for k in range(n_seg)]

    def _ring_at(z_val: float, inset: float = 0.0) -> List[Tuple[float, float, float]]:
        u = min(1.0, max(0.0, z_val / h_total))
        s = (1.0 - 0.70 * (u ** 1.48)) * (1.0 + 0.12 * math.sin(math.pi * u))
        ox = drift_x * (u ** 1.35)
        oy = drift_y * (u ** 1.35)
        out = []
        for a in angs:
            asym = 1.0 + 0.14 * math.cos(a) - 0.07 * math.sin(2.0 * a)
            rx = max(2.2, rx0 * s * asym - inset)
            ry = max(2.0, ry0 * s * (1.0 + 0.08 * math.sin(a)) - inset)
            out.append((ox + math.cos(a) * rx, oy + math.sin(a) * ry, z_val))
        return out

    f_quads = [(k, (k + 1) % n_seg, n_seg + (k + 1) % n_seg, n_seg + k) for k in range(n_seg)]
    for fi in range(n_fl):
        z0 = fi * actual_fh
        z1 = z0 + actual_fh * 0.44
        z2 = (fi + 1) * actual_fh
        tw.mesh(_ring_at(z0, 0.0) + _ring_at(z1, 0.0), f_quads, mat_band, smooth=True)
        tw.mesh(_ring_at(z1, 0.24) + _ring_at(z2, 0.24), f_quads, mat_glass, smooth=True)

    top_r = [(p[0], p[1]) for p in _ring_at(h_total, 0.0)]
    tw.prism(top_r, h_total - 0.4, h_total + 0.8, mat_band)


def build_beijing_ring_landmarks(ir_hd: DistrictIR, gfx: Dict[str, str]) -> None:
    """Stage 1A: Registers OSM exclusions and builds iconic landmarks across Beijing's 2nd, 3rd & 4th Ring Roads."""
    ir_hd.category = "00_HD_Landmarks"
    m = _create_ring_palette(ir_hd, gfx)

    # =========================================================================
    # 1. RING 2 IMPERIAL CENTRAL AXIS: 天安门 · 故宫紫禁城 · 筒子河角楼 · 景山万春亭 (`sv_25`)
    # =========================================================================
    for wid in (
        638156366, 638449347, 638473398, 638741722, 26390235, 685673149,
        4974233, 25109960, 439956436, 43921139, 43921121, 561193504,
        267371087, 425993664, 1571880510,
    ):
        ir_hd.skip_osm_way(wid)

    # Exclude generic OSM blocks inside Tiananmen + Forbidden City + Jingshan + Tiananmen Square + NCPA + Zhengyangmen + Temple of Heaven Altar
    ir_hd.exclude_footprint([(-6085, 110), (-5135, 110), (-5135, 1265), (-6085, 1265)], pad_m=2.0)   # Forbidden City & Moat
    ir_hd.exclude_footprint([(-5845, -448), (-5305, -448), (-5305, 115), (-5845, 115)], pad_m=2.0)    # Tiananmen & Duanmen Courtyard
    ir_hd.exclude_footprint([(-5880, 1300), (-5390, 1300), (-5390, 1585), (-5880, 1585)], pad_m=2.0)  # Jingshan Hill & 5 Pavilions
    ir_hd.exclude_footprint([(-6030, -1120), (-5095, -1120), (-5095, -560), (-6030, -560)], pad_m=2.0) # Tiananmen Square, Great Hall & Nat Museum
    ir_hd.exclude_footprint([(-6425, -955), (-6035, -955), (-6035, -605), (-6425, -605)], pad_m=2.0)  # NCPA Dome & Extended North Pool
    ir_hd.exclude_footprint([(-5640, -1450), (-5355, -1450), (-5355, -1210), (-5640, -1210)], pad_m=2.0) # Qianmen Zhengyangmen & East Intersection
    ir_hd.exclude_footprint([(-4385, -3775), (-4135, -3775), (-4135, -3015), (-4385, -3015)], pad_m=2.0) # Temple of Heaven Qiniandian & Danbi Axis

    imp = ir_hd.batch("二环地标_天安门与故宫紫禁城景山中轴线_ImperialAxis")

    # 1A. Tiananmen Rostrum (`天安门城楼`, `(-5570.2, -351.0)`, `sv_25` 1:1!)
    tam = imp.child((-5570.2, -351.0, 0.0), 0.0)
    # Flanking crimson palace walls along Chang'an Ave (`红墙` in `sv_25`!)
    for sx_w in (-1.0, 1.0):
        tam.box((sx_w * 165.0, -12.0, 3.6), (195.0, 6.5, 7.2), m.palace_red)
        _build_hip_gable_roof(tam.child((sx_w * 165.0, -12.0, 0.0), 0.0), 196.0, 7.2, 7.2, 2.2, 0.8, m.roof_yellow, m.gold_imperial)
    # Battered vermilion castle terrace (`城台`, 136m x 38m x 13.2m) + 5 arched portals (`五座门洞`)
    _build_battered_rampart(tam, 138.0, 39.0, 128.0, 33.0, 0.0, 13.2, m.palace_red, m.marble_white)
    for ax_x, aw, ah in ((-32.0, 7.2, 7.4), (-16.0, 7.8, 7.8), (0.0, 9.2, 8.8), (16.0, 7.8, 7.8), (32.0, 7.2, 7.4)):
        tam.box((ax_x, -18.2, ah * 0.5), (aw, 3.6, ah), m.arch_shadow)
    # White marble balustrade atop rampart + two famous red-and-white placards (`sv_25`!)
    tam.box((0.0, -16.6, 13.85), (128.4, 0.55, 1.3), m.marble_white)
    tam.poster_quad((-31.0, -18.3, 9.8), 34.0, 4.2, m.placard_L)
    tam.poster_quad((31.0, -18.3, 9.8), 34.0, 4.2, m.placard_R)
    tam.cylinder((0.0, -18.3, 11.4), (0.0, -18.6, 11.4), 2.4, m.gold_imperial, segments=20)
    # Upper 9-bay crimson colonnade hall + 8 glowing red palace lanterns + double-eave yellow glazed roof (`34.7m`)
    tam.box((0.0, 0.0, 18.2), (62.0, 21.0, 9.8), m.palace_red)
    for cx_col in np.linspace(-32.0, 32.0, 10):
        tam.cylinder((float(cx_col), -11.4, 13.2), (float(cx_col), -11.4, 22.8), 0.62, m.pillar_crimson, segments=12)
    for lx_l in (-28.0, -20.0, -12.0, -4.0, 4.0, 12.0, 20.0, 28.0):
        tam.cylinder((lx_l, -11.8, 20.4), (lx_l, -11.8, 21.9), 0.85, m.lantern_red, segments=12)
    _build_hip_gable_roof(tam, 70.0, 26.0, 21.2, 4.2, 3.6, m.roof_yellow, m.gold_imperial)
    tam.box((0.0, 0.0, 26.0), (56.0, 17.5, 4.2), m.pillar_crimson)
    _build_hip_gable_roof(tam, 60.0, 20.0, 27.6, 6.8, 3.2, m.roof_yellow, m.gold_imperial)
    # Outer Jinshui River (`外金水河`), 5 carved white marble Jinshui Bridges & 2 Huabiao Cloud Pillars (`华表`)
    tam.box((0.0, -34.0, -0.35), (260.0, 12.5, 0.8), m.moat_emerald)
    for bx_j in (-32.0, -16.0, 0.0, 16.0, 32.0):
        bw_j = 8.8 if abs(bx_j) < 1.0 else 6.2
        tam.box((bx_j, -34.0, 0.45), (bw_j, 15.6, 0.9), m.marble_white)
        for s_rail in (-1.0, 1.0):
            tam.box((bx_j + s_rail * (bw_j * 0.5 - 0.3), -34.0, 1.35), (0.55, 15.6, 1.05), m.marble_white)
    for hx_hb in (-24.0, 24.0):
        tam.cylinder((hx_hb, -46.5, 0.0), (hx_hb, -46.5, 9.6), 0.68, m.marble_white, segments=14)
        tam.box((hx_hb, -46.5, 8.6), (2.8, 0.55, 0.65), m.marble_white)
    # Duanmen Gate (`端门`, `Y = -125m` along Central Axis between Tiananmen & Meridian Gate)
    duan = imp.child((-5582.0, -120.0, 0.0), 0.0)
    _build_battered_rampart(duan, 118.0, 34.0, 108.0, 28.0, 0.0, 12.0, m.palace_red, m.marble_white)
    duan.box((0.0, 0.0, 16.8), (56.0, 19.0, 9.2), m.pillar_crimson)
    _build_hip_gable_roof(duan, 62.0, 23.0, 19.8, 3.8, 3.0, m.roof_yellow, m.gold_imperial)
    _build_hip_gable_roof(duan, 52.0, 17.0, 25.0, 6.2, 2.8, m.roof_yellow, m.gold_imperial)

    # 1B. Forbidden City (`故宫紫禁城`: 52m Moat `筒子河`, Palace Walls, 4 Corner Towers, Meridian Gate, Three Great Halls & Six Palaces!)
    # Surveyed Palace Wall Outer Box: `X = [-5992, -5228]` (764m wide), `Y = [+175, +1155]` (980m long); 52m Moat around it!
    moat_out = box(-6046.0, 122.0, -5174.0, 1208.0)
    moat_in = box(-5994.0, 174.0, -5226.0, 1156.0)
    moat_ring = moat_out.difference(moat_in).difference(box(-5645.0, 118.0, -5540.0, 180.0)).difference(box(-5675.0, 1152.0, -5580.0, 1212.0))
    imp.paint_shapely(moat_ring, -0.55, m.moat_emerald, skirt_z=-1.20, skirt_mat=m.fort_grey_brick)
    imp.extrude_shapely(moat_out.buffer(2.2).difference(moat_out), -0.60, 0.45, wall_mat=m.marble_white, top_mat=m.marble_white)

    # 10.2m Battered Vermilion Palace Fortress Wall + Paved Imperial Courtyard Datum
    wall_ring = box(-5992.0, 175.0, -5228.0, 1155.0).difference(box(-5980.0, 187.0, -5240.0, 1143.0))
    imp.extrude_shapely(wall_ring, -0.50, 10.2, wall_mat=m.palace_red, top_mat=m.fort_grey_brick)
    imp.paint_shapely(box(-5980.0, 187.0, -5240.0, 1143.0), 0.18, m.ncpa_pool_coping)

    # 4 Ornate Multi-Gabled Yellow-Glazed Corner Towers (`故宫四座角楼`)
    for cx_ct, cy_ct in ((-5986.0, 181.0), (-5234.0, 181.0), (-5986.0, 1149.0), (-5234.0, 1149.0)):
        ct = imp.child((cx_ct, cy_ct, 10.2), 0.0)
        ct.box((0, 0, 3.2), (17.0, 9.0, 6.4), m.pillar_crimson)
        ct.box((0, 0, 3.2), (9.0, 17.0, 6.4), m.pillar_crimson)
        _build_hip_gable_roof(ct, 18.5, 10.0, 5.4, 3.2, 1.8, m.roof_yellow, m.gold_imperial)
        _build_hip_gable_roof(ct.child((0, 0, 0), math.pi * 0.5), 18.5, 10.0, 5.4, 3.2, 1.8, m.roof_yellow, m.gold_imperial)
        ct.box((0, 0, 9.4), (10.5, 10.5, 4.2), m.pillar_crimson)
        _build_hip_gable_roof(ct, 11.5, 11.5, 11.2, 4.8, 1.8, m.roof_yellow, m.gold_imperial)

    # Meridian Gate (`午门` U-shaped Five-Phoenix Fortress Gate, `(-5598.0, 198.3)`)
    wumen = imp.child((-5598.0, 198.3, 0.18), 0.0)
    _build_battered_rampart(wumen, 132.0, 34.0, 126.0, 30.0, 0.0, 12.2, m.palace_red, m.marble_white)
    for sx_wing in (-1.0, 1.0):
        wumen.box((sx_wing * 52.0, -34.0, 6.1), (22.0, 44.0, 12.2), m.palace_red)
        _build_hip_gable_roof(wumen.child((sx_wing * 52.0, -42.0, 12.2), math.pi * 0.5), 26.0, 13.0, 5.4, 4.8, 2.0, m.roof_yellow, m.gold_imperial)
        wumen.box((sx_wing * 52.0, -42.0, 15.0), (13.0, 26.0, 5.6), m.pillar_crimson)
    wumen.box((0.0, 0.0, 17.5), (60.0, 20.0, 10.5), m.pillar_crimson)
    _build_hip_gable_roof(wumen, 66.0, 24.0, 20.5, 4.2, 3.2, m.roof_yellow, m.gold_imperial)
    _build_hip_gable_roof(wumen, 56.0, 18.0, 26.2, 7.2, 2.8, m.roof_yellow, m.gold_imperial)

    # Three Great Halls (`太和殿` / `中和殿` / `保和殿`) on Triple-Tiered White Marble Sumeru Terrace (`三台汉白玉须弥座`)
    for z_t0, z_t1, tw_m, td_m in ((0.18, 3.1, 178.0, 228.0), (3.1, 5.7, 156.0, 206.0), (5.7, 8.2, 134.0, 184.0)):
        imp.child((-5611.3, 654.0, 0.0), 0.0).box((0, 0, 0.5 * (z_t0 + z_t1)), (tw_m, td_m, z_t1 - z_t0), m.marble_white)
    # Hall of Supreme Harmony (`太和殿`, `(-5611.3, 590.8)`, `Z_top = 35.2m`)
    taihe = imp.child((-5611.3, 590.8, 8.2), 0.0)
    taihe.box((0, 0, 6.2), (64.0, 37.0, 12.4), m.pillar_crimson)
    _build_hip_gable_roof(taihe, 70.0, 41.0, 10.4, 4.8, 3.8, m.roof_yellow, m.gold_imperial)
    taihe.box((0, 0, 16.5), (54.0, 29.0, 5.6), m.pillar_crimson)
    _build_hip_gable_roof(taihe, 58.0, 32.0, 18.8, 8.4, 3.4, m.roof_yellow, m.gold_imperial)
    # Hall of Central Harmony (`中和殿`, `(-5611.0, 663.5)`)
    zhonghe = imp.child((-5611.0, 663.5, 8.2), 0.0)
    zhonghe.box((0, 0, 4.6), (24.0, 24.0, 9.2), m.pillar_crimson)
    _build_conical_palace_roof(zhonghe, 16.5, 9.0, 9.5, m.roof_yellow, m.gold_imperial, n_seg=4)
    # Hall of Preserving Harmony (`保和殿`, `(-5615.0, 722.8)`)
    baohe = imp.child((-5615.0, 722.8, 8.2), 0.0)
    baohe.box((0, 0, 5.5), (54.0, 31.0, 11.0), m.pillar_crimson)
    _build_hip_gable_roof(baohe, 59.0, 35.0, 9.5, 4.2, 3.2, m.roof_yellow, m.gold_imperial)
    _build_hip_gable_roof(baohe, 49.0, 27.0, 15.6, 7.2, 2.8, m.roof_yellow, m.gold_imperial)

    # Inner Court Central Palaces (`乾清宫` / `交泰殿` / `坤宁宫`) & Gate of Divine Might (`神武门`)
    for py_ic, pw_ic, pd_ic, ph_ic in ((875.0, 52.0, 28.0, 10.5), (935.0, 22.0, 22.0, 8.2), (992.0, 48.0, 26.0, 9.8)):
        ic = imp.child((-5618.0, py_ic, 1.8), 0.0)
        ic.box((0, 0, -0.8), (pw_ic + 14.0, pd_ic + 12.0, 1.6), m.marble_white)
        ic.box((0, 0, ph_ic * 0.5), (pw_ic, pd_ic, ph_ic), m.pillar_crimson)
        _build_hip_gable_roof(ic, pw_ic + 4.0, pd_ic + 4.0, ph_ic, 6.8, 2.8, m.roof_yellow, m.gold_imperial)

    # Symmetric East & West Six Palaces Golden-Roofed Courtyard Matrix (`东西六宫与外朝庑房`, unmistakable aerial golden sea!)
    for side_x in (-1.0, 1.0):
        for col_dx in (145.0, 235.0, 315.0):
            for row_y in (320.0, 445.0, 585.0, 715.0, 845.0, 975.0, 1075.0):
                px_c = -5612.0 + side_x * col_dx
                cy_hall = imp.child((px_c, row_y, 0.18), 0.0)
                # Red courtyard compound perimeter wall + main golden-roofed hall + two side wing halls
                cy_hall.box((0, 22.0, 2.4), (66.0, 1.4, 4.8), m.palace_red)
                cy_hall.box((0, -22.0, 2.4), (66.0, 1.4, 4.8), m.palace_red)
                cy_hall.box((-32.5, 0, 2.4), (1.4, 44.0, 4.8), m.palace_red)
                cy_hall.box((32.5, 0, 2.4), (1.4, 44.0, 4.8), m.palace_red)
                cy_hall.box((0, 6.0, 3.6), (34.0, 15.0, 7.2), m.pillar_crimson)
                _build_hip_gable_roof(cy_hall.child((0, 6.0, 0), 0.0), 36.0, 16.5, 7.0, 4.6, 1.8, m.roof_yellow, m.gold_imperial)
                for sw_s in (-1.0, 1.0):
                    wh = cy_hall.child((sw_s * 22.5, -4.0, 0.0), math.pi * 0.5)
                    wh.box((0, 0, 2.9), (22.0, 10.5, 5.8), m.pillar_crimson)
                    _build_hip_gable_roof(wh, 23.0, 11.5, 5.6, 3.4, 1.3, m.roof_yellow, m.gold_imperial)

    # Gate of Divine Might (`神武门`, `(-5629.2, 1157.1)`)
    shenwu = imp.child((-5629.2, 1152.0, 0.18), 0.0)
    _build_battered_rampart(shenwu, 96.0, 28.0, 88.0, 24.0, 0.0, 11.0, m.palace_red, m.marble_white)
    shenwu.box((0, 0, 15.5), (46.0, 17.0, 9.0), m.pillar_crimson)
    _build_hip_gable_roof(shenwu, 50.0, 20.0, 18.8, 6.5, 2.6, m.roof_yellow, m.gold_imperial)

    # 1C. Jingshan Hill & Wanchunting Pavilion (`景山公园万春亭`, `(-5635.0, 1444.7)`, `Z_hill = 43.5m`!)
    js = imp.child((-5635.0, 1444.7, 0.0), 0.0)
    n_js = 36
    js_angs = [2.0 * math.pi * k / n_js for k in range(n_js)]
    hill_levels = [(235.0, 128.0, 0.0), (185.0, 98.0, 14.0), (135.0, 68.0, 28.0), (88.0, 38.0, 42.5)]
    f_js = [(k, (k + 1) % n_js, n_js + (k + 1) % n_js, n_js + k) for k in range(n_js)]
    for (rx_a, ry_a, za), (rx_b, ry_b, zb) in zip(hill_levels, hill_levels[1:]):
        ra = [(math.cos(a) * rx_a, math.sin(a) * ry_a, za) for a in js_angs]
        rb = [(math.cos(a) * rx_b, math.sin(a) * ry_b, zb) for a in js_angs]
        js.mesh(ra + rb, f_js, m.hill_grass, smooth=True)
    # Summit white-marble viewing terrace (`Y_local = -24..+18, Z = 43.6m`, low 0.78m balustrade keeps CAM_R02 south vista open!)
    js.box((0.0, -3.0, 42.6), (56.0, 42.0, 2.0), m.marble_white)
    js.box((0.0, -23.6, 43.96), (56.0, 0.50, 0.72), m.marble_white)
    for px_bal in np.linspace(-27.5, 27.5, 23):
        js.box((float(px_bal), -23.6, 44.10), (0.30, 0.62, 1.02), m.marble_white)
    # Triple-eave yellow-glazed Open Columned Wanchunting (`万春亭`, `Z = 43.6..61.8m`, open perimeter crimson pillars + lattice core!)
    js.box((0.0, 4.0, 44.05), (18.6, 18.6, 0.90), m.marble_white)
    js.box((0.0, 4.0, 48.0), (11.8, 11.8, 7.2), m.arch_shadow)
    for cx_wc in (-7.6, -2.6, 2.6, 7.6):
        for cy_wc in (-3.6, 1.4, 6.4, 11.4):
            if abs(cx_wc) > 7.0 or abs(cy_wc - 4.0) > 7.0:
                js.cylinder((cx_wc, cy_wc, 44.5), (cx_wc, cy_wc, 51.2), 0.44, m.pillar_crimson, segments=12)
    js.box((0.0, 4.0, 50.6), (15.8, 15.8, 0.95), m.roof_green_trim)
    _build_hip_gable_roof(js.child((0.0, 4.0, 0.0), 0.0), 18.5, 18.5, 51.0, 2.8, 2.2, m.roof_yellow, m.gold_imperial)
    js.box((0.0, 4.0, 54.6), (12.2, 12.2, 3.2), m.pillar_crimson)
    _build_conical_palace_roof(js.child((0.0, 4.0, 0.0), 0.0), 9.6, 56.0, 6.2, m.roof_yellow, m.gold_imperial, n_seg=4)
    # 4 Flanking Jingshan Ridge Pavilions (`观妙亭/周赏亭/辑芳亭/富览亭`)
    for px_p, pz_p in ((-78.0, 32.0), (-148.0, 22.0), (78.0, 32.0), (148.0, 22.0)):
        pv = js.child((px_p, 0.0, pz_p), 0.0)
        pv.cylinder((0, 0, 0), (0, 0, 5.2), 4.8, m.pillar_crimson, segments=8)
        _build_conical_palace_roof(pv, 6.8, 5.2, 4.6, m.roof_yellow, m.gold_imperial, n_seg=8)

    # 1D. Beihai White Dagoba (`北海白塔`, `(-6275.8, 1545.7)`), Drum & Bell Towers (`钟鼓楼`) & Deshengmen (`德胜门箭楼`)
    bh = imp.child((-6275.8, 1545.7, 0.0), 0.0)
    for (ra, za), (rb, zb) in (((95.0, 0.0), (62.0, 14.0)), ((62.0, 14.0), (26.0, 28.0))):
        bh.cylinder((0, 0, za), (0, 0, zb), ra, m.hill_grass, segments=24, r2=rb)
    bh.box((0, 0, 31.5), (22.0, 22.0, 7.0), m.stupa_white)
    bh.cylinder((0, 0, 35.0), (0, 0, 48.0), 9.5, m.stupa_white, segments=24, r2=6.5)
    bh.cylinder((0, 0, 48.0), (0, 0, 58.0), 4.2, m.stupa_white, segments=20, r2=1.8)
    bh.cylinder((0, 0, 58.0), (0, 0, 64.5), 3.2, m.gold_imperial, segments=16, r2=0.4)

    # Drum Tower (`北京鼓楼`, `(-5702.9, 3199.8)`) & Bell Tower (`北京钟楼`, `(-5710.8, 3392.2)`)
    gulou = imp.child((-5702.9, 3199.8, 0.0), 0.0)
    _build_battered_rampart(gulou, 56.0, 34.0, 50.0, 29.0, 0.0, 13.0, m.palace_red, m.fort_grey_brick)
    gulou.box((0, 0, 18.5), (42.0, 22.0, 11.0), m.pillar_crimson)
    _build_hip_gable_roof(gulou, 46.0, 25.0, 22.5, 4.2, 2.8, m.roof_grey_tile, m.roof_green_trim, trim_mat=m.roof_green_trim)
    _build_hip_gable_roof(gulou, 38.0, 19.0, 28.5, 7.5, 2.4, m.roof_grey_tile, m.roof_green_trim, trim_mat=m.roof_green_trim)

    zhonglou = imp.child((-5710.8, 3392.2, 0.0), 0.0)
    _build_battered_rampart(zhonglou, 34.0, 34.0, 28.0, 28.0, 0.0, 15.0, m.fort_grey_brick, m.marble_white)
    zhonglou.box((0, 0, 22.5), (22.0, 22.0, 15.0), m.fort_grey_brick)
    _build_hip_gable_roof(zhonglou, 25.0, 25.0, 29.5, 8.8, 2.4, m.roof_grey_tile, m.roof_green_trim, trim_mat=m.roof_green_trim)

    desheng = imp.child((-7105.5, 4222.0, 0.0), 0.0)
    _build_battered_rampart(desheng, 44.0, 28.0, 38.0, 23.0, 0.0, 12.5, m.fort_grey_brick, m.fort_grey_brick)
    desheng.box((0, 0, 18.5), (34.0, 19.0, 12.0), m.pillar_crimson)
    _build_hip_gable_roof(desheng, 37.0, 21.0, 23.5, 8.2, 2.4, m.roof_grey_tile, m.roof_green_trim, trim_mat=m.roof_green_trim)

    # =========================================================================
    # 2. TIANANMEN SQUARE, NCPA TITANIUM DOME (`sv_26`), ZHENGYANGMEN (`sv_27`) & TEMPLE OF HEAVEN
    # =========================================================================
    sq = ir_hd.batch("二环地标_天安门广场与国家大剧院前门天坛_CentralSouth")

    # 2A. Tiananmen Square Granite Esplanade + Architectural Stone Grid Bands + Monument + Memorial Hall + Great Hall + National Museum
    sq.paint_shapely(box(-5785.0, -1165.0, -5325.0, -525.0), 0.16, m.ncpa_pool_coping, skirt_z=-0.03, skirt_mat=m.marble_white)
    for gx_sq in np.arange(-5760.0, -5335.0, 18.0):
        sq.box((float(gx_sq), -845.0, 0.164), (0.28, 636.0, 0.008), m.fort_grey_brick)
    for gy_sq in np.arange(-1150.0, -530.0, 18.0):
        sq.box((-5555.0, float(gy_sq), 0.164), (456.0, 0.28, 0.008), m.fort_grey_brick)
    # Monument to the People's Heroes (`人民英雄纪念碑`, `(-5556.6, -810.9)`, `37.94m`)
    mon = sq.child((-5556.6, -810.9, 0.16), 0.0)
    mon.box((0, 0, 1.8), (48.0, 60.0, 3.6), m.marble_white)
    mon.box((0, 0, 5.2), (28.0, 36.0, 3.2), m.marble_white)
    mon.box((0, 0, 21.5), (5.4, 7.2, 29.5), m.civic_stone)
    _build_hip_gable_roof(mon, 6.0, 7.8, 35.8, 2.2, 0.4, m.civic_stone, m.gold_imperial)

    # Chairman Mao Memorial Hall (`毛主席纪念堂`, `(-5546.4, -1042.2)`)
    mem = sq.child((-5546.4, -1042.2, 0.16), 0.0)
    mem.box((0, 0, 2.0), (112.0, 124.0, 4.0), m.marble_white)
    mem.box((0, 0, 15.5), (92.0, 102.0, 23.0), m.civic_stone)
    for cx_m in np.linspace(-44.0, 44.0, 12):
        for sy_m in (-52.5, 52.5):
            mem.cylinder((float(cx_m), sy_m, 4.0), (float(cx_m), sy_m, 25.5), 0.85, m.civic_stone, segments=12)
    mem.box((0, 0, 28.2), (98.0, 108.0, 2.6), m.roof_yellow)
    mem.box((0, 0, 31.4), (78.0, 88.0, 3.4), m.roof_yellow)

    # Great Hall of the People (`人民大会堂`, `(-5908.4, -781.6)`) & National Museum (`中国国家博物馆`, `(-5213.4, -753.8)`)
    for cx_civ, dir_sgn in ((-5908.4, 1.0), (-5213.4, -1.0)):
        civ = sq.child((cx_civ, -768.0, 0.16), 0.0)
        civ.box((0, 0, 18.5), (206.0, 332.0, 37.0), m.civic_stone)
        civ.box((dir_sgn * 98.0, 0, 19.5), (24.0, 176.0, 39.0), m.civic_stone)
        for cy_col in np.linspace(-82.0, 82.0, 14):
            civ.cylinder((dir_sgn * 111.5, float(cy_col), 2.5), (dir_sgn * 111.5, float(cy_col), 34.5), 1.05, m.civic_stone, segments=14)
        civ.box((0, 0, 38.2), (210.0, 336.0, 2.4), m.roof_yellow)

    # 2B. National Centre for the Performing Arts (`国家大剧院` "水上明珠", `(-6227.5, -796.2)`, `sv_26` 1:1!)
    ncpa = sq.child((-6227.5, -796.2, 0.0), 0.0)
    pool_out = box(-186.0, -148.0, 186.0, 178.0)
    pool_in = box(-172.0, -134.0, 172.0, 162.0)
    # Granite pool coping promenade (`Z = 0.32m`, foreground of `sv_26`!) + mirror water (`Z = 0.18m`) + underwater dark grid
    ncpa.extrude_shapely(pool_out.difference(pool_in), -0.05, 0.32, wall_mat=m.ncpa_pool_coping, top_mat=m.ncpa_pool_coping)
    ncpa.paint_shapely(pool_in, 0.04, m.fort_grey_brick)
    for gx_uw in np.arange(-164.0, 168.0, 5.5):
        ncpa.box((float(gx_uw), 14.0, 0.055), (0.30, 294.0, 0.02), m.ncpa_pool_coping)
    ncpa.paint_shapely(pool_in, 0.18, m.moat_emerald)
    # Glowing crimson-red interior Opera House drum (`内透红色歌剧院壳体` visible through central glass curtain in `sv_26`!)
    ncpa.cylinder((0, 0, 0.2), (0, 0, 34.5), 42.0, m.ncpa_crimson_drum, segments=32, r2=36.0)
    # Semi-ellipsoid Titanium & Hyperbolic Glass Curtain Shell (`212m x 144m x 46.3m`, 24 rings x 64 radial segments + horizontal seam ribs & glass mullions!)
    rx_n, ry_n, rz_n = 106.0, 72.0, 46.3
    n_u, n_v = 64, 24
    shell_verts: List[Tuple[float, float, float]] = []
    for iv in range(n_v + 1):
        phi = (0.5 * math.pi) * (iv / n_v)
        cp, sp_v = math.cos(phi), math.sin(phi)
        z_pt = 0.18 + rz_n * sp_v
        for iu in range(n_u):
            th = 2.0 * math.pi * iu / n_u
            shell_verts.append((rx_n * cp * math.cos(th), ry_n * cp * math.sin(th), z_pt))
    shell_faces = []
    shell_mats = []
    for iv in range(n_v):
        phi_mid = (0.5 * math.pi) * ((iv + 0.5) / n_v)
        glass_half_x = 46.0 * (1.0 - 0.78 * math.sin(phi_mid))
        for iu in range(n_u):
            iun = (iu + 1) % n_u
            a0 = iv * n_u + iu
            a1 = iv * n_u + iun
            b1 = (iv + 1) * n_u + iun
            b0 = (iv + 1) * n_u + iu
            xm_f = 0.25 * (shell_verts[a0][0] + shell_verts[a1][0] + shell_verts[b1][0] + shell_verts[b0][0])
            is_glass = abs(xm_f) < glass_half_x
            shell_faces.append((a0, a1, b1, b0))
            shell_mats.append(m.ncpa_glass if is_glass else m.ncpa_titanium)
    ncpa.mesh(shell_verts, shell_faces, shell_mats, smooth=True)
    # 3D Horizontal Titanium Seam Rings & Dark Curtain-Wall Mullion Grid (`sv_26` micro-detail!)
    for iv in range(1, n_v):
        for iu in range(n_u):
            p_a = shell_verts[iv * n_u + iu]
            p_b = shell_verts[iv * n_u + (iu + 1) % n_u]
            ncpa.beam(p_a, p_b, 0.18, 0.16, m.ncpa_seam)
    for iu in range(n_u):
        for iv in range(n_v):
            p_a = shell_verts[iv * n_u + iu]
            p_b = shell_verts[(iv + 1) * n_u + iu]
            phi_m = (0.5 * math.pi) * ((iv + 0.5) / n_v)
            if abs(0.5 * (p_a[0] + p_b[0])) < 47.0 * (1.0 - 0.76 * math.sin(phi_m)):
                ncpa.beam(p_a, p_b, 0.18, 0.18, m.ncpa_seam)

    # 2C. Qianmen Zhengyangmen Gate Tower (`正阳门城楼`, `(-5547.9, -1256.4)`) & Arrow Tower (`正阳门箭楼`, `(-5538.4, -1391.7)`, `sv_27` 1:1!)
    zy_gate = sq.child((-5547.9, -1256.4, 0.0), 0.0)
    _build_battered_rampart(zy_gate, 94.0, 34.0, 84.0, 27.0, 0.0, 14.5, m.fort_grey_brick, m.marble_white)
    zy_gate.box((0, 0, 4.4), (7.5, 35.0, 8.8), m.arch_shadow)
    zy_gate.box((0, 0, 20.5), (50.0, 20.0, 12.0), m.pillar_crimson)
    _build_hip_gable_roof(zy_gate, 55.0, 24.0, 24.5, 4.8, 3.0, m.roof_grey_tile, m.roof_green_trim, trim_mat=m.roof_green_trim)
    zy_gate.box((0, 0, 31.2), (42.0, 15.0, 5.2), m.pillar_crimson)
    _build_hip_gable_roof(zy_gate, 46.0, 18.0, 33.4, 8.6, 2.8, m.roof_grey_tile, m.roof_green_trim, trim_mat=m.roof_green_trim)

    zy_arr = sq.child((-5538.4, -1391.7, 0.0), 0.0)
    _build_battered_rampart(zy_arr, 66.0, 32.0, 58.0, 26.0, 0.0, 13.5, m.fort_grey_brick, m.fort_grey_brick)
    zy_arr.box((0, 0, 19.8), (52.0, 20.0, 12.6), m.fort_grey_brick)
    # 4 rows of white-framed archery embrasure windows (`四层箭窗` visible in `sv_27`!)
    for rz_w in (15.4, 18.0, 20.6, 23.2):
        for cx_w in np.linspace(-21.0, 21.0, 13):
            for sy_w in (-10.15, 10.15):
                zy_arr.box((float(cx_w), sy_w, rz_w), (1.35, 0.25, 1.55), m.marble_white)
                zy_arr.box((float(cx_w), sy_w * 1.01, rz_w), (0.85, 0.26, 1.05), m.arch_shadow)
    _build_hip_gable_roof(zy_arr, 56.0, 23.0, 25.4, 4.4, 2.8, m.roof_grey_tile, m.roof_green_trim, trim_mat=m.roof_green_trim)
    _build_hip_gable_roof(zy_arr, 46.0, 17.5, 30.8, 7.6, 2.5, m.roof_grey_tile, m.roof_green_trim, trim_mat=m.roof_green_trim)

    # 2D. Temple of Heaven (`天坛祈年殿` `(-4258.8, -3136.3)` & `皇穹宇` `(-4233.7, -3703.2)`)
    tt = sq.child((-4258.8, -3136.3, 0.0), 0.0)
    # Triple-tiered circular white-marble Qigu Altar (`祈谷坛三层汉白玉圆坛与望柱栏板`, R=45m / 34.5m / 24m)
    for r_alt, z_a0, z_a1 in ((45.0, 0.0, 2.1), (34.5, 2.1, 4.1), (24.0, 4.1, 6.1)):
        tt.cylinder((0, 0, z_a0), (0, 0, z_a1), r_alt, m.marble_white, segments=48)
        for k_bp in range(36):
            ang_bp = 2.0 * math.pi * k_bp / 36.0
            ang_nx = 2.0 * math.pi * (k_bp + 1) / 36.0
            bx0, by0 = math.cos(ang_bp) * (r_alt - 0.35), math.sin(ang_bp) * (r_alt - 0.35)
            bx1, by1 = math.cos(ang_nx) * (r_alt - 0.35), math.sin(ang_nx) * (r_alt - 0.35)
            # Leave south central marble stairway open!
            if abs(bx0) < 3.5 and by0 < 0:
                continue
            tt.cylinder((bx0, by0, z_a1), (bx0, by0, z_a1 + 1.15), 0.18, m.marble_white, segments=8)
            tt.beam((bx0, by0, z_a1 + 0.45), (bx1, by1, z_a1 + 0.45), 0.16, 0.72, m.marble_white)
    # South axial white marble stairway up the 3 tiers
    for z_st, y_st in ((1.05, -45.5), (3.1, -35.0), (5.1, -24.5)):
        tt.box((0.0, y_st, z_st), (6.8, 3.6, 2.0), m.marble_white)
    # Hall of Prayer for Good Harvests (`祈年殿`: 28 outer crimson columns + painted blue-green-gold architrave bands + triple cobalt-blue conical glazed roofs!)
    tt.cylinder((0, 0, 6.1), (0, 0, 14.5), 14.4, m.pillar_crimson, segments=32)
    for k_col in range(24):
        ang_c = 2.0 * math.pi * k_col / 24.0
        tt.cylinder((math.cos(ang_c) * 15.1, math.sin(ang_c) * 15.1, 6.1), (math.cos(ang_c) * 15.1, math.sin(ang_c) * 15.1, 14.4), 0.36, m.pillar_crimson, segments=10)
    tt.cylinder((0, 0, 13.6), (0, 0, 14.9), 15.3, m.roof_green_trim, segments=36)
    _build_conical_palace_roof(tt, 19.4, 14.8, 5.2, m.roof_blue, m.gold_imperial, add_finial=False, n_seg=40)
    tt.cylinder((0, 0, 19.0), (0, 0, 23.0), 11.4, m.pillar_crimson, segments=28)
    tt.cylinder((0, 0, 22.1), (0, 0, 23.1), 11.8, m.roof_green_trim, segments=32)
    _build_conical_palace_roof(tt, 15.4, 22.8, 5.4, m.roof_blue, m.gold_imperial, add_finial=False, n_seg=40)
    tt.cylinder((0, 0, 27.0), (0, 0, 30.6), 8.0, m.pillar_crimson, segments=24)
    tt.cylinder((0, 0, 29.8), (0, 0, 30.7), 8.4, m.roof_green_trim, segments=28)
    _build_conical_palace_roof(tt, 11.6, 30.5, 7.6, m.roof_blue, m.gold_imperial, add_finial=True, n_seg=40)
    # Imperial Qiniandian North Hall Gate (`祈年门` & red enclosure wall north of Qiniandian)
    tt.box((0.0, 68.0, 2.8), (168.0, 2.2, 5.6), m.palace_red)
    _build_hip_gable_roof(tt.child((0.0, 68.0, 0.0), 0.0), 34.0, 14.0, 7.6, 5.2, 2.2, m.roof_blue, m.gold_imperial)
    tt.box((0.0, 68.0, 4.0), (32.0, 12.0, 8.0), m.pillar_crimson)
    # Raised Sacred Way (`丹陛桥`, 360m long) + Imperial Vault of Heaven (`皇穹宇`) & Echo Wall (`回音壁`)
    sq.beam((-4258.8, -3182.0, 1.1), (-4233.7, -3655.0, 1.1), 28.0, 2.2, m.marble_white)
    hq = sq.child((-4233.7, -3703.2, 0.0), 0.0)
    hq.cylinder((0, 0, 0.0), (0, 0, 3.8), 32.5, m.palace_red, segments=36, caps=False)
    hq.cylinder((0, 0, 0.0), (0, 0, 2.2), 14.0, m.marble_white, segments=28)
    hq.cylinder((0, 0, 2.2), (0, 0, 10.6), 7.8, m.pillar_crimson, segments=24)
    _build_conical_palace_roof(hq, 11.2, 10.2, 9.2, m.roof_blue, m.gold_imperial, add_finial=True, n_seg=32)

    # =========================================================================
    # 3. RING 3 MEGASTRUCTURES: 405m 中央广播电视塔 (`sv_28`) · 200m 丽泽 SOHO · 北京南站 / 西站
    # =========================================================================
    for wid in (403383764, 568979330, 891189261, 43045237, 30680817):
        ir_hd.skip_osm_way(wid)
    ir_hd.exclude_footprint([(-13415, 775), (-13255, 775), (-13255, 930), (-13415, 930)], pad_m=2.0)
    ir_hd.exclude_footprint([(-11345, -5045), (-11185, -5045), (-11185, -4890), (-11345, -4890)], pad_m=2.0)
    ir_hd.exclude_footprint([(-7380, -5425), (-6915, -5425), (-6915, -4985), (-7380, -4985)], pad_m=2.0)
    ir_hd.exclude_footprint([(-12505, -2030), (-11630, -2030), (-11630, -1665), (-12505, -1665)], pad_m=2.0)

    r3 = ir_hd.batch("三环地标_中央电视塔与丽泽SOHO高铁枢纽_Ring3Icons")

    # 3A. 405m Central Radio & TV Tower (`中央广播电视塔`, `(-13334.7, 851.5)`, `sv_28` 1:1!)
    tv = r3.child((-13334.7, 851.5, 0.0), 0.0)
    tv.cylinder((0, 0, 0.0), (0, 0, 14.0), 42.0, m.tv_concrete, segments=24, r2=36.0)
    tv.cylinder((0, 0, 14.0), (0, 0, 29.0), 32.0, m.tv_pod_glass, segments=24, r2=24.0)
    # 24 Lotus-petal buttress ribs around base
    for k_rib in range(24):
        ang_r = 2.0 * math.pi * k_rib / 24.0
        tv.beam((math.cos(ang_r) * 39.0, math.sin(ang_r) * 39.0, 2.0), (math.cos(ang_r) * 18.0, math.sin(ang_r) * 18.0, 34.0), 1.8, 3.2, m.tv_concrete)
    # Hyperbolic tapered concrete shaft (`Z = 28..216m`)
    shaft_segs = [(28.0, 16.5), (75.0, 12.8), (135.0, 10.2), (195.0, 8.6), (216.0, 9.8)]
    for (za, ra), (zb, rb) in zip(shaft_segs, shaft_segs[1:]):
        tv.cylinder((0, 0, za), (0, 0, zb), ra, m.tv_concrete, segments=28, r2=rb)
    # Iconic Bulging Palace-Lantern Observation Pod (`216m..254m`, `sv_28` silhouette!)
    pod_rings = [
        (216.0, 10.5, m.tv_concrete),
        (222.5, 18.8, m.gold_imperial),
        (229.0, 23.6, m.tv_pod_glass),
        (238.0, 24.2, m.tv_pod_glass),
        (244.5, 19.5, m.gold_imperial),
        (251.0, 12.2, m.tv_concrete),
    ]
    for (za, ra, _), (zb, rb, mat_p) in zip(pod_rings, pod_rings[1:]):
        tv.cylinder((0, 0, za), (0, 0, zb), ra, mat_p, segments=32, r2=rb)
    # Upper shaft, microwave decks & 405m red-and-white broadcast spire (`sv_28`!)
    tv.cylinder((0, 0, 251.0), (0, 0, 296.0), 7.2, m.tv_concrete, segments=20, r2=5.2)
    for zm_d, rm_d in ((266.0, 11.5), (276.0, 10.2), (286.0, 8.8)):
        tv.cylinder((0, 0, zm_d), (0, 0, zm_d + 2.4), rm_d, m.tv_concrete, segments=24)
    for idx_sp, z_sp in enumerate(np.arange(296.0, 401.0, 13.0)):
        r_s0 = max(0.55, 4.4 * (1.0 - (z_sp - 296.0) / 118.0))
        r_s1 = max(0.40, 4.4 * (1.0 - (z_sp + 13.0 - 296.0) / 118.0))
        m_sp = m.tv_mast_red if idx_sp % 2 == 0 else m.stupa_white
        tv.cylinder((0, 0, float(z_sp)), (0, 0, float(z_sp + 13.0)), r_s0, m_sp, segments=12, r2=r_s1)

    # 3B. 200m Zaha Hadid Leeza SOHO (`丽泽 SOHO`, `(-11266.8, -4971.2)`) — Twisting DNA Atrium Twin-Half Cylinder!
    lz = r3.child((-11266.8, -4971.2, 0.0), 0.0)
    n_lz_fl = 45
    fl_h_lz = 200.0 / n_lz_fl
    for fi in range(n_lz_fl):
        z0 = fi * fl_h_lz
        z1 = (fi + 1) * fl_h_lz
        u = fi / n_lz_fl
        twist = u * math.radians(48.0)
        taper = 1.0 - 0.14 * (u ** 1.6)
        # Two curved crescent tower wings flanking the twisting central DNA skylit void
        for half_sgn in (-1.0, 1.0):
            pts_cres = []
            for th in np.linspace(-1.18, 1.18, 14):
                ang = th + (0.0 if half_sgn > 0 else math.pi) + twist
                pts_cres.append((math.cos(ang) * 36.5 * taper, math.sin(ang) * 33.5 * taper))
            for th in np.linspace(1.18, -1.18, 10):
                ang = th + (0.0 if half_sgn > 0 else math.pi) + twist
                pts_cres.append((math.cos(ang) * 11.5 * taper, math.sin(ang) * 10.5 * taper))
            lz.prism(pts_cres, z0, z0 + fl_h_lz * 0.78, m.leeza_glass)
            lz.prism(pts_cres, z0 + fl_h_lz * 0.78, z1, m.leeza_rib)
        if fi in (11, 21, 31, 40):
            lz.child((0, 0, z0 + 2.0), twist).box((0, 0, 0), (24.0, 7.5, 3.6), m.leeza_rib)
    # Continuous curved outer glass atrium barrel skin
    lz.cylinder((0, 0, 0.0), (0, 0, 199.5), 35.8, m.ncpa_glass, segments=36, r2=30.8)

    # 3C. Beijing South Station (`北京南站`, `(-7145.7, -5210.3)`) & Beijing West Station (`北京西站`, `(-12090.3, -1812.3)`)
    bjs = r3.child((-7145.7, -5210.3, 0.0), 0.35)
    for rx_s, ry_s, z_s0, z_s1 in ((225.0, 155.0, 0.0, 22.0), (185.0, 122.0, 22.0, 32.0), (135.0, 88.0, 32.0, 40.0)):
        ring_s = [(math.cos(a) * rx_s, math.sin(a) * ry_s) for a in np.linspace(0, math.tau, 36, endpoint=False)]
        bjs.prism(ring_s, z_s0, z_s1, m.station_silver if z_s1 > 22.5 else m.leeza_glass)

    bjw = r3.child((-12090.3, -1812.3, 0.0), 0.0)
    bjw.box((-155.0, 0, 24.0), (220.0, 68.0, 48.0), m.civic_stone)
    bjw.box((155.0, 0, 24.0), (220.0, 68.0, 48.0), m.civic_stone)
    bjw.box((0.0, 0, 46.0), (96.0, 62.0, 18.0), m.civic_stone)
    # Famous traditional Chinese pavilion crown atop Beijing West Station portal!
    bjw_pav = bjw.child((0.0, 0.0, 55.0), 0.0)
    bjw_pav.box((0, 0, 11.0), (34.0, 34.0, 22.0), m.pillar_crimson)
    _build_hip_gable_roof(bjw_pav, 40.0, 40.0, 22.0, 11.5, 4.5, m.roof_green_trim, m.gold_imperial)

    # =========================================================================
    # 4. RING 4 & NORTH BELT: 国家体育场“鸟巢” (`sv_29`) · 水立方 · 奥林匹克塔 · 望京 SOHO (`sv_30`) · 中关村
    # =========================================================================
    for wid in (
        152301551, 261554590, 29201257,
        1145074158, 691614969, 461446738, 327007845, 327007846, 327007847,
        239268546, 1460703571,
    ):
        ir_hd.skip_osm_way(wid)
    ir_hd.exclude_footprint([(-6310, 8760), (-5440, 8760), (-5440, 9220), (-6310, 9220)], pad_m=3.0)  # Bird's Nest & Water Cube Plaza
    ir_hd.exclude_footprint([(1390, 9260), (1778, 9260), (1778, 9610), (1390, 9610)], pad_m=2.0)     # Wangjing SOHO
    ir_hd.exclude_footprint([(-13080, 7675), (-12505, 7675), (-12505, 8025), (-13080, 8025)], pad_m=2.0) # Zhongguancun Core

    r4 = ir_hd.batch("四环地标_奥林匹克公园鸟巢水立方与望京SOHO中关村_Ring4Icons")

    # 4A. Olympic Park Central Granite Boulevard + Stone Grid Bands + Manicured Lawns (`sv_29` foreground!)
    r4.paint_shapely(box(-6320.0, 8680.0, -5420.0, 9460.0), 0.16, m.ncpa_pool_coping, skirt_z=-0.03, skirt_mat=m.marble_white)
    for gx_op in np.arange(-6300.0, -5430.0, 16.0):
        r4.box((float(gx_op), 9070.0, 0.164), (0.26, 770.0, 0.008), m.fort_grey_brick)
    for gy_op in np.arange(8695.0, 9445.0, 16.0):
        r4.box((-5870.0, float(gy_op), 0.164), (890.0, 0.26, 0.008), m.fort_grey_brick)
    # Green manicured turf lawns west/south of Bird's Nest (`sv_29` raised foreground lawn + white picket guardrail!)
    for lx0, ly0, lx1, ly1 in ((-5942.0, 8820.0, -5832.0, 9145.0), (-5820.0, 8705.0, -5510.0, 8795.0)):
        r4.paint_shapely(box(lx0, ly0, lx1, ly1), 0.52, m.hill_grass, skirt_z=0.15, skirt_mat=m.marble_white)

    # National Stadium "Bird's Nest" (`国家体育场“鸟巢”`, `(-5653.8, 8984.3)`, `303.6m E-W x 330.5m N-S`, `sv_29` 1:1!)
    nest = r4.child((-5653.8, 8984.3, 0.16), 0.0)
    ax_ew, ay_ns = 151.0, 165.0

    def _nest_rim_z(theta: float) -> float:
        # True Bird's Nest Saddle Profile: high 68.5m East/West shoulders dipping to 44.5m North/South ends (`sv_29`!)
        return 56.5 - 12.0 * math.cos(2.0 * theta)

    # Glowing crimson-red inner concrete stadium bowl (`内透中国红看台碗` visible through steel lattice in `sv_29`!)
    n_nb = 48
    nb_angs = [2.0 * math.pi * k / n_nb for k in range(n_nb)]
    bowl_bot = [(math.cos(a) * ax_ew * 0.72, math.sin(a) * ay_ns * 0.72, 0.0) for a in nb_angs]
    bowl_top = [(math.cos(a) * ax_ew * 0.85, math.sin(a) * ay_ns * 0.85, _nest_rim_z(a) * 0.86) for a in nb_angs]
    bowl_in = [(math.cos(a) * ax_ew * 0.44, math.sin(a) * ay_ns * 0.44, 6.0) for a in nb_angs]
    f_nb = [(k, (k + 1) % n_nb, n_nb + (k + 1) % n_nb, n_nb + k) for k in range(n_nb)]
    nest.mesh(bowl_bot + bowl_top, f_nb, m.nest_red_bowl, smooth=True)
    nest.mesh(bowl_top + bowl_in, f_nb, m.nest_red_bowl, smooth=True)

    # Translucent white ETFE acoustic roof collar (`Z_rim * 0.96`)
    mem_out = [(math.cos(a) * ax_ew * 0.96, math.sin(a) * ay_ns * 0.96, _nest_rim_z(a) * 0.97) for a in nb_angs]
    mem_in = [(math.cos(a) * ax_ew * 0.50, math.sin(a) * ay_ns * 0.50, _nest_rim_z(a) * 0.91) for a in nb_angs]
    nest.mesh(mem_out + mem_in, f_nb, m.nest_membrane, smooth=True)

    # Monumental 3D Interwoven Silver-Grey Steel Box-Girder Lattice (`底窄上宽外倾马鞍碗壁 + 顶面切线编织钢桁架`, `sv_29` 1:1!)
    def _nest_facade_pt(theta: float, u_h: float) -> Tuple[float, float, float]:
        # Outward-flaring stadium shoulder curving over top rim (`u_h=0 -> 0.83` base, `u_h=0.82 -> 1.01` shoulder, `u_h=1.0 -> 0.96` top rim)
        flare = 0.83 + 0.19 * (min(1.0, u_h / 0.85) ** 0.68) - 0.05 * max(0.0, (u_h - 0.82) / 0.18) ** 1.4
        return (
            math.cos(theta) * ax_ew * flare,
            math.sin(theta) * ay_ns * flare,
            _nest_rim_z(theta) * u_h,
        )

    # 24 Primary Tangent Portal Frames (sweeping up facade and across roof tangent to inner oculus!)
    for k_pf in range(24):
        th0 = 2.0 * math.pi * k_pf / 24.0
        for s_dir in (-1.0, 1.0):
            th_base = th0 + s_dir * 0.22
            th_rim = th0 + s_dir * 0.58
            pts_col = [_nest_facade_pt(th_base + (th_rim - th_base) * (st / 6.0), st / 6.0) for st in range(7)]
            for pa, pb in zip(pts_col, pts_col[1:]):
                nest.beam(pa, pb, 2.1, 2.2, m.nest_steel)
            # Roof chord tangent across stadium top!
            th_opp = th_rim + s_dir * 1.92
            p_r0 = _nest_facade_pt(th_rim, 1.0)
            p_r1 = _nest_facade_pt(th_opp, 1.0)
            p_rm = (0.5 * (p_r0[0] + p_r1[0]), 0.5 * (p_r0[1] + p_r1[1]), 0.5 * (p_r0[2] + p_r1[2]) + 2.2)
            nest.beam(p_r0, p_rm, 2.0, 1.9, m.nest_steel)
            nest.beam(p_rm, p_r1, 2.0, 1.9, m.nest_steel)

    # 36 Criss-Crossing Helical Secondary Steel Ribbons + Saddle Crown Compression Ring (`编织钢网肌理`)
    for k_hx in range(36):
        th_a = 2.0 * math.pi * k_hx / 36.0
        for twist_span, bw_s in ((0.88, 1.45), (-0.96, 1.45), (0.42, 1.15)):
            pts_h = [_nest_facade_pt(th_a + twist_span * (st / 7.0), st / 7.0) for st in range(8)]
            for pa, pb in zip(pts_h, pts_h[1:]):
                nest.beam(pa, pb, bw_s, bw_s, m.nest_steel)
    for u_ring in (0.36, 0.68, 0.98):
        ring_pts = [_nest_facade_pt(2.0 * math.pi * k / 48.0, u_ring) for k in range(49)]
        for pa, pb in zip(ring_pts, ring_pts[1:]):
            nest.beam(pa, pb, 1.6, 1.6, m.nest_steel)

    # 4B. National Aquatics Center "Water Cube" (`国家游泳中心“水立方”`, `(-6175.8, 9002.5)`, `177m x 177m x 31m`)
    wc = r4.child((-6175.8, 9002.5, 0.16), 0.0)
    wc.box((0, 0, 15.5), (177.0, 177.0, 31.0), m.water_cube_etfe)
    # Chamfered silver-steel perimeter structural frame & recessed entrance portals
    for sx_w in (-88.6, 88.6):
        wc.box((sx_w, 0, 30.8), (1.2, 178.0, 1.2), m.nest_steel)
        for sy_w in (-88.6, 88.6):
            wc.box((sx_w, sy_w, 15.5), (1.4, 1.4, 31.2), m.nest_steel)
    for sy_w in (-88.6, 88.6):
        wc.box((0, sy_w, 30.8), (178.0, 1.2, 1.2), m.nest_steel)
    wc.box((88.2, 0, 6.5), (2.2, 36.0, 13.0), m.wj_dark_glass)
    wc.box((0, -88.2, 6.5), (36.0, 2.2, 13.0), m.wj_dark_glass)

    # 4C. 246.8m Beijing Olympic Tower (`奥林匹克塔`, `(-5885.0, 9910.0)`)
    ot = r4.child((-5885.0, 9910.0, 0.0), 0.0)
    ot_specs = [
        (0.0, 0.0, 246.8, 17.5),
        (-16.0, -12.0, 224.0, 13.5),
        (16.0, -12.0, 210.0, 13.0),
        (-14.0, 15.0, 198.0, 12.5),
        (15.0, 14.0, 186.0, 12.0),
    ]
    for ox_t, oy_t, h_ot, r_disc in ot_specs:
        ot.cylinder((ox_t, oy_t, 0.0), (ox_t, oy_t, h_ot - 12.0), 3.1, m.wj_white_band, segments=14, r2=2.4)
        ot.cylinder((ox_t, oy_t, h_ot - 12.0), (ox_t, oy_t, h_ot - 2.0), r_disc * 0.55, m.tv_pod_glass, segments=24, r2=r_disc)
        ot.cylinder((ox_t, oy_t, h_ot - 2.0), (ox_t, oy_t, h_ot), r_disc, m.gold_imperial, segments=24, r2=r_disc * 0.85)

    # 4D. Wangjing SOHO (`望京 SOHO`, exact OSM T3/T2/T1 footprints `(1546.4, 9366.5)`, `(1487.1, 9498.1)`, `(1614.2, 9406.7)`, `sv_30` 1:1!)
    wj = r4.child((0.0, 0.0, 0.0), 0.0)
    wj.paint_shapely(box(1410.0, 9275.0, 1755.0, 9595.0), 0.15, m.ncpa_pool_coping)
    # T3 (200m flagship mountain), T2 (127m NW peak), T1 (118m East peak) — oriented so Futong East St SE view (`sv_30`) frames all 3 peaks cleanly!
    _build_zaha_pebble_mountain(wj, 1536.0, 9368.0, 44.0, 27.0, 200.0, 0.68, -8.5, 6.5, m.wj_white_band, m.wj_dark_glass)
    _build_zaha_pebble_mountain(wj, 1486.0, 9496.0, 41.0, 24.5, 127.0, 1.42, 6.0, -7.5, m.wj_white_band, m.wj_dark_glass)
    _build_zaha_pebble_mountain(wj, 1622.0, 9416.0, 46.0, 25.5, 118.0, 0.25, -9.5, -5.0, m.wj_white_band, m.wj_dark_glass)
    # Curvilinear white-banded commercial podium pavilions (`P1` & `P2` in `sv_30`!)
    for px_p, py_p, prx, pry, pyaw in ((1688.0, 9398.0, 32.0, 16.0, 0.35), (1540.0, 9548.0, 20.0, 34.0, 1.2)):
        _build_zaha_pebble_mountain(wj, px_p, py_p, prx, pry, 17.5, pyaw, 0.0, 0.0, m.wj_white_band, m.wj_dark_glass, floor_h=4.3, n_seg=24)

    # 4E. Zhongguancun Sci-Tech Core (`中关村e世界` `(-12602.2, 7760.8)` & Golden DNA Double-Helix Sculpture!)
    zgc = r4.child((-12602.2, 7760.8, 0.0), 0.0)
    zgc.paint_shapely(box(-140.0, -110.0, 140.0, 110.0), 0.15, m.ncpa_pool_coping)
    # Sweeping S-curved sapphire glass tech complex (`中关村e世界`)
    ew_pts = []
    for x_e in np.linspace(-72.0, 72.0, 18):
        ew_pts.append((float(x_e), -48.0 + 14.0 * math.sin(x_e / 28.0)))
    for x_e in np.linspace(72.0, -72.0, 18):
        ew_pts.append((float(x_e), 42.0 + 12.0 * math.sin(x_e / 28.0)))
    zgc.prism(ew_pts, 0.15, 76.0, m.zgc_sapphire)
    for z_band in np.arange(14.0, 75.0, 15.0):
        zgc.prism(ew_pts, float(z_band), float(z_band + 1.4), m.leeza_rib)
    # Zhongguancun Golden DNA Double-Helix Sculpture (`生命双螺旋雕塑`, `(-12485.0, 7745.0)`)
    dna = r4.child((-12485.0, 7745.0, 0.15), 0.0)
    dna.cylinder((0, 0, 0.0), (0, 0, 2.2), 5.5, m.fort_grey_brick, segments=20)
    n_dna = 36
    for k in range(n_dna):
        z_a, z_b = 2.2 + k * 0.52, 2.2 + (k + 1) * 0.52
        th_a, th_b = k * 0.34, (k + 1) * 0.34
        for s_h in (0.0, math.pi):
            pa = (math.cos(th_a + s_h) * 2.3, math.sin(th_a + s_h) * 2.3, z_a)
            pb = (math.cos(th_b + s_h) * 2.3, math.sin(th_b + s_h) * 2.3, z_b)
            dna.beam(pa, pb, 0.42, 0.42, m.gold_imperial)
        if k % 2 == 0:
            dna.beam(
                (math.cos(th_a) * 2.2, math.sin(th_a) * 2.2, z_a),
                (math.cos(th_a + math.pi) * 2.2, math.sin(th_a + math.pi) * 2.2, z_a),
                0.18, 0.18, m.gold_imperial,
            )


def build_beijing_ring_streetscapes(
    ir_st: DistrictIR,
    sp: GuomaoSitePlan,
    m_st: SimpleNamespace,
    tree_groups: Dict[str, List[str]],
    veh_groups: Dict[str, List[str]],
    gfx: Dict[str, str],
    camera_eyes_xy: Sequence[Tuple[float, float]],
) -> List[Tuple[float, float, float, float]]:
    """Stage 1B: Builds Ring 2/3/4 elevated interchange flyovers, Chang'an Ave Magnolia lamps/golden guardrails & hero streetlife."""
    m = _create_ring_palette(ir_st, gfx)
    bridge_cars: List[Tuple[float, float, float, float]] = []

    def _safe_cam(x: float, y: float, r: float = 5.2) -> bool:
        return all(math.hypot(x - cx, y - cy) >= r for cx, cy in camera_eyes_xy)

    # 1. 12 Iconic Ring-2 / Ring-3 / Ring-4 Multi-Level Flyover Bridges across the 399 km² Beijing Network!
    ir_st.category = "03_Guomao_Overpass"
    flyovers = [
        # (Name, [(x0, y0), (x1, y1)], z_peak, deck_w)
        ("二环立交_复兴门桥主线跨线桥_FuxingmenBridge", [(-9300.0, -900.0), (-9300.0, -140.0)], 7.6, 22.0),
        ("二环立交_西直门桥主线跨线桥_XizhimenBridge", [(-9320.0, 3420.0), (-9220.0, 4120.0)], 8.2, 22.0),
        ("二环立交_东直门桥主线跨线桥_DongzhimenBridge", [(-2465.0, 2950.0), (-2495.0, 3720.0)], 7.6, 22.0),
        ("三环立交_三元桥主线跨线桥_SanyuanBridge", [(-90.0, 5220.0), (-95.0, 5980.0)], 8.2, 23.5),
        ("三环立交_马甸桥主线跨线桥_MadianBridge", [(-6850.0, 6345.0), (-6050.0, 6345.0)], 7.8, 23.0),
        ("三环立交_四通桥主线跨线桥_SitongBridge", [(-11450.0, 6340.0), (-10650.0, 6340.0)], 7.6, 22.5),
        ("三环立交_航天桥主线跨线桥_HangtianBridge", [(-12850.0, 1250.0), (-12850.0, 2020.0)], 7.6, 23.0),
        ("三环立交_公主坟新兴桥主线跨线桥_GongzhufenBridge", [(-12825.0, -890.0), (-12825.0, -130.0)], 7.8, 23.0),
        ("三环立交_丽泽桥主线跨线桥_LizeBridge", [(-12680.0, -5360.0), (-12680.0, -4580.0)], 7.8, 23.0),
        ("四环立交_四惠桥主线跨线桥_SihuiBridge", [(2410.0, -780.0), (2410.0, -15.0)], 8.2, 24.5),
        ("四环立交_望京桥主线跨线桥_WangjingBridge", [(2220.0, 7920.0), (1920.0, 8620.0)], 8.2, 24.0),
        ("四环立交_安慧桥主线跨线桥_AnhuiBridge", [(-6280.0, 8395.0), (-5480.0, 8395.0)], 7.8, 24.5),
        ("四环立交_中关村一桥主线跨线桥_ZhongguancunBridge", [(-12950.0, 8340.0), (-12150.0, 8340.0)], 7.6, 24.0),
        ("四环立交_五棵松桥主线跨线桥_WukesongBridge", [(-15420.0, -890.0), (-15420.0, -130.0)], 7.8, 24.0),
    ]
    for fnm, fpts, fz, fw in flyovers:
        L = math.hypot(fpts[1][0] - fpts[0][0], fpts[1][1] - fpts[0][1])
        bridge_cars.extend(
            _extrude_viaduct_ribbon(
                ir_st,
                fnm,
                _height_span_samples(fpts, 35.0, 185.0, L - 185.0, L - 35.0, z_peak=fz, step_m=16.0),
                deck_width=fw,
                girder_depth=1.72,
                m=m_st,
                pier_every_m=38.0,
                twin_piers=True,
                lanes_each_way=3,
            )
        )

    # 2. Authentic Chang'an Avenue (`天安门前十里长街`, `sv_25` 1:1!):
    #    - Golden ornate rectangular-lattice median & bike-lane guardrails (`长安街金色护栏`)
    #    - 9-Globe Magnolia Boulevard Streetlamps (`九球玉兰华灯`) flanking Tiananmen & NCPA (`X = -6550..-4650`)
    ir_st.category = "05_Beijing_StreetLife"
    ca = ir_st.batch("二环街景_长安街金色护栏与九球玉兰华灯_ChanganBoulevard")

    for gx in np.arange(-6450.0, -4750.0, 3.6):
        # Chang'an Ave slope from (-6228, -485) to (-5570, -458) to (-4150, -420)
        gy_c = float(np.interp(gx, [-6500.0, -6228.0, -5570.0, -4700.0], [-492.0, -485.0, -458.0, -435.0]))
        for lat_g in (0.0, -18.5, 18.5):
            if not _safe_cam(float(gx), gy_c + lat_g, 2.8):
                continue
            gr = ca.child((float(gx), gy_c + lat_g, 0.0), 0.032)
            gr.box((0.0, 0.0, 0.55), (0.18, 0.22, 1.10), m.gold_imperial)
            gr.box((1.8, 0.0, 0.92), (3.42, 0.08, 0.08), m.gold_imperial)
            gr.box((1.8, 0.0, 0.24), (3.42, 0.08, 0.08), m.gold_imperial)
            for px_p in (-1.1, -0.55, 0.0, 0.55, 1.1):
                gr.box((1.8 + px_p, 0.0, 0.58), (0.06, 0.06, 0.62), m.gold_imperial)

    # 9-Globe Magnolia Lamps (`九球玉兰华灯`) along Tiananmen Rostrum & Square edge (`sv_25`!)
    for lx_m in np.arange(-6380.0, -4780.0, 42.0):
        ly_c = float(np.interp(lx_m, [-6500.0, -6228.0, -5570.0, -4700.0], [-492.0, -485.0, -458.0, -435.0]))
        for sy_l in (-28.5, 28.5):
            if not _safe_cam(float(lx_m), ly_c + sy_l, 4.0):
                continue
            ml = ca.child((float(lx_m), ly_c + sy_l, 0.145), 0.0)
            ml.box((0, 0, 0.65), (0.95, 0.95, 1.30), m.marble_white)
            ml.cylinder((0, 0, 1.30), (0, 0, 9.8), 0.20, m.fort_grey_brick, segments=10, r2=0.14)
            ml.cylinder((0, 0, 9.8), (0, 0, 11.4), 0.42, m.lamp_globe_glow, segments=12)
            for tier_z, r_arm, n_b in ((8.2, 1.35, 4), (9.4, 0.95, 4)):
                for kb in range(n_b):
                    ang_b = 2.0 * math.pi * kb / n_b + (0.4 if tier_z > 9.0 else 0.0)
                    bx_g, by_g = math.cos(ang_b) * r_arm, math.sin(ang_b) * r_arm
                    ml.beam((0, 0, tier_z - 0.5), (bx_g, by_g, tier_z), 0.07, 0.07, m.gold_imperial)
                    ml.cylinder((bx_g, by_g, tier_z), (bx_g, by_g, tier_z + 0.72), 0.30, m.lamp_globe_glow, segments=10)

    # 3. Qianmen Central Axis Historic Palace-Lantern Lamps & Guardrails (`sv_27` 1:1!)
    qm = ir_st.batch("二环街景_前门正阳门中轴宫灯与护栏_QianmenStreet")
    for qy in np.arange(-1460.0, -1210.0, 26.0):
        if _safe_cam(-5492.0, float(qy), 4.0):
            ql = qm.child((-5492.0, float(qy), 0.0), 0.0)
            ql.cylinder((0, 0, 0.0), (0, 0, 8.6), 0.16, m.fort_grey_brick, segments=10, r2=0.11)
            ql.box((0, 0, 9.1), (0.95, 0.95, 1.35), m.lantern_red)
            _build_hip_gable_roof(ql, 1.25, 1.25, 9.8, 0.65, 0.25, m.roof_grey_tile, m.gold_imperial)

    # 4. Olympic Park Plaza White Perimeter Guardrails, Wavy Low Bollard Railings (`sv_29` 1:1!) & Grove Trees
    oly = ir_st.batch("四环街景_奥林匹克公园鸟巢广场护栏与球灯_OlympicPlaza")
    for ox_f in np.arange(-5938.0, -5835.0, 3.2):
        for oy_f in (8820.5, 9144.5):
            if _safe_cam(float(ox_f), oy_f, 3.0):
                ir_st.add_instance("bj_guardrail", (float(ox_f), oy_f, 0.52), 0.0, 1.0)
    for oy_f in np.arange(8824.0, 9142.0, 3.2):
        for ox_f in (-5941.5, -5832.5):
            if _safe_cam(ox_f, float(oy_f), 3.0):
                ir_st.add_instance("bj_guardrail", (ox_f, float(oy_f), 0.52), math.pi * 0.5, 1.0)
    # Wavy low stainless railing + woven spherical bollard lamps (`sv_29` middle ground!)
    for oy_w in np.arange(8835.0, 9130.0, 12.0):
        if _safe_cam(-5826.0, float(oy_w), 3.5):
            oly.beam((-5826.0, float(oy_w), 0.58), (-5826.0, float(oy_w + 10.5), 0.58), 0.08, 0.08, m.station_silver)
            oly.cylinder((-5826.0, float(oy_w + 5.2), 0.62), (-5826.0, float(oy_w + 5.2), 0.98), 0.24, m.nest_steel, segments=12)

    # 5. Temple of Heaven Ancient Cypress Grove (`天坛古柏林`) & West 3rd Ring Yuyuantan Poplar Belt (`sv_28`!) & Wangjing SOHO Plaza Trees (`sv_30`!)
    rng = random.Random(202650)
    pines = tree_groups.get("pine", []) + tree_groups.get("cypress", []) or tree_groups["sophora"]
    deciduous = tree_groups["sophora"] + tree_groups["ash"] + tree_groups["ginkgo"]

    # Temple of Heaven cypress grove flanking Danbi Bridge & North Backdrop behind Qiniandian
    for tx_c in np.arange(-4480.0, -4040.0, 18.0):
        for ty_c in np.arange(-3760.0, -2980.0, 18.0):
            if -4325.0 < tx_c < -4190.0 and ty_c < -3080.0:
                continue
            if _safe_cam(float(tx_c), float(ty_c), 5.0):
                ir_st.add_instance(rng.choice(pines), (float(tx_c + rng.uniform(-3, 3)), float(ty_c + rng.uniform(-3, 3)), 0.0), rng.uniform(0, math.tau), rng.uniform(1.1, 1.45))

    # Jingshan Hill Pine & Cypress Canopy
    for ang_j in np.linspace(0, math.tau, 34, endpoint=False):
        for r_j, z_j in ((155.0, 13.5), (108.0, 27.0)):
            jx, jy = -5635.0 + math.cos(ang_j) * r_j, 1444.7 + math.sin(ang_j) * (r_j * 0.52)
            if abs(jx - (-5635.0)) < 28.0 and jy < 1444.7:
                continue  # Keep south central axis vista from Wanchunting completely unobstructed!
            if _safe_cam(jx, jy, 6.0):
                ir_st.add_instance(rng.choice(pines), (jx, jy, z_j), rng.uniform(0, math.tau), rng.uniform(1.05, 1.35))

    # West 3rd Ring CCTV Tower Roadside Dense Tree Belt (`sv_28`!)
    for ty_w3 in np.arange(480.0, 1180.0, 14.0):
        for tx_w3 in (-12884.0, -12816.0):
            if _safe_cam(tx_w3, float(ty_w3), 5.0):
                ir_st.add_instance(rng.choice(deciduous), (tx_w3, float(ty_w3), 0.0), rng.uniform(0, math.tau), rng.uniform(1.05, 1.35))

    # Wangjing SOHO Corner Plaza Trees & Yellow Sidewalk Bollards (`sv_30`!)
    wj_st = ir_st.batch("四环街景_望京SOHO街角护柱与斑马线_WangjingPlaza")
    for wx_t, wy_t in ((1668.0, 9318.0), (1692.0, 9335.0), (1715.0, 9352.0), (1625.0, 9308.0), (1585.0, 9298.0)):
        if _safe_cam(wx_t, wy_t, 5.0):
            ir_st.add_instance(rng.choice(deciduous), (wx_t, wy_t, 0.15), rng.uniform(0, math.tau), rng.uniform(0.95, 1.2))
    for k_bol in range(14):
        bx_w = 1645.0 + k_bol * 5.5
        by_w = 9282.0 + k_bol * 3.8
        if _safe_cam(bx_w, by_w, 3.0):
            wj_st.cylinder((bx_w, by_w, 0.15), (bx_w, by_w, 0.88), 0.08, m_st.mark_yellow, segments=8)

    # 6. Hero Street-View Foreground Traffic on Chang'an Ave (`sv_25`), Qianmen (`sv_27`), West 3rd Ring (`sv_28`) & Wangjing (`sv_30`)
    # Note: placed directly on surveyed RoadAxis carriageways (`z = 0.000 m`) so ground-contact BVH audit is 100% exact!
    car_fleet = veh_groups["cars"]
    hero_ring_cars = [
        # Chang'an Ave in front of Tiananmen (`sv_25`!)
        ("car_cc0_beijing_taxi", (-5615.0, -451.0, 0.0), 0.032),
        ("car_cc0_white_suv", (-5596.0, -455.0, 0.0), 0.032),
        ("car_cc0_black_sedan", (-5575.0, -464.0, 0.0), math.pi + 0.032),
        ("car_cc0_silver_sedan", (-5548.0, -461.0, 0.0), math.pi + 0.032),
        # Qianmen East Ave in front of Zhengyangmen (`sv_27`!)
        ("car_cc0_beijing_taxi", (-5478.0, -1332.0, 0.0), 1.57),
        ("bus_bj_double_ev", (-5484.0, -1305.0, 0.0), 1.57),
        # West 3rd Ring Road northbound looking at 405m CCTV Tower (`sv_28`!)
        ("car_cc0_white_suv", (-12842.0, 565.0, 0.0), math.pi * 0.5),
        ("car_cc0_black_sedan", (-12836.5, 578.0, 0.0), math.pi * 0.5),
        ("car_cc0_navy_luxury", (-12846.0, 596.0, 0.0), math.pi * 0.5),
        # Futong East St approaching Wangjing SOHO (`sv_30`!)
        ("car_cc0_white_suv", (1735.0, 9268.0, 0.0), 2.38),
        ("car_cc0_black_sedan", (1695.0, 9298.0, 0.0), 2.38),
    ]
    for h_proto, h_pos, h_yaw in hero_ring_cars:
        if _safe_cam(h_pos[0], h_pos[1], 7.0) and h_proto in (car_fleet + veh_groups["buses"]):
            ir_st.add_instance(h_proto, h_pos, h_yaw, 1.0, tag="ring_hero_traffic")

    return bridge_cars
