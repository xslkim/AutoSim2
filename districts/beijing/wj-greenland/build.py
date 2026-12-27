"""Rebuild the independent BJ03 C07 Hongtai East St & Wangjing Greenland Center GTA/R72 1080p64 package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

VIEWS = [
    dict(id="Main", eye=[-1.8, -3.0, 2.48], target=[25.77, 54.18, 23.20], hfov=88.5),
    dict(id="Offset", eye=[25.5, -0.6, 2.25], target=[45.5, 58.5, 23.80], hfov=88.0),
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
    )
