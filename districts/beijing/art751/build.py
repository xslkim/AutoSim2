"""Rebuild the independent BJ03 C02 751 D·Park overhead steam-pipe street package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

VIEWS = [
    dict(id="Main", eye=[-0.3, -0.1, 2.45], target=[46.0, -0.8, 3.85], hfov=86.0),
    dict(id="Offset", eye=[9.2, -2.2, 1.76], target=[34.5, 8.6, 4.25], hfov=80.0),
]

if __name__ == "__main__":
    assemble(
        "art751",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(3145.0, 8278.0, 0.0),
        rotation_deg=0.0,
    )
