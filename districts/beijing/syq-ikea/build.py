"""Rebuild the independent BJ03 C04 Siyuanqiao interchange & IKEA megastore package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

VIEWS = [
    dict(id="Main", eye=[0.0, 0.0, 2.48], target=[25.3, 54.3, 3.30], hfov=86.0),
    dict(id="Offset", eye=[12.5, 4.8, 1.80], target=[36.0, 52.0, 4.20], hfov=80.0),
    # Diagnostic-only single-tile check camera matching SYQ_01_facade heading=66.99 deg & pitch=-0.97 deg
    # (NO `reference` key: does not replace or disguise the cross-tile conflict on Ref_SYQ_01_facade!)
    dict(id="Check_Ikea", eye=[-2.0, -0.29, 2.48], target=[19.123, 45.029, 1.6334], hfov=86.0),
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
        context=build_context,
        match_reference_frame=True,
    )
