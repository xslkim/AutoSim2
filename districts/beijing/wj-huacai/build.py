"""Rebuild the independent BJ03 C08 Guangshun North St & Wangjing Huacai Center GTA/R72 1080p64 package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

VIEWS = [
    dict(id="Main", eye=[0.0, -2.1, 2.38], target=[0.48, 60.0, 16.90], hfov=90.5),
    dict(id="Offset", eye=[-13.2, -1.8, 2.20], target=[-1.2, 60.0, 16.90], hfov=90.0),
]

if __name__ == "__main__":
    assemble(
        "wj-huacai",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(399.2, 10947.9, 0.0),
        rotation_deg=-90.0,
    )
