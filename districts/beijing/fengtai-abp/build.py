"""Build BJ06 F04 `fengtai-abp` (Waihuan West Rd ABP Headquarters Campus & X=-15000 east seam)."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import OX, OY, build_street

# Registered `S18_facade` is at (-15130.5, -9834.6), heading = 285.96 deg (WNW), pitch = 0.0 deg, hfov = 86.0 deg.
# Offset shifts 5.6 m South-West + 8.2 m West-North-West (~9.9 m displacement) for independent courtyard & HQ matrix parallax.
VIEWS = [
    dict(id="Main", eye=[0.0, 0.0, 2.45], target=[-48.074, 13.748, 2.45], hfov=86.0),
    dict(id="Offset", eye=[-8.2, -4.8, 2.05], target=[-56.50, 14.50, 3.30], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "fengtai-abp",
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
