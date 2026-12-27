"""Rebuild the independent BJ03 A03 Bagou Rd BHG Mall & Wanliu Middle Rd package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble
from blocks import build_blocks
from corridor import build_corridor
from landmark import build_landmark
from street import build_street
from context import build_context

if __name__ == "__main__":
    assemble(
        "wanliu",
        dict(
            street=build_street,
            blocks=build_blocks,
            landmark=build_landmark,
            corridor=build_corridor,
        ),
        [
            dict(id="Main", eye=[0.0, 0.0, 2.35], target=[48.0, -2.0, 5.2], hfov=86.0),
            dict(id="Offset", eye=[7.5, -4.5, 1.75], target=[50.0, 1.8, 4.9], hfov=78.0),
            dict(id="Mall", eye=[0.0, 0.0, 2.35], target=[-16.5, -52.0, 11.2], hfov=86.0),
            dict(id="WanliuAve", eye=[111.7, -358.5, 2.30], target=[118.2, -308.5, 4.8], hfov=86.0),
        ],
        origin=(-14298.1, 6932.9, 0.0),
        context=build_context,
    )
