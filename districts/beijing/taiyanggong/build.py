"""Rebuild BJ06 C09 Taiyanggong Middle Rd & CapitaMall Taiyanggong package (`taiyanggong`)."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

# Local frame: origin at registered TYG_02 station (-1370.8, 6653.1, 0.0), rotation_deg = -38.60
# +Y = NE along Taiyanggong Middle Rd (heading 38.60 deg), +X = SE toward CapitaMall, -X = NW across median fence
VIEWS = [
    dict(id="Main", eye=[0.0, 0.0, 2.45], target=[2.6, 62.0, 3.55], hfov=86.0),
    dict(id="Offset", eye=[-6.6, -8.2, 2.05], target=[18.5, 42.0, 9.80], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "taiyanggong",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(-1370.8, 6653.1, 0.0),
        rotation_deg=-38.60,
        context=build_context,
        match_reference_frame=True,
    )
