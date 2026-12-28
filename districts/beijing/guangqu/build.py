"""Rebuild BJ06 C12 Guangqu Expressway Viaduct & Baiziwan South 1st Rd Loft Street (`guangqu`).

Two distinct locations (~499.8 m apart inside cell `[3, -3]`, `[3000, -3000, 4000, -2000]`):
  - Sub-Site A (`E13_axis` at `(3522.0, -2979.0)`, heading `264.20 deg`, 21 m north of south grid line `Y = -3000`):
    Guangqu Expressway continuous elevated multi-cell box-girder viaduct, cantilevered transverse portal bent
    at Guanghua Ave (`广化大街`, `w373962310`/`w373962322`), pedestrian overpass link, under-bridge carriageways & red bike lane.
  - Sub-Site B (`E13_facade` at `(3597.3, -2484.9)`, heading `106.66 deg`):
    Baiziwan South 1st Rd (`百子湾南一路`, `w1360873415`) & Yanhai Silo City (`沿海赛洛城`) minimalist white-grey stepped Loft apartments & ground-floor shops.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

# World-aligned tile-center frame: origin = (3500.0, -2500.0, 0.0), rotation_deg = 0.0
# core bounds [3000, -3000, 4000, -2000] == local lx in [-500, +500], ly in [-500, +500]
# Ref_E13_axis is at (+22.0, -479.0); Ref_E13_facade is at (+97.3, +15.1).
VIEWS = [
    dict(id="Main", eye=[19.5, -479.2, 2.45], target=[-42.0, -484.8, 3.20], hfov=86.0),
    dict(id="Offset", eye=[28.0, -485.6, 1.95], target=[-34.0, -473.8, 5.40], hfov=86.0),
    dict(id="Baiziwan_Offset", eye=[89.5, 19.2, 1.95], target=[146.0, 2.2, 10.60], hfov=84.0),
]

if __name__ == "__main__":
    assemble(
        "guangqu",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(3500.0, -2500.0, 0.0),
        rotation_deg=0.0,
        context=build_context,
        match_reference_frame=True,
    )
