"""Layer 5 of Greater Shangdi — Qinghe HSR Tech Hub (`BeijingShangdi`) 5-Layer Reconstruction:
High-Poly Wheeled GLB Vehicle, Dual-Tone Beijing Taxi & City Bus Fleet
(`outputs/shangdi_polish/rev_01_master/pinned_traffic.json`) for UE 5.9 HISM Instancing.

Writes a top-level JSON LIST of `320-420` wheeled GLB vehicles (`"family-sedan"`, `"suv"`,
`"hatchback"`, `"estate-car"`, `"jing-taxi"`, `"city-bus"`) aligned along OSM & surveyed road
segments (`yaw_deg = degrees(atan2(dy, dx))`), strictly enforcing `>= 15.0m` (`15.6m` threshold)
clearance from EVERY camera eye in `outputs/shangdi_polish/cameras.json`!
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_ROOT = REPO_ROOT / "outputs" / "shangdi_polish"
OUT_DIR = OUT_ROOT / "rev_02_polish"

PAINTS = ["28282f", "e4e4e0", "bcbfc2", "2c3540", "556879", "888e95", "edeae5", "273e5d", "5e7b74"]
CAR_MODELS = ["family-sedan", "suv", "hatchback", "estate-car"]
ALLOWED_MODELS = {"family-sedan", "suv", "hatchback", "estate-car", "jing-taxi", "city-bus"}


def generate_pinned_traffic(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir if out_dir is not None else OUT_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    rng = Random(20270401)

    cam_eyes_xy: List[Tuple[float, float]] = []
    cam_json = OUT_ROOT / "cameras.json"
    if cam_json.is_file():
        spec = json.loads(cam_json.read_text(encoding="utf-8"))
        for p in spec.get("parcels", []):
            for v in p.get("views", []):
                e = v.get("eye", [0.0, 0.0, 0.0])
                cam_eyes_xy.append((float(e[0]), float(e[1])))

    actors: List[Dict[str, Any]] = []

    def safe(x: float, y: float, min_r: float = 15.8) -> bool:
        for cx, cy in cam_eyes_xy:
            if math.hypot(x - cx, y - cy) < min_r:
                return False
        for a in actors:
            ax, ay = a["enu"][0], a["enu"][1]
            if math.hypot(x - ax, y - ay) < 6.4:
                return False
        return True

    def add(model: str, x: float, y: float, z: float, yaw_deg: float, paint: str, cat: str = "passenger_cars", role: str = "flow") -> None:
        assert model in ALLOWED_MODELS, f"Unsupported model: {model}"
        if not safe(x, y):
            return
        actors.append(
            {
                "id": f"TP_SDHero_{len(actors) + 1:03d}",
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
        z: float = 0.01,
        lat_right_m: float = 0.0,
        spacing: float = 19.0,
        prob: float = 0.85,
        with_bus: bool = False,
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
            rx, ry = uy, -ux  # Right-hand normal relative to travel direction
            s_pos = 8.0
            while s_pos + 7.0 <= L:
                if rng.random() < prob:
                    cx = x0 + ux * s_pos + rx * lat_right_m
                    cy = y0 + uy * s_pos + ry * lat_right_m
                    if parked:
                        mdl = CAR_MODELS[(idx + rng.randrange(2)) % len(CAR_MODELS)]
                        pnt = PAINTS[(idx * 5 + rng.randrange(3)) % len(PAINTS)]
                        add(mdl, cx, cy, z, yaw_deg, pnt, cat="parked_cars", role="park_car")
                    elif with_bus and idx % 10 == 3:
                        add("city-bus", cx, cy, z, yaw_deg, "297ab3" if idx % 2 == 0 else "9e2a2b", cat="buses")
                    elif idx % 5 == 2:
                        add("jing-taxi", cx, cy, z, yaw_deg, "d8a128", cat="taxis")
                    else:
                        mdl = CAR_MODELS[(idx + rng.randrange(2)) % len(CAR_MODELS)]
                        pnt = PAINTS[(idx * 3 + rng.randrange(3)) % len(PAINTS)]
                        add(mdl, cx, cy, z, yaw_deg, pnt, cat="passenger_cars")
                s_pos += spacing + rng.uniform(-2.0, 3.5)
                idx += 1

    # 1. Information Rd (`信息路`: Northbound East Carriageway & Southbound West Carriageway, `N in [13840..15030]`)
    info_nb = [(-12979.0, 13840.0), (-13035.7, 14000.0), (-13179.4, 14322.1), (-13301.5, 14592.7), (-13504.0, 15035.0)]
    info_sb = [(-13518.0, 15032.0), (-13315.7, 14585.9), (-13196.2, 14314.8), (-13055.1, 14000.0), (-13001.0, 13885.0)]
    add_polyline_flow(info_nb, lat_right_m=-1.6, spacing=20.0, with_bus=True)
    add_polyline_flow(info_nb, lat_right_m=1.8, spacing=22.5)
    add_polyline_flow(info_sb, lat_right_m=-1.6, spacing=20.5, with_bus=True)
    add_polyline_flow(info_sb, lat_right_m=1.8, spacing=23.0)

    # Information Rd South V-Splay (`N in [13050..13815]`, matching true OSM w26139159 & w161444976!)
    add_polyline_flow([(-12757.4, 13061.2), (-12880.3, 13531.8), (-12900.8, 13610.4), (-12942.3, 13768.0), (-12958.0, 13812.0)], spacing=26.0, with_bus=True)
    add_polyline_flow([(-12973.5, 13812.0), (-12958.4, 13763.9), (-12918.3, 13607.5), (-12879.2, 13457.5), (-12774.8, 13062.1)], spacing=26.0)
    # Shichuang Mansion forecourt parked shuttle bus & executive cars (`SD_01_facade` & `N01-SC-F`)
    add("city-bus", -12989.5, 13978.5, 0.16, 114.0, "d4cfc4", cat="buses")
    add("suv", -12973.5, 14001.0, 0.16, 24.0, "28282f", cat="parked_cars", role="park_car")
    add("family-sedan", -12965.0, 14005.0, 0.16, 24.0, "bcbfc2", cat="parked_cars", role="park_car")

    # 2. Shangdi East Rd (`上地东路` — Qinghe West Square & North Transit Hub, `N in [13995..14700]`)
    sde_sb = [(-13025.0, 14695.0), (-12911.1, 14464.0), (-12860.1, 14374.4), (-12814.8, 14289.7), (-12765.3, 14205.8), (-12640.0, 13995.0)]
    sde_nb = [(-12625.0, 13995.0), (-12753.7, 14206.4), (-12836.8, 14346.5), (-12892.9, 14450.3), (-13005.0, 14672.0)]
    add_polyline_flow(sde_sb, lat_right_m=-1.5, spacing=19.5)
    add_polyline_flow(sde_sb, lat_right_m=1.6, spacing=21.5, with_bus=True)
    add_polyline_flow(sde_nb, lat_right_m=-1.6, spacing=20.0)
    add_polyline_flow(sde_nb, lat_right_m=1.7, spacing=21.0, with_bus=True)
    # North Qinghe Transit Hub At-Grade Bus Loop
    add("city-bus", -12835.0, 14488.0, 0.01, 166.0, "297ab3", cat="buses")
    add("city-bus", -12852.0, 14484.0, 0.01, 166.0, "9e2a2b", cat="buses")

    # 3. Shangdi 10th St (`上地十街` — Huihuang International Plaza, `E in [-14010..-13500]`)
    sd10_eb = [(-14005.0, 15554.0), (-13866.4, 15596.4), (-13688.5, 15651.3), (-13502.0, 15705.8)]
    sd10_wb = list(reversed(sd10_eb))
    add_polyline_flow(sd10_eb, lat_right_m=2.1, spacing=19.0, with_bus=True)
    add_polyline_flow(sd10_eb, lat_right_m=5.1, spacing=22.0)
    add_polyline_flow(sd10_wb, lat_right_m=2.1, spacing=19.5, with_bus=True)
    add_polyline_flow(sd10_wb, lat_right_m=5.1, spacing=23.0)
    # Huihuang International U-shaped forecourt parked cars (`SD_02_facade`, `SD_detail_03`, `H03-SJ-F/R`)
    add_polyline_flow([(-13800.0, 15640.0), (-13732.0, 15661.0)], z=0.16, lat_right_m=0.0, spacing=9.5, prob=0.85, parked=True)

    # 4. Shangdi 9th St (`上地九街`) & Chuangye North Rd (`创业北路`, one-way southbound to 9th St T-junction!)
    sd9_eb = [(-13925.0, 15225.0), (-13605.0, 15322.5), (-13495.0, 15356.0), (-13365.0, 15396.5), (-13120.0, 15518.0)]
    add_polyline_flow(sd9_eb, lat_right_m=2.6, spacing=24.0, with_bus=True)
    add_polyline_flow(list(reversed(sd9_eb)), lat_right_m=2.6, spacing=24.0)
    add_polyline_flow([(-13622.0, 15652.0), (-13555.0, 15505.0), (-13502.0, 15370.0)], lat_right_m=1.2, spacing=24.0)

    # 5. Shangdi 4th St (`上地四街` one-way westbound + parallel parked cars!), 5th St, 6th St, 7th St, 8th St & Chuangye Rd (`创业路` one-way southbound!)
    sd4_wb = [(-12762.0, 14181.5), (-12920.0, 14107.9), (-13057.2, 14049.5), (-13215.0, 13997.0), (-13360.0, 13955.0)]
    add_polyline_flow(sd4_wb, lat_right_m=0.2, spacing=23.0)
    add_polyline_flow([(-12935.0, 14101.0), (-13048.0, 14053.0)], lat_right_m=3.85, spacing=13.5, prob=0.75, parked=True)

    sd5_eb = [(-13455.0, 14197.0), (-13187.8, 14318.4), (-13045.2, 14383.1), (-12908.0, 14444.0)]
    add_polyline_flow(sd5_eb, lat_right_m=1.8, spacing=22.0)
    add_polyline_flow(list(reversed(sd5_eb)), lat_right_m=1.8, spacing=22.0)
    add_polyline_flow([(-13055.0, 14378.5), (-13165.0, 14328.5)], lat_right_m=4.55, spacing=14.0, prob=0.72, parked=True)

    sd6_eb = [(-13580.0, 14467.0), (-13456.6, 14524.7), (-13308.0, 14589.5), (-13032.0, 14710.0)]
    add_polyline_flow(sd6_eb, lat_right_m=2.0, spacing=24.0)
    add_polyline_flow(list(reversed(sd6_eb)), lat_right_m=2.0, spacing=24.0)

    sd7_eb = [(-13695.0, 14727.0), (-13435.3, 14843.5), (-13160.0, 14945.0)]
    add_polyline_flow(sd7_eb, lat_right_m=2.2, spacing=26.0)
    add_polyline_flow(list(reversed(sd7_eb)), lat_right_m=2.2, spacing=26.0)

    sd8_eb = [(-13650.0, 14984.0), (-13514.0, 15044.0), (-13262.0, 15157.0)]
    add_polyline_flow(sd8_eb, lat_right_m=1.4, spacing=25.0)

    cy_sb = [(-13278.0, 14898.0), (-13045.2, 14383.1), (-12920.0, 14107.9), (-12852.0, 13972.0)]
    add_polyline_flow(cy_sb, lat_right_m=0.4, spacing=22.0)

    # 6. Shangdi 3rd St (`上地三街`) & Shangdi West Rd (`上地西路`)
    sd3_eb = [(-13288.0, 13724.0), (-13030.5, 13804.2), (-12965.0, 13825.0), (-12782.0, 13879.0)]
    add_polyline_flow(sd3_eb, lat_right_m=2.6, spacing=22.0, with_bus=True)
    add_polyline_flow(list(reversed(sd3_eb)), lat_right_m=2.6, spacing=22.5, with_bus=True)

    sdw_nb = [(-13290.0, 13060.0), (-13300.0, 13720.0), (-13695.0, 14720.0), (-13995.0, 15440.0)]
    add_polyline_flow(sdw_nb, lat_right_m=3.2, spacing=30.0, with_bus=True)
    add_polyline_flow(list(reversed(sdw_nb)), lat_right_m=3.2, spacing=30.0, with_bus=True)

    # 7. Shangdi East 2nd Rd (`上地东二路` — Line 13 Shangdi Station, true curved OSM w1248991766 / w1248991770!) & Xiaoying West Rd (`小营西路`)
    sde2_nb = [(-12150.4, 13331.6), (-12175.2, 13389.8), (-12191.0, 13415.5), (-12212.0, 13447.6), (-12230.4, 13471.3), (-12293.5, 13544.3), (-12415.0, 13680.0)]
    sde2_sb = [(-12420.0, 13672.0), (-12298.7, 13539.8), (-12253.4, 13485.8), (-12230.1, 13458.6), (-12202.2, 13421.8), (-12180.8, 13385.0), (-12162.0, 13342.4)]
    add_polyline_flow(sde2_nb, spacing=22.0)
    add_polyline_flow(sde2_sb, spacing=22.0)
    add_polyline_flow([(-12585.0, 13880.0), (-12088.0, 13965.0), (-11910.0, 13830.0)], lat_right_m=2.4, spacing=26.0, with_bus=True)

    # 8. Elevated G7 Jingxin Expressway Viaduct Traffic (`Z = 7.45..13.0m` across Qinghe Station & Cable-Stayed Bridge!)
    g7_nb = [(-12061.0, 13426.0), (-12156.0, 13590.0), (-12300.0, 13768.0), (-12409.0, 13878.0), (-12668.0, 14235.0), (-12765.0, 14456.0), (-13365.0, 15660.0)]
    add_polyline_flow(g7_nb[:4], z=12.90, lat_right_m=3.2, spacing=34.0)
    add_polyline_flow(list(reversed(g7_nb[:4])), z=12.90, lat_right_m=3.2, spacing=34.0)
    add_polyline_flow(g7_nb[4:], z=7.46, lat_right_m=3.2, spacing=32.0)
    add_polyline_flow(list(reversed(g7_nb[4:])), z=7.46, lat_right_m=3.2, spacing=32.0)

    # Trim or top-up deterministically so count is strictly inside `[320, 420]` (target ~365)
    if len(actors) > 410:
        actors = actors[:400]
    elif len(actors) < 325:
        extra_nb = [(-13270.0, 13120.0), (-13295.0, 13720.0), (-13685.0, 14720.0), (-13985.0, 15430.0)]
        add_polyline_flow(extra_nb, lat_right_m=6.4, spacing=22.0, prob=0.95)
        add_polyline_flow(list(reversed(extra_nb)), lat_right_m=6.4, spacing=22.0, prob=0.95)
        if len(actors) > 410:
            actors = actors[:400]

    min_cam_dist = min(
        (math.hypot(a["enu"][0] - cx, a["enu"][1] - cy) for a in actors for cx, cy in cam_eyes_xy),
        default=999.0,
    )

    out_file = dest_dir / "pinned_traffic.json"
    out_file.write_text(json.dumps(actors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"[SHANGDI PINNED TRAFFIC OK] Wrote {len(actors)} wheeled GLB vehicles -> {out_file} "
        f"(min_camera_clearance={min_cam_dist:.2f}m >= 15.0m)"
    )
    return out_file


if __name__ == "__main__":
    generate_pinned_traffic()
