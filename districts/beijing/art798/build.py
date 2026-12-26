"""Rebuild the independent BJ03 C01 798 Art Zone (706 North 1st St) package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

VIEWS = [
    dict(id="Main", eye=[-0.1, 0.1, 2.45], target=[-16.9, 36.4, 5.10], hfov=88.0),
    dict(id="Offset", eye=[-8.2, 5.8, 1.68], target=[8.5, 34.0, 4.40], hfov=82.0),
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
    )
