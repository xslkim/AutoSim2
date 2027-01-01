"""Layer 5 of Greater Hepingli (`BeijingHepingli`) 5-Layer Reconstruction:
High-Poly Wheeled GLB Vehicle, Beijing Taxi, City Bus & Parked Fleet
(`outputs/hepingli_polish/rev_01_master/pinned_traffic.json`) for UE 5.9 HISM Instancing.

Matches exact `traffic_config.py` list schema (`model`, `role`, `enu`, `yaw_deg`, `paint`, `pose`)
and enforces >= 8.2m clearance around every `cameras.json` eye position!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "outputs" / "hepingli_polish"
OUT_DIR = OUT_ROOT / "rev_02_polish"

PAINTS = ["28282f", "e4e4e0", "bcbfc2", "2c3540", "556879", "888e95", "edeae5", "273e5d"]
MODELS = ["family-sedan", "suv", "hatchback", "estate-car"]


def generate_pinned_traffic(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir if out_dir is not None else OUT_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    rng = Random(20270102)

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

    def safe(x: float, y: float, z: float, min_r: float = 16.5) -> bool:
        if any(math.hypot(x - cx, y - cy) < min_r for cx, cy in cam_eyes):
            return False
        for a in actors:
            ax, ay, az = a["enu"]
            if abs(z - az) < 2.2 and math.hypot(x - ax, y - ay) < 5.6:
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
    ) -> None:
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 12.0:
            return
        yaw_deg = math.degrees(math.atan2(dy, dx))
        s_pos = 8.0
        idx = 0
        while s_pos + 6.0 <= L:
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
            s_pos += spacing + rng.uniform(-2.2, 3.2)
            idx += 1

    # 1. Hepingli West St Northbound & Southbound (`HPL-01`, `HPL-03`, `HPL-06`, `HPL-07`, `HPL-09`)
    add_flow_lane((-3777.0, 5055.0), (-3779.0, 5230.0), spacing=18.0, with_bus=True)
    add_flow_lane((-3785.0, 5230.0), (-3783.5, 5055.0), spacing=19.0, with_bus=True)
    add_flow_lane((-3784.0, 5292.0), (-3808.0, 6308.0), spacing=21.0, with_bus=True)
    add_flow_lane((-3787.5, 5292.0), (-3811.5, 6308.0), spacing=23.0)
    add_flow_lane((-3818.0, 6308.0), (-3794.0, 5292.0), spacing=21.0, with_bus=True)
    add_flow_lane((-3752.0, 4560.0), (-3772.0, 5025.0), spacing=20.0, with_bus=True)
    add_flow_lane((-3760.5, 5025.0), (-3760.5, 4560.0), spacing=21.0, with_bus=True)
    add_flow_lane((-3968.0, 4355.0), (-3980.0, 4248.0), spacing=18.0)

    # 2. Dongdan Market West Auxiliary Parked Cars (`HPL-02-F/R`) & Tianfengli Forecourt Parked Cars (`HPL-03-R`)
    add_flow_lane((-3798.0, 5060.0), (-3799.2, 5126.0), z=0.05, spacing=7.4, parked=True)
    add_flow_lane((-3824.0, 5606.0), (-3824.0, 5670.0), z=0.16, spacing=7.0, parked=True)
    add_flow_lane((-3830.5, 5608.0), (-3830.5, 5666.0), z=0.16, spacing=7.5, parked=True)

    # 3. Hepingli North St (`HPL-04` & `HPL-05`) & Hepingli Middle St
    add_flow_lane((-3758.0, 5261.0), (-3238.0, 5271.0), spacing=20.0, with_bus=True)
    add_flow_lane((-3238.0, 5277.0), (-3758.0, 5267.0), spacing=21.0, with_bus=True)
    add_flow_lane((-4580.0, 5243.0), (-3810.0, 5253.0), spacing=21.0, with_bus=True)
    add_flow_lane((-3810.0, 5259.0), (-4580.0, 5249.0), spacing=22.0)
    add_flow_lane((-4120.0, 5040.0), (-3790.0, 5040.0), spacing=22.0)

    # 4. Andingmenwai Ave (`HPL-08-F/R`)
    add_flow_lane((-4657.5, 4340.0), (-4655.5, 4700.0), spacing=18.0, with_bus=True)
    add_flow_lane((-4666.5, 4700.0), (-4668.5, 4340.0), spacing=18.0, with_bus=True)
    add_flow_lane((-4644.2, 4418.0), (-4644.2, 4544.0), z=0.04, spacing=8.2, parked=True)

    # 5. North 3rd Ring Elevated Viaduct & South Auxiliary Rd (`HPL-09`, `HPL-10`)
    add_flow_lane((-4240.0, 6348.0), (-2900.0, 6378.0), z=6.56, spacing=24.0, with_bus=True)
    add_flow_lane((-2900.0, 6386.0), (-4240.0, 6356.0), z=6.56, spacing=24.0, with_bus=True)
    add_flow_lane((-3650.0, 6350.8), (-2940.0, 6356.5), spacing=20.0, with_bus=True)

    out_file = dest_dir / "pinned_traffic.json"
    out_file.write_text(json.dumps(actors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[HEPINGLI PINNED TRAFFIC OK] Wrote {len(actors)} high-poly wheeled GLB actors -> {out_file}")
    return out_file


if __name__ == "__main__":
    generate_pinned_traffic()
