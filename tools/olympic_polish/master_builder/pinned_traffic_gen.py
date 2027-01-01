"""Layer 5 of Beijing Olympic Green, North Central Axis & G6 Beishatan (`BeijingOlympic`, `rev_02_polish`):
High-Poly Wheeled GLB Vehicle, Dual-Tone Beijing Taxi, Red/Blue BRT3 Bus & G6 Expressway Fleet
(`outputs/olympic_polish/rev_02_polish/pinned_traffic.json`) for UE 5.9 HISM Instancing.

Populates:
  - Anli Rd (`安立路`) dedicated crimson-red/silver & slate-blue/silver BRT `city-bus` fleet + N-S traffic
  - National Stadium South Rd / Beichen Rd (`OLY_01_facade` foreground carriageway) traffic
  - Beichen West Rd (`盘古大观`), National Stadium North Rd (`玲珑塔`), Datun Rd & Beiyuan Rd (`5号线`)
  - North 5th Ring (`仰山桥` & `林萃桥/科星路`) & North 4th Ring
  - Dense G6 Jingzang Expressway (`京藏高速`, inbound & outbound 3-lane highway flow), G6 East & West
    auxiliary service roads (`QH_02_axis` depressed West bus, `B03-*` East service road cars, Macalline
    forecourt & under-bridge parked cars) across `g6-beishatan-master`!
Strictly enforces >= 15.8m (>= 15.0m spec) clearance around EVERY camera eye in `cameras.json`!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Tuple

from .g6_beishatan_master import G6_AZ_RAD, g6_in_bounds, g6_su_to_enu

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "outputs" / "olympic_polish"
OUT_DIR = OUT_ROOT / "rev_02_polish"

PAINTS = ["28282f", "e4e4e0", "bcbfc2", "2c3540", "556879", "888e95", "edeae5", "273e5d", "5e7b74", "7c292b"]
MODELS = ["family-sedan", "suv", "hatchback", "estate-car"]


def generate_pinned_traffic(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir if out_dir is not None else OUT_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    rng = Random(20270809)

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
        spacing: float = 30.0,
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
                    add("city-bus", cx, cy, cz, yaw_deg, "a82628" if idx % 3 == 0 else ("2e679c" if idx % 2 == 0 else "b8c0c8"), cat="buses")
                elif idx % 5 == 3:
                    add("jing-taxi", cx, cy, cz, yaw_deg, "d8a128", cat="taxis")
                else:
                    mdl = MODELS[(idx + rng.randrange(2)) % len(MODELS)]
                    pnt = PAINTS[(idx * 3 + rng.randrange(3)) % len(PAINTS)]
                    add(mdl, cx, cy, cz, yaw_deg, pnt, cat="passenger_cars")
            s_pos += spacing + rng.uniform(-3.0, 4.0)
            idx += 1

    # 1. ANLI RD DEDICATED RED/BLUE/SILVER BRT3 BUS LANES (`安立路BRT专用道`) + N-S MOTOR LANES
    brt_paints = ("a82628", "346a9a", "b8c0c8")
    for idx_b, ny_sb in enumerate((9920.0, 9995.0, 10065.0, 10148.0, 10268.0, 10318.0, 10382.0, 10465.0, 10560.0)):
        add("city-bus", -4694.8, ny_sb, 0.01, -90.0, brt_paints[idx_b % 3], cat="buses")
    for idx_b, ny_nb in enumerate((9945.0, 10035.0, 10145.0, 10258.0, 10305.0, 10355.0, 10435.0, 10525.0, 10615.0)):
        add("city-bus", -4676.8, ny_nb, 0.01, 90.0, brt_paints[(idx_b + 1) % 3], cat="buses")
    add_flow_lane((-4701.8, 10940.0), (-4701.8, 9630.0), spacing=56.0, prob=0.74)
    add_flow_lane((-4708.2, 10620.0), (-4708.2, 9860.0), spacing=62.0, prob=0.70)
    add_flow_lane((-4669.8, 9630.0), (-4669.8, 10940.0), spacing=56.0, prob=0.74)
    add_flow_lane((-4663.5, 9860.0), (-4663.5, 10620.0), spacing=62.0, prob=0.70)

    # 2. NATIONAL STADIUM SOUTH RD / BEICHEN BOULEVARD (`OLY_01_facade` foreground carriageway at `N in [8678..8702]`!)
    add_flow_lane((-6250.0, 8681.5), (-5350.0, 8680.2), spacing=34.0, prob=0.82, with_bus=True)
    add_flow_lane((-6050.0, 8688.8), (-5400.0, 8687.5), spacing=30.0, prob=0.84)
    add_flow_lane((-5350.0, 8698.2), (-6250.0, 8699.2), spacing=30.0, prob=0.84, with_bus=True)
    add_flow_lane((-5400.0, 8701.8), (-6050.0, 8702.6), spacing=36.0, prob=0.78)

    # 3. BEICHEN WEST RD (`北辰西路` Pangu 7-Star Plaza & CNCC Corridor)
    add_flow_lane((-6450.2, 10340.0), (-6449.5, 8530.0), spacing=58.0, prob=0.74, with_bus=True)
    add_flow_lane((-6444.0, 9950.0), (-6443.5, 8560.0), spacing=62.0, prob=0.70)
    add_flow_lane((-6434.2, 8530.0), (-6434.5, 10340.0), spacing=58.0, prob=0.74, with_bus=True)

    # 4. NATIONAL STADIUM NORTH RD (`国家体育场北路`, skipping Central Axis pedestrian crossing!)
    add_flow_lane((-6415.0, 9562.2), (-6002.0, 9562.2), spacing=58.0, prob=0.72)
    add_flow_lane((-6002.0, 9569.8), (-6415.0, 9569.8), spacing=58.0, prob=0.72)
    add_flow_lane((-5868.0, 9562.2), (-4720.0, 9564.0), spacing=58.0, prob=0.74, with_bus=True)
    add_flow_lane((-4720.0, 9571.2), (-5868.0, 9569.8), spacing=58.0, prob=0.74, with_bus=True)

    # 5. DATUN RD (`大屯路`) & BEIYUAN RD (`北苑路`)
    add_flow_lane((-4645.0, 10099.6), (-3080.0, 10099.6), spacing=58.0, prob=0.74, with_bus=True)
    add_flow_lane((-3080.0, 10110.2), (-4645.0, 10110.2), spacing=58.0, prob=0.74, with_bus=True)
    add_flow_lane((-3874.2, 10065.0), (-3874.2, 8550.0), spacing=54.0, prob=0.74, with_bus=True)
    add_flow_lane((-3878.0, 9960.0), (-3878.0, 9380.0), spacing=58.0, prob=0.72)
    add_flow_lane((-3853.2, 8550.0), (-3853.2, 10065.0), spacing=54.0, prob=0.74, with_bus=True)

    # 6. NORTH 5TH RING (`N5R_01_axis` & `N5R_01_barrier`) & NORTH 4TH RING
    add_flow_lane((-5220.0, 12267.2), (-4475.0, 12267.2), spacing=46.0, prob=0.78)
    add_flow_lane((-5220.0, 12263.6), (-4475.0, 12263.6), spacing=50.0, prob=0.74, with_bus=True)
    add_flow_lane((-4475.0, 12279.0), (-5220.0, 12279.0), spacing=46.0, prob=0.78)
    add_flow_lane((-7548.0, 12130.0), (-7505.5, 12366.0), spacing=32.0, prob=0.82)
    add_flow_lane((-7516.5, 12366.0), (-7559.0, 12130.0), spacing=34.0, prob=0.80, with_bus=True)
    add_flow_lane((-6650.0, 8442.0), (-3400.0, 8434.0), spacing=96.0, prob=0.72, with_bus=True)

    # 7. G6 JINGZANG EXPRESSWAY (`京藏高速` Main 3+3 Highway + East & West Service Roads + Macalline Forecourt!)
    yaw_nw = math.degrees(math.atan2(math.cos(G6_AZ_RAD), math.sin(G6_AZ_RAD)))  # ~120.3 deg ENU yaw (329.7 deg azimuth)
    yaw_se = yaw_nw - 180.0
    # Inbound SE-bound 3 lanes (`u = -6.2, -2.6, +1.0` — facing camera in QH_02_axis, B02-R, B02-BR-F!)
    for u_in, sp_in in ((-6.2, 34.0), (-2.6, 32.0), (1.0, 34.0)):
        add_flow_lane(g6_su_to_enu(900.0, u_in), g6_su_to_enu(-680.0, u_in), spacing=sp_in, prob=0.82)
    # Outbound NW-bound 3 lanes (`u = +7.0, +10.2, +13.4` — visible behind green anti-glare paddles!)
    for u_out, sp_out in ((7.0, 34.0), (10.2, 34.0), (13.4, 42.0)):
        add_flow_lane(g6_su_to_enu(-680.0, u_out), g6_su_to_enu(900.0, u_out), spacing=sp_out, prob=0.80)
    # G6 East Service Road (`G110辅路`, `u = +21.0, +24.4`, NW-bound)
    add_flow_lane(g6_su_to_enu(-640.0, 24.4), g6_su_to_enu(880.0, 24.4), spacing=36.0, prob=0.80, with_bus=True)
    add_flow_lane(g6_su_to_enu(-220.0, 21.0), g6_su_to_enu(760.0, 21.0), spacing=38.0, prob=0.78)
    # Depressed West Service Road (`QH_02_axis` signature red/maroon city-bus peeking above left parapet at Z = -2.58m!)
    for s_wb in (212.0, 244.0, 286.0):
        if g6_in_bounds(s_wb, -13.5, 3.0):
            wx, wy = g6_su_to_enu(s_wb, -13.5)
            add("city-bus" if s_wb < 250.0 else "suv", wx, wy, -2.58, yaw_se, "8e2426" if s_wb < 250.0 else "e4e4e0", cat="buses" if s_wb < 250.0 else "passenger_cars")
    # Under-Beishatan-Bridge Parked Cars (`B03-BT-F` left under soffit `s in [390..465], u = +14.8`!)
    for idx_pk, s_pk in enumerate(range(392, 466, 8)):
        wx, wy = g6_su_to_enu(float(s_pk), 15.2)
        add(MODELS[idx_pk % 4], wx, wy, 0.02, yaw_nw + 88.0, PAINTS[idx_pk % len(PAINTS)], cat="parked_cars")
    # Red Star Macalline Raised Forecourt Parked SUVs/Sedans (`QH_02_facade`, `B03-R/D`, `B03-BT-F/R`!)
    c24, s24 = math.cos(math.radians(24.0)), math.sin(math.radians(24.0))
    for idx_mc, sm_p in enumerate((-18.0, -13.5, -8.5, -3.5, 2.0, 7.5, 33.0, 38.5, 44.0)):
        px_m = -7940.0 + c24 * 14.5 - s24 * sm_p
        py_m = 10032.0 + s24 * 14.5 + c24 * sm_p
        add("suv" if idx_mc % 2 == 0 else "family-sedan", px_m, py_m, 0.15, 24.0, "e4e4e0" if idx_mc % 3 != 1 else "7c292b", cat="parked_cars")

    out_file = dest_dir / "pinned_traffic.json"
    out_file.write_text(json.dumps(actors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OLYMPIC + G6 PINNED TRAFFIC OK] Wrote {len(actors)} high-poly wheeled GLB actors -> {out_file}")
    return out_file


if __name__ == "__main__":
    generate_pinned_traffic()
