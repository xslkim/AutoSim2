"""Rebuild BJ06 H05 Tiancun Rd Residential-Commercial Corridor (`tiancun`, cell [-18, 1])."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import ORIGIN, build_street

# World-aligned local frame (`ORIGIN = (-17700.0, 1960.0, 0.0)`, `rotation_deg = 0.0`):
#   wx = -17700.0 + lx, wy = 1960.0 + ly
# Registered `W21_facade` sits at (-17662.6, 1963.1) -> local (37.4, 3.1), heading 28.77 deg.
# Main: driving perspective along divided Tiancun Rd with median hedge, delivery e-bikes & ground-floor shops;
# Offset: shifted -8.6 m W & +8.8 m N onto north bike/sidewalk verge for foreground parallax reversal.
VIEWS = [
    dict(id="Main", eye=[29.0, 0.5, 2.10], target=[90.0, 4.5, 4.20], hfov=86.0),
    dict(id="Offset", eye=[20.4, 9.3, 1.88], target=[78.0, -3.5, 5.20], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "tiancun",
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
