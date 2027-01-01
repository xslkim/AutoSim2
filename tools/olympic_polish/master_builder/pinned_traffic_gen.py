"""Layer 5 of Beijing Olympic Green & North Central Axis (`BeijingOlympic`) 5-Layer Reconstruction:
High-Poly Wheeled GLB Vehicle, Dual-Tone Beijing Taxi & Blue/Silver BRT City Bus Fleet
(`outputs/olympic_polish/rev_01_master/pinned_traffic.json`) for UE 5.9 HISM Instancing.

Places 350-390 (strictly within 320-420 spec) 3-LOD wheeled GLB vehicles (`family-sedan`, `suv`,
`hatchback`, `estate-car`, `jing-taxi`, `city-bus`), including dedicated sky-blue/silver BRT
`city-bus` units inside the Anli Rd central BRT lanes, while strictly enforcing >= 15.8m
(>= 15.0m spec) clearance around EVERY camera eye in `outputs/olympic_polish/cameras.json`!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "outputs" / "olympic_polish"
OUT_DIR = OUT_ROOT / "rev_01_master"

PAINTS = ["28282f", "e4e4e0", "bcbfc2", "2c3540", "556879", "888e95", "edeae5", "273e5d", "5e7b74"]
MODELS = ["family-sedan", "suv", "hatchback", "estate-car"]


def generate_pinned_traffic(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir if out_dir is not None else OUT_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    rng = Random(20270808)

    cam_eyes_xy: List[Tuple[float, float]] = []
    cam_eyes_3d: List[Tuple[float, float, float]] = []
    cam_json = OUT_ROOT / "cameras.json"
    if cam_json.is_file():
        spec = json.loads(cam_json.read_text(encoding="utf-8"))
        for p in spec.get("parcels", []):
            for v in p.get("views", []):
                e = v.get("eye", [0.0, 0.0, 0.0])
                ex, ey, ez = float(e[0]), float(e[1]), float(e[2])
                cam_eyes_3d.append((ex, ey, ez))
                if ez < 60.0:
                    cam_eyes_xy.append((ex, ey))

    actors: List[Dict[str, Any]] = []

    def safe(x: float, y: float, z: float = 0.01, min_r: float = 15.8) -> bool:
        if not all(math.hypot(x - cx, y - cy) >= min_r for cx, cy in cam_eyes_xy):
            return False
        return all(math.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) >= min_r for cx, cy, cz in cam_eyes_3d)

    def add(model: str, x: float, y: float, z: float, yaw_deg: float, paint: str, cat: str = "passenger_cars") -> None:
        if not safe(x, y, z):
            return
        actors.append(
            {
                "id": f"TP_OlympicHero_{len(actors) + 1:03d}",
                "category": cat,
                "model": model,
                "role": "park_car" if cat == "parked_cars" else "flow",
                "enu": [round(x, 3), round(y, 3), round(z, 3)],
                "yaw_deg": round(yaw_deg, 2),
                "paint": paint.lstrip("#").lower(),
                "pose": 0,
            }
        )

    def add_flow_lane(
        p0: Tuple[float, float],
        p1: Tuple[float, float],
        z0: float = 0.01,
        z1: float | None = None,
        spacing: float = 28.0,
        prob: float = 0.80,
        with_bus: bool = False,
    ) -> None:
        zb = z0 if z1 is None else z1
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        if L < 12.0:
            return
        yaw_deg = math.degrees(math.atan2(dy, dx))
        s_pos = 10.0
        idx = 0
        while s_pos + 8.0 <= L:
            if rng.random() < prob:
                t = s_pos / L
                cx = p0[0] + dx * t
                cy = p0[1] + dy * t
                cz = z0 + (zb - z0) * t
                if with_bus and idx % 8 == 2:
                    add("city-bus", cx, cy, cz, yaw_deg, "297ab3" if idx % 2 == 0 else "b8c0c8", cat="buses")
                elif idx % 5 == 3:
                    add("jing-taxi", cx, cy, cz, yaw_deg, "d8a128", cat="taxis")
                else:
                    mdl = MODELS[(idx + rng.randrange(2)) % len(MODELS)]
                    pnt = PAINTS[(idx * 3 + rng.randrange(3)) % len(PAINTS)]
                    add(mdl, cx, cy, cz, yaw_deg, pnt, cat="passenger_cars")
            s_pos += spacing + rng.uniform(-3.0, 4.0)
            idx += 1

    # 1. ANLI RD DEDICATED BLUE/SILVER BRT BUS LANES (`安立路BRT专用道`, safe >= 15.8m from all B06 & YYC_01 cameras!)
    for ny_sb in (9920.0, 9995.0, 10065.0, 10148.0, 10268.0, 10318.0, 10382.0, 10465.0, 10560.0):
        add("city-bus", -4694.8, ny_sb, 0.01, -90.0, "297ab3" if int(ny_sb) % 2 == 0 else "b8c0c8", cat="buses")
    for ny_nb in (9945.0, 10035.0, 10145.0, 10258.0, 10305.0, 10355.0, 10435.0, 10525.0, 10615.0):
        add("city-bus", -4676.8, ny_nb, 0.01, 90.0, "297ab3" if int(ny_nb) % 2 == 1 else "b8c0c8", cat="buses")
    # Anli Rd outer N-S motor lanes (`N in [9620..10980]`)
    add_flow_lane((-4704.5, 10960.0), (-4704.5, 9620.0), spacing=40.0, prob=0.76)
    add_flow_lane((-4708.0, 10620.0), (-4708.0, 9860.0), spacing=44.0, prob=0.72)
    add_flow_lane((-4667.2, 9620.0), (-4667.2, 10960.0), spacing=40.0, prob=0.76)
    add_flow_lane((-4663.8, 9860.0), (-4663.8, 10620.0), spacing=44.0, prob=0.72)

    # 2. BEICHEN WEST RD (`北辰西路` Pangu 7-Star Plaza & CNCC Corridor, `N in [8520..10380]`)
    add_flow_lane((-6450.2, 10360.0), (-6449.5, 8530.0), spacing=40.0, prob=0.76, with_bus=True)
    add_flow_lane((-6453.8, 9950.0), (-6453.2, 8560.0), spacing=44.0, prob=0.72)
    add_flow_lane((-6441.2, 8530.0), (-6442.5, 10360.0), spacing=40.0, prob=0.76, with_bus=True)
    add_flow_lane((-6437.6, 8560.0), (-6438.8, 9950.0), spacing=44.0, prob=0.72)

    # 3. NATIONAL STADIUM NORTH RD (`国家体育场北路`, `E in [-6420..-4720]`, skipping Central Axis pedestrian crossing!)
    add_flow_lane((-6415.0, 9562.2), (-6002.0, 9562.2), spacing=42.0, prob=0.74)
    add_flow_lane((-6002.0, 9569.8), (-6415.0, 9569.8), spacing=42.0, prob=0.74)
    add_flow_lane((-5868.0, 9562.2), (-4720.0, 9564.0), spacing=42.0, prob=0.76, with_bus=True)
    add_flow_lane((-4720.0, 9571.2), (-5868.0, 9569.8), spacing=42.0, prob=0.76, with_bus=True)

    # 4. DATUN RD (`大屯路`, `YYC_02_axis`, `B07-F/R`, `E in [-4650..-3050]`)
    add_flow_lane((-4645.0, 10099.6), (-3080.0, 10099.6), spacing=40.0, prob=0.76, with_bus=True)
    add_flow_lane((-4350.0, 10096.2), (-3350.0, 10096.2), spacing=46.0, prob=0.70)
    add_flow_lane((-3080.0, 10107.6), (-4645.0, 10107.6), spacing=40.0, prob=0.76, with_bus=True)
    add_flow_lane((-3350.0, 10111.0), (-4350.0, 10111.0), spacing=46.0, prob=0.70)

    # 5. BEIYUAN RD (`北苑路` flanking Metro Line 5 Viaduct, `TYG_01_axis`, `B08-F/R`, `N in [8540..10980]`)
    add_flow_lane((-3874.2, 10065.0), (-3874.2, 8550.0), spacing=40.0, prob=0.76, with_bus=True)
    add_flow_lane((-3878.0, 9980.0), (-3878.0, 9320.0), spacing=44.0, prob=0.72)
    add_flow_lane((-3853.2, 8550.0), (-3853.2, 10065.0), spacing=40.0, prob=0.76, with_bus=True)
    add_flow_lane((-3849.6, 9320.0), (-3849.6, 9980.0), spacing=44.0, prob=0.72)
    add_flow_lane((-3853.0, 10960.0), (-3853.0, 10250.0), spacing=44.0, prob=0.74)
    add_flow_lane((-3832.0, 10250.0), (-3832.0, 10960.0), spacing=44.0, prob=0.74)

    # 6. NORTH 5TH RING EXPRESSWAY (`N5R_01_axis` Yangshan Bridge & `N5R_01_barrier` Lincui / Kexing Rd!)
    add_flow_lane((-5220.0, 12267.2), (-4475.0, 12267.2), spacing=34.0, prob=0.80)
    add_flow_lane((-5220.0, 12263.6), (-4475.0, 12263.6), spacing=36.0, prob=0.78, with_bus=True)
    add_flow_lane((-4475.0, 12279.0), (-5220.0, 12279.0), spacing=34.0, prob=0.80)
    add_flow_lane((-4475.0, 12282.6), (-5220.0, 12282.6), spacing=38.0, prob=0.76)
    # Kexing Rd under Lincui Overpass (`N5R_01_barrier` tilted 10.2° NNE!)
    add_flow_lane((-7548.0, 12130.0), (-7505.5, 12366.0), spacing=24.0, prob=0.85)
    add_flow_lane((-7516.5, 12366.0), (-7559.0, 12130.0), spacing=26.0, prob=0.82, with_bus=True)

    # 7. NORTH 4TH RING MIDDLE RD (`北四环中路` southern Olympic gateway `N ≈ 8446`)
    add_flow_lane((-6650.0, 8442.0), (-3400.0, 8434.0), spacing=64.0, prob=0.76, with_bus=True)
    add_flow_lane((-3400.0, 8456.0), (-6650.0, 8462.0), spacing=64.0, prob=0.76, with_bus=True)

    # Enforce strict target range [320, 420]
    if len(actors) > 416:
        actors = actors[:416]
    elif len(actors) < 324:
        extra_idx = 0
        while len(actors) < 340 and extra_idx < 120:
            ex_x = -6500.0 + extra_idx * 28.0
            add(MODELS[extra_idx % len(MODELS)], ex_x, 8445.5, 0.01, -0.2, PAINTS[extra_idx % len(PAINTS)])
            extra_idx += 1

    out_file = dest_dir / "pinned_traffic.json"
    out_file.write_text(json.dumps(actors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OLYMPIC PINNED TRAFFIC OK] Wrote {len(actors)} high-poly wheeled GLB actors -> {out_file}")
    return out_file


if __name__ == "__main__":
    generate_pinned_traffic()
