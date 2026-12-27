"""Rebuild the independent BJ03 C07 Hongtai East St & Wangjing Greenland Center package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

VIEWS = [
    dict(id="Main", eye=[-1.8, -3.0, 2.48], target=[25.77, 54.18, 23.20], hfov=88.5),
    dict(id="Offset", eye=[6.4, 0.2, 1.96], target=[33.2, 50.0, 22.80], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "wj-greenland",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(2051.3, 9715.3, 0.0),
        rotation_deg=-43.09,
        context=build_context,
        match_reference_frame=True,
    )
