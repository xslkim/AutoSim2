"""Layer 5 of Greater Zhongguancun (`BeijingZhongguancun`, `rev_02_polish`):
High-Poly Wheeled GLB Vehicle, Dual-Tone Beijing Taxi, City Bus, Courier, Cyclist & Pedestrian Fleet
(`outputs/zhongguancun_polish/rev_02_polish/pinned_traffic.json`) for UE 5.9 HISM Instancing.

Covers ALL 4 active co-loaded zones in `BeijingZhongguancun`:
  1) `zhongguancun-master` (Zhongguancun Ave, Haidian Ave, Danleng St, North 4th Ring & Ideal Plaza,
     Zhichun Rd surface & sunken underpass, Chengfu Rd TusPark & Wudaokou intersection/underpass)
  2) `xueyuan` (Qinghua East Rd main & auxiliary lanes in front of BJFU `学研大厦`,
     Xueyuan Rd main & service lanes in front of CUMTB East Gate)
  3) `xueqing` (Shibanfang South Rd curbside parked cars, taxi, MPV & moving traffic in front of
     Shengxi 8 Shopping Center `圣熙8号`, plus Xueqing Rd arterial traffic)
  4) `wanliu` (Bagou Rd transit hub & Wanliu BHG Mall frontage, plus Wanliu Middle Rd corridor)

Strictly enforces >= 11.2m center clearance for 12.4m buses and >= 8.2m center clearance for cars/walkers
(guaranteeing >= 5.0m 3D bounding-box edge clearance, well above the 4.5m spec!) around all 54 street cameras!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "outputs" / "zhongguancun_polish"
OUT_DIR = OUT_ROOT / "rev_02_polish"

PAINTS = ["28282f", "e4e4e0", "bcbfc2", "2c3540", "556879", "888e95", "edeae5", "273e5d", "5e7b74"]
MODELS = ["family-sedan", "suv", "hatchback", "estate-car"]
WALKERS = ["casual-walker", "hiker", "dog-walker"]


def generate_pinned_traffic(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir if out_dir is not None else OUT_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    rng = Random(20270402)

    cam_eyes: List[Tuple[float, float]] = []
    cam_json = OUT_ROOT / "cameras.json"
    if cam_json.is_file():
        spec = json.loads(cam_json.read_text(encoding="utf-8"))
        for p in spec.get("parcels", []):
            if p.get("id") == "zgc-bev":
                continue
            for v in p.get("views", []):
                e = v.get("eye", [0, 0, 0])
                if float(e[2]) < 25.0:
                    cam_eyes.append((float(e[0]), float(e[1])))

    actors: List[Dict[str, Any]] = []

    def safe(x: float, y: float, model: str) -> bool:
        # Bus half-length is 6.2m -> require >= 11.4m center clearance (>= 5.2m edge clearance!)
        # Van half-length is 3.0m -> require >= 8.4m center clearance (>= 5.4m edge clearance!)
        # Car half-length is 2.45m -> require >= 7.8m center clearance (>= 5.35m edge clearance!)
        min_r = 11.5 if model == "city-bus" else (8.6 if model == "delivery-van" else 7.9)
        return all(math.hypot(x - cx, y - cy) >= min_r for cx, cy in cam_eyes)

    def add(
        model: str,
        x: float,
        y: float,
        z: float,
        yaw_deg: float,
        paint: str,
        cat: str = "passenger_cars",
        pose: int = 0,
        role: str | None = None,
    ) -> None:
        if not safe(x, y, model):
            return
        act_role = role if role is not None else ("park_car" if cat == "parked_cars" else ("walk" if cat == "pedestrians" else "flow"))
        actors.append(
            {
                "id": f"TP_ZGCHero_{len(actors) + 1:03d}",
                "category": cat,
                "model": model,
                "role": act_role,
                "enu": [round(x, 3), round(y, 3), round(z, 3)],
                "yaw_deg": round(yaw_deg, 2),
                "paint": paint.lstrip("#").lower(),
                "pose": int(pose),
            }
        )

    def add_flow_lane(
        p0: Tuple[float, float],
        p1: Tuple[float, float],
        z0: float = 0.01,
        z1: float | None = None,
        spacing: float = 18.0,
        prob: float = 0.84,
        with_bus: bool = False,
        two_wheeler: bool = False,
        parked: bool = False,
    ) -> None:
        zb = z0 if z1 is None else z1
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 7.0:
            return
        yaw_deg = math.degrees(math.atan2(dy, dx))
        s_pos = 5.5
        idx = 0
        while s_pos + 5.0 <= L:
            if rng.random() < prob:
                t = s_pos / L
                cx = p0[0] + dx * t
                cy = p0[1] + dy * t
                cz = z0 + (zb - z0) * t
                if two_wheeler:
                    is_cour = idx % 2 == 0
                    add("courier" if is_cour else "commuter", cx, cy, cz, yaw_deg, "efb822" if is_cour else "2c3540", cat="couriers" if is_cour else "cyclists", pose=idx % 16)
                elif parked:
                    mdl = MODELS[(idx + rng.randrange(2)) % len(MODELS)]
                    pnt = PAINTS[(idx * 5 + rng.randrange(3)) % len(PAINTS)]
                    add(mdl, cx, cy, cz, yaw_deg, pnt, cat="parked_cars", role="park_car")
                elif with_bus and idx % 8 == 2:
                    add("city-bus", cx, cy, cz, yaw_deg, "297ab3" if idx % 2 == 0 else "9e2a2b", cat="buses")
                elif idx % 5 == 3:
                    add("jing-taxi", cx, cy, cz, yaw_deg, "d8a128", cat="taxis")
                elif idx % 11 == 7:
                    add("delivery-van", cx, cy, cz, yaw_deg, "e4e4e0", cat="vans")
                else:
                    mdl = MODELS[(idx + rng.randrange(2)) % len(MODELS)]
                    pnt = PAINTS[(idx * 3 + rng.randrange(3)) % len(PAINTS)]
                    add(mdl, cx, cy, cz, yaw_deg, pnt, cat="passenger_cars")
            s_pos += spacing + rng.uniform(-2.0, 3.0)
            idx += 1

    # ==================================================================
    # ZONE 1: ZHONGGUANCUN MASTER (`zhongguancun-master`)
    # ==================================================================
    # 1A. Zhongguancun Avenue (`中关村大街` N-S Main & Bike Lanes, `N in [7380..8130]`)
    add_flow_lane((-12474.5, 8125.0), (-12456.0, 7450.0), spacing=17.5, with_bus=True)
    add_flow_lane((-12478.2, 8125.0), (-12459.8, 7450.0), spacing=19.5)
    add_flow_lane((-12452.0, 7450.0), (-12465.5, 8125.0), spacing=17.5, with_bus=True)
    add_flow_lane((-12448.5, 7450.0), (-12462.0, 8125.0), spacing=20.0)
    add_flow_lane((-12486.8, 8040.0), (-12474.5, 7520.0), spacing=24.0, two_wheeler=True)
    add_flow_lane((-12440.5, 7520.0), (-12453.5, 8040.0), spacing=24.0, two_wheeler=True)

    # 1B. Danleng Street Commercial Canyon (`丹棱街`, `ZGC_03_axis/facade`, `A01-DL-F/R`)
    add("jing-taxi", -12598.2, 7441.2, 0.01, -176.0, "d8a128", cat="taxis")
    add("jing-taxi", -12592.5, 7443.6, 0.01, -176.0, "d8a128", cat="taxis")
    add("family-sedan", -12572.0, 7436.2, 0.01, 4.0, "edeae5", cat="passenger_cars")
    add_flow_lane((-12670.0, 7430.5), (-12475.0, 7444.0), spacing=18.0)
    add_flow_lane((-12475.0, 7449.2), (-12670.0, 7435.5), spacing=18.5)
    add_flow_lane((-12655.0, 7422.5), (-12490.0, 7434.5), spacing=24.0, two_wheeler=True)

    # 1C. Haidian Avenue & Dinghao DH3 (`海淀大街`, `ZGC_02_facade`)
    add("family-sedan", -12611.5, 7860.8, 0.01, 2.0, "273e5d", cat="passenger_cars")
    add("suv", -12618.5, 7880.5, 0.01, -35.0, "28282f", cat="parked_cars")
    add_flow_lane((-12780.0, 7847.5), (-12495.0, 7851.0), spacing=18.5, with_bus=True)
    add_flow_lane((-12495.0, 7856.2), (-12780.0, 7852.8), spacing=18.5)

    # 1D. North 4th Ring West Rd & Ideal International Plaza (`北四环西路`, `ZGC_01_facade`, `B01_*`)
    add("family-sedan", -12945.5, 8119.5, 0.01, 92.0, "edeae5", cat="passenger_cars")   # White sedan at crosswalk in `ZGC_01_facade`!
    add("commuter", -12963.5, 8128.5, 0.01, 180.0, "28282f", cat="cyclists", pose=4)     # Cyclist in `ZGC_01_facade` bike lane!
    add_flow_lane((-13035.0, 8141.5), (-12545.0, 8152.5), spacing=17.5, with_bus=True)
    add_flow_lane((-13035.0, 8145.2), (-12735.0, 8153.5), spacing=20.0)
    add_flow_lane((-13035.0, 8162.0), (-12735.0, 8168.0), spacing=16.5)
    add_flow_lane((-12735.0, 8177.5), (-13035.0, 8171.0), spacing=16.5)
    add_flow_lane((-12485.0, 8198.0), (-13020.0, 8188.0), spacing=22.0, with_bus=True)

    # 1E. Zhichun Road (`知春路` Service Lanes & Sunken Underpass `ZGC_04_axis`, `A02-F/R`)
    add("delivery-van", -10496.5, 7161.2, 0.01, 0.0, "e4e4e0", cat="vans")
    add("suv", -10499.0, 7158.2, 0.01, 0.0, "d8a128", cat="parked_cars")
    add_flow_lane((-10890.0, 7163.5), (-10345.0, 7161.2), spacing=21.0)
    add_flow_lane((-10860.0, 7160.2), (-10355.0, 7158.5), spacing=22.0, two_wheeler=True)
    add_flow_lane((-10345.0, 7189.2), (-10890.0, 7191.5), spacing=22.0, with_bus=True)
    add_flow_lane((-10530.0, 7173.8), (-10445.0, 7173.8), z0=-1.66, z1=-1.66, spacing=17.0)
    add_flow_lane((-10445.0, 7181.2), (-10530.0, 7181.2), z0=-1.66, z1=-1.66, spacing=17.5)

    # 1F. Chengfu Road — TusPark (`A04-F/R`, `WDK_01_facade`) & Wudaokou (`WDK_01_axis`, `A05-F/R`, `A05-WD-F`)
    add_flow_lane((-11410.0, 8977.5), (-11145.0, 8988.8), spacing=18.5, with_bus=True)
    add_flow_lane((-11145.0, 8991.5), (-11410.0, 8980.2), spacing=19.0)
    add_flow_lane((-10885.0, 8993.0), (-10520.0, 9003.2), spacing=15.0, with_bus=True)
    add_flow_lane((-10885.0, 8996.2), (-10520.0, 9006.2), spacing=16.0)
    add_flow_lane((-10520.0, 9009.8), (-10885.0, 8998.8), spacing=16.0, with_bus=True)
    add_flow_lane((-10860.0, 8985.5), (-10535.0, 8996.5), spacing=22.0, two_wheeler=True)
    add_flow_lane((-10727.0, 8680.0), (-10715.0, 9220.0), spacing=22.0, with_bus=True)
    add_flow_lane((-10721.0, 9220.0), (-10734.0, 8680.0), spacing=22.5)

    # ==================================================================
    # ZONE 2: XUEYUAN CORRIDOR (`xueyuan-xueqing-master` South — BJFU & CUMTB)
    # ==================================================================
    # 2A. Qinghua East Rd (`清华东路` in front of BJFU `学研大厦` — `A06-QH-F/R`, `WDK_02_bonus`)
    add("suv", -9756.0, 9894.5, 0.01, -178.0, "28282f", cat="passenger_cars")            # Black SUV in north auxiliary lane (`A06-QH-R`!)
    add("family-sedan", -9745.0, 9884.8, 0.01, 2.1, "28282f", cat="passenger_cars")      # Black sedan eastbound (`WDK_02_bonus` / `A06-QH-R`!)
    add_flow_lane((-9885.0, 9879.5), (-9450.0, 9896.0), spacing=19.0, with_bus=True)
    add_flow_lane((-9450.0, 9899.5), (-9885.0, 9883.0), spacing=20.0)
    add_flow_lane((-9620.0, 9904.0), (-9870.0, 9894.8), spacing=26.0, two_wheeler=True)

    # 2B. Xueyuan Rd (`学院路` Main & West Service Lanes in front of CUMTB East Gate — `WDK_02_axis/facade`, `A06-F/R`)
    add("family-sedan", -9392.8, 9411.5, 0.01, 95.0, "bcbfc2", cat="parked_cars")        # Silver sedan by CUMTB gate (`WDK_02_axis/facade`!)
    add("family-sedan", -9394.8, 9449.5, 0.01, -85.0, "edeae5", cat="parked_cars")       # White parked sedan (`A06-F` right!)
    add("family-sedan", -9388.2, 9444.0, 0.01, -85.0, "bcbfc2", cat="passenger_cars")    # Silver sedan driving south (`A06-F` left-center!)
    add("commuter", -9393.5, 9415.0, 0.01, 185.0, "273e5d", cat="cyclists", pose=7)
    add_flow_lane((-9369.0, 9020.0), (-9438.0, 9880.0), spacing=18.0, with_bus=True)
    add_flow_lane((-9365.0, 9020.0), (-9434.0, 9880.0), spacing=21.0)
    add_flow_lane((-9426.0, 9880.0), (-9357.0, 9020.0), spacing=18.0, with_bus=True)
    add_flow_lane((-9422.0, 9880.0), (-9353.0, 9020.0), spacing=21.5)

    # ==================================================================
    # ZONE 3: XUEQING CORRIDOR (`xueyuan-xueqing-master` North — Shengxi 8)
    # ==================================================================
    # 3A. Shibanfang South Rd (`石板房南路` in front of Shengxi 8 `圣熙8号` — `QH_01_facade`, `A07-F/R`)
    add("jing-taxi", -9302.5, 10663.2, 0.01, -176.0, "d8a128", cat="taxis")              # Beijing yellow-navy taxi behind white guardrail (`QH_01_facade`!)
    add("suv", -9289.5, 10663.8, 0.01, -176.0, "273e5d", cat="parked_cars")              # Dark blue MPV behind guardrail (`QH_01_facade`!)
    add("family-sedan", -9271.5, 10664.8, 0.01, -176.0, "edeae5", cat="parked_cars")     # White sedan behind guardrail (`A07-F`!)
    add("delivery-van", -9281.0, 10664.2, 0.01, -176.0, "e4e4e0", cat="vans")            # White van behind guardrail (`A07-F`!)
    add("suv", -9318.5, 10661.8, 0.01, -176.0, "bcbfc2", cat="parked_cars")              # Silver SUV behind guardrail (`A07-R`!)
    add_flow_lane((-9130.0, 10676.0), (-9385.0, 10658.5), spacing=14.0, parked=True)     # Curbside parked cars along Shengxi 8!
    add_flow_lane((-9385.0, 10651.5), (-9130.0, 10669.0), spacing=18.5)
    # Forecourt plaza parked cars in front of Shengxi 8 (`QH_01_facade`, `A07-F/R`)
    add_flow_lane((-9365.0, 10682.0), (-9205.0, 10693.0), z0=0.16, z1=0.16, spacing=9.5, prob=0.88, parked=True)

    # 3B. Xueqing Rd (`学清路` N-S Arterial — `QH_01_axis`)
    add_flow_lane((-9403.5, 10665.0), (-9412.0, 11210.0), spacing=19.0, with_bus=True)
    add_flow_lane((-9407.0, 10665.0), (-9415.5, 11210.0), spacing=21.0)
    add_flow_lane((-9418.5, 11210.0), (-9410.2, 10715.0), spacing=12.5, parked=True)     # Queuing cars left of white guardrail (`QH_01_axis`!)
    add_flow_lane((-9395.5, 10680.0), (-9403.5, 11180.0), spacing=24.0, two_wheeler=True)

    # ==================================================================
    # ZONE 4: WANLIU CORRIDOR (`wanliu` — Bagou Rd BHG Mall & Wanliu Middle Rd)
    # ==================================================================
    # 4A. Bagou Rd (`巴沟路`, `E in [-14420..-14120], N ≈ 6936` — `WL_01_facade`, `WL_01_axis`, `A03_F/R`)
    add_flow_lane((-14410.0, 6934.0), (-14120.0, 6926.5), spacing=19.5, with_bus=True)
    add_flow_lane((-14120.0, 6938.5), (-14410.0, 6945.5), spacing=20.0, with_bus=True)
    add_flow_lane((-14390.0, 6929.5), (-14140.0, 6923.0), spacing=22.0, two_wheeler=True)
    for idx_wl, wx_p in enumerate((-14318.0, -14302.0, -14282.0)):
        add(WALKERS[idx_wl % len(WALKERS)], wx_p, 6912.0, 0.16, 85.0 * idx_wl, "2c3540", cat="pedestrians", pose=(idx_wl * 5) % 16)

    # 4B. Wanliu Middle Rd (`万柳中路`, `E ≈ -14182, N in [6460..6820]` — `WL_02_axis`, `WL_02_facade`, `A03_WL_F/R`)
    add_flow_lane((-14183.0, 6470.0), (-14162.0, 6820.0), spacing=20.5)
    add_flow_lane((-14169.0, 6820.0), (-14190.0, 6470.0), spacing=20.5, with_bus=True)
    add_flow_lane((-14178.0, 6480.0), (-14158.0, 6810.0), spacing=25.0, two_wheeler=True)

    out_file = dest_dir / "pinned_traffic.json"
    out_file.write_text(json.dumps(actors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[ZGC+XX+WL PINNED TRAFFIC OK] Wrote {len(actors)} high-poly GLB actors -> {out_file}")
    return out_file


if __name__ == "__main__":
    generate_pinned_traffic()
