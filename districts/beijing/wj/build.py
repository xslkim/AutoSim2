"""Rebuild the independent BJ03 C05 Wangjing Xiyuan Zone 4 residential & retail podium package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

VIEWS = [
    dict(id="Main", eye=[0.0, 0.0, 2.48], target=[-43.3, 41.5, 19.46], hfov=86.0),
    dict(id="Offset", eye=[2.2, -6.5, 2.15], target=[-16.5, 48.0, 10.50], hfov=84.0),
]

if __name__ == "__main__":
    assemble(
        "wj",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(908.5, 9661.8, 0.0),
        rotation_deg=50.57,
        context=build_context,
        match_reference_frame=True,
    )
