"""Rebuild the independent BJ03 A05 Chengfu Road Wudaokou Line 13 Station package."""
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
        "wudaokou",
        dict(
            street=build_street,
            blocks=build_blocks,
            landmark=build_landmark,
            corridor=build_corridor,
        ),
        [
            dict(id="Main", eye=[0.0, 0.0, 2.32], target=[56.0, -2.2, 4.3], hfov=86.0),
            dict(id="Offset", eye=[8.8, -6.2, 1.80], target=[62.0, -4.0, 5.4], hfov=80.0),
        ],
        origin=(-10769.6, 8993.2, 0.0),
        context=build_context,
    )
