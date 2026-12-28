"""Build BJ06 F02 `nanyuan-heyi` (2020 Nanyuan Rd Heyi Neighborhood Retail & Y=-11000 4-carriageway north seam)."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import OX, OY, build_street

# Registered `S16_facade` is at (-5178.3, -11045.2), heading = 102.19 deg, pitch = +7.61 deg, hfov = 86.0 deg.
# Offset shifts 8.5 m South + 3.5 m East (~9.2 m displacement) for independent oblique parallax across median & forecourt.
VIEWS = [
    dict(id="Main", eye=[0.0, 0.0, 2.45], target=[48.873, -10.557, 9.130], hfov=86.0),
    dict(id="Offset", eye=[3.5, -8.5, 2.05], target=[50.00, -4.00, 8.20], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "nanyuan-heyi",
        dict(
            road=build_street,
            blocks=build_landmark,
            greenery=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(OX, OY, 0.0),
        rotation_deg=0.0,
        context=build_context,
        match_reference_frame=True,
    )
