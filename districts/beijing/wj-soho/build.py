"""Rebuild the independent BJ03 C06 Futong East Ave & Wangjing SOHO three-tower package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

VIEWS = [
    dict(id="Main", eye=[0.0, 0.0, 2.48], target=[-53.06, 28.00, 13.60], hfov=86.0),
    dict(id="Offset", eye=[-1.8, -22.5, 2.15], target=[-56.0, 22.0, 15.80], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "wj-soho",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(1788.0, 9372.6, 0.0),
        rotation_deg=22.37,
    )
