"""Generate Wheeled GLB Hero Traffic Fleet for Citywide BeijingPanorama (`rev_02_polish/pinned_traffic.json`).

Populates authentic traffic flows along all street-level Panorama hero corridors:
  - Chang'an Ave (`CAM_R01` Tiananmen, `CAM_R03` NCPA)
  - Qianmen East St (`CAM_R04` Zhengyangmen)
  - East 2nd Ring Chaoyangmen (`CAM_M02` Galaxy SOHO) & Sanlitun Rd (`CAM_M01` Taikoo Li)
  - West 3rd Ring Middle Rd (`CAM_R06` Central Radio & TV Tower)
  - Beichen East Rd (`CAM_R07` Bird's Nest) & Wangjing SOHO intersection (`CAM_R08`)
  - 798 Art Zone (`CAM_F04`), Yizhuang Rongjing East St (`CAM_F05`), Tongzhou Boulevard (`CAM_C03`)
  - Capital Airport T3 Elevated Departure Viaduct (`CAM_C04`, `Z = 10.13m`)
  - Lugou Bridge West Approach (`CAM_C05`, `Z = 4.83m`)
Strictly enforces >= 15.5m clearance around every Panorama camera eye.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = REPO_ROOT / "outputs" / "panorama_polish"
OUT_DIR = OUT_ROOT / "rev_02_polish"

PAINTS = ["28282f", "e4e4e0", "bcbfc2", "2c3540", "556879", "888e95", "edeae5", "273e5d", "5e7b74"]
CAR_MODELS = ["family-sedan", "suv", "hatchback", "estate-car"]
ALLOWED_MODELS = {"family-sedan", "suv", "hatchback", "estate-car", "jing-taxi", "city-bus"}


def generate_pinned_traffic(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir if out_dir is not None else OUT_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    rng = Random(20270502)

    cam_eyes_xy: List[Tuple[float, float]] = []
    cam_json = OUT_ROOT / "cameras.json"
    if cam_json.is_file():
        spec = json.loads(cam_json.read_text(encoding="utf-8"))
        for p in spec.get("parcels", []):
            for v in p.get("views", []):
                e = v.get("eye", [0.0, 0.0, 0.0])
                cam_eyes_xy.append((float(e[0]), float(e[1])))

    actors: List[Dict[str, Any]] = []

    def safe(x: float, y: float, min_r: float = 15.6) -> bool:
        for cx, cy in cam_eyes_xy:
            if math.hypot(x - cx, y - cy) < min_r:
                return False
        for a in actors:
            ax, ay = a["enu"][0], a["enu"][1]
            if math.hypot(x - ax, y - ay) < 6.5:
                return False
        return True

    def add(
        model: str,
        x: float,
        y: float,
        z: float,
        yaw_deg: float,
        paint: str,
        cat: str = "passenger_cars",
        role: str = "flow",
    ) -> None:
        assert model in ALLOWED_MODELS, f"Unsupported model: {model}"
        if not safe(x, y):
            return
        actors.append(
            {
                "id": f"TP_PanoHero_{len(actors) + 1:03d}",
                "category": cat,
                "model": model,
                "role": role,
                "enu": [round(x, 3), round(y, 3), round(z, 3)],
                "yaw_deg": round(yaw_deg, 2),
                "paint": paint.lstrip("#").lower(),
                "pose": 0,
            }
        )

    def add_flow(
        pts: Sequence[Tuple[float, float]],
        *,
        z: float = 0.14,
        lat_right_m: float = 0.0,
        spacing: float = 20.0,
        prob: float = 0.85,
        with_bus: bool = False,
        with_taxi: bool = True,
        parked: bool = False,
    ) -> None:
        idx = 0
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy)
            if L < 10.0:
                continue
            yaw_deg = math.degrees(math.atan2(dy, dx))
            ux, uy = dx / L, dy / L
            rx, ry = uy, -ux
            s_pos = 8.0
            while s_pos + 6.0 <= L:
                if rng.random() < prob:
                    cx = x0 + ux * s_pos + rx * lat_right_m
                    cy = y0 + uy * s_pos + ry * lat_right_m
                    if parked:
                        mdl = CAR_MODELS[(idx + rng.randrange(2)) % len(CAR_MODELS)]
                        pnt = PAINTS[(idx * 3 + rng.randrange(3)) % len(PAINTS)]
                        add(mdl, cx, cy, z, yaw_deg, pnt, cat="parked_cars", role="park_car")
                    elif with_bus and idx % 8 == 2:
                        add("city-bus", cx, cy, z, yaw_deg, "9e2a2b" if idx % 2 == 0 else "297ab3", cat="buses")
                    elif with_taxi and idx % 5 == 1:
                        add("jing-taxi", cx, cy, z, yaw_deg, "d9a928", cat="taxis")
                    else:
                        mdl = CAR_MODELS[idx % len(CAR_MODELS)]
                        pnt = PAINTS[(idx * 7) % len(PAINTS)]
                        add(mdl, cx, cy, z, yaw_deg, pnt)
                s_pos += spacing + rng.uniform(-3.0, 3.0)
                idx += 1

    # 1) Chang'an Ave (Tiananmen & NCPA)
    changan_eb = [(-6420.0, -490.0), (-6228.0, -485.0), (-5570.0, -458.0), (-4820.0, -437.0)]
    changan_wb = list(reversed(changan_eb))
    for off in (4.5, 9.5):
        add_flow(changan_eb, z=0.04, lat_right_m=off, spacing=26.0, with_bus=True)
        add_flow(changan_wb, z=0.04, lat_right_m=off, spacing=26.0, with_bus=True)

    # 2) Qianmen East St (`CAM_R04`)
    add_flow([(-5350.0, -1324.5), (-5512.0, -1324.5)], z=0.15, lat_right_m=3.5, spacing=17.0, with_bus=True)
    add_flow([(-5512.0, -1332.5), (-5350.0, -1332.5)], z=0.15, lat_right_m=3.5, spacing=18.0, with_bus=False)

    # 3) Sanlitun Rd at Taikoo Li (`CAM_M01`) & Chaoyangmen (`CAM_M02`)
    add_flow([(-723.8, 2380.0), (-723.8, 2555.0)], z=0.13, spacing=16.0, with_taxi=True)
    add_flow([(-731.5, 2555.0), (-731.5, 2380.0)], z=0.13, spacing=18.0, with_taxi=True)
    add_flow([(-2590.0, 955.0), (-2480.0, 955.0)], z=0.05, spacing=18.0)

    # 4) West 3rd Ring Middle Rd at Central TV Tower (`CAM_R06`)
    add_flow([(-12838.0, 485.0), (-12838.0, 745.0)], z=0.15, spacing=18.0, with_bus=True)
    add_flow([(-12845.0, 485.0), (-12845.0, 745.0)], z=0.15, spacing=21.0)
    add_flow([(-12860.0, 745.0), (-12860.0, 485.0)], z=0.15, spacing=19.0, with_bus=True)

    # 5) Beichen East Rd at Bird's Nest (`CAM_R07`)
    add_flow([(-5927.0, 8820.0), (-5927.0, 9030.0)], z=0.15, spacing=18.0, with_bus=True)
    add_flow([(-5946.0, 9030.0), (-5946.0, 8820.0)], z=0.15, spacing=20.0)

    # 6) Wangjing SOHO Intersection (`CAM_R08`)
    add_flow([(1775.0, 9225.0), (1660.0, 9325.0)], z=0.13, spacing=18.0, with_taxi=True)
    add_flow([(1655.0, 9308.0), (1785.0, 9290.0)], z=0.13, spacing=19.0, with_bus=True)

    # 7) 798 Art Zone (`CAM_F04`), Yizhuang Rongjing (`CAM_F05`) & Tongzhou (`CAM_C03`)
    add_flow([(2801.5, 8022.0), (2801.5, 8074.0)], z=0.16, spacing=13.5, parked=True, prob=0.92)
    add_flow([(4210.0, -13095.0), (4380.0, -13112.0)], z=0.05, spacing=18.0, with_bus=True)
    add_flow([(21505.0, -3398.0), (21700.0, -3158.0)], z=0.45, lat_right_m=3.8, spacing=22.0)

    # 8) Capital Airport T3 Elevated Departure Viaduct (`CAM_C04`, `Z = 10.13m`)
    add_flow([(13368.0, 16066.0), (13175.0, 16258.0)], z=10.13, lat_right_m=4.5, spacing=16.5, with_taxi=True)
    add_flow([(13368.0, 16066.0), (13175.0, 16258.0)], z=10.13, lat_right_m=-2.2, spacing=21.0, with_taxi=True)
    add_flow([(13355.0, 16079.0), (13195.0, 16238.0)], z=10.13, lat_right_m=9.2, spacing=15.0, parked=True, prob=0.90)

    # 9) Lugou Bridge West Approach (`CAM_C05`, `Z = 4.83m`)
    add_flow([(-20472.0, -7024.0), (-20395.0, -7016.0)], z=4.83, spacing=12.5, parked=True, prob=0.95)

    out_file = dest_dir / "pinned_traffic.json"
    out_file.write_text(json.dumps(actors, indent=2, ensure_ascii=False), encoding="utf-8")
    (dest_dir / "meta.json").write_text(
        json.dumps({"label": "二至六环全域深度精修版 rev_02_polish"}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[PANORAMA PINNED TRAFFIC] Generated {len(actors)} hero vehicles -> {out_file}", flush=True)
    return out_file


if __name__ == "__main__":
    generate_pinned_traffic()
