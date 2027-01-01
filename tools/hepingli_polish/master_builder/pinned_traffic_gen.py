"""Layer 5 of Greater Hepingli & Taiyanggong (`BeijingHepingli`, `rev_03_polish`) 5-Layer Reconstruction:
High-Poly Wheeled GLB Vehicle, Beijing Taxi, City Bus & Curbside Parked Fleet
(`outputs/hepingli_polish/rev_03_polish/pinned_traffic.json`) for UE 5.9 HISM Instancing.

Covers BOTH `hepingli-master` AND `taiyanggong-master` corridors and enforces >= 11.5m clearance
around every `cameras.json` street camera `eye` position!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "outputs" / "hepingli_polish"
OUT_DIR = OUT_ROOT / "rev_03_polish"

PAINTS = ["28282f", "e4e4e0", "bcbfc2", "2c3540", "556879", "888e95", "edeae5", "273e5d"]
MODELS = ["family-sedan", "suv", "hatchback", "estate-car"]


def generate_pinned_traffic(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir if out_dir is not None else OUT_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    rng = Random(20270103)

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

    def safe(x: float, y: float, z: float, min_r: float = 12.5) -> bool:
        if any(math.hypot(x - cx, y - cy) < min_r for cx, cy in cam_eyes):
            return False
        for a in actors:
            ax, ay, az = a["enu"]
            if abs(z - az) < 2.2 and math.hypot(x - ax, y - ay) < 5.5:
                return False
        return True

    def add(model: str, x: float, y: float, z: float, yaw_deg: float, paint: str, cat: str = "passenger_cars", pose: int = 0) -> None:
        if not safe(x, y, z):
            return
        actors.append(
            {
                "id": f"TP_HPLHero_{len(actors) + 1:03d}",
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
        z: float = 0.02,
        spacing: float = 20.0,
        prob: float = 0.78,
        with_bus: bool = False,
        parked: bool = False,
        yaw_override: float | None = None,
    ) -> None:
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 10.0:
            return
        # Note: UE yaw_deg in traffic_config uses atan2(dy, dx) in ENU (+X East, +Y North)
        yaw_deg = yaw_override if yaw_override is not None else math.degrees(math.atan2(dy, dx))
        s_pos = 6.0
        idx = 0
        while s_pos + 5.0 <= L:
            if parked or rng.random() < prob:
                cx = p0[0] + (dx / L) * s_pos
                cy = p0[1] + (dy / L) * s_pos
                if parked:
                    mdl = MODELS[(idx + rng.randrange(3)) % len(MODELS)]
                    pnt = PAINTS[(idx * 5 + rng.randrange(3)) % len(PAINTS)]
                    add(mdl, cx, cy, z, yaw_deg, pnt, cat="parked_cars")
                elif with_bus and idx % 8 == 2:
                    add("city-bus", cx, cy, z, yaw_deg, "297ab3", cat="buses")
                elif idx % 5 == 3:
                    add("jing-taxi", cx, cy, z, yaw_deg, "d8a128", cat="taxis")
                else:
                    mdl = MODELS[(idx + rng.randrange(2)) % len(MODELS)]
                    pnt = PAINTS[(idx * 3 + rng.randrange(3)) % len(PAINTS)]
                    add(mdl, cx, cy, z, yaw_deg, pnt, cat="passenger_cars")
            s_pos += spacing + (rng.uniform(-0.4, 0.6) if parked else rng.uniform(-2.2, 3.2))
            idx += 1

    # ==================================================================
    # PART A: GREATER HEPINGLI (`hepingli-master`)
    # ==================================================================
    # 1. Hepingli West St Northbound & Southbound (`HPL-01`, `HPL-03`, `HPL-06`, `HPL-07`, `HPL-09`)
    add_flow_lane((-3777.0, 5055.0), (-3779.0, 5230.0), spacing=18.0, with_bus=True)
    add_flow_lane((-3785.0, 5230.0), (-3783.5, 5055.0), spacing=19.0, with_bus=True)
    add_flow_lane((-3784.0, 5292.0), (-3808.0, 6308.0), spacing=21.0, with_bus=True)
    add_flow_lane((-3787.5, 5292.0), (-3811.5, 6308.0), spacing=23.0)
    add_flow_lane((-3821.5, 6308.0), (-3796.5, 5292.0), spacing=20.0, with_bus=True)
    add_flow_lane((-3752.0, 4560.0), (-3772.0, 5025.0), spacing=20.0, with_bus=True)
    add_flow_lane((-3761.5, 5025.0), (-3761.5, 4560.0), spacing=21.0, with_bus=True)
    # South Gateway (`HPL-07`) flow & curbside parked cars
    add_flow_lane((-3962.0, 4355.0), (-3985.0, 4254.0), spacing=17.0)
    add_flow_lane((-3946.0, 4254.0), (-3942.0, 4355.0), spacing=19.0, with_bus=True)
    add_flow_lane((-3987.0, 4258.0), (-3979.5, 4322.0), z=0.05, spacing=7.6, parked=True)

    # 2. Dongdan Market Aux Parked (`HPL-02`), Tianfengli Forecourt & Curbside Parked (`HPL-03`), Hospital Parked (`HPL-05`)
    add_flow_lane((-3798.0, 5060.0), (-3799.2, 5126.0), z=0.05, spacing=7.2, parked=True)
    add_flow_lane((-3819.5, 5605.0), (-3819.5, 5672.0), z=0.17, spacing=6.6, parked=True)
    add_flow_lane((-3826.5, 5606.0), (-3826.5, 5668.0), z=0.17, spacing=6.8, parked=True)
    add_flow_lane((-3805.0, 5604.0), (-3809.5, 5676.0), z=0.04, spacing=7.4, parked=True)
    add_flow_lane((-4232.0, 5223.5), (-4175.0, 5223.5), z=0.15, spacing=6.8, parked=True)

    # 3. Hepingli North St (`HPL-04` & `HPL-05`) & Hepingli Middle St
    add_flow_lane((-3758.0, 5261.0), (-3238.0, 5271.0), spacing=20.0, with_bus=True)
    add_flow_lane((-3238.0, 5277.0), (-3758.0, 5267.0), spacing=21.0, with_bus=True)
    add_flow_lane((-4580.0, 5246.0), (-3810.0, 5252.0), spacing=21.0, with_bus=True)
    add_flow_lane((-3810.0, 5260.0), (-4580.0, 5256.0), spacing=22.0)
    add_flow_lane((-4120.0, 5040.0), (-3790.0, 5040.0), spacing=22.0)

    # 4. Andingmenwai Ave (`HPL-08`) & North 3rd Ring Viaduct + Under-Bridge Parking (`HPL-09`, `HPL-10`)
    add_flow_lane((-4658.0, 4340.0), (-4656.5, 4700.0), spacing=18.0, with_bus=True)
    add_flow_lane((-4669.0, 4700.0), (-4670.5, 4340.0), spacing=18.0, with_bus=True)
    add_flow_lane((-4645.2, 4416.0), (-4645.2, 4544.0), z=0.05, spacing=7.8, parked=True)
    add_flow_lane((-4240.0, 6348.0), (-2900.0, 6378.0), z=6.56, spacing=24.0, with_bus=True)
    add_flow_lane((-2900.0, 6386.0), (-4240.0, 6356.0), z=6.56, spacing=24.0, with_bus=True)
    add_flow_lane((-3650.0, 6350.8), (-2940.0, 6356.5), spacing=20.0, with_bus=True)
    add_flow_lane((-3580.0, 6357.5), (-3265.0, 6365.5), z=0.05, spacing=8.5, parked=True)

    # ==================================================================
    # PART B: GREATER TAIYANGGONG (`taiyanggong-master`)
    # ==================================================================
    # 5. CapitaMall Taiyanggong Avenue (`TYG_02_facade`, `TYG_02_axis`, `C09-KD-F/R`):
    #    Continuous row of parked sedans/SUVs along SE auxiliary lane behind the clipped hedge + main avenue traffic!
    add_flow_lane((-1478.0, 6494.0), (-1329.0, 6684.0), z=0.04, spacing=6.8, parked=True)
    add_flow_lane((-1505.0, 6480.0), (-1320.0, 6716.0), spacing=18.0, with_bus=True)
    add_flow_lane((-1332.0, 6732.0), (-1518.0, 6496.0), spacing=19.0, with_bus=True)

    # 6. Taiyanggong Middle Rd Middle Section (`C09-BY-F/R`): SE curbside parked cars + bidirectional flow
    add_flow_lane((-1262.0, 6774.0), (-1098.0, 7004.0), z=0.04, spacing=6.8, parked=True)
    add_flow_lane((-1272.0, 6778.0), (-1106.0, 7010.0), spacing=17.0)
    add_flow_lane((-1112.0, 7020.0), (-1282.0, 6786.0), spacing=18.0, with_bus=True)

    # 7. Taiyanggong North St (`C09-HK-F/R`): NE auxiliary parked cars + NW/SE main carriageway flow
    add_flow_lane((-1215.0, 7280.0), (-1095.0, 7095.0), z=0.04, spacing=7.4, parked=True)
    add_flow_lane((-1042.0, 7035.0), (-640.0, 6648.0), z=0.04, spacing=7.4, parked=True)
    add_flow_lane((-1340.0, 7450.0), (-1104.0, 7086.0), spacing=19.0, with_bus=True)
    add_flow_lane((-640.0, 6625.0), (-1058.0, 7022.0), spacing=19.0, with_bus=True)
    add_flow_lane((-1072.0, 7012.0), (-655.0, 6610.0), spacing=21.0)

    # 8. Taiyanggong Middle Rd North Extension (`C09-NE-F/R` -> North 4th Ring Wangjing Bridge) + Taiyanggong Park Parking Lot!
    add_flow_lane((-1068.0, 7072.0), (-665.0, 7630.0), spacing=19.0, with_bus=True)
    add_flow_lane((-675.0, 7638.0), (-1082.0, 7078.0), spacing=18.0, with_bus=True)
    # Taiyanggong Park surface parking lot rows (`C09-NE-F` right & `C09-NE-R` left!)
    add_flow_lane((-956.0, 7152.0), (-882.0, 7254.0), z=0.05, spacing=6.6, parked=True)
    add_flow_lane((-946.0, 7144.0), (-872.0, 7246.0), z=0.05, spacing=6.8, parked=True)
    # North 4th Ring Wangjing Bridge Viaduct traffic
    add_flow_lane((-950.0, 7902.0), (-360.0, 7395.0), z=6.82, spacing=24.0, with_bus=True)
    add_flow_lane((-352.0, 7406.0), (-942.0, 7912.0), z=6.82, spacing=24.0)

    out_file = dest_dir / "pinned_traffic.json"
    out_file.write_text(json.dumps(actors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[HEPINGLI+TAIYANGGONG PINNED TRAFFIC OK] Wrote {len(actors)} wheeled GLB actors -> {out_file}")
    return out_file


if __name__ == "__main__":
    generate_pinned_traffic()
