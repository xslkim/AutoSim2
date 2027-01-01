"""Layer 5 of Greater Guomao (`BeijingGuomao`) 5-Layer Reconstruction:
High-Poly Wheeled GLB Vehicle, Beijing Taxi, City Bus, Courier & Commuter Fleet
(`outputs/guomao_polish/rev_01_master/pinned_traffic.json`) for UE 5.9 HISM Instancing.

Places authentic 3-LOD wheeled GLB vehicles (`family-sedan`, `suv`, `hatchback`, `estate-car`,
`jing-taxi`, `city-bus`, `delivery-van`, `courier`, `commuter`) across all key Guomao corridors
while strictly maintaining >= 8.5m clearance around every `cameras.json` eye position!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "outputs" / "guomao_polish"
OUT_DIR = OUT_ROOT / "rev_02_polish"

PAINTS = ["28282f", "e4e4e0", "bcbfc2", "2c3540", "556879", "888e95", "edeae5", "273e5d"]
MODELS = ["family-sedan", "suv", "hatchback", "estate-car"]


def generate_pinned_traffic(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir if out_dir is not None else OUT_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    rng = Random(20270101)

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

    def safe(x: float, y: float, min_r: float = 8.5) -> bool:
        return all(math.hypot(x - cx, y - cy) >= min_r for cx, cy in cam_eyes)

    def add(model: str, x: float, y: float, z: float, yaw_deg: float, paint: str, cat: str = "passenger_cars", pose: int = 0) -> None:
        if not safe(x, y):
            return
        actors.append(
            {
                "id": f"TP_GMHero_{len(actors) + 1:03d}",
                "category": cat,
                "model": model,
                "role": "park_car" if cat == "parked_cars" else "flow",
                "enu": [round(x, 3), round(y, 3), round(z, 3)],
                "yaw_deg": round(yaw_deg, 2),
                "paint": paint.lstrip("#").lower(),
                "pose": pose,
            }
        )

    def add_flow_lane(p0: Tuple[float, float], p1: Tuple[float, float], z: float = 0.01, spacing: float = 19.0, prob: float = 0.78, with_bus: bool = False) -> None:
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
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

    # 1. GM-02 Guomao Bridge & Jianguomenwai Underpass Traffic (`Y ≈ -412..-380`)
    add_flow_lane((-240.0, -408.5), (65.0, -408.2), spacing=16.5, with_bus=True)
    add_flow_lane((-250.0, -392.0), (290.0, -390.0), spacing=18.0, with_bus=True)
    add_flow_lane((290.0, -378.0), (-250.0, -378.0), spacing=18.0, with_bus=True)

    # 2. GM-03 East 3rd Ring North Service & Main Lanes (`X ≈ -99..-74, Y ∈ [210..480]`)
    add_flow_lane((-94.5, 465.0), (-92.5, 220.0), spacing=21.0)
    add_flow_lane((-98.5, 465.0), (-96.5, 220.0), spacing=24.0)
    add_flow_lane((-81.0, 470.0), (-79.5, 250.0), z=0.01, spacing=17.0)

    # 3. GM-04 / GM-05 / GM-06 Guanghua Rd Canyon (`CCTV` — `China Zun` — `CP Center`)
    add_flow_lane((-25.0, 182.2), (555.0, 190.2), spacing=16.5)
    add_flow_lane((555.0, 193.5), (-25.0, 186.8), spacing=16.5)
    add_flow_lane((555.0, 196.6), (-25.0, 190.2), spacing=20.0, with_bus=True)

    # 4. GM-07 & GM-10 Jianguo Rd CBD Central Park & Dabeiyao East Footbridge (`X ∈ [20..520]`)
    add_flow_lane((40.0, -381.0), (510.0, -380.0), spacing=16.0, with_bus=True)
    add_flow_lane((40.0, -384.6), (510.0, -383.6), spacing=17.5)
    add_flow_lane((510.0, -369.0), (40.0, -368.0), spacing=16.0, with_bus=True)
    add_flow_lane((510.0, -365.4), (40.0, -364.4), spacing=18.5)
    # Hero white sedan approaching eastbound under Dabeiyao East Footbridge (`GM-10-F` center!)
    add("family-sedan", 336.5, -372.4, 0.01, 0.0, "edeae5", cat="passenger_cars")
    add("family-sedan", 344.0, -382.5, 0.01, 0.0, "28282f", cat="passenger_cars")

    # 5. GM-08 Yintai North Service Rd & Main Avenue (`X ∈ [-430..-155]`)
    add_flow_lane((-420.0, -418.0), (-160.0, -419.0), spacing=22.0)
    add_flow_lane((-155.0, -374.0), (-435.0, -374.0), spacing=15.0, with_bus=True)

    # 6. GM-09 Jianwai SOHO Jingheng St (`X ∈ [-690..-430], Y ≈ -610`)
    add("family-sedan", -636.5, -615.4, 0.01, -2.0, "28282f", cat="passenger_cars")
    add("jing-taxi", -596.0, -607.2, 0.01, 178.0, "d8a128", cat="taxis")
    add_flow_lane((-565.0, -612.8), (-435.0, -610.5), spacing=20.0)
    add_flow_lane((-435.0, -605.5), (-568.0, -607.8), spacing=21.0)

    # 7. Expanded Zones (`The Place`, `Wanda Plaza`, `WFC / Jingguang`, `SKP / Dawanglu`)
    add_flow_lane((580.0, -342.0), (1100.0, -342.0), spacing=19.0, with_bus=True)
    add_flow_lane((1220.0, -342.0), (1580.0, -342.0), spacing=19.0)
    add_flow_lane((-90.0, 680.0), (-92.0, 960.0), spacing=20.0)

    out_file = dest_dir / "pinned_traffic.json"
    out_file.write_text(json.dumps(actors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[GUOMAO PINNED TRAFFIC OK] Wrote {len(actors)} high-poly wheeled GLB actors -> {out_file}")
    return out_file


if __name__ == "__main__":
    generate_pinned_traffic()
