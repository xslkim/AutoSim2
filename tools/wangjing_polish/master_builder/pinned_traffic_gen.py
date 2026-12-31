"""Generate Exact Pinned High-Poly Wheeled GLB Vehicle, Bus, Courier & Pedestrian Fleet
(`outputs/wangjing_polish/rev_03_master/pinned_traffic.json`) for UE 5.9 HISM Instancing.

Replaces low-poly procedural box cars across all key Greater Wangjing streetview corridors
with compliant 3-LOD wheeled GLB vehicles (`family-sedan`, `suv`, `hatchback`, `estate-car`,
`jing-taxi`, `city-bus`, `delivery-van`, `courier`, `commuter`), grounded cleanly at exact
surface elevations (`Z = 0.01 m` on carriageways, `Z = 1.05 m` on Huacai's 7-step terrace!).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from random import Random
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = REPO_ROOT / "outputs" / "wangjing_polish" / "rev_03_master"

PAINTS = ["e4e4e0", "2c3540", "bcbfc2", "556879", "28282f", "888e95", "edeae5", "273e5d"]
MODELS = ["family-sedan", "suv", "hatchback", "estate-car"]


def _l2w(origin: Tuple[float, float], rot_deg: float, lx: float, ly: float) -> Tuple[float, float]:
    r = math.radians(rot_deg)
    cr, sr = math.cos(r), math.sin(r)
    return (origin[0] + cr * lx - sr * ly, origin[1] + sr * lx + cr * ly)


def generate_pinned_traffic(out_dir: Path | None = None) -> Path:
    dest_dir = out_dir if out_dir is not None else OUT_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    rng = Random(20261231)
    actors: List[Dict[str, Any]] = []

    def add(model: str, x: float, y: float, z: float, yaw_deg: float, paint: str, cat: str = "parked_cars", pose: int = 0) -> None:
        actors.append(
            {
                "id": f"TP_WJHero_{len(actors) + 1:03d}",
                "category": cat,
                "model": model,
                "role": "park_car" if cat == "parked_cars" else "flow",
                "enu": [round(x, 3), round(y, 3), round(z, 3)],
                "yaw_deg": round(yaw_deg, 2),
                "paint": paint.lstrip("#").lower(),
                "pose": pose,
            }
        )

    def add_row(
        p0: Tuple[float, float],
        p1: Tuple[float, float],
        z: float,
        spacing: float = 7.2,
        skip_s: Tuple[Tuple[float, float], ...] = (),
        prob: float = 0.85,
    ) -> None:
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        yaw_deg = math.degrees(math.atan2(dy, dx))
        s_pos = 2.5
        idx = 0
        while s_pos + 4.2 <= L:
            if not any(sa <= s_pos <= sb for sa, sb in skip_s) and rng.random() < prob:
                cx = p0[0] + (dx / L) * s_pos
                cy = p0[1] + (dy / L) * s_pos
                mdl = MODELS[(idx + rng.randrange(2)) % len(MODELS)]
                pnt = PAINTS[(idx * 3 + rng.randrange(3)) % len(PAINTS)]
                add(mdl, cx, cy, z, yaw_deg, pnt)
            s_pos += spacing
            idx += 1

    # 1. WANGJING HUACAI CENTER (`wj-huacai`):
    #    - 2 perpendicular rows of parked SUVs/sedans on the elevated `Z = 1.05 m` granite terrace (`WJ_03_facade` & `C08-D`!)
    #    - Foreground white-and-blue transit bus (`city-bus`) on northbound Guangshun North St (`WJ_03_facade` right foreground!)
    for yc in range(10945, 10985, 3):
        if not (10963 <= yc <= 10971) and rng.random() < 0.82:
            add(rng.choice(MODELS), 442.6, float(yc) + 0.4, 1.05, 0.0 if rng.random() < 0.7 else 180.0, rng.choice(PAINTS))
        if not (10953 <= yc <= 10972) and rng.random() < 0.80:
            add(rng.choice(MODELS), 455.6, float(yc) + 0.4, 1.05, 180.0 if rng.random() < 0.7 else 0.0, rng.choice(PAINTS))
    add_row((428.5, 10942.0), (428.5, 10972.0), 0.01, spacing=8.5)
    add("family-sedan", 428.4, 10977.4, 0.01, 90.0, "edeae5")
    add("city-bus", 418.4, 10935.5, 0.01, 90.0, "297ab3", cat="buses")
    add("family-sedan", 414.6, 10952.0, 0.01, 90.0, "28282f", cat="passenger_cars")
    add("suv", 414.6, 11044.0, 0.01, 90.0, "e4e4e0", cat="passenger_cars")

    # 2. WANGJING GREENLAND CENTER & HONGTAI EAST ST (`wj-greenland`, `origin=(2051.3, 9715.3)`, `rot=-43.09`):
    #    - NE & SW curbside parked sedans/SUVs (`WJ_02_facade`, `WJ_02_axis`, `C07-F`!)
    #    - Foreground blue delivery e-bike rider (`courier`) in right bike/curb lane of `Ref_WJ_02_axis`!
    gl_org, gl_rot = (2051.3, 9715.3), -43.09
    add_row(_l2w(gl_org, gl_rot, 96.0, 15.1), _l2w(gl_org, gl_rot, 12.0, 15.1), 0.01, spacing=7.0, prob=0.90)
    add_row(_l2w(gl_org, gl_rot, 8.0, -4.6), _l2w(gl_org, gl_rot, 158.0, -4.6), 0.01, spacing=7.2, prob=0.90)
    cx_cour, cy_cour = _l2w(gl_org, gl_rot, 13.8, -1.8)
    add("courier", cx_cour, cy_cour, 0.01, gl_rot, "297ab3", cat="couriers", pose=2)
    cx_sed, cy_sed = _l2w(gl_org, gl_rot, 68.0, 1.8)
    add("family-sedan", cx_sed, cy_sed, 0.01, gl_rot, "2c3540", cat="passenger_cars")

    # 3. WANGJING ST & KOREATOWN (`wj`, `origin=(908.5, 9661.8)`, `rot=50.57`, `+Y = 140.57 deg CCW`):
    #    - Green-and-white transit bus on NE lane (`WJ_04_axis` & `C05-R`!)
    #    - Curbside parked cars along 2F Koreatown retail strip (`WJ_04_facade` & `C05-F`!)
    wj_org, wj_rot = (908.5, 9661.8), 50.57
    bx_bus, by_bus = _l2w(wj_org, wj_rot, 3.55, 24.5)
    add("city-bus", bx_bus, by_bus, 0.01, wj_rot + 90.0, "5e7b74", cat="buses")
    add_row(_l2w(wj_org, wj_rot, -13.1, -60.0), _l2w(wj_org, wj_rot, -13.1, 128.0), 0.01, spacing=6.8, skip_s=((72.0, 92.0),), prob=0.88)

    # 4. WANGJING SOHO & FUTONG EAST AVE (`wj-soho`, `origin=(1788.0, 9372.6)`, `rot=22.37`):
    so_org, so_rot = (1788.0, 9372.6), 22.37
    add_row(_l2w(so_org, so_rot, -10.8, 26.0), _l2w(so_org, so_rot, -10.8, -28.0), 0.01, spacing=8.2, prob=0.88)
    add_row(_l2w(so_org, so_rot, 17.2, -138.0), _l2w(so_org, so_rot, 17.2, -10.0), 0.01, spacing=7.2, prob=0.85)

    # 5. SIYUANQIAO & IKEA (`syq-ikea`, shifted ring frame `origin=(-22.49, 7089.69)`, `rot=-42.0`):
    #    - Matches Screenshot 1 Left (`Ref_SYQ_01_facade`): black sedan in left-center lane, red SUV on right lane, silver/white cars ahead!
    syq_org, syq_rot = (-22.49, 7089.69), -42.0
    for lx_c, ly_c, mdl_c, pnt_c, dir_sgn in (
        (-22.5, 9.2, "family-sedan", "28282f", 1.0),
        (-6.5, 1.4, "suv", "8c2626", 1.0),
        (-10.0, 13.8, "family-sedan", "e4e4e0", 1.0),
        (12.0, 9.5, "delivery-van", "e2e2df", 1.0),
        (18.0, 1.6, "estate-car", "bcbfc2", 1.0),
        (-54.0, 9.2, "suv", "2c3540", 1.0),
        (-36.0, 26.0, "jing-taxi", "d8a128", -1.0),
    ):
        wx_c, wy_c = _l2w(syq_org, syq_rot, lx_c, ly_c)
        add(mdl_c, wx_c, wy_c, 0.01, syq_rot if dir_sgn > 0 else (syq_rot + 180.0), pnt_c, cat="passenger_cars")

    out_file = dest_dir / "pinned_traffic.json"
    out_file.write_text(json.dumps(actors, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[PINNED TRAFFIC OK] Wrote {len(actors)} high-poly wheeled GLB actors -> {out_file}")
    return out_file


if __name__ == "__main__":
    generate_pinned_traffic()
