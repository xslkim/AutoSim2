"""BJ08 H02 `shangdi-five`: Gaoli 2000, Secondary Campus Gatehouses & 4th-to-8th St Office Street-Wall.

BJ08 Upgrades:
  1. Fixes the south red-brick R&D building (`w915670812`) recessed window depth (`y = -16.58` proud of
     `-16.75` brick wall so all 70 dark glass windows + white frames render crisply in `Main` & `Offset`!).
  2. Adds the western slice (`X <= -13000.0`) of cross-boundary 8F `w915670820` on the SE corner of
     Shangdi 5th St x Chuangye Rd + NE corner R&D pavilion (`Route_01` street-wall framing `X = -13000`!).
  3. Adds secondary campus gatehouses (`补园区门岗`, guard booths, black granite gate piers & boom barriers)
     at the Chuangye Rd & Information Rd campus driveways, plus authentic OSM office buildings with true
     setbacks along Shangdi 6th to 8th St (`w915293662`, `w915293661`, `w590719388`, `w590719389`, `w911133302`
     `自主创新大厦`, `w910718289` `许继集团`, `w795041771` `华为大厦`, `w915670817`, `w915670818`).
"""

from __future__ import annotations

import math
from shapely.affinity import translate
from shapely.geometry import Polygon, box as sbox

from beijing_assets.storefront import display as shop_display
from street import ORIGIN, P5_0, P5_1, YAW5, YAW5E

CORE_CLIP = sbox(-13999.8, 14000.02, -13000.0, 14999.9)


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
        "campus_terra": ir.mat(f"{prefix}CampusTerra", "#a66452", rough=0.72),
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


def _emit_poly(root, poly: Polygon, z0: float, z1: float, wall_m: int, top_m: int | None = None, clip_box=CORE_CLIP) -> None:
    ox, oy, _ = ORIGIN
    c = poly.intersection(clip_box)
    if c.is_empty:
        return
    root.extrude_shapely(translate(c, xoff=-ox, yoff=-oy), z0, z1, wall_mat=wall_m, top_mat=top_m if top_m is not None else wall_m)


def _secondary_gate_station(root, p: dict, wx: float, wy: float, yaw_deg: float, title: str) -> None:
    """Compact campus entrance guardhouse, granite name wall & red-white boom barrier (`补园区门岗`)."""
    ox, oy, _ = ORIGIN
    if not (-13992.0 <= wx <= -13008.0 and 14008.0 <= wy <= 14992.0):
        return
    sc = root.child((wx - ox, wy - oy, 0.14), math.radians(yaw_deg))
    # Guard booth (`保安亭`) + granite compound plaque wall + raised boom barrier
    sc.box((-3.8, 0.0, 1.15), (1.8, 2.2, 2.30), p["booth_dark"])
    sc.box((-3.8, 0.0, 2.38), (2.3, 2.6, 0.16), p["booth_roof"])
    sc.box((-6.6, -0.4, 0.88), (3.4, 0.46, 1.76), p["gate_granite"])
    sc.text_3d(title, (-6.6, -0.66, 0.98), 0.28, p["inox"], local_yaw=0.0, max_width=3.0, bold=True, depth=0.02)
    sc.box((3.6, 0.0, 0.62), (0.28, 0.28, 1.24), p["booth_dark"])
    for ks in range(5):
        sc.box((-2.2 + ks * 0.95, 0.1, 0.96), (0.95, 0.06, 0.08), p["boom_red"] if ks % 2 == 0 else p["win_frame_w"])


def _build_gaoli_2000_building(root, p: dict) -> None:
    """Build Gaoli 2000 5F yellow-brick R&D building (`w915293660`) with chamfered glass corner & white roof trellis."""
    ox, oy, _ = ORIGIN
    sw_x, sw_y = -13126.37, 14371.03
    se_x, se_y = -13075.07, 14394.86
    b_yaw = math.atan2(se_y - sw_y, se_x - sw_x)
    b = root.child((sw_x - ox, sw_y - oy, 0.14), b_yaw)

    len_x = 46.5
    dep_y = 19.2
    z_1f = 4.35
    z_top = 20.15

    b.box((0.5 * len_x + 1.8, 0.5 * (3.70 + dep_y), 0.5 * z_1f), (len_x - 3.6, dep_y - 3.70, z_1f), p["interior_wall"])
    b.box((len_x - 2.2, 1.85, 0.5 * z_1f), (4.4, 3.70, z_1f), p["yellow_brick"])

    upper_poly = Polygon([(3.85, 0.0), (len_x, 0.0), (len_x, dep_y), (0.0, dep_y), (0.0, 3.85)])
    b.extrude_shapely(upper_poly, z_1f, z_top, wall_mat=p["yellow_brick"], top_mat=p["booth_roof"])

    n_upper = 4
    fh = (z_top - z_1f) / n_upper
    for fi in range(n_upper + 1):
        zb = z_1f + fi * fh
        b.box((0.5 * (3.85 + len_x), -0.05, zb), (len_x - 3.85, 0.12, 0.42), p["tan_band"])
        b.box((-0.05, 0.5 * (3.85 + dep_y), zb), (0.12, dep_y - 3.85, 0.42), p["tan_band"])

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

    corner_poly = Polygon([(0.15, 3.85), (3.85, 0.15), (4.25, 0.15), (4.25, 4.25), (0.15, 4.25)])
    b.extrude_shapely(corner_poly, 0.0, z_top - 0.25, wall_mat=p["corner_glass"], top_mat=p["booth_roof"])
    for fi in range(1, n_upper + 1):
        zb_c = z_1f + (fi - 1) * fh
        b.beam((0.05, 3.92, zb_c + 0.12), (3.92, 0.05, zb_c + 0.12), 0.18, 0.26, p["booth_dark"])
        if fi >= 2:
            for dz_r in (0.55, 0.88):
                b.cylinder((-0.05, 3.85, zb_c + dz_r), (0.02, 2.55, zb_c + dz_r), 0.025, p["trellis_white"], 6)
                b.cylinder((0.02, 2.55, zb_c + dz_r), (2.55, 0.02, zb_c + dz_r), 0.025, p["trellis_white"], 6)
                b.cylinder((2.55, 0.02, zb_c + dz_r), (3.85, -0.05, zb_c + dz_r), 0.025, p["trellis_white"], 6)

    z_tr = z_top + 0.72
    out_tr = 1.65
    b.beam((-out_tr, -out_tr, z_tr), (len_x + 0.6, -out_tr, z_tr), 0.20, 0.22, p["trellis_white"])
    b.beam((-out_tr, -out_tr, z_tr), (-out_tr, dep_y + 0.4, z_tr), 0.20, 0.22, p["trellis_white"])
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
    span = abs(x1 - x0)
    n_seg = max(4, int(round(span / 0.38)))
    dx = (x1 - x0) / n_seg
    for i in range(n_seg):
        xa, xb = x0 + i * dx, x0 + (i + 1) * dx
        for dy_g in (-0.11, 0.11):
            scope.cylinder((xa, y + dy_g, 0.06), (xa, y + dy_g, height), 0.016, p["inox"], 6)
            scope.beam((xa, y + dy_g, 0.12), (xb, y + dy_g, height - 0.08), 0.018, 0.022, p["inox"])
            scope.beam((xa, y + dy_g, height - 0.08), (xb, y + dy_g, 0.12), 0.018, 0.022, p["inox"])
    scope.box((x1 + (0.18 if x1 > x0 else -0.18), y, 0.5 * (height + 0.12)), (0.36, 0.44, height + 0.04), p["inox"])
    scope.box((x1 + (0.18 if x1 > x0 else -0.18), y - 0.23, height - 0.18), (0.28, 0.03, 0.12), p["boom_red"])


def _build_campus_gate_complex(root, p: dict) -> None:
    """Build Gaoli 2000 primary gate (`SD_detail_02`) + secondary campus gatehouses (`补园区门岗`)."""
    ox, oy, _ = ORIGIN
    g = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)
    bz = 0.14

    g.box((41.65, 9.45, bz + 0.96), (6.1, 0.52, 1.92), p["gate_granite"])
    g.box((41.65, 9.45, bz + 1.96), (6.26, 0.62, 0.08), p["booth_roof"])
    g.box((44.62, 9.45, bz + 1.04), (0.56, 0.64, 2.08), p["gate_granite"])
    g.text_3d("高立二千大厦", (41.6, 9.16, bz + 1.24), 0.32, p["inox"], local_yaw=0.0, max_width=4.8, bold=True, depth=0.03)
    g.text_3d("GAOLI 2000 · 望海大厦", (41.6, 9.16, bz + 0.78), 0.19, p["inox"], local_yaw=0.0, max_width=4.8, bold=True, depth=0.02)

    _scissor_gate(g.child((0.0, 0.0, bz)), p, 45.3, 52.8, 10.65, height=1.46)

    g.box((54.4, 10.85, bz + 1.22), (1.95, 2.55, 2.44), p["booth_dark"])
    g.box((54.4, 10.75, bz + 2.52), (2.75, 3.35, 0.18), p["booth_roof"])
    g.box((54.7, 11.25, bz + 2.86), (0.78, 0.34, 0.52), p["win_frame_w"])
    g.quad((53.55, 9.55, bz + 1.05), (55.25, 9.55, bz + 1.05), (55.25, 9.55, bz + 2.15), (53.55, 9.55, bz + 2.15), p["shop_glass"])
    g.quad((55.40, 9.70, bz + 1.05), (55.40, 11.75, bz + 1.05), (55.40, 11.75, bz + 2.15), (55.40, 9.70, bz + 2.15), p["shop_glass"])

    g.box((55.85, 9.65, bz + 0.26), (0.58, 0.48, 0.52), p["cardboard"])
    g.box((56.35, 9.95, bz + 0.20), (0.44, 0.42, 0.40), p["cardboard"])
    _scissor_gate(g.child((0.0, 0.0, bz)), p, 55.5, 58.6, 11.25, height=1.18)

    for bs_x in (58.8, 63.8):
        g.box((bs_x, 14.5, bz + 0.65), (0.28, 0.28, 1.30), p["booth_dark"])
        g.box((bs_x, 13.9, bz + 0.58), (0.22, 0.22, 1.15), p["gate_granite"])
    for seg_i in range(6):
        ax0 = 59.0 + seg_i * 0.68
        g.box((ax0 + 0.34, 14.5, bz + 0.98), (0.68, 0.06, 0.08), p["boom_red"] if seg_i % 2 == 0 else p["win_frame_w"])

    for kp_f in range(13):
        fp_s = 64.5 + kp_f * 5.6
        g.box((fp_s, 9.4, bz + 0.85), (0.48, 0.48, 1.70), p["cream_trim"])
        if kp_f < 12:
            g.box((fp_s + 2.8, 9.4, bz + 0.20), (5.15, 0.28, 0.40), p["tan_band"])
            g.box((fp_s + 2.8, 9.4, bz + 1.42), (5.15, 0.06, 0.06), p["iron_fence"])
            for rf in range(8):
                g.box((fp_s + 0.6 + rf * 0.62, 9.4, bz + 0.92), (0.04, 0.04, 1.00), p["iron_fence"])

    g.box((59.6, 4.65, 0.025), (0.38, 0.38, 0.05), p["cone_black"])
    g.cylinder((59.6, 4.65, 0.05), (59.6, 4.65, 0.72), 0.14, p["cone_black"], 10, r2=0.035)

    # Secondary Campus Gatehouses along Chuangye Rd & Information Rd (`补园区门岗`!)
    _secondary_gate_station(root, p, -13014.0, 14338.0, -65.5, "上地科技园")
    _secondary_gate_station(root, p, -13084.0, 14507.0, -65.5, "自主创新园")
    _secondary_gate_station(root, p, -13108.0, 14201.0, 24.5, "信息产业园")
    _secondary_gate_station(root, p, -13234.0, 14480.0, 24.5, "上地六街园")


def _build_south_and_surrounding_campus_blocks(root, p: dict) -> None:
    """Build south red-brick campus (with fixed proud glass!), `Route_01` corner blocks & 6th-8th St street-wall."""
    ox, oy, _ = ORIGIN
    g = root.child((P5_0[0] - ox, P5_0[1] - oy, 0.0), YAW5)

    # 1. South-Side Red-Brick Classical Campus (`w915670812`, north wall at `y = -16.75`; dark glass proud at `y = -16.58`!)
    g.box((94.0, -25.5, 9.8), (74.0, 17.5, 19.3), p["red_brick"])
    for fi in range(5):
        zf = 1.2 + fi * 3.7
        g.box((94.0, -16.65, zf + 2.95), (74.4, 0.28, 0.32), p["cream_trim"])
        for kw in range(14):
            wx_s = 59.5 + kw * 5.2
            g.box((wx_s, -16.68, zf + 1.45), (1.92, 0.16, 2.08), p["cream_trim"])
            # Place dark office_glass proud at y = -16.58 (> -16.60 front of cream_trim!) facing +Y toward 5th St!
            g.quad((wx_s + 0.80, -16.58, zf + 0.54), (wx_s - 0.80, -16.58, zf + 0.54),
                   (wx_s - 0.80, -16.58, zf + 2.36), (wx_s + 0.80, -16.58, zf + 2.36), p["office_glass"])
            g.box((wx_s, -16.56, zf + 1.45), (0.06, 0.04, 1.82), p["win_frame_w"])
            g.box((wx_s, -16.56, zf + 1.55), (1.60, 0.04, 0.06), p["win_frame_w"])
    g.box((94.0, -25.5, 19.75), (75.0, 18.2, 0.65), p["cream_trim"])

    for ks_f in range(18):
        fs_s = 32.0 + ks_f * 5.6
        g.box((fs_s, -9.4, 1.05), (0.50, 0.50, 1.85), p["cream_trim"])
        if ks_f < 17:
            g.box((fs_s + 2.8, -9.4, 0.32), (5.10, 0.30, 0.38), p["cream_trim"])
            g.box((fs_s + 2.8, -9.4, 1.68), (5.10, 0.06, 0.06), p["win_frame_w"])
            for rf in range(8):
                g.box((fs_s + 0.6 + rf * 0.62, -9.4, 1.08), (0.04, 0.04, 1.18), p["win_frame_w"])

    # East-of-Chuangye 5th St Campus Perimeter Fence (`Route_01` foreground left & right up to X = -13001!)
    g5e = root.child((P5_1[0] - ox, P5_1[1] - oy, 0.0), YAW5E)
    for v_fe in (-9.3, 9.3):
        for kf_e in range(6):
            sf_e = 12.0 + kf_e * 5.4
            if P5_1[0] + sf_e * math.cos(YAW5E) - abs(v_fe) * math.sin(YAW5E) <= -13002.0:
                g5e.box((sf_e, v_fe, 0.95), (0.44, 0.44, 1.65), p["cream_trim"])
                if kf_e < 5:
                    g5e.box((sf_e + 2.7, v_fe, 0.30), (4.95, 0.28, 0.34), p["tan_band"])
                    g5e.box((sf_e + 2.7, v_fe, 1.48), (4.95, 0.05, 0.05), p["iron_fence"])

    # 2. Articulated 6F `望海大厦` East Wing & 2F Cylindrical Glass Corner Rotunda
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

    rot_x, rot_y = -13173.8 - ox, 14361.2 - oy
    root.cylinder((rot_x, rot_y, 0.14), (rot_x, rot_y, 9.2), 5.4, p["corner_glass"], 18)
    for zr_b in (0.35, 4.65, 9.05):
        root.cylinder((rot_x, rot_y, zr_b), (rot_x, rot_y, zr_b + 0.36), 5.58, p["cream_trim"], 18)

    # 3. Full 4th-to-8th St OSM Office Blocks with True Setbacks & Cross-Tile `X = -13000.0` Continuity!
    osm_blocks = [
        # Cross-boundary SE corner of 5th St x Chuangye Rd (`w915670820`, 8F, sliced flush at X = -13000.0 to join H06!)
        (
            [(-13005.21, 14372.73), (-12995.75, 14351.62), (-12966.96, 14289.50), (-12904.85, 14318.05),
             (-12922.53, 14410.58)],
            28.8, 8, "campus_terra",
        ),
        # NE corner of 5th St x Chuangye Rd R&D block (`Route_01` left street-wall, sliced flush at X = -13000.0 to join H06!)
        (
            [(-13038.0, 14416.0), (-13029.0, 14397.5), (-12980.0, 14419.5), (-12989.0, 14438.5)],
            22.4, 6, "campus_beige",
        ),
        # `w911133302` (`自主创新大厦`, 8F along Chuangye Rd & 6th St, sliced at X = -13000.0 to join H06!)
        (
            [(-13128.9, 14640.1), (-13059.7, 14485.6), (-13032.9, 14482.7), (-12980.5, 14498.4), (-13048.0, 14656.0)],
            29.0, 8, "campus_grey",
        ),
        # `w915293659` (`望海大厦`) & `w795044626` (`如家酒店`)
        ([(-13195.04, 14411.73), (-13175.79, 14364.55), (-13164.90, 14359.89), (-13144.20, 14374.32), (-13170.09, 14428.23)], 21.5, 6, "campus_grey"),
        ([(-13155.68, 14439.82), (-13148.20, 14424.27), (-13098.79, 14447.84), (-13106.26, 14463.37)], 19.0, 5, "campus_beige"),
        # 4th-to-5th St east-of-Information-Rd & Chuangye Rd blocks (`w915670819`, `w915670816`, `w915670817`, `w915670818`)
        ([(-13113.37, 14231.12), (-13095.05, 14190.99), (-13054.73, 14208.09), (-13072.15, 14248.00)], 22.0, 6, "campus_beige"),
        ([(-13072.38, 14142.43), (-13060.92, 14119.17), (-13032.29, 14131.02), (-13017.17, 14096.14), (-12957.2, 14122.4), (-13011.91, 14168.65)], 22.0, 6, "campus_grey"),
        ([(-13037.3, 14201.9), (-13029.8, 14184.2), (-12997.3, 14198.7), (-13005.7, 14216.1)], 21.5, 6, "campus_terra"),
        ([(-13059.0, 14250.3), (-13051.4, 14232.5), (-13018.9, 14247.1), (-13027.4, 14264.4)], 21.5, 6, "campus_beige"),
        # West of Information Rd (4th to 5th St: `w795049108`, `w795049278`, `w915293669`, `w915293657`)
        ([(-13233.37, 14070.34), (-13212.50, 14022.80), (-13145.15, 14052.10), (-13131.00, 14097.39), (-13165.0, 14112.0)], 23.0, 6, "campus_grey"),
        ([(-13256.82, 14127.70), (-13242.84, 14097.05), (-13180.85, 14125.07), (-13158.16, 14137.80), (-13185.04, 14196.71)], 22.5, 6, "campus_beige"),
        ([(-13239.80, 14249.92), (-13215.19, 14198.38), (-13189.81, 14210.76), (-13207.58, 14254.97)], 21.0, 6, "campus_grey"),
        ([(-13311.23, 14345.90), (-13292.83, 14303.33), (-13256.16, 14320.25), (-13246.51, 14347.54), (-13262.84, 14383.67), (-13303.08, 14367.44)], 22.0, 6, "campus_beige"),
        # 5th to 8th St Office Street-Wall along Information Rd & Chuangye Rd (`六至八街沿线办公楼退距`!):
        # East of Information Rd (`w915293662`, `w915293661`, 6th-7th St R&D blocks)
        ([(-13191.6, 14474.7), (-13184.7, 14457.4), (-13142.1, 14476.0), (-13150.5, 14492.5)], 21.5, 6, "campus_terra"),
        ([(-13226.2, 14493.7), (-13215.3, 14485.0), (-13147.8, 14514.0), (-13156.5, 14531.0)], 28.0, 8, "campus_grey"),
        ([(-13296.0, 14636.0), (-13278.0, 14602.0), (-13188.0, 14642.0), (-13204.0, 14678.0)], 25.0, 7, "campus_beige"),
        ([(-13364.0, 14786.0), (-13344.0, 14742.0), (-13242.0, 14786.0), (-13262.0, 14830.0)], 28.0, 8, "campus_grey"),
        ([(-13448.0, 14956.0), (-13426.0, 14908.0), (-13328.0, 14950.0), (-13348.0, 14996.0)], 26.0, 7, "campus_terra"),
        # West of Information Rd (`w590719388`, `w590719389`, `w911133304`, `w910718289` 许继集团, `w795041771` 华为大厦, 8th St corner)
        ([(-13331.4, 14463.2), (-13296.7, 14389.8), (-13271.6, 14401.3), (-13307.5, 14475.1)], 22.0, 6, "campus_grey"),
        ([(-13394.4, 14430.3), (-13381.6, 14404.9), (-13317.1, 14433.0), (-13329.2, 14459.3)], 19.0, 5, "campus_beige"),
        ([(-13361.7, 14538.6), (-13341.6, 14492.5), (-13328.5, 14497.5), (-13348.4, 14544.9)], 22.0, 6, "campus_terra"),
        ([(-13444.3, 14713.3), (-13416.4, 14654.2), (-13382.0, 14670.0), (-13410.0, 14728.0)], 28.5, 8, "campus_grey"),
        ([(-13544.7, 14772.9), (-13524.1, 14724.3), (-13434.3, 14755.8), (-13452.0, 14802.0)], 21.0, 6, "campus_beige"),
        ([(-13548.0, 14986.0), (-13524.0, 14932.0), (-13478.0, 14952.0), (-13502.0, 14998.0)], 28.5, 8, "campus_grey"),
        # North 2.5 m cap of `w915293671` (`金融科贸大厦` crossing Y = 14000 from H01!)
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
        _emit_poly(root, poly.buffer(0.12), z_h, z_h + 0.65, p["cream_trim"], clip_box=sbox(-13999.6, 14000.1, -13000.15, 14999.7))


def build_landmark(ir, root) -> None:
    p = landmark_palette(ir)
    _build_gaoli_2000_building(root, p)
    _build_campus_gate_complex(root, p)
    _build_south_and_surrounding_campus_blocks(root, p)
