"""Gaoli 2000 Yellow-Brick R&D Building, Chamfered Glass Corner, Campus Gate & OSM Blocks (`shangdi-five`).

Key visual anchors verified across `SD_03_axis` (`65.69°`), `SD_03_facade` (`22.42°`), and `SD_detail_02` (`17.16°`):
  1. Gaoli 2000 (`高立二千` 5F enclosed R&D building, OSM `w915293660`):
     - SW corner at `(-13126.37, 14371.03)` (`22.47°` from camera — dead center of `SD_03_facade`!).
     - 5 stories (`Z = 0.14..20.45 m`) of warm yellow-ochre split-face brick (`黄砖楼`) with terracotta-tan
       horizontal spandrel bands, 6-bay SSE white-mullioned window facade, recessed 1F showroom colonnade
       with 3 `beijing_assets.storefront.display(..., clear_depth=2.20)` bays (`0/3` blocked!),
       chamfered 5-story dark-green glass corner (`玻璃折角`) with white horizontal balcony rails, and
       projecting white steel roof pergola/trellis frame (`屋顶白色钢构挑檐格栅`)!
  2. Campus Gate Complex (`门岗固定墙、电动伸缩门、保安亭、快递箱、车牌识别道闸`, `SD_detail_02`!):
     - Black granite fixed gate wall (`高立二千`), stainless-steel scissor retractable gate (`电动伸缩门`),
       charcoal-black security guard booth (`保安亭`) with flat overhanging cream roof & AC condenser,
       parcel boxes, inner automatic boom-barrier gate, and curb traffic cone.
  3. South-Side Red-Brick Classical R&D Campus (`w915670812` + east wing, `SD_03_axis` right!) behind
     black wrought-iron fence & stone piers, plus surrounding `[-14, 14]` OSM campus blocks (excluding
     `layer=-1` underground garages and keeping Shichuang Tower out of `core` per `[-13, 14]` proposal).
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import ORIGIN, P5_0, YAW5

CORE_CLIP = sbox(-13999.6, 14000.05, -13000.25, 14999.75)


def landmark_palette(ir, prefix: str = "SD5_L_") -> dict:
    return {
        "yellow_brick": ir.mat(f"{prefix}YellowBrick", "#c49c72", rough=0.72),
        "tan_band": ir.mat(f"{prefix}TanBand", "#9e7758", rough=0.75),
        "trellis_white": ir.mat(f"{prefix}TrellisWhite", "#e6e7e4", rough=0.42, metal=0.22),
        "win_frame_w": ir.mat(f"{prefix}WinFrameWhite", "#dedfda", rough=0.46),
        "corner_glass": ir.mat(f"{prefix}CornerGlass", "#263b38", kind="facade_glass", rough=0.08, metal=0.16),
        "office_glass": ir.mat(f"{prefix}OfficeGlass", "#334650", kind="facade_glass", rough=0.09, metal=0.15),
        "shop_glass": ir.mat(f"{prefix}ShopGlass", "#374c52", kind="glass", rough=0.08),
        "red_brick": ir.mat(f"{prefix}SouthRedBrick", "#8f4e42", rough=0.76),
        "cream_trim": ir.mat(f"{prefix}CreamTrim", "#d8d1c3", rough=0.66),
        "white_wall": ir.mat(f"{prefix}AnnexWhite", "#dedfd9", rough=0.68),
        "teal_roof": ir.mat(f"{prefix}AnnexTealRoof", "#4e7573", kind="metal", rough=0.48, metal=0.28),
        "campus_grey": ir.mat(f"{prefix}CampusGrey", "#94979b", rough=0.70),
        "campus_beige": ir.mat(f"{prefix}CampusBeige", "#b4aa9a", rough=0.70),
        "gate_granite": ir.mat(f"{prefix}GateBlackGranite", "#1d2024", rough=0.38),
        "booth_dark": ir.mat(f"{prefix}BoothDark", "#25282c", kind="metal", rough=0.44, metal=0.35),
        "booth_roof": ir.mat(f"{prefix}BoothRoof", "#b8b4aa", rough=0.62),
        "inox": ir.mat(f"{prefix}InoxGate", "#b6bcc2", kind="metal", rough=0.28, metal=0.78),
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


def _emit_poly(root, poly: Polygon, z0: float, z1: float, wall_m: int, top_m: int | None = None) -> None:
    ox, oy, _ = ORIGIN
    c = poly.intersection(CORE_CLIP)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)


def _build_gaoli_2000_building(root, p: dict) -> None:
    """Build Gaoli 2000 5F yellow-brick R&D building (`w915293660`) with chamfered glass corner & white roof trellis."""
    ox, oy, _ = ORIGIN
    # Anchor local building scope at exact OSM SW corner (-13126.37, 14371.03) aligned with SSE wall -> (-13087.31, 14389.17)
    sw_x, sw_y = -13126.37, 14371.03
    se_x, se_y = -13075.07, 14394.86
    b_yaw = math.atan2(se_y - sw_y, se_x - sw_x)  # ~24.92 deg CCW from +X (+X ENE along street, +Y NNW into building!)
    b = root.child((sw_x - ox, sw_y - oy, 0.14), b_yaw)

    len_x = 46.5   # SSE street frontage length (m)
    dep_y = 19.2   # NNW building depth (m)
    z_1f = 4.35
    z_top = 20.15  # 5 tall R&D stories above Z=0.14 m

    # 1. Core Building Mass (leaving 3.6 m recessed 1F showroom hall & chamfered SW glass corner `[0..4.2, 0..4.2]`!)
    b.box((0.5 * len_x + 1.8, 0.5 * (3.70 + dep_y), 0.5 * z_1f), (len_x - 3.6, dep_y - 3.70, z_1f), p["interior_wall"])
    b.box((len_x - 2.2, 1.85, 0.5 * z_1f), (4.4, 3.70, z_1f), p["yellow_brick"])

    # Upper Floors 2..5 (`Z = 4.35 .. 20.15 m`, notched at SW corner `(0..3.8, 0..3.8)` for chamfered glass bay!)
    upper_poly = Polygon([
        (3.85, 0.0),
        (len_x, 0.0),
        (len_x, dep_y),
        (0.0, dep_y),
        (0.0, 3.85),
    ])
    b.extrude_shapely(upper_poly, z_1f, z_top, wall_mat=p["yellow_brick"], top_mat=p["booth_roof"])

    # Horizontal terracotta-tan spandrel belt courses (`腰线`) & vertical yellow-brick pilasters (`SD_03_facade`!)
    n_upper = 4
    fh = (z_top - z_1f) / n_upper  # 3.95 m per floor
    for fi in range(n_upper + 1):
        zb = z_1f + fi * fh
        b.box((0.5 * (3.85 + len_x), -0.05, zb), (len_x - 3.85, 0.12, 0.42), p["tan_band"])
        b.box((-0.05, 0.5 * (3.85 + dep_y), zb), (0.12, dep_y - 3.85, 0.42), p["tan_band"])

    # 7 SSE Pilasters dividing 6 R&D bays (matching `SD_03_facade` & `SD_03_axis` left!)
    bay_x0, bay_x1 = 4.20, len_x - 1.20
    n_bays = 6
    pitch = (bay_x1 - bay_x0) / n_bays
    tones = [p["tone0"], p["tone1"], p["tone2"], p["tone3"]]
    shop_id = 1
    for bi in range(n_bays + 1):
        px = bay_x0 + bi * pitch
        b.box((px, -0.14, 0.5 * z_top), (0.86, 0.36, z_top), p["yellow_brick"])
        if bi < n_bays:
            cx = px + 0.5 * pitch
            # Floors 2..5: paired white-mullioned 4-pane R&D windows per bay!
            for fi in range(n_upper):
                wz0 = z_1f + fi * fh + 0.78
                wz1 = z_1f + (fi + 1) * fh - 0.52
                wzm = 0.5 * (wz0 + wz1)
                wh = wz1 - wz0
                for sub_off in (-0.24 * pitch, 0.24 * pitch):
                    wx_c = cx + sub_off
                    ww = 0.34 * pitch
                    b.box((wx_c, -0.03, wzm), (ww + 0.14, 0.08, wh + 0.14), p["win_frame_w"])
                    b.quad((wx_c - 0.5 * ww, -0.08, wz0), (wx_c + 0.5 * ww, -0.08, wz0),
                           (wx_c + 0.5 * ww, -0.08, wz1), (wx_c - 0.5 * ww, -0.08, wz1), p["office_glass"])
                    b.box((wx_c, -0.09, wzm), (0.06, 0.05, wh), p["win_frame_w"])
                    b.box((wx_c, -0.09, wzm + 0.22 * wh), (ww, 0.05, 0.06), p["win_frame_w"])

            # 1F Recessed White-Framed Showroom / Lobby Windows + 3 `storefront.display` Bays (`clear_depth=2.20`)!
            if bi < 5:
                b.quad((cx - 0.42 * pitch, 0.28, 0.24), (cx + 0.42 * pitch, 0.28, 0.24),
                       (cx + 0.42 * pitch, 0.28, z_1f - 0.32), (cx - 0.42 * pitch, 0.28, z_1f - 0.32), p["shop_glass"])
                b.box((cx, 0.24, z_1f - 1.15), (0.84 * pitch, 0.08, 0.08), p["win_frame_w"])
                b.box((cx, 1.85, z_1f - 0.16), (0.82 * pitch, 2.80, 0.10), p["interior_light"])
                if bi in (0, 1, 2):
                    shop_display(
                        b.child((cx, 0.55, 0.02), 0.0),
                        min(3.60, pitch - 1.30),
                        shop_id,
                        p["win_frame_w"],
                        p["interior_light"],
                        p["shelf"],
                        tones,
                        clear_depth=2.20,
                    )
                    shop_id += 1

    # WSW Gable Facade (`x = 0`, facing 5th St East Mouth & left half of `SD_03_facade`!): vertical pilasters & small windows
    for ky in range(4):
        py_g = 4.5 + ky * 4.4
        b.box((-0.12, py_g, 0.5 * z_top), (0.32, 0.78, z_top), p["yellow_brick"])
        if ky < 3:
            wy_g = py_g + 2.2
            for fi in range(1, n_upper + 1):
                wz_g = 0.8 + fi * fh
                b.box((-0.04, wy_g, wz_g), (0.08, 1.05, 1.65), p["win_frame_w"])
                b.quad((-0.09, wy_g + 0.45, wz_g - 0.75), (-0.09, wy_g - 0.45, wz_g - 0.75),
                       (-0.09, wy_g - 0.45, wz_g + 0.75), (-0.09, wy_g + 0.45, wz_g + 0.75), p["office_glass"])

    # 2. Signature 5-Story Chamfered Dark-Green Glass Corner (`玻璃折角`) + White Balcony Guardrails (`SD_03_facade` center!)
    corner_poly = Polygon([(0.15, 3.85), (3.85, 0.15), (4.25, 0.15), (4.25, 4.25), (0.15, 4.25)])
    b.extrude_shapely(corner_poly, 0.0, z_top - 0.25, wall_mat=p["corner_glass"], top_mat=p["booth_roof"])
    for fi in range(1, n_upper + 1):
        zb_c = z_1f + (fi - 1) * fh
        b.beam((0.05, 3.92, zb_c + 0.12), (3.92, 0.05, zb_c + 0.12), 0.18, 0.26, p["booth_dark"])
        # Double white horizontal balcony safety rails outside chamfered corner windows (`SD_03_facade`!)
        if fi >= 2:
            for dz_r in (0.55, 0.88):
                b.cylinder((-0.05, 3.85, zb_c + dz_r), (0.02, 2.55, zb_c + dz_r), 0.025, p["trellis_white"], 6)
                b.cylinder((0.02, 2.55, zb_c + dz_r), (2.55, 0.02, zb_c + dz_r), 0.025, p["trellis_white"], 6)
                b.cylinder((2.55, 0.02, zb_c + dz_r), (3.85, -0.05, zb_c + dz_r), 0.025, p["trellis_white"], 6)

    # 3. Signature Projecting White Steel Roof Pergola / Open Trellis Frame (`屋顶白色镂空钢构挑檐格栅`, `SD_03_facade` & `SD_03_axis`!)
    z_tr = z_top + 0.72
    out_tr = 1.65
    # Perimeter cantilevered white I-beams along SSE (`y = -out_tr`) and WSW (`x = -out_tr`)
    b.beam((-out_tr, -out_tr, z_tr), (len_x + 0.6, -out_tr, z_tr), 0.20, 0.22, p["trellis_white"])
    b.beam((-out_tr, -out_tr, z_tr), (-out_tr, dep_y + 0.4, z_tr), 0.20, 0.22, p["trellis_white"])
    # Regular transverse white rafters & short parapet posts
    nx_r = 20
    for kr in range(nx_r + 1):
        xr = -out_tr + kr * ((len_x + 0.6 + out_tr) / nx_r)
        b.beam((xr, -out_tr, z_tr), (xr, 1.4, z_tr), 0.14, 0.18, p["trellis_white"])
        if 0.0 <= xr <= len_x:
            b.box((xr, 0.10, z_top + 0.36), (0.16, 0.16, 0.72), p["trellis_white"])
    ny_r = 9
    for kr_y in range(1, ny_r + 1):
        yr = -out_tr + kr_y * ((dep_y + 0.4 + out_tr) / ny_r)
        b.beam((-out_tr, yr, z_tr), (1.4, yr, z_tr), 0.14, 0.18, p["trellis_white"])
        if 0.0 <= yr <= dep_y:
            b.box((0.10, yr, z_top + 0.36), (0.16, 0.16, 0.72), p["trellis_white"])


def _scissor_gate(scope, p: dict, x0: float, x1: float, y: float, height: float = 1.42) -> None:
    """Stainless-steel collapsible electric accordion gate (`电动伸缩门`, `SD_detail_02`!)."""
    span = abs(x1 - x0)
    n_seg = max(4, int(round(span / 0.38)))
    dx = (x1 - x0) / n_seg
    for i in range(n_seg):
        xa, xb = x0 + i * dx, x0 + (i + 1) * dx
        for dy_g in (-0.11, 0.11):
            scope.cylinder((xa, y + dy_g, 0.06), (xa, y + dy_g, height), 0.016, p["inox"], 6)
            scope.beam((xa, y + dy_g, 0.12), (xb, y + dy_g, height - 0.08), 0.018, 0.022, p["inox"])
            scope.beam((xa, y + dy_g, height - 0.08), (xb, y + dy_g, 0.12), 0.018, 0.022, p["inox"])
    # Motorized drive head cabinet with red LED scrolling bar at x1
    scope.box((x1 + (0.18 if x1 > x0 else -0.18), y, 0.5 * (height + 0.12)), (0.36, 0.44, height + 0.04), p["inox"])
    scope.box((x1 + (0.18 if x1 > x0 else -0.18), y - 0.23, height - 0.18), (0.28, 0.03, 0.12), p["boom_red"])


def _build_campus_gate_complex(root, p: dict) -> None:
    """Build exact `SD_03_facade` & `SD_detail_02` campus gate wall, scissor gate, guard booth, parcel boxes & boom gate."""
    ox, oy, _ = ORIGIN
    g = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)
    bz = 0.14

    # 1. Left Black Granite Compound Gate Wall (`门岗固定墙`, `s = 38.6..44.7, v = 9.45`, `SD_03_facade` & `N02-GL-F`!)
    g.box((41.65, 9.45, bz + 0.96), (6.1, 0.52, 1.92), p["gate_granite"])
    g.box((41.65, 9.45, bz + 1.96), (6.26, 0.62, 0.08), p["booth_roof"])
    g.box((44.62, 9.45, bz + 1.04), (0.56, 0.64, 2.08), p["gate_granite"])
    g.text_3d("高立二千大厦", (41.6, 9.16, bz + 1.24), 0.32, p["inox"], local_yaw=0.0, max_width=4.8, bold=True, depth=0.03)
    g.text_3d("GAOLI 2000 · 望海大厦", (41.6, 9.16, bz + 0.78), 0.19, p["inox"], local_yaw=0.0, max_width=4.8, bold=True, depth=0.02)

    # 2. Stainless-Steel Electric Retractable Gate (`电动伸缩门`, `s = 45.3 .. 52.8, v = 10.6`, `SD_detail_02` left!)
    _scissor_gate(g.child((0.0, 0.0, bz)), p, 45.3, 52.8, 10.65, height=1.46)

    # 3. Charcoal-Black Security Guard Booth (`保安亭`, `s = 54.4, v = 10.8`, dead-center of `SD_detail_02` at 17.16°!)
    g.box((54.4, 10.85, bz + 1.22), (1.95, 2.55, 2.44), p["booth_dark"])
    # Flat cream/grey overhanging roof slab with rounded fascia + white rooftop AC condenser (`SD_detail_02`!)
    g.box((54.4, 10.75, bz + 2.52), (2.75, 3.35, 0.18), p["booth_roof"])
    g.box((54.7, 11.25, bz + 2.86), (0.78, 0.34, 0.52), p["win_frame_w"])
    # Guard booth sliding service window & blue notice board on right/front faces
    g.quad((53.55, 9.55, bz + 1.05), (55.25, 9.55, bz + 1.05), (55.25, 9.55, bz + 2.15), (53.55, 9.55, bz + 2.15), p["shop_glass"])
    g.quad((55.40, 9.70, bz + 1.05), (55.40, 11.75, bz + 1.05), (55.40, 11.75, bz + 2.15), (55.40, 9.70, bz + 2.15), p["shop_glass"])

    # Express delivery cardboard boxes / parcel bin & secondary short scissor barrier (`SD_detail_02` center!)
    g.box((55.85, 9.65, bz + 0.26), (0.58, 0.48, 0.52), p["cardboard"])
    g.box((56.35, 9.95, bz + 0.20), (0.44, 0.42, 0.40), p["cardboard"])
    _scissor_gate(g.child((0.0, 0.0, bz)), p, 55.5, 58.6, 11.25, height=1.18)

    # 4. Inner Vehicle License-Plate Camera Bollards & Red-White Boom Gate (`s = 61.5..65.5, v = 14.5`, `SD_detail_02` right!)
    for bs_x in (58.8, 63.8):
        g.box((bs_x, 14.5, bz + 0.65), (0.28, 0.28, 1.30), p["booth_dark"])
        g.box((bs_x, 13.9, bz + 0.58), (0.22, 0.22, 1.15), p["gate_granite"])
    for seg_i in range(6):
        ax0 = 59.0 + seg_i * 0.68
        g.box((ax0 + 0.34, 14.5, bz + 0.98), (0.68, 0.06, 0.08), p["boom_red"] if seg_i % 2 == 0 else p["win_frame_w"])

    # North perimeter fence & stone piers continuing east of driveway (`s = 64.2 .. 136.0, v = 9.4`)
    for kp_f in range(13):
        fp_s = 64.5 + kp_f * 5.6
        g.box((fp_s, 9.4, bz + 0.85), (0.48, 0.48, 1.70), p["cream_trim"])
        if kp_f < 12:
            g.box((fp_s + 2.8, 9.4, bz + 0.20), (5.15, 0.28, 0.40), p["tan_band"])
            g.box((fp_s + 2.8, 9.4, bz + 1.42), (5.15, 0.06, 0.06), p["iron_fence"])
            for rf in range(8):
                g.box((fp_s + 0.6 + rf * 0.62, 9.4, bz + 0.92), (0.04, 0.04, 1.00), p["iron_fence"])

    # Black rubber traffic cone at right throat of campus gate driveway (`s = 59.6, v = 4.65`, `SD_03_axis` & `SD_detail_02`!)
    g.box((59.6, 4.65, 0.025), (0.38, 0.38, 0.05), p["cone_black"])
    g.cylinder((59.6, 4.65, 0.05), (59.6, 4.65, 0.72), 0.14, p["cone_black"], 10, r2=0.035)


def _build_south_and_surrounding_campus_blocks(root, p: dict) -> None:
    """Build south-side 5F red-brick classical R&D campus (`SD_03_axis` right!) & surrounding `[-14, 14]` OSM buildings."""
    ox, oy, _ = ORIGIN
    g = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)

    # 1. South-Side Red-Brick Classical Campus (`w915670812` & east courtyard wing, `s = 55..135, v = -36..-15`, `SD_03_axis` right!)
    g.box((94.0, -25.5, 9.8), (74.0, 17.5, 19.3), p["red_brick"])
    for fi in range(5):
        zf = 1.2 + fi * 3.7
        g.box((94.0, -16.65, zf + 2.95), (74.4, 0.28, 0.32), p["cream_trim"])
        for kw in range(14):
            wx_s = 59.5 + kw * 5.2
            g.box((wx_s, -16.70, zf + 1.45), (1.85, 0.16, 2.05), p["cream_trim"])
            g.quad((wx_s + 0.78, -16.82, zf + 0.52), (wx_s - 0.78, -16.82, zf + 0.52),
                   (wx_s - 0.78, -16.82, zf + 2.38), (wx_s + 0.78, -16.82, zf + 2.38), p["office_glass"])
    g.box((94.0, -25.5, 19.75), (75.0, 18.2, 0.65), p["cream_trim"])

    # South sidewalk white wrought-iron fence & stone piers (`v = -9.4`, `SD_03_axis` right foreground!)
    for ks_f in range(18):
        fs_s = 32.0 + ks_f * 5.6
        g.box((fs_s, -9.4, 1.05), (0.50, 0.50, 1.85), p["cream_trim"])
        if ks_f < 17:
            g.box((fs_s + 2.8, -9.4, 0.32), (5.10, 0.30, 0.38), p["cream_trim"])
            g.box((fs_s + 2.8, -9.4, 1.68), (5.10, 0.06, 0.06), p["win_frame_w"])
            for rf in range(8):
                g.box((fs_s + 0.6 + rf * 0.62, -9.4, 1.08), (0.04, 0.04, 1.18), p["win_frame_w"])

    # 2. Articulated 6F `望海大厦` East Wing behind Gaoli 2000 Gate (`SD_03_facade` left & `N02-GL-F`!)
    #    Fenestrated on BOTH south (`v = 23.25`) and east (`s = 51.25`) faces with horizontal stone bands & dark glass!
    g.box((43.0, 32.5, 11.2), (16.5, 18.5, 22.0), p["white_wall"])
    g.cylinder((34.75, 32.5, 21.8), (51.25, 32.5, 21.8), 2.8, p["teal_roof"], 14)
    for fi in range(6):
        zf_a = 1.8 + fi * 3.3
        g.box((43.0, 23.18, zf_a + 1.82), (16.7, 0.18, 0.28), p["campus_grey"])
        for xa_w in (36.6, 39.8, 43.0, 46.2, 49.4):
            g.box((xa_w, 23.21, zf_a + 0.85), (2.25, 0.10, 1.65), p["win_frame_w"])
            g.quad((xa_w - 1.02, 23.14, zf_a + 0.12), (xa_w + 1.02, 23.14, zf_a + 0.12),
                   (xa_w + 1.02, 23.14, zf_a + 1.58), (xa_w - 1.02, 23.14, zf_a + 1.58), p["office_glass"])
        for ya_w in (25.5, 29.0, 32.5, 36.0, 39.5):
            g.quad((51.30, ya_w - 0.55, zf_a), (51.30, ya_w + 0.55, zf_a),
                   (51.30, ya_w + 0.55, zf_a + 1.55), (51.30, ya_w - 0.55, zf_a + 1.55), p["office_glass"])

    # 2b. 2F Curved Cylindrical Dark-Glass Corner Rotunda at 5th St East Mouth (`w915293659` SW corner, `N02-WJ-F`!)
    rot_x, rot_y = -13173.8 - ox, 14361.2 - oy
    root.cylinder((rot_x, rot_y, 0.14), (rot_x, rot_y, 9.2), 5.4, p["corner_glass"], 18)
    for zr_b in (0.35, 4.65, 9.05):
        root.cylinder((rot_x, rot_y, zr_b), (rot_x, rot_y, zr_b + 0.36), 5.58, p["cream_trim"], 18)

    # 3. OSM Campus Buildings across [-14, 14] (strictly non-underground `layer != -1`, clipped to CORE_CLIP!)
    osm_blocks = [
        # w915293659 (west neighbor of Gaoli 2000, visible on far-left edge of SD_03_facade!)
        ([(-13195.04, 14411.73), (-13175.79, 14364.55), (-13164.90, 14359.89), (-13144.20, 14374.32), (-13170.09, 14428.23)], 21.5, 6, "campus_grey"),
        # w795044626 (`如家酒店` north of Gaoli 2000)
        ([(-13155.68, 14439.82), (-13148.20, 14424.27), (-13098.79, 14447.84), (-13106.26, 14463.37)], 19.0, 5, "campus_beige"),
        # w915670819 (east of Information Rd between 4th & 5th St)
        ([(-13113.37, 14231.12), (-13095.05, 14190.99), (-13054.73, 14208.09), (-13072.15, 14248.00)], 22.0, 6, "campus_beige"),
        # w915670816 (clipped cleanly to X <= -13000.25 inside [-14, 14]!)
        ([(-13072.38, 14142.43), (-13060.92, 14119.17), (-13032.29, 14131.02), (-13017.17, 14096.14), (-13000.3, 14103.5), (-13000.3, 14163.5), (-13011.91, 14168.65)], 22.0, 6, "campus_grey"),
        # w795049108 & w795049278 (west of Information Rd north of 4th St)
        ([(-13233.37, 14070.34), (-13212.50, 14022.80), (-13145.15, 14052.10), (-13131.00, 14097.39), (-13165.0, 14112.0)], 23.0, 6, "campus_grey"),
        ([(-13256.82, 14127.70), (-13242.84, 14097.05), (-13180.85, 14125.07), (-13158.16, 14137.80), (-13185.04, 14196.71)], 22.5, 6, "campus_beige"),
        # w915293669 & w915293657 (west of Information Rd near 5th St)
        ([(-13239.80, 14249.92), (-13215.19, 14198.38), (-13189.81, 14210.76), (-13207.58, 14254.97)], 21.0, 6, "campus_grey"),
        ([(-13311.23, 14345.90), (-13292.83, 14303.33), (-13256.16, 14320.25), (-13246.51, 14347.54), (-13262.84, 14383.67), (-13303.08, 14367.44)], 22.0, 6, "campus_beige"),
        # North 2.5 m cap of w915293671 (`金融科贸大厦` crossing Y = 14000 from H01!)
        ([(-13098.0, 14000.05), (-13084.5, 14000.05), (-13091.18, 14002.56)], 8.15, 2, "tan_band"),
    ]
    for pts, z_h, n_fl, col_k in osm_blocks:
        poly = Polygon(pts)
        _emit_poly(root, poly, 0.14, 3.6, p["tan_band"])
        fh_b = (z_h - 3.6) / max(1, n_fl - 1)
        for fi in range(max(1, n_fl - 1)):
            zf = 3.6 + fi * fh_b
            _emit_poly(root, poly, zf, zf + 1.1, p[col_k])
            _emit_poly(root, poly.buffer(-0.18), zf + 1.1, zf + fh_b - 0.2, p["office_glass"])
            _emit_poly(root, poly, zf + fh_b - 0.2, zf + fh_b, p["cream_trim"])
        _emit_poly(root, poly.buffer(0.12), z_h, z_h + 0.65, p["cream_trim"])


def build_landmark(ir, root) -> None:
    p = landmark_palette(ir)
    _build_gaoli_2000_building(root, p)
    _build_campus_gate_complex(root, p)
    _build_south_and_surrounding_campus_blocks(root, p)
