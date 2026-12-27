"""Rebuild the independent BJ03 C03 Siyuanqiao Jingmi Rd & Airport Express viaduct package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

VIEWS = [
    dict(id="Main", eye=[0.0, 4.0, 2.48], target=[0.0, 64.0, 3.35], hfov=86.0),
    dict(id="Offset", eye=[5.6, 26.2, 1.82], target=[15.4, 43.5, 5.85], hfov=60.0),
]

if __name__ == "__main__":
    assemble(
        "jingmi",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(859.2, 7035.6, 0.0),
        rotation_deg=-40.23,
        context=build_context,
        match_reference_frame=True,
    )
