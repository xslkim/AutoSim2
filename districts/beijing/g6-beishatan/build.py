"""Rebuild the independent BJ03 B02 G6 Expressway Beishatan (g6-beishatan) package."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble
from blocks import build_blocks
from context import build_context
from road import build_road
from scene import build_greenery, build_traffic


if __name__ == "__main__":
    # Unified ENU frame inside Tile [-8, 9] (bounds [-8000, 9000, -7000, 10000]).
    # rotation_deg = 35.56 aligns local +Y with G6 NW heading 324.44 deg (QH_02_axis).
    assemble(
        "g6-beishatan",
        dict(
            road=build_road,
            blocks=build_blocks,
            greenery=build_greenery,
            traffic=build_traffic,
        ),
        [
            dict(id="Main", eye=[-5.2, 0.0, 2.42], target=[-2.0, 95.0, 4.55], hfov=87.5),
            dict(id="Offset", eye=[-10.3, 11.5, 2.35], target=[16.5, 86.0, 12.6], hfov=82.0),
        ],
        origin=(-7807.8, 9755.3, 0.0),
        rotation_deg=35.56,
        context=build_context,
        match_reference_frame=True,
    )
