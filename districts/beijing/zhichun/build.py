"""Rebuild the independent BJ03 A02 Zhichun Road Line 13 Viaduct & Old Facade package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble
from blocks import build_blocks
from context import build_context
from corridor import build_corridor
from landmark import build_landmark
from street import build_street

if __name__ == "__main__":
    assemble(
        "zhichun",
        dict(
            street=build_street,
            blocks=build_blocks,
            landmark=build_landmark,
            corridor=build_corridor,
        ),
        [
            dict(id="Main", eye=[0.0, 0.0, 2.35], target=[32.0, -0.5, 5.15], hfov=86.0),
            dict(id="Offset", eye=[7.6, -4.9, 1.72], target=[34.0, 2.5, 5.55], hfov=78.0),
            dict(id="Facade", eye=[-278.4, 4.4, 2.35], target=[-248.0, -24.0, 7.6], hfov=86.0),
        ],
        origin=(-10519.5, 7159.9, 0.0),
        context=build_context,
        match_reference_frame=True,
    )
