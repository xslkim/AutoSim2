"""Build BJ06 F01 `nanyuan-brt` (Nanyuan Rd BRT1 Island Station & Y=-11000 4-carriageway south seam)."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import OX, OY, build_street

# Registered `S16_axis` is at (-5164.4, -10587.4), heading = 349.77 deg, pitch = 0.0 deg, hfov = 86.0 deg.
# Offset shifts 7.5 m East + 6.0 m South onto the east divider verge for independent lateral parallax & occlusion reversal.
VIEWS = [
    dict(id="Main", eye=[0.0, 0.0, 2.45], target=[-8.880, 49.205, 2.45], hfov=86.0),
    dict(id="Offset", eye=[7.5, -6.0, 2.15], target=[-9.50, 48.00, 3.10], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "nanyuan-brt",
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
