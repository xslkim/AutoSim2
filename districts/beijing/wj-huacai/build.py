"""Rebuild the independent BJ03 C08 Guangshun North St & Wangjing Huacai Center package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

VIEWS = [
    dict(id="Main", eye=[0.0, 0.0, 2.50], target=[0.48, 60.0, 18.58], hfov=90.0),
    dict(id="Offset", eye=[8.2, 3.2, 1.95], target=[-2.0, 58.0, 19.20], hfov=88.0),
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
        context=build_context,
        match_reference_frame=True,
    )
