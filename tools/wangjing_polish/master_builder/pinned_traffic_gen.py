"""Generate Exact Pinned High-Poly Wheeled GLB Vehicle, Bus, Courier & Pedestrian Fleet
(`outputs/wangjing_polish/rev_04_polish/pinned_traffic.json`) for UE 5.9 HISM Instancing.

Populates rich, multi-view calibrated 3-LOD wheeled GLB vehicles (`family-sedan`, `suv`,
`hatchback`, `estate-car`, `jing-taxi`, `city-bus`, `delivery-van`, `courier`, `commuter`,
`city-bicycle`, `delivery-scooter`, `casual-walker`, `hiker`) across ALL 8 Greater Wangjing
sub-districts (`wj-huacai`, `wj-greenland`, `wj-soho`, `wj`, `syq-ikea`, `jingmi`, `art798`, `art751`),
with automatic >= 4.85 m OBB camera-clearance protection around every street camera `eye`!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = REPO_ROOT / "outputs" / "wangjing_polish" / "rev_04_polish"
CAMERAS_JSON = REPO_ROOT / "outputs" / "wangjing_polish" / "cameras.json"

PAINTS = ["e4e4e0", "2c3540", "bcbfc2", "556879", "28282f", "888e95", "edeae5", "273e5d", "6e2628"]
MODELS = ["family-sedan", "suv", "hatchback", "estate-car"]

# Approximate half-extents (half_len_m, half_wid_m) for OBB camera-clearance guard
MODEL_HALF_EXTENTS: Dict[str, Tuple[float, float]] = {
    "city-bus": (6.15, 1.32),
    "delivery-van": (2.65, 1.05),
    "suv": (2.42, 1.00),
    "estate-car": (2.40, 0.98),
    "family-sedan": (2.36, 0.96),
    "jing-taxi": (2.32, 0.95),
    "hatchback": (2.15, 0.94),
    "courier": (0.95, 0.45),
    "commuter": (0.90, 0.40),
    "delivery-scooter": (0.92, 0.42),
    "city-bicycle": (0.88, 0.36),
    "casual-walker": (0.40, 0.40),
    "hiker": (0.42, 0.42),
    "road-worker": (0.40, 0.40),
    "dog-walker": (0.55, 0.45),
}


def _l2w(origin: Tuple[float, float], rot_deg: float, lx: float, ly: float) -> Tuple[float, float]:
    r = math.radians(rot_deg)
    cr, sr = math.cos(r), math.sin(r)
    return (origin[0] + cr * lx - sr * ly, origin[1] + sr * lx + cr * ly)


def _load_street_camera_eyes() -> List[Tuple[float, float, float, str]]:
    if not CAMERAS_JSON.is_file():
        return []
    data = json.loads(CAMERAS_JSON.read_bytes())
    eyes: List[Tuple[float, float, float, str]] = []
    for p in data.get("parcels", []):
        for v in p.get("views", []):
            eye = v.get("eye", [0.0, 0.0, 999.0])
            if float(eye[2]) < 35.0:
                eyes.append((float(eye[0]), float(eye[1]), float(eye[2]), f"{p['id']}/{v['id']}"))
    return eyes


def _obb_dist_2d(
    cx: float,
    cy: float,
    yaw_deg: float,
    hl: float,
    hw: float,
    ex: float,
    ey: float,
) -> float:
    dx, dy = ex - cx, ey - cy
    r = math.radians(yaw_deg)
    cr, sr = math.cos(r), math.sin(r)
    u = abs(cr * dx + sr * dy) - hl
    v = abs(-sr * dx + cr * dy) - hw
    return math.hypot(max(0.0, u), max(0.0, v))


def generate_pinned_traffic(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir if out_dir is not None else OUT_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    rng = Random(20270102)
    actors: List[Dict[str, Any]] = []
    cam_eyes = _load_street_camera_eyes()
    min_cam_clear_m = 4.90

    def is_cam_safe(model: str, x: float, y: float, yaw_deg: float) -> bool:
        hl, hw = MODEL_HALF_EXTENTS.get(model, (2.40, 1.00))
        for ex, ey, _ez, _cid in cam_eyes:
            if abs(ex - x) > 18.0 or abs(ey - y) > 18.0:
                continue
            if _obb_dist_2d(x, y, yaw_deg, hl, hw, ex, ey) < min_cam_clear_m:
                return False
        return True

    def add(
        model: str,
        x: float,
        y: float,
        z: float,
        yaw_deg: float,
        paint: str,
        cat: str = "parked_cars",
        pose: int = 0,
    ) -> bool:
        if not is_cam_safe(model, x, y, yaw_deg):
            return False
        role_map = {
            "parked_cars": "park_car",
            "parked_bikes": "park_bike",
            "pedestrians": "walker",
        }
        actors.append(
            {
                "id": f"TP_WJHero_{len(actors) + 1:03d}",
                "category": cat,
                "model": model,
                "role": role_map.get(cat, "flow"),
                "enu": [round(x, 3), round(y, 3), round(z, 3)],
                "yaw_deg": round(yaw_deg, 2),
                "paint": paint.lstrip("#").lower(),
                "pose": pose,
            }
        )
        return True

    def add_row(
        p0: Tuple[float, float],
        p1: Tuple[float, float],
        z: float,
        spacing: float = 6.6,
        skip_s: Sequence[Tuple[float, float]] = (),
        prob: float = 0.88,
    ) -> None:
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 5.0:
            return
        yaw_deg = math.degrees(math.atan2(dy, dx))
        s_pos = 2.5
        idx = 0
        while s_pos + 4.0 <= L:
            if not any(sa <= s_pos <= sb for sa, sb in skip_s) and rng.random() < prob:
                cx = p0[0] + (dx / L) * s_pos
                cy = p0[1] + (dy / L) * s_pos
                mdl = MODELS[(idx + rng.randrange(2)) % len(MODELS)]
                pnt = PAINTS[(idx * 3 + rng.randrange(3)) % len(PAINTS)]
                add(mdl, cx, cy, z, yaw_deg, pnt)
            s_pos += spacing
            idx += 1

    # =========================================================================
    # 1. WANGJING HUACAI CENTER (`wj-huacai` — `WJ_03_facade`, `C08-F/R/D`, `Est_WJ_03_axis`)
    # =========================================================================
    for yc in range(10944, 10986, 3):
        if not (10963 <= yc <= 10971) and rng.random() < 0.86:
            add(rng.choice(MODELS), 442.6, float(yc) + 0.4, 1.05, 0.0 if rng.random() < 0.72 else 180.0, rng.choice(PAINTS))
        if not (10953 <= yc <= 10972) and rng.random() < 0.84:
            add(rng.choice(MODELS), 455.6, float(yc) + 0.4, 1.05, 180.0 if rng.random() < 0.72 else 0.0, rng.choice(PAINTS))
    # East auxiliary service-road (`辅路`) parked cars & riders (`C08-F`, `C08-R`, `WJ_03_facade`)
    add_row((428.8, 10886.0), (428.8, 10973.0), 0.01, spacing=6.8, prob=0.92)
    add_row((428.8, 10992.0), (428.8, 11050.0), 0.01, spacing=7.0, prob=0.88)
    add("family-sedan", 428.5, 10977.2, 0.01, 90.0, "edeae5")
    # Main carriageway buses, taxis & sedans (`WJ_03_facade`, `C08-F`, `C08-R`, `Est_WJ_03_axis`)
    add("city-bus", 418.4, 10923.5, 0.01, 90.0, "297ab3", cat="buses")
    add("family-sedan", 414.1, 10954.0, 0.01, 90.0, "28282f", cat="passenger_cars")
    add("suv", 411.5, 10972.0, 0.01, 90.0, "e4e4e0", cat="passenger_cars")
    add("jing-taxi", 415.8, 10904.0, 0.01, 90.0, "d8a128", cat="passenger_cars")
    add("family-sedan", 399.6, 10922.0, 0.01, -90.0, "bcbfc2", cat="passenger_cars")
    add("suv", 394.8, 10966.0, 0.01, -90.0, "2c3540", cat="passenger_cars")
    add("estate-car", 394.8, 11036.0, 0.01, -90.0, "e4e4e0", cat="passenger_cars")
    # `Est_WJ_03_axis` (`413.8, 11080.2` northbound) intersection traffic
    add("delivery-van", 411.6, 11104.0, 0.01, 90.0, "edeae5", cat="passenger_cars")
    add("city-bus", 397.2, 11116.0, 0.01, -90.0, "2e7d47", cat="buses")
    add("family-sedan", 415.8, 11118.0, 0.01, 90.0, "28282f", cat="passenger_cars")
    add("courier", 426.4, 10962.0, 0.01, 90.0, "297ab3", cat="couriers", pose=1)
    for px_w, py_w, pw_yaw, pw_col, pw_pose in (
        (463.2, 10960.5, 95.0, "8c2828", 0),
        (462.6, 10971.0, -85.0, "2c3e50", 2),
        (435.0, 10967.5, 12.0, "d8a128", 1),
    ):
        add("casual-walker", px_w, py_w, 1.06, pw_yaw, pw_col, cat="pedestrians", pose=pw_pose)

    # =========================================================================
    # 2. WANGJING GREENLAND CENTER & HONGTAI EAST ST (`wj-greenland`, `origin=(2051.3, 9715.3)`, `rot=-43.09`)
    # =========================================================================
    gl_org, gl_rot = (2051.3, 9715.3), -43.09
    add_row(_l2w(gl_org, gl_rot, 138.0, 15.1), _l2w(gl_org, gl_rot, 10.0, 15.1), 0.01, spacing=6.2, prob=0.95)
    add_row(_l2w(gl_org, gl_rot, 8.0, -4.6), _l2w(gl_org, gl_rot, 168.0, -4.6), 0.01, spacing=6.5, prob=0.94)
    for lx_g, ly_g, mdl_g, pnt_g, dir_g, cat_g in (
        (13.8, -1.8, "courier", "297ab3", 1.0, "couriers"),
        (26.5, 1.6, "family-sedan", "edeae5", 1.0, "passenger_cars"),
        (48.0, -1.6, "suv", "28282f", 1.0, "passenger_cars"),
        (68.0, 1.8, "family-sedan", "2c3540", 1.0, "passenger_cars"),
        (94.0, 1.6, "jing-taxi", "d8a128", 1.0, "passenger_cars"),
        (44.0, 5.6, "estate-car", "e4e4e0", -1.0, "passenger_cars"),
        (82.0, 8.8, "suv", "556879", -1.0, "passenger_cars"),
        (118.0, 5.6, "city-bus", "297ab3", -1.0, "buses"),
    ):
        gx_w, gy_w = _l2w(gl_org, gl_rot, lx_g, ly_g)
        add(mdl_g, gx_w, gy_w, 0.01, gl_rot if dir_g > 0 else (gl_rot + 180.0), pnt_g, cat=cat_g, pose=2 if mdl_g == "courier" else 0)

    # =========================================================================
    # 3. WANGJING SOHO & FUTONG EAST AVE (`wj-soho`, `origin=(1788.0, 9372.6)`, `rot=22.37`)
    # =========================================================================
    so_org, so_rot = (1788.0, 9372.6), 22.37
    # Note: in `soho_st` (`rot=22.37`), `+Y` = NW (`112.37` math CCW = `337.63` heading), `-Y` = SE (`-67.63` math CCW = `157.63` heading `WJ_01_axis`!)
    yaw_nw = so_rot + 90.0
    yaw_se = so_rot - 90.0
    # West curbside parked luxury sedans/SUVs in front of Wangjing SOHO (`WJ_01_facade`, `C06-F`)
    add_row(_l2w(so_org, so_rot, -10.8, 42.0), _l2w(so_org, so_rot, -10.8, -82.0), 0.01, spacing=7.0, prob=0.92)
    # East curbside continuous parked car row on left side of `WJ_01_axis`!
    add_row(_l2w(so_org, so_rot, 17.1, -168.0), _l2w(so_org, so_rot, 17.1, -108.0), 0.01, spacing=6.4, prob=0.94)
    add_row(_l2w(so_org, so_rot, 17.1, -82.0), _l2w(so_org, so_rot, 17.1, 45.0), 0.01, spacing=6.2, prob=0.95)
    # `Ref_WJ_01_axis`: signature maroon/dark-red Beijing transit bus on right + red sedan ahead + oncoming CBD traffic!
    for lx_s, ly_s, mdl_s, pnt_s, yw_s, cat_s in (
        (-3.1, -20.5, "city-bus", "8c2428", yaw_se, "buses"),
        (-0.8, -36.5, "family-sedan", "9e2a2b", yaw_se, "passenger_cars"),
        (-4.6, -54.0, "suv", "28282f", yaw_se, "passenger_cars"),
        (-1.1, -74.0, "estate-car", "e4e4e0", yaw_se, "passenger_cars"),
        (5.9, -32.0, "family-sedan", "edeae5", yaw_nw, "passenger_cars"),
        (9.4, -48.0, "jing-taxi", "d8a128", yaw_nw, "passenger_cars"),
        (5.9, -68.0, "suv", "2c3540", yaw_nw, "passenger_cars"),
        (9.4, -118.0, "city-bus", "297ab3", yaw_nw, "buses"),
        # `WJ_01_facade` & `Est_C06_F` foreground moving sedans
        (-4.6, 8.5, "family-sedan", "20242a", yaw_se, "passenger_cars"),
        (-8.1, -4.5, "suv", "282c34", yaw_se, "passenger_cars"),
        (5.8, 18.0, "jing-taxi", "d8a128", yaw_nw, "passenger_cars"),
        # `Est_C06_R` (`(-4.43, +71.60)` looking `250 deg` WSW across Fuan West × Futong East intersection!)
        (-13.4, 66.2, "estate-car", "edeae5", yaw_se + 12.0, "passenger_cars"),
        (-10.8, 58.2, "hatchback", "323842", yaw_se, "passenger_cars"),
        (-6.4, 53.5, "family-sedan", "242830", yaw_se, "passenger_cars"),
        (-18.2, 70.5, "suv", "bcbfc2", so_rot + 8.0, "passenger_cars"),
        (5.8, 98.0, "family-sedan", "e4e4e0", yaw_nw, "passenger_cars"),
    ):
        sx_w, sy_w = _l2w(so_org, so_rot, lx_s, ly_s)
        add(mdl_s, sx_w, sy_w, 0.01, yw_s, pnt_s, cat=cat_s)
    # Parked e-scooters & strolling pedestrians at SOHO north corner (`C06-R` bottom-left & `WJ_01_facade` plaza)
    for sc_y in (41.5, 43.2, 44.8, 46.5):
        bx_s, by_s = _l2w(so_org, so_rot, -13.6, sc_y)
        add("delivery-scooter", bx_s, by_s, 0.16, so_rot + 15.0, "297ab3" if int(sc_y) % 2 == 0 else "e5b524", cat="parked_bikes")
    for wx_l, wy_l, wyaw_l, wcol_l in ((-16.2, 6.0, yaw_nw, "2c3540"), (-15.8, 36.0, yaw_se, "8c2828"), (-15.4, 49.0, yaw_nw, "3b5998")):
        wx_p, wy_p = _l2w(so_org, so_rot, wx_l, wy_l)
        add("casual-walker", wx_p, wy_p, 0.16, wyaw_l, wcol_l, cat="pedestrians", pose=1)

    # =========================================================================
    # 4. WANGJING ST & KOREATOWN (`wj`, `origin=(908.5, 9661.8)`, `rot=50.57`)
    # =========================================================================
    wj_org, wj_rot = (908.5, 9661.8), 50.57
    wj_nw = wj_rot + 90.0
    wj_se = wj_rot - 90.0
    # Dense continuous curbside parked SUVs/MPVs/sedans along the 2F Koreatown retail strip (`WJ_04_facade`, `WJ_detail_03`, `C05-F`!)
    add_row(_l2w(wj_org, wj_rot, -13.15, -76.0), _l2w(wj_org, wj_rot, -13.15, 134.0), 0.01, spacing=5.75, prob=0.96)
    # Green-and-silver Beijing transit buses + lane traffic (`WJ_04_axis` & `C05-F`!)
    for lx_w, ly_w, mdl_w, pnt_w, yw_w, cat_w in (
        (3.45, 24.5, "city-bus", "3b8748", wj_nw, "buses"),
        (0.55, 42.0, "hatchback", "edeae5", wj_nw, "passenger_cars"),
        (3.40, 56.0, "suv", "2c3540", wj_nw, "passenger_cars"),
        (-3.55, 24.0, "family-sedan", "28282f", wj_se, "passenger_cars"),
        (-3.55, 51.5, "estate-car", "e4e4e0", wj_se, "passenger_cars"),
        (-3.55, 93.0, "city-bus", "3b8748", wj_se, "buses"),
        (-7.40, 84.0, "jing-taxi", "d8a128", wj_se, "passenger_cars"),
        (6.95, 20.5, "commuter", "297ab3", wj_nw, "cyclists"),
        (-11.8, 45.0, "courier", "e5b524", wj_se, "couriers"),
    ):
        wx_w, wy_w = _l2w(wj_org, wj_rot, lx_w, ly_w)
        add(mdl_w, wx_w, wy_w, 0.01, yw_w, pnt_w, cat=cat_w)

    # `Ref_WJ_04_bikelane` (`Futong West Ave`, `origin=(964.9, 9313.5)`, `rot=49.45`, `+X` = NE `40.55 deg` heading)
    ft_org, ft_rot = (964.9, 9313.5), 49.45
    for u_ft, v_ft, mdl_ft, pnt_ft, cat_ft in (
        (16.5, 9.2, "commuter", "2c3e50", "cyclists"),
        (28.0, 10.6, "courier", "e5b524", "couriers"),
        (24.0, -1.2, "family-sedan", "edeae5", "passenger_cars"),
        (42.0, -1.4, "jing-taxi", "d8a128", "passenger_cars"),
    ):
        fx_w, fy_w = _l2w(ft_org, ft_rot, u_ft, v_ft)
        add(mdl_ft, fx_w, fy_w, 0.01, ft_rot, pnt_ft, cat=cat_ft)

    # =========================================================================
    # 5. SIYUANQIAO & IKEA (`syq-ikea`, ring frame `origin=(-22.49, 7089.69)`, `rot=-42.0`)
    # =========================================================================
    syq_org, syq_rot = (-22.49, 7089.69), -42.0
    for lx_c, ly_c, mdl_c, pnt_c, dir_sgn, cat_c in (
        (-22.5, 9.2, "family-sedan", "28282f", 1.0, "passenger_cars"),
        (-10.5, 1.4, "suv", "8c2626", 1.0, "passenger_cars"),
        (-10.0, 13.8, "family-sedan", "e4e4e0", 1.0, "passenger_cars"),
        (12.0, 9.5, "delivery-van", "e2e2df", 1.0, "passenger_cars"),
        (15.0, 1.6, "estate-car", "bcbfc2", 1.0, "passenger_cars"),
        (-54.0, 9.2, "suv", "2c3540", 1.0, "passenger_cars"),
        (-66.0, 13.6, "family-sedan", "edeae5", 1.0, "passenger_cars"),
        (-36.0, 26.0, "jing-taxi", "d8a128", -1.0, "passenger_cars"),
        (-18.0, 36.8, "city-bus", "297ab3", -1.0, "buses"),
        (-62.0, 29.5, "family-sedan", "556879", -1.0, "passenger_cars"),
    ):
        wx_c, wy_c = _l2w(syq_org, syq_rot, lx_c, ly_c)
        add(mdl_c, wx_c, wy_c, 0.01, syq_rot if dir_sgn > 0 else (syq_rot + 180.0), pnt_c, cat=cat_c)
    add_row(_l2w(syq_org, syq_rot, -118.0, 127.0), _l2w(syq_org, syq_rot, -28.0, 127.0), 0.02, spacing=7.8, prob=0.85)

    # =========================================================================
    # 6. JINGMI RD G101 & AIRPORT EXPRESS VIADUCT (`jingmi`, `origin=(859.2, 7035.6)`, `rot=-40.23`)
    # =========================================================================
    jm_org, jm_rot = (859.2, 7035.6), -40.23
    jm_ne = jm_rot + 90.0
    jm_sw = jm_rot - 90.0
    for lx_j, ly_j, mdl_j, pnt_j, yw_j, cat_j in (
        (-3.35, 224.0, "family-sedan", "edeae5", jm_ne, "passenger_cars"),
        (0.15, 248.0, "suv", "2c3540", jm_ne, "passenger_cars"),
        (-3.40, 276.0, "family-sedan", "bcbfc2", jm_ne, "passenger_cars"),
        (-3.35, 174.5, "family-sedan", "e4e4e0", jm_ne, "passenger_cars"),
        (0.10, 134.0, "suv", "28282f", jm_ne, "passenger_cars"),
        (3.45, 102.0, "jing-taxi", "d8a128", jm_ne, "passenger_cars"),
        (-3.30, 38.0, "family-sedan", "edeae5", jm_ne, "passenger_cars"),
        (-10.8, 218.0, "suv", "28282f", jm_sw, "passenger_cars"),
        (-14.2, 246.0, "jing-taxi", "d8a128", jm_sw, "passenger_cars"),
        (-10.8, 176.0, "family-sedan", "556879", jm_sw, "passenger_cars"),
        (-14.2, 138.0, "city-bus", "297ab3", jm_sw, "buses"),
        (6.85, 205.5, "courier", "297ab3", jm_ne, "couriers"),
    ):
        jx_w, jy_w = _l2w(jm_org, jm_rot, lx_j, ly_j)
        add(mdl_j, jx_w, jy_w, 0.01, yw_j, pnt_j, cat=cat_j)
    for kb_j in range(5):
        bx_j, by_j = _l2w(jm_org, jm_rot, 9.55, 203.2 + kb_j * 1.05)
        add("city-bicycle", bx_j, by_j, 0.16, jm_ne + 20.0, "e5b524" if kb_j % 2 == 0 else "1d94c6", cat="parked_bikes")

    # =========================================================================
    # 7. 798 ART ZONE — JIUXIANQIAO NORTH RD, 798 RD UCCA & 706 N 1ST ST (`art798`)
    # =========================================================================
    # Sector C (`jx` origin = `(2894.0 - 235.2, 8257.0 + 204.6) = (2658.8, 8461.6)`, `rot = 181.40` -> `+U` West `268.6 deg`)
    jx_org, jx_rot = (2658.8, 8461.6), 181.40
    for u_jx, v_jx, mdl_jx, pnt_jx, yw_jx, cat_jx in (
        # Signature foreground-right yellow-and-blue Beijing taxi in `Ref_ART_01_axis`!
        (11.2, -1.65, "jing-taxi", "d8a128", jx_rot - 8.0, "passenger_cars"),
        (22.5, 1.35, "family-sedan", "7d2428", jx_rot, "passenger_cars"),
        (43.5, 1.45, "family-sedan", "edeae5", jx_rot, "passenger_cars"),
        (56.0, -1.45, "jing-taxi", "d8a128", jx_rot, "passenger_cars"),
        (74.0, 1.40, "suv", "2c3540", jx_rot, "passenger_cars"),
        # White SUV at left 798 North Gate (`ART_01_axis` left!)
        (23.6, 11.4, "suv", "edeae5", jx_rot, "parked_cars"),
        # Eastbound oncoming lane (`v = +5.6`)
        (46.5, 5.65, "family-sedan", "28282f", jx_rot + 180.0, "passenger_cars"),
        (68.0, 5.65, "estate-car", "e4e4e0", jx_rot + 180.0, "passenger_cars"),
        # North segregated slow/bike lane cyclist (`ART_01_axis` right!)
        (18.5, -9.4, "commuter", "8c2828", jx_rot, "cyclists"),
    ):
        ax_w, ay_w = _l2w(jx_org, jx_rot, u_jx, v_jx)
        add(mdl_jx, ax_w, ay_w, 0.01, yw_jx, pnt_jx, cat=cat_jx)

    # Sector B (`uc` 798 Rd UCCA gallery walk, `origin=(2793.7, 8056.9)`, `rot=178.37`)
    uc_org, uc_rot = (2793.7, 8056.9), 178.37
    for u_uc, v_uc, z_uc, mdl_uc, pnt_uc, yw_uc, cat_uc, ps_uc in (
        (31.2, 3.85, 0.16, "casual-walker", "d6cfc2", uc_rot + 180.0, "pedestrians", 0),
        (29.8, 4.25, 0.16, "casual-walker", "3b5998", uc_rot + 180.0, "pedestrians", 2),
        (25.4, 3.70, 0.16, "hiker", "2c3540", uc_rot, "pedestrians", 1),
        (19.6, 4.05, 0.16, "casual-walker", "8c2828", uc_rot + 180.0, "pedestrians", 3),
        (14.8, 3.80, 0.16, "casual-walker", "556879", uc_rot, "pedestrians", 0),
        (30.4, -3.95, 0.16, "casual-walker", "2f4f4f", uc_rot + 80.0, "pedestrians", 2),
        (22.5, -4.15, 0.16, "hiker", "a85d0d", uc_rot + 180.0, "pedestrians", 1),
        (16.2, -4.05, 0.16, "casual-walker", "28282f", uc_rot, "pedestrians", 0),
        (20.5, 1.15, 0.01, "commuter", "297ab3", uc_rot + 180.0, "cyclists", 0),
        (-16.5, -0.85, 0.01, "jing-taxi", "d8a128", uc_rot + 180.0, "passenger_cars", 0),
    ):
        ux_w, uy_w = _l2w(uc_org, uc_rot, u_uc, v_uc)
        add(mdl_uc, ux_w, uy_w, z_uc, yw_uc, pnt_uc, cat=cat_uc, pose=ps_uc)

    # Sector A (`706 North 1st St`, `origin=(2894.0, 8257.0)`)
    for lx_a, ly_a, z_a, mdl_a, pnt_a, yw_a, cat_a in (
        (-18.5, -8.4, 0.01, "suv", "edeae5", 0.0, "parked_cars"),
        (24.0, -8.4, 0.01, "family-sedan", "28282f", 0.0, "parked_cars"),
        (-7.5, 13.5, 0.35, "casual-walker", "8c2828", -90.0, "pedestrians"),
        (2.4, 24.5, 0.01, "hiker", "2c3540", -90.0, "pedestrians"),
    ):
        add(mdl_a, 2894.0 + lx_a, 8257.0 + ly_a, z_a, yw_a, pnt_a, cat=cat_a)

    # =========================================================================
    # 8. 751 D·PARK — 751 NORTH RD (`art751`, `origin=(3145.0, 8278.0)`, `rot=0.0`)
    # =========================================================================
    for lx_7, ly_7, z_7, mdl_7, pnt_7, yw_7, cat_7 in (
        (47.5, 1.65, 0.01, "family-sedan", "223a5e", 180.0, "passenger_cars"),
        (88.0, -1.62, 0.01, "suv", "edeae5", 0.0, "passenger_cars"),
        (12.8, 7.25, 0.16, "family-sedan", "242830", 0.0, "parked_cars"),
        (-4.5, 6.20, 0.16, "delivery-van", "edeae5", 6.0, "parked_cars"),
        (-11.8, 6.10, 0.16, "suv", "556879", 10.0, "parked_cars"),
        (23.5, -5.65, 0.16, "casual-walker", "28282f", 0.0, "pedestrians"),
        (54.0, -5.25, 0.16, "hiker", "8c2828", 180.0, "pedestrians"),
    ):
        add(mdl_7, 3145.0 + lx_7, 8278.0 + ly_7, z_7, yw_7, pnt_7, cat=cat_7)

    out_file = dest_dir / "pinned_traffic.json"
    out_file.write_text(json.dumps(actors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[PINNED TRAFFIC OK] Wrote {len(actors)} high-poly wheeled GLB actors -> {out_file}")
    return out_file


if __name__ == "__main__":
    generate_pinned_traffic()
