"""Build BJ06 F03 `fengke` (Fengke Rd Tech-Park Boulevard & Waihuan West Rd real junction)."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import OX, OY, build_street

# Registered `S18_axis` is at (-14112.6, -9518.7), heading = 0.11 deg (due North), pitch = 0.0 deg, hfov = 86.0 deg.
# Offset shifts 7.2 m West + 8.5 m North (~11.1 m displacement across carriageway) for independent oblique tower parallax.
VIEWS = [
    dict(id="Main", eye=[0.0, 0.0, 2.45], target=[0.096, 50.000, 2.45], hfov=86.0),
    dict(id="Offset", eye=[-7.2, 8.5, 2.05], target=[3.50, 58.00, 3.40], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "fengke",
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
