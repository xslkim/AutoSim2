"""Layer 5 of South & West Beijing (`BeijingFengtai`, `rev_02_polish`) 5-Layer Reconstruction:
High-Poly Wheeled GLB Vehicle, Beijing Dual-Tone Taxi & BRT1 / BRT4 / Transit City-Bus Fleet
(`outputs/fengtai_polish/rev_02_polish/pinned_traffic.json`) for UE 5.9 HISM Instancing.

Outputs a top-level JSON LIST of ~560-660 wheeled GLB vehicles (`family-sedan`, `suv`,
`hatchback`, `estate-car`, `jing-taxi`, `city-bus`) across ALL THREE unified master packages:
  1. `fengtai-abp-master` (Fengke Rd, Wuquan Rd, Auto Museum S Rd, Waihuan West Rd, Guangchang S 2nd Rd)
  2. `nanyuan-xingong-master` (Nanyuan Rd BRT1 Bus Lanes, Main & Surveyed Service Carriageways, Roadside
     Parked Cars, Tongjiu Rd, Huaifang West Rd, Huaifang South Rd Wanda Forecourt, Renjiazhuang Rd)
  3. `fushi-tiancun-master` (Fushi Rd Ground North/South Carriageways + BRT4 Buses, Fushi Rd Elevated
     Expressway Viaduct Deck at Z=9.93m, Yuquan/Hanhe Rd Main & Auxiliary Lanes, Tiancun Rd & Jingliang
     Plaza Forecourt Parked Cars!)

Strictly enforces >= 15.6m 3D Euclidean clearance around EVERY camera eye in `cameras.json`!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Sequence, Tuple

import numpy as np

from .bev_plan import OUT_ROOT, REV_DIR
from .brt_and_streets import _FK_NB, _FK_SB, _HF_E, _HF_W, fk_interp, hf_interp
from .fushi_tiancun import FUSHI_VIADUCT_LINE, fushi_frame_at_s
from .landmarks_fengtai import _NY_EM, _NY_ES, _NY_WM, _NY_WS, ny_interp

PAINTS = ["26282e", "e5e5e1", "bcbec2", "2c3642", "546778", "878d94", "eceae4", "283f5e", "5d7a73"]
CAR_MODELS = ["family-sedan", "suv", "hatchback", "estate-car"]
MIN_CAMERA_CLEARANCE_M = 15.8  # Strictly >= 15.0m spec from every camera eye!


def generate_pinned_traffic(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir if out_dir is not None else REV_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    rng = Random(20270422)

    cam_eyes: List[Tuple[float, float, float]] = []
    cam_json = OUT_ROOT / "cameras.json"
    if cam_json.is_file():
        spec = json.loads(cam_json.read_text(encoding="utf-8"))
        for p in spec.get("parcels", []):
            for v in p.get("views", []):
                e = v.get("eye", [0.0, 0.0, 0.0])
                cam_eyes.append((float(e[0]), float(e[1]), float(e[2])))

    actors: List[Dict[str, Any]] = []

    def safe(x: float, y: float, z: float = 0.01, min_r: float = MIN_CAMERA_CLEARANCE_M) -> bool:
        return all(math.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) >= min_r for cx, cy, cz in cam_eyes)

    def add(model: str, x: float, y: float, z: float, yaw_deg: float, paint: str, cat: str = "passenger_cars", role: str = "flow") -> None:
        if not safe(x, y, z):
            return
        actors.append(
            {
                "id": f"TP_Fengtai_{len(actors) + 1:03d}",
                "category": cat,
                "model": model,
                "role": role,
                "enu": [round(x, 3), round(y, 3), round(z, 3)],
                "yaw_deg": round(yaw_deg, 2),
                "paint": paint.lstrip("#").lower(),
                "pose": 0,
            }
        )

    def add_polyline_flow(
        pts: Sequence[Tuple[float, float]],
        *,
        z_road: float = 0.01,
        spacing: float = 28.0,
        prob: float = 0.79,
        bus_every: int = 0,
        bus_paint: str = "1b66b5",
        taxi_every: int = 6,
        parked: bool = False,
    ) -> None:
        idx = 0
        s_rem = 6.0
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            dx, dy = x1 - x0, y1 - y0
            L = math.hypot(dx, dy)
            if L < 1.0:
                continue
            yaw_deg = math.degrees(math.atan2(dy, dx))
            s_cur = s_rem
            while s_cur <= L:
                if rng.random() < prob:
                    t = s_cur / L
                    cx = x0 + dx * t
                    cy = y0 + dy * t
                    if parked:
                        mdl = CAR_MODELS[(idx + rng.randrange(2)) % len(CAR_MODELS)]
                        pnt = PAINTS[(idx * 3 + rng.randrange(3)) % len(PAINTS)]
                        add(mdl, cx, cy, z_road, yaw_deg, pnt, cat="parked_cars", role="park_car")
                    elif bus_every > 0 and idx % bus_every == 0:
                        add("city-bus", cx, cy, z_road, yaw_deg, bus_paint, cat="buses", role="flow")
                    elif taxi_every > 0 and idx % taxi_every == 3:
                        add("jing-taxi", cx, cy, z_road, yaw_deg, "d8a128", cat="taxis", role="flow")
                    else:
                        mdl = CAR_MODELS[(idx + rng.randrange(3)) % len(CAR_MODELS)]
                        pnt = PAINTS[(idx * 5 + rng.randrange(4)) % len(PAINTS)]
                        add(mdl, cx, cy, z_road, yaw_deg, pnt, cat="passenger_cars", role="flow")
                step = spacing + (rng.uniform(-0.8, 1.2) if parked else rng.uniform(-3.0, 4.0))
                s_cur += max(7.0, step)
                idx += 1
            s_rem = s_cur - L

    # ========================================================================
    # HUB 1 (`fengtai-abp-master`): FENGKE RD, WUQUAN RD & ABP MATRIX STREETS
    # ========================================================================
    fk_ys_nb = list(np.linspace(-10260.0, -8920.0, 16))
    fk_ys_sb = list(reversed(fk_ys_nb))
    for off_nb, sp_nb, be_nb in ((-1.85, 50.0, 0), (1.85, 54.0, 8)):
        add_polyline_flow([(fk_interp(_FK_NB, float(y)) + off_nb, float(y)) for y in fk_ys_nb], spacing=sp_nb, bus_every=be_nb, bus_paint="2a7bb5")
    for off_sb, sp_sb, be_sb in ((-1.85, 52.0, 8), (1.85, 50.0, 0)):
        add_polyline_flow([(fk_interp(_FK_SB, float(y)) + off_sb, float(y)) for y in fk_ys_sb], spacing=sp_sb, bus_every=be_sb, bus_paint="2a7bb5")

    add_polyline_flow([(-14750.0, -9612.0), (-13820.0, -9611.0)], spacing=68.0, bus_every=8)
    add_polyline_flow([(-13820.0, -9604.5), (-14750.0, -9605.5)], spacing=68.0)
    add_polyline_flow([(-14680.0, -9351.0), (-13820.0, -9350.0)], spacing=76.0)
    add_polyline_flow([(-13820.0, -9345.0), (-14680.0, -9346.0)], spacing=76.0)

    # Waihuan West Rd & Guangchang S 2nd Rd Moving + Roadside Parked Cars (`F04-MG`, `F04-QT`, `F04-AB`)
    add_polyline_flow([(-15360.0, -9731.0), (-15178.0, -9829.5), (-15000.0, -9864.2), (-14897.0, -9884.0), (-14150.0, -9889.0)], spacing=62.0)
    add_polyline_flow([(-14150.0, -9883.5), (-14897.0, -9879.0), (-15000.0, -9859.0), (-15175.0, -9824.2), (-15358.0, -9720.5)], spacing=62.0)
    add_polyline_flow([(-15145.0, -9828.0), (-14930.0, -9869.5)], spacing=15.0, prob=0.82, parked=True)
    add_polyline_flow([(-15018.0, -9869.5), (-15140.0, -9846.0)], spacing=15.0, prob=0.82, parked=True)
    add_polyline_flow([(-15158.0, -9786.0), (-15075.0, -9642.0)], spacing=15.0, prob=0.80, parked=True)
    add_polyline_flow([(-15216.0, -9960.0), (-15178.0, -9830.0), (-15072.0, -9640.0)], spacing=54.0)

    # ========================================================================
    # HUB 2 (`nanyuan-xingong-master`): XINGONG WANDA HUB & NANYUAN BRT1 AXIS
    # ========================================================================
    hf_ys_nb = list(np.linspace(-11480.0, -10460.0, 14))
    hf_ys_sb = list(reversed(hf_ys_nb))
    add_polyline_flow([(hf_interp(_HF_E, float(y)) - 1.6, float(y)) for y in hf_ys_nb], spacing=56.0, bus_every=5, bus_paint="4ca638")
    add_polyline_flow([(hf_interp(_HF_E, float(y)) + 1.6, float(y)) for y in hf_ys_nb], spacing=62.0, bus_every=7, bus_paint="4ca638")
    add_polyline_flow([(hf_interp(_HF_W, float(y)) + 1.6, float(y)) for y in hf_ys_sb], spacing=56.0, bus_every=6, bus_paint="4ca638")
    add_polyline_flow([(hf_interp(_HF_W, float(y)) - 1.6, float(y)) for y in hf_ys_sb], spacing=62.0)

    # Huaifang South Rd (`槐房南路` along Wanda North Facade) Moving + Curbside Parked Cars (`F05-XG-F/R`!)
    add_polyline_flow([(-8310.0, -10722.2), (-7925.0, -10712.5)], spacing=44.0)
    add_polyline_flow([(-7925.0, -10708.5), (-8310.0, -10718.5)], spacing=46.0)
    add_polyline_flow([(-8215.0, -10724.5), (-8125.0, -10722.0)], spacing=14.0, prob=0.80, parked=True)
    add_polyline_flow([(-7910.0, -11080.0), (-7907.0, -10500.0)], spacing=74.0)

    # Nanyuan Rd Central Dedicated BRT1 Lanes (`快速公交1线` Cobalt-Blue Fleet, +/-4.55m flanking island stations!)
    ny_brt_nb = list(np.linspace(-11420.0, -9220.0, 22))
    ny_brt_sb = list(reversed(ny_brt_nb))
    add_polyline_flow(
        [(0.5 * (ny_interp(_NY_WM, float(y)) + ny_interp(_NY_EM, float(y))) + 4.55, float(y)) for y in ny_brt_nb],
        spacing=155.0, prob=0.96, bus_every=1, bus_paint="1664b8", taxi_every=0,
    )
    add_polyline_flow(
        [(0.5 * (ny_interp(_NY_WM, float(y)) + ny_interp(_NY_EM, float(y))) - 4.55, float(y)) for y in ny_brt_sb],
        spacing=160.0, prob=0.96, bus_every=1, bus_paint="1664b8", taxi_every=0,
    )

    # Nanyuan Rd Dual 3-Lane Main Carriageways & Surveyed Service Roads (`_NY_ES` & `_NY_WS`)
    for off_ny, sp_ny, be_ny in ((-1.8, 54.0, 0), (1.8, 56.0, 8)):
        add_polyline_flow([(ny_interp(_NY_EM, float(y)) + off_ny, float(y)) for y in ny_brt_nb], spacing=sp_ny, bus_every=be_ny, bus_paint="2878b2")
        add_polyline_flow([(ny_interp(_NY_WM, float(y)) + off_ny, float(y)) for y in ny_brt_sb], spacing=sp_ny, bus_every=be_ny, bus_paint="9e2a2b")

    # Service Road Moving Taxis/Cars + Roadside Parked Cars (keeping `F01-JM` `-10445..-10365` zero-parked!)
    add_polyline_flow([(ny_interp(_NY_ES, float(y)) - 0.2, float(y)) for y in np.linspace(-11350.0, -10540.0, 10)], spacing=68.0, taxi_every=3)
    add_polyline_flow([(ny_interp(_NY_ES, float(y)) - 0.2, float(y)) for y in np.linspace(-10180.0, -9320.0, 10)], spacing=68.0, taxi_every=3)
    add_polyline_flow([(ny_interp(_NY_ES, float(y)) + 3.2, float(y)) for y in np.linspace(-11020.0, -10860.0, 6)], spacing=16.0, prob=0.76, parked=True)
    add_polyline_flow([(ny_interp(_NY_WS, float(y)) + 0.2, float(y)) for y in np.linspace(-9560.0, -11350.0, 16)], spacing=72.0, taxi_every=4)

    add_polyline_flow([(-6100.0, -9905.0), (-5235.0, -9852.0)], spacing=72.0, bus_every=8)
    add_polyline_flow([(-5235.0, -9842.0), (-6100.0, -9895.0)], spacing=72.0)

    # ========================================================================
    # HUB 3 (`fushi-tiancun-master`): FUSHI RD BRT4 & TIANCUN JINGLIANG PLAZA
    # ========================================================================
    L_fs = FUSHI_VIADUCT_LINE.length
    s_fs_eb = list(np.linspace(30.0, L_fs - 30.0, 26))
    s_fs_wb = list(reversed(s_fs_eb))

    # 1. Fushi Rd Ground South Carriageway (Eastbound: `-9.8m` & `-13.6m`, incl. Cobalt-Blue BRT4 `city-bus` fleet!)
    for lat_eb, sp_eb, be_eb in ((-9.8, 42.0, 5), (-13.6, 46.0, 0)):
        pts_eb = [(fushi_frame_at_s(float(sv))[0] + fushi_frame_at_s(float(sv))[3] * lat_eb,
                   fushi_frame_at_s(float(sv))[1] + fushi_frame_at_s(float(sv))[4] * lat_eb) for sv in s_fs_eb]
        add_polyline_flow(pts_eb, spacing=sp_eb, bus_every=be_eb, bus_paint="1b68ba", taxi_every=5)

    # 2. Fushi Rd Ground North Carriageway (Westbound: `+9.6m` & `+13.4m`, incl. Cobalt-Blue BRT4 `city-bus` fleet!)
    for lat_wb, sp_wb, be_wb in ((9.6, 44.0, 5), (13.4, 48.0, 0)):
        pts_wb = [(fushi_frame_at_s(float(sv))[0] + fushi_frame_at_s(float(sv))[3] * lat_wb,
                   fushi_frame_at_s(float(sv))[1] + fushi_frame_at_s(float(sv))[4] * lat_wb) for sv in s_fs_wb]
        add_polyline_flow(pts_wb, spacing=sp_wb, bus_every=be_wb, bus_paint="1b68ba", taxi_every=5)

    # 3. Fushi Rd Elevated Expressway Viaduct Deck Traffic (`Z = 9.93m`, BRT4 Elevated Rapid Buses + Cars!)
    pts_vd_eb = [(fushi_frame_at_s(float(sv))[0] - fushi_frame_at_s(float(sv))[3] * 5.8,
                  fushi_frame_at_s(float(sv))[1] - fushi_frame_at_s(float(sv))[4] * 5.8) for sv in s_fs_eb]
    pts_vd_wb = [(fushi_frame_at_s(float(sv))[0] + fushi_frame_at_s(float(sv))[3] * 5.8,
                  fushi_frame_at_s(float(sv))[1] + fushi_frame_at_s(float(sv))[4] * 5.8) for sv in s_fs_wb]
    add_polyline_flow(pts_vd_eb, z_road=9.93, spacing=58.0, bus_every=4, bus_paint="1b68ba")
    add_polyline_flow(pts_vd_wb, z_road=9.93, spacing=58.0, bus_every=4, bus_paint="1b68ba")

    # 4. Hanhe Rd / Yuquan Rd (`旱河路 / 玉泉路` N-S Main & Auxiliary Lanes, `Pano_W21_facade`, `H05-YS-F/R`)
    add_polyline_flow([(-17892.2, 990.0), (-17890.8, 1965.0), (-17890.8, 2430.0)], spacing=48.0, bus_every=7, bus_paint="2a7bb5")
    add_polyline_flow([(-17909.5, 2430.0), (-17909.5, 1965.0), (-17908.5, 990.0)], spacing=48.0, bus_every=7, bus_paint="2a7bb5")
    # Jingliang Plaza East Auxiliary Lane & Forecourt Parked Cars (`W21_facade`!)
    add_polyline_flow([(-17876.8, 2005.0), (-17876.8, 2410.0)], spacing=56.0, taxi_every=3)
    add_polyline_flow([(-17854.0, 2068.0), (-17854.0, 2215.0)], spacing=14.5, prob=0.78, parked=True)

    # 5. Tiancun Rd (`田村路` E-W Corridor across `[-18820 .. -17080]`)
    add_polyline_flow([(-18820.0, 1972.5), (-17900.0, 1972.0), (-17295.0, 1943.5), (-17080.0, 1933.0)], spacing=56.0, bus_every=7, bus_paint="9e2a2b")
    add_polyline_flow([(-17080.0, 1939.5), (-17295.0, 1950.5), (-17900.0, 1980.5), (-18820.0, 1981.5)], spacing=56.0, bus_every=7, bus_paint="2a7bb5")

    out_file = dest_dir / "pinned_traffic.json"
    out_file.write_text(json.dumps(actors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[FENGTAI REV_02 PINNED TRAFFIC OK] Wrote {len(actors)} wheeled GLB vehicles (min cam clearance >= {MIN_CAMERA_CLEARANCE_M}m) -> {out_file}")
    return out_file


if __name__ == "__main__":
    generate_pinned_traffic()
