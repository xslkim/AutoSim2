"""Layer 5 of Greater Guomao (`BeijingGuomao`, `rev_03_polish`) Reconstruction:
High-Poly Wheeled GLB Vehicle, Beijing Taxi, City Bus, Courier, Parked Curbside Cars & Pedestrian Fleet
(`outputs/guomao_polish/rev_03_polish/pinned_traffic.json`) for UE 5.9 HISM Instancing.

Covers ALL 5 co-loaded districts in `BeijingGuomao.yaml`:
  1. `guomao-cbd-master` (Core CBD `GM-01..10`, `GM-05-R` Jinhe East Rd black executive sedan,
     `SV03` overpass queue, `SV09` The Place plaza walkers, `SV11` Wanda Jianguo, `SV15` Tonghui River,
     `SV13/14/19` East 3rd Ring & Dongdaqiao, `SV21` Beijing SKP & Xidawang Rd)
  2. `joy-pilot-master` (`Chaoyang Joy City` / Chaoyang North Rd / Qingnian Rd `E11_*`, `C10-*`)
  3. `jinchan-master` (`Jinchan West Rd` / `Happy Valley` / `Houfeng Bridge` / `Fuli Youyicheng` `E14_*`, `C13-*`, `C14-*`)
  4. `guangqu` (`Guangqu Viaduct` & `Baiziwan Today Art Museum` `E13_*`)
  5. `gaobeidian` (`Jingtong Expressway` & `Gaobeidian Classical Archway` `E12_*`)

Strictly enforces >= 8.0m clearance for vehicles (>= 6.5m for walkers) around every `cameras.json` eye!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "outputs" / "guomao_polish"
OUT_DIR = OUT_ROOT / "rev_03_polish"

PAINTS = ["24262c", "e4e4e0", "bcbfc2", "2c3540", "556879", "888e95", "edeae5", "273e5d", "8a282c"]
MODELS = ["family-sedan", "suv", "hatchback", "estate-car"]
WALKERS = ["casual-walker", "hiker", "dog-walker"]


def generate_pinned_traffic(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir if out_dir is not None else OUT_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    rng = Random(20270303)

    cam_eyes: List[Tuple[float, float]] = []
    cam_json = OUT_ROOT / "cameras.json"
    if cam_json.is_file():
        spec = json.loads(cam_json.read_text(encoding="utf-8"))
        for p in spec.get("parcels", []):
            for v in p.get("views", []):
                e = v.get("eye", [0, 0, 0])
                if float(e[2]) < 25.0:
                    cam_eyes.append((float(e[0]), float(e[1])))

    actors: List[Dict[str, Any]] = []
    occupied: List[Tuple[float, float, float]] = []

    def safe(x: float, y: float, min_cam_r: float = 8.2, self_r: float = 2.4) -> bool:
        if any(math.hypot(x - cx, y - cy) < min_cam_r for cx, cy in cam_eyes):
            return False
        for ox, oy, orad in occupied:
            if (x - ox) ** 2 + (y - oy) ** 2 < (self_r + orad) ** 2:
                return False
        occupied.append((x, y, self_r))
        return True

    def add(
        model: str,
        x: float,
        y: float,
        z: float,
        yaw_deg: float,
        paint: str,
        cat: str = "passenger_cars",
        pose: int = 0,
    ) -> None:
        is_ped = cat == "pedestrians"
        is_2w = cat in ("couriers", "cyclists", "parked_two_wheelers")
        min_cam = 6.6 if is_ped else (7.4 if is_2w else 8.4)
        self_r = 0.65 if is_ped else (1.1 if is_2w else (5.5 if model == "city-bus" else 2.45))
        if not safe(x, y, min_cam_r=min_cam, self_r=self_r):
            return
        clean_paint = paint.lstrip("#").lower()
        if clean_paint == "ffffff":
            clean_paint = "edeae5"
        role = "walk" if is_ped else ("park_car" if cat == "parked_cars" else ("bike_flow" if is_2w else "flow"))
        actors.append(
            {
                "id": f"TP_GM03_{len(actors) + 1:04d}",
                "category": cat,
                "model": model,
                "role": role,
                "enu": [round(x, 3), round(y, 3), round(z, 3)],
                "yaw_deg": round(yaw_deg, 2),
                "paint": clean_paint,
                "pose": int(pose),
            }
        )

    def add_flow_lane(
        p0: Tuple[float, float],
        p1: Tuple[float, float],
        z: float = 0.01,
        spacing: float = 19.0,
        prob: float = 0.80,
        with_bus: bool = False,
    ) -> None:
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 12.0:
            return
        yaw_deg = math.degrees(math.atan2(dy, dx))
        s_pos = 8.0
        idx = 0
        while s_pos + 6.0 <= L:
            if rng.random() < prob:
                cx = p0[0] + (dx / L) * s_pos
                cy = p0[1] + (dy / L) * s_pos
                if with_bus and idx == 2:
                    add("city-bus", cx, cy, z, yaw_deg, "297ab3", cat="buses")
                elif idx % 6 == 4:
                    add("jing-taxi", cx, cy, z, yaw_deg, "d8a128", cat="taxis")
                else:
                    mdl = MODELS[(idx + rng.randrange(2)) % len(MODELS)]
                    pnt = PAINTS[(idx * 3 + rng.randrange(3)) % len(PAINTS)]
                    add(mdl, cx, cy, z, yaw_deg, pnt, cat="passenger_cars")
            s_pos += spacing + rng.uniform(-3.0, 4.0)
            idx += 1

    # =========================================================================
    # 1. GUOMAO CBD CORE & FOUR-DIRECTION LANDMARKS (`guomao-cbd-master`)
    # =========================================================================
    # GM-02 & SV03 Guomao Bridge Underpass & Intersection
    add("family-sedan", -48.5, -416.2, 0.01, 138.0, "202228", cat="passenger_cars")
    add("suv", -53.2, -413.5, 0.01, 145.0, "edeae5", cat="passenger_cars")
    add_flow_lane((-240.0, -408.5), (65.0, -408.2), spacing=16.5, with_bus=True)
    add_flow_lane((-250.0, -392.0), (290.0, -390.0), spacing=18.0, with_bus=True)
    add_flow_lane((290.0, -378.0), (-250.0, -378.0), spacing=18.0, with_bus=True)

    # GM-03 East 3rd Ring North Service & Main Lanes
    add_flow_lane((-94.5, 465.0), (-92.5, 220.0), spacing=21.0)
    add_flow_lane((-98.5, 465.0), (-96.5, 220.0), spacing=24.0)
    add_flow_lane((-81.0, 470.0), (-79.5, 250.0), spacing=17.0)

    # GM-04 / GM-05 / GM-06 Guanghua Rd & Jinhe East Rd (`China Zun` Executive Sedans & Walkers!)
    add("family-sedan", 367.8, 166.5, 0.01, 91.0, "202228", cat="passenger_cars")   # GM-05-R hero black executive sedan!
    add("family-sedan", 368.1, 147.0, 0.01, 91.0, "bcbfc2", cat="passenger_cars")
    add("suv", 368.4, 128.0, 0.01, 91.0, "edeae5", cat="passenger_cars")
    add("family-sedan", 377.5, 152.0, 0.01, -89.0, "24262c", cat="passenger_cars")
    add("delivery-van", 252.5, 184.2, 0.01, 4.0, "e2e2df", cat="vans")
    for wx_z, wy_z, wyaw_z, wp_z in (
        (304.5, 158.0, 15.0, 2), (313.5, 156.5, -45.0, 5), (322.0, 159.5, 160.0, 9),
        (357.8, 138.0, 88.0, 3), (358.2, 146.5, -92.0, 7),
    ):
        add("casual-walker", wx_z, wy_z, 0.24, wyaw_z, "2c3540", cat="pedestrians", pose=wp_z)
    add_flow_lane((-25.0, 182.2), (555.0, 190.2), spacing=16.5)
    add_flow_lane((555.0, 193.5), (-25.0, 186.8), spacing=16.5)
    add_flow_lane((555.0, 196.6), (-25.0, 190.2), spacing=20.0, with_bus=True)

    # GM-07 / GM-08 / GM-10 Jianguo Rd Core & Dabeiyao East Footbridge
    add_flow_lane((40.0, -381.0), (510.0, -380.0), spacing=16.0, with_bus=True)
    add_flow_lane((40.0, -384.6), (510.0, -383.6), spacing=17.5)
    add_flow_lane((510.0, -369.0), (40.0, -368.0), spacing=16.0, with_bus=True)
    add_flow_lane((510.0, -365.4), (40.0, -364.4), spacing=18.5)
    add("family-sedan", 336.5, -372.4, 0.01, 0.0, "edeae5", cat="passenger_cars")
    add("family-sedan", 344.0, -382.5, 0.01, 0.0, "24262c", cat="passenger_cars")
    add_flow_lane((-420.0, -418.0), (-160.0, -419.0), spacing=22.0)
    add_flow_lane((-155.0, -374.0), (-435.0, -374.0), spacing=15.0, with_bus=True)

    # GM-09 Jianwai SOHO Jingheng St
    add("family-sedan", -636.5, -615.4, 0.01, -2.0, "24262c", cat="passenger_cars")
    add("jing-taxi", -596.0, -607.2, 0.01, 178.0, "d8a128", cat="taxis")
    add_flow_lane((-565.0, -612.8), (-435.0, -610.5), spacing=20.0)
    add_flow_lane((-435.0, -605.5), (-568.0, -607.8), spacing=21.0)

    # SV09 The Place SkyScreen Promenade Pedestrians (`z = 0.19m` on patterned granite plaza!)
    for pi_9, (px_9, py_9, pyaw_9) in enumerate((
        (-975.0, 513.5, 165.0),
        (-968.2, 509.5, 75.0),
        (-967.0, 508.6, 255.0),
        (-952.0, 515.8, 5.0),
        (-936.0, 512.4, 185.0),
        (-916.0, 518.2, 12.0),
        (-892.0, 514.6, 190.0),
    )):
        add(WALKERS[pi_9 % len(WALKERS)], px_9, py_9, 0.19, pyaw_9, "2c3540", cat="pedestrians", pose=(pi_9 * 3) % 16)

    # SV11 Wanda Plaza & Gemdale Jianguo Rd Traffic + Plaza Walkers
    add_flow_lane((560.0, -365.0), (1180.0, -367.0), spacing=17.5, with_bus=True)
    add_flow_lane((1180.0, -388.0), (560.0, -386.0), spacing=18.5, with_bus=True)
    add_flow_lane((650.0, -345.0), (1090.0, -345.0), spacing=22.0)
    add("casual-walker", 662.5, -317.8, 0.17, 25.0, "24262c", cat="pedestrians", pose=4)
    add("hiker", 671.0, -315.6, 0.17, 95.0, "556879", cat="pedestrians", pose=11)

    # SV21 Beijing SKP & Xidawang Rd (`eye=[1274.5, -338.0]`) Hero White SUV, Black Luxury Sedans & Traffic!
    add("suv", 1285.2, -327.0, 0.01, 90.0, "edeae5", cat="passenger_cars")
    add("suv", 1284.8, -319.5, 0.01, 90.0, "e4e4e0", cat="passenger_cars")
    add("family-sedan", 1296.5, -312.0, 0.01, 89.0, "202228", cat="passenger_cars")
    add("family-sedan", 1294.0, -294.0, 0.01, 90.0, "bcbfc2", cat="passenger_cars")
    add("suv", 1288.5, -278.0, 0.01, 90.0, "556879", cat="passenger_cars")
    add("courier", 1293.0, -303.0, 0.01, 90.0, "297ab3", cat="couriers")
    add_flow_lane((1286.0, -260.0), (1285.5, -130.0), spacing=18.5)
    add_flow_lane((1274.2, -130.0), (1274.5, -315.0), spacing=20.0, with_bus=True)
    add_flow_lane((1315.0, -368.0), (1640.0, -370.0), spacing=18.5, with_bus=True)

    # SV15 Tonghui River Promenade Parked Sedan (`64m` ahead on right curb!)
    add("family-sedan", 131.5, -867.6, 0.01, 21.5, "202228", cat="parked_cars")

    # SV13 / SV14 / SV19 Hujialou, WFC & Parkview Green (Dongdaqiao Rd)
    add("jing-taxi", -72.5, 790.0, 0.01, 102.0, "d8a128", cat="taxis")
    add("suv", -75.2, 796.5, 0.01, 98.0, "202228", cat="passenger_cars")
    add("family-sedan", -78.5, 804.0, 0.01, 96.0, "edeae5", cat="passenger_cars")
    add_flow_lane((-81.0, 815.0), (-86.0, 960.0), spacing=18.0, with_bus=True)
    add("family-sedan", -278.0, 720.5, 0.01, 28.0, "edeae5", cat="passenger_cars")
    add("city-bus", -1059.5, 788.0, 0.01, -92.0, "297ab3", cat="buses")
    add("hatchback", -1057.2, 798.5, 0.01, -92.0, "8a282c", cat="passenger_cars")
    add_flow_lane((-1049.5, 790.0), (-1048.0, 920.0), spacing=20.0)

    # =========================================================================
    # 2. CHAOYANG JOY CITY (`joy-pilot-master`: `E in [4100..5550], N in [750..2050]`)
    # =========================================================================
    # C10-DY-F (`eye=[4597.4, 1255.8]`) Hero Queue approaching Qingnian Rd
    add("hatchback", 4611.0, 1261.8, 0.01, 5.0, "edeae5", cat="passenger_cars")
    add("suv", 4618.5, 1259.6, 0.01, 5.0, "202228", cat="passenger_cars")
    add("estate-car", 4625.0, 1263.2, 0.01, 5.0, "888e95", cat="passenger_cars")
    add("family-sedan", 4628.5, 1256.2, 0.01, 5.0, "edeae5", cat="passenger_cars")
    add("jing-taxi", 4636.0, 1257.0, 0.01, 5.0, "d8a128", cat="taxis")
    # C10-QN-F (`eye=[4665.4, 1266.9]`) White Sedans crossing Qingnian Rd intersection toward Joy City
    add("family-sedan", 4678.5, 1273.5, 0.01, 8.0, "edeae5", cat="passenger_cars")
    add("family-sedan", 4689.0, 1278.5, 0.01, 9.0, "e4e4e0", cat="passenger_cars")
    add("family-sedan", 4695.0, 1274.8, 0.01, 9.0, "edeae5", cat="passenger_cars")
    # E11_axis (`eye=[4801.2, 1253.3]`) Restaurant-row parked cars & Chaoyang North Rd main flow to E=5500
    add("delivery-van", 4844.0, 1244.2, 0.01, 9.0, "bcbfc2", cat="parked_cars")
    add("family-sedan", 4856.5, 1245.5, 0.01, 9.0, "556879", cat="parked_cars")
    add("family-sedan", 4864.5, 1246.5, 0.01, 9.0, "edeae5", cat="parked_cars")
    add_flow_lane((4180.0, 1226.0), (4585.0, 1256.0), spacing=21.0, with_bus=True)
    add_flow_lane((4645.0, 1276.0), (4180.0, 1240.0), spacing=22.0)
    add_flow_lane((4735.0, 1272.0), (4965.0, 1308.0), spacing=19.0, with_bus=True)
    add_flow_lane((4965.0, 1322.0), (4735.0, 1286.0), spacing=20.0)
    add_flow_lane((5015.0, 1316.0), (5500.0, 1338.0), spacing=22.0, with_bus=True)
    add_flow_lane((5500.0, 1350.0), (5015.0, 1328.0), spacing=23.0)
    add_flow_lane((4705.0, 820.0), (4692.0, 1235.0), spacing=24.0)
    add_flow_lane((4680.0, 1320.0), (4665.0, 1850.0), spacing=25.0)

    # =========================================================================
    # 3. JINCHAN & FULI YOUYICHENG (`jinchan-master`: `E in [2750..3950], N in [-5850..-3550]`)
    # =========================================================================
    # E14_axis (`eye=[3199.96, -5047.75]`) Southbound White Van + North/South Flow
    add("delivery-van", 3202.8, -5025.0, 0.01, -90.0, "e2e2df", cat="vans")
    add_flow_lane((3212.0, -5780.0), (3212.0, -4915.0), spacing=22.0, with_bus=True)
    add_flow_lane((3202.0, -4915.0), (3202.0, -5780.0), spacing=22.0, with_bus=True)

    # C13-ZK-F (`eye=[3218.71, -5368.07]`) East Curbside Parked Cars (`X = 3225.2`)
    for py_zk, pnt_zk, mdl_zk in (
        (-5348.0, "24262c", "family-sedan"),
        (-5340.5, "8a282c", "hatchback"),
        (-5332.5, "edeae5", "family-sedan"),
        (-5324.0, "bcbfc2", "family-sedan"),
        (-5315.5, "8a282c", "hatchback"),
    ):
        add(mdl_zk, 3225.2, py_zk, 0.01, 90.0, pnt_zk, cat="parked_cars")

    # C13-CK-F (`eye=[3307.06, -5277.69]`, looking West `270°`) North & South Curbside Parked Sedans!
    for px_ck, py_ck, yaw_ck, pnt_ck in (
        (3294.0, -5271.8, 180.0, "202228"),
        (3285.5, -5271.8, 180.0, "edeae5"),
        (3276.5, -5271.8, 180.0, "888e95"),
        (3288.0, -5287.2, 0.0, "edeae5"),
        (3279.0, -5287.2, 0.0, "202228"),
        (3270.0, -5287.2, 0.0, "556879"),
    ):
        add("family-sedan", px_ck, py_ck, 0.01, yaw_ck, pnt_ck, cat="parked_cars")

    # C14-JB-F & C14-JB-R (`Y ≈ -4905..-4845`) Intersection Beijing Taxis & East Curbside Cars!
    add("jing-taxi", 3196.5, -4886.0, 0.01, -110.0, "d8a128", cat="taxis")
    add("jing-taxi", 3201.5, -4876.0, 0.01, -92.0, "d8a128", cat="taxis")
    add("jing-taxi", 3220.5, -4880.0, 0.01, 88.0, "d8a128", cat="taxis")
    add("family-sedan", 3225.0, -4868.0, 0.01, -90.0, "edeae5", cat="parked_cars")
    add("family-sedan", 3225.0, -4876.5, 0.01, -90.0, "202228", cat="parked_cars")

    # C14-HF-F & C14-FL-F (`Houfeng Bridge` elevated ramp cars & East service road walkers!)
    add("family-sedan", 3204.0, -4722.0, 1.05, 90.0, "bcbfc2", cat="passenger_cars")
    add("suv", 3212.5, -4712.0, 1.52, 90.0, "24262c", cat="passenger_cars")
    add("family-sedan", 3208.2, -4696.0, 2.38, 90.0, "edeae5", cat="passenger_cars")
    add("casual-walker", 3233.2, -4728.0, 0.16, 90.0, "8a282c", cat="pedestrians", pose=6)
    add("hiker", 3234.1, -4729.0, 0.16, 90.0, "556879", cat="pedestrians", pose=12)

    # C14-BD-F (`eye=[3257.47, -4262.29]`, looking South `188°`) Curbside Parked SUV, Micro-EV, Van & Sedans!
    add("suv", 3263.8, -4277.5, 0.01, -102.0, "edeae5", cat="parked_cars")
    add("hatchback", 3263.2, -4285.0, 0.01, -96.0, "e4e4e0", cat="parked_cars")
    add("delivery-van", 3262.4, -4293.8, 0.01, -95.0, "bcbfc2", cat="parked_cars")
    add("family-sedan", 3261.6, -4302.5, 0.01, -94.0, "24262c", cat="parked_cars")
    add("family-sedan", 3260.8, -4311.0, 0.01, -94.0, "556879", cat="parked_cars")
    add_flow_lane((3246.0, -4335.0), (3310.0, -4050.0), spacing=21.0)
    add_flow_lane((3300.0, -4050.0), (3238.0, -4335.0), spacing=22.0)
    add_flow_lane((3320.0, -4020.0), (3470.0, -3600.0), spacing=24.0, with_bus=True)

    # =========================================================================
    # 4. GUANGQU & GAOBEIDIAN (`guangqu` + `gaobeidian` co-loaded parcels)
    # =========================================================================
    add_flow_lane((3340.0, -2975.0), (3720.0, -2975.0), spacing=20.0, with_bus=True)
    add_flow_lane((3720.0, -2984.0), (3340.0, -2984.0), spacing=20.0)
    add("delivery-van", 3622.0, -2489.5, 0.01, -16.0, "edeae5", cat="vans")
    add_flow_lane((3540.0, -2482.0), (3760.0, -2525.0), spacing=21.0)

    add_flow_lane((5480.0, -1106.0), (5820.0, -1096.0), spacing=20.0, with_bus=True)
    add_flow_lane((5820.0, -1090.0), (5480.0, -1100.0), spacing=21.0)
    add("delivery-van", 5198.5, -1899.5, 0.01, 15.0, "edeae5", cat="parked_cars")
    add("family-sedan", 5207.5, -1898.2, 0.01, 10.0, "24262c", cat="parked_cars")

    out_file = dest_dir / "pinned_traffic.json"
    out_file.write_text(json.dumps(actors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[GUOMAO PINNED TRAFFIC OK] Wrote {len(actors)} high-poly wheeled GLB actors -> {out_file}")
    return out_file


if __name__ == "__main__":
    generate_pinned_traffic()
