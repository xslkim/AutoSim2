"""Rebuild BJ06 H04 Fushi Rd Elevated Expressway & BRT4 Corridor (`fushi-brt`, cell [-19, 1])."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import ORIGIN, build_street

# World-aligned local frame (`ORIGIN = (-18100.0, 1650.0, 0.0)`, `rotation_deg = 0.0`):
#   wx = -18100.0 + lx, wy = 1650.0 + ly
# Registered `W21_axis` sits at (-18063.0, 1650.6) -> local (37.0, 0.6), heading 103.04 deg.
# Main: ground-level driving perspective under the multi-girder viaduct & BRT4 station box;
# Offset: shifted -8.5 m WNW & +6.8 m N onto north sidewalk/bike verge for clear pier/overpass occlusion reversal.
VIEWS = [
    dict(id="Main", eye=[35.5, 1.0, 2.05], target=[95.0, -15.0, 3.80], hfov=86.0),
    dict(id="Offset", eye=[27.5, 7.6, 1.85], target=[88.0, -18.5, 5.20], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "fushi-brt",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=ORIGIN,
        rotation_deg=0.0,
        context=build_context,
        match_reference_frame=True,
    )
