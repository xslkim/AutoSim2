"""Rebuild BJ06 C13 Jinchan West Rd Happy Valley Entrance Plaza, Coaster & Pedestrian Overpass (`jinchan`).

Two stereo-linked stations 41.6 m apart along Jinchan West Rd (`金蝉西路`, cell `[3, -6]`, `[3000, -6000, 4000, -5000]`):
  - `E14_axis` at `(3200.1, -5047.7)`, heading `343.33 deg` (northward boulevard vista toward the Mediterranean
    3-arch themed pedestrian overpass `Z_clear = 5.45 m`, NE residential towers, and OCT Grand Theatre on left).
  - `E14_facade` at `(3200.0, -5089.3)`, heading `283.83 deg` (westward plaza vista across green roadside railing,
    foreground winter tree, parked e-bikes, Happy Valley entrance plaza, red roller-coaster arch & Wonder Mountain,
    with shared festive red-drum sculptures, 4 silver flagpoles & OCT Grand Theatre on right).
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

# World-aligned tile-center frame: origin = (3500.0, -5500.0, 0.0), rotation_deg = 0.0
# core bounds [3000, -6000, 4000, -5000] == local lx in [-500, +500], ly in [-500, +500]
# Ref_E14_axis is at (-299.9, +452.3); Ref_E14_facade is at (-300.0, +410.7).
VIEWS = [
    dict(id="Main", eye=[-299.9, 448.5, 2.45], target=[-313.5, 498.0, 4.30], hfov=86.0),
    dict(id="Offset", eye=[-308.6, 434.5, 1.95], target=[-348.0, 476.0, 7.10], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "jinchan",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(3500.0, -5500.0, 0.0),
        rotation_deg=0.0,
        context=build_context,
        match_reference_frame=True,
    )
