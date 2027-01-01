"""Layer 5 of Greater Zhongguancun (`BeijingZhongguancun`) 5-Layer Reconstruction:
High-Poly Wheeled GLB Vehicle, Dual-Tone Beijing Taxi, City Bus, Courier & Commuter Fleet
(`outputs/zhongguancun_polish/rev_01_master/pinned_traffic.json`) for UE 5.9 HISM Instancing.

Places 280+ authentic 3-LOD wheeled GLB vehicles (`family-sedan`, `suv`, `hatchback`, `estate-car`,
`jing-taxi`, `city-bus`, `delivery-van`, `courier`, `commuter`) across Zhongguancun Ave, North 4th Ring,
Haidian Ave, Danleng St, Zhichun Rd, Chengfu Rd (TusPark & Wudaokou), and Heqing/Zhongguancun East Rd,
while strictly enforcing >= 7.5m (>= 6.5m spec) clearance around every ground camera eye in `cameras.json`!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "outputs" / "zhongguancun_polish"
OUT_DIR = OUT_ROOT / "rev_01_master"

PAINTS = ["28282f", "e4e4e0", "bcbfc2", "2c3540", "556879", "888e95", "edeae5", "273e5d", "5e7b74"]
MODELS = ["family-sedan", "suv", "hatchback", "estate-car"]


def generate_pinned_traffic(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir if out_dir is not None else OUT_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    rng = Random(20270315)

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

    def safe(x: float, y: float, min_r: float = 7.6) -> bool:
        return all(math.hypot(x - cx, y - cy) >= min_r for cx, cy in cam_eyes)

    def add(model: str, x: float, y: float, z: float, yaw_deg: float, paint: str, cat: str = "passenger_cars", pose: int = 0) -> None:
        if not safe(x, y):
            return
        actors.append(
            {
                "id": f"TP_ZGCHero_{len(actors) + 1:03d}",
                "category": cat,
                "model": model,
                "role": "park_car" if cat == "parked_cars" else "flow",
                "enu": [round(x, 3), round(y, 3), round(z, 3)],
                "yaw_deg": round(yaw_deg, 2),
                "paint": paint.lstrip("#").lower(),
                "pose": pose,
            }
        )

    def add_flow_lane(
        p0: Tuple[float, float],
        p1: Tuple[float, float],
        z0: float = 0.01,
        z1: float | None = None,
        spacing: float = 18.0,
        prob: float = 0.82,
        with_bus: bool = False,
        two_wheeler: bool = False,
    ) -> None:
        zb = z0 if z1 is None else z1
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 8.0:
            return
        yaw_deg = math.degrees(math.atan2(dy, dx))
        s_pos = 7.0
        idx = 0
        while s_pos + 6.0 <= L:
            if rng.random() < prob:
                t = s_pos / L
                cx = p0[0] + dx * t
                cy = p0[1] + dy * t
                cz = z0 + (zb - z0) * t
                if two_wheeler:
                    is_cour = idx % 2 == 0
                    add("courier" if is_cour else "commuter", cx, cy, cz, yaw_deg, "efb822" if is_cour else "2c3540", cat="couriers" if is_cour else "cyclists", pose=idx % 16)
                elif with_bus and idx % 9 == 2:
                    add("city-bus", cx, cy, cz, yaw_deg, "297ab3" if idx % 2 == 0 else "9e2a2b", cat="buses")
                elif idx % 5 == 3:
                    add("jing-taxi", cx, cy, cz, yaw_deg, "d8a128", cat="taxis")
                elif idx % 11 == 7:
                    add("delivery-van", cx, cy, cz, yaw_deg, "e4e4e0", cat="vans")
                else:
                    mdl = MODELS[(idx + rng.randrange(2)) % len(MODELS)]
                    pnt = PAINTS[(idx * 3 + rng.randrange(3)) % len(PAINTS)]
                    add(mdl, cx, cy, cz, yaw_deg, pnt, cat="passenger_cars")
            s_pos += spacing + rng.uniform(-2.5, 3.5)
            idx += 1

    # 1. Zhongguancun Avenue (`中关村大街` N-S Main & Bike Lanes, `N in [7380..8130]`)
    add_flow_lane((-12476.5, 8125.0), (-12456.0, 7450.0), spacing=18.5, with_bus=True)
    add_flow_lane((-12480.2, 8125.0), (-12459.8, 7450.0), spacing=21.0)
    add_flow_lane((-12452.0, 7450.0), (-12471.0, 8125.0), spacing=18.5, with_bus=True)
    add_flow_lane((-12448.5, 7450.0), (-12467.5, 8125.0), spacing=21.5)
    add_flow_lane((-12489.5, 8040.0), (-12474.5, 7520.0), spacing=26.0, two_wheeler=True)
    add_flow_lane((-12442.5, 7520.0), (-12456.5, 8040.0), spacing=26.0, two_wheeler=True)

    # 2. Danleng Street Commercial Canyon (`丹棱街`, `ZGC_03_axis/facade`, `A01-DL-F/R`)
    add("jing-taxi", -12600.2, 7440.8, 0.01, -176.0, "d8a128", cat="taxis")
    add("jing-taxi", -12594.5, 7443.4, 0.01, -176.0, "d8a128", cat="taxis")
    add("family-sedan", -12572.0, 7436.2, 0.01, 4.0, "edeae5", cat="passenger_cars")
    add_flow_lane((-12670.0, 7430.5), (-12475.0, 7444.0), spacing=18.0)
    add_flow_lane((-12475.0, 7449.2), (-12670.0, 7435.5), spacing=18.5)
    add_flow_lane((-12655.0, 7422.5), (-12490.0, 7434.5), spacing=24.0, two_wheeler=True)

    # 3. Haidian Avenue (`海淀大街`, `ZGC_02_facade`)
    add_flow_lane((-12780.0, 7847.5), (-12495.0, 7851.0), spacing=19.5, with_bus=True)
    add_flow_lane((-12495.0, 7856.2), (-12780.0, 7852.8), spacing=19.5)

    # 4. North 4th Ring West Rd (`北四环西路` Surface & Service Lanes `E in [-13040..-12540]`)
    add_flow_lane((-13035.0, 8141.5), (-12545.0, 8154.0), spacing=17.5, with_bus=True)
    add_flow_lane((-13035.0, 8145.0), (-12735.0, 8152.5), spacing=20.5)
    add_flow_lane((-13035.0, 8158.5), (-12735.0, 8165.0), spacing=16.5)
    add_flow_lane((-12735.0, 8174.5), (-13035.0, 8168.0), spacing=16.5)
    add_flow_lane((-12485.0, 8196.0), (-13020.0, 8184.0), spacing=22.0, with_bus=True)

    # 5. Zhichun Road (`知春路` Service Lanes & Sunken Underpass `ZGC_04_axis`, `A02-F/R`)
    add_flow_lane((-10890.0, 7164.2), (-10345.0, 7161.2), spacing=21.0)
    add_flow_lane((-10860.0, 7161.2), (-10355.0, 7158.8), spacing=22.0, two_wheeler=True)
    add_flow_lane((-10345.0, 7187.5), (-10890.0, 7190.2), spacing=22.0, with_bus=True)
    # Sunken main-road traffic under Line 13 Yellow Girder (`Z = -1.66m`)
    add_flow_lane((-10530.0, 7171.5), (-10445.0, 7171.5), z0=-1.66, z1=-1.66, spacing=17.0)
    add_flow_lane((-10445.0, 7179.0), (-10530.0, 7179.0), z0=-1.66, z1=-1.66, spacing=17.5)

    # 6. Chengfu Road — TusPark (`A04-F/R`, `WDK_01_facade`) & Wudaokou (`WDK_01_axis`, `A05-F/R`, `A05-WD-F`)
    add_flow_lane((-11410.0, 8967.5), (-11145.0, 8979.0), spacing=19.0, with_bus=True)
    add_flow_lane((-11145.0, 8986.0), (-11410.0, 8974.5), spacing=19.5)
    # Wudaokou intersection queue & underpass flow (matching `WDK_01_axis`, `A05-F/R` & `A05-WD-F`!)
    add_flow_lane((-10885.0, 8991.5), (-10520.0, 9003.2), spacing=15.5, with_bus=True)
    add_flow_lane((-10885.0, 8994.8), (-10520.0, 9006.2), spacing=16.5)
    add_flow_lane((-10520.0, 9010.2), (-10885.0, 8998.8), spacing=16.5, with_bus=True)
    add_flow_lane((-10860.0, 8985.5), (-10535.0, 8996.5), spacing=23.0, two_wheeler=True)

    # 7. Zhongguancun East Rd / Heqing Rd (`E ≈ -10730`, `N in [8650..9220]`)
    add_flow_lane((-10727.0, 8680.0), (-10715.0, 9220.0), spacing=22.0, with_bus=True)
    add_flow_lane((-10721.0, 9220.0), (-10734.0, 8680.0), spacing=22.5)

    out_file = dest_dir / "pinned_traffic.json"
    out_file.write_text(json.dumps(actors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[ZGC PINNED TRAFFIC OK] Wrote {len(actors)} high-poly wheeled GLB actors -> {out_file}")
    return out_file


if __name__ == "__main__":
    generate_pinned_traffic()
