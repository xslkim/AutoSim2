"""Rebuild the independent BJ03 C04 Siyuanqiao interchange & IKEA megastore package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

VIEWS = [
    dict(id="Main", eye=[0.0, 0.0, 2.48], target=[25.3, 54.3, 3.30], hfov=86.0),
    dict(id="Offset", eye=[13.5, 4.8, 1.82], target=[38.0, 50.5, 4.25], hfov=80.0),
]

if __name__ == "__main__":
    assemble(
        "syq-ikea",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(-135.0, 7191.0, 0.0),
        rotation_deg=-42.0,
    )
