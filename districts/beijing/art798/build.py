"""Rebuild the independent BJ03 C01 798 Art Zone (706 North 1st St) package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

VIEWS = [
    dict(id="Main", eye=[-0.1, 0.1, 2.45], target=[-16.9, 36.4, 5.10], hfov=88.0),
    dict(id="Offset", eye=[5.6, -2.4, 1.82], target=[-11.0, 30.0, 5.10], hfov=85.0),
]

if __name__ == "__main__":
    assemble(
        "art798",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(2894.0, 8257.0, 0.0),
        rotation_deg=0.0,
        context=build_context,
        match_reference_frame=True,
    )
