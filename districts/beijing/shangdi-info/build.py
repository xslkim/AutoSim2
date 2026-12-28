"""Rebuild BJ06 H01 Information Rd & Shichuang Tower (`shangdi-info`, cell [-14, 13])."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import ORIGIN, build_street

# Local frame has rotation_deg = 0.0 around ORIGIN = (-13050.0, 13950.0, 0.0):
#   wx = -13050.0 + lx, wy = 13950.0 + ly
# Main: (-13030.6, 13935.5, 2.15) -> (-13050.0, 13996.0, 3.10) along Xinxi Rd boulevard
# Offset: shifted +8.6 m ENE & +8.5 m N to (-13022.0, 13944.0, 1.95) for genuine occlusion reversal
VIEWS = [
    dict(id="Main", eye=[19.4, -14.5, 2.15], target=[0.0, 46.0, 3.10], hfov=86.0),
    dict(id="Offset", eye=[28.0, -6.0, 1.95], target=[-3.0, 52.0, 4.40], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "shangdi-info",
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
