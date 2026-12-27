"""Rebuild the independent BJ03 B03 G6 East Service Rd Macalline (g6-east) package."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble
from blocks import build_blocks
from context import build_context
from road import build_road
from scene import build_greenery, build_traffic


if __name__ == "__main__":
    # Unified ENU frame inside Tile [-8, 10] (bounds [-8000, 10000, -7000, 11000]).
    # Main matches QH_02_facade ((-7940.3, 10031.3), heading 17.95 deg NNE);
    # Offset shifts 8m West & 18m North to verify left G6 retaining wall height
    # differential alongside the right diamond-facade setback & forecourt parking.
    assemble(
        "g6-east",
        dict(
            road=build_road,
            blocks=build_blocks,
            greenery=build_greenery,
            traffic=build_traffic,
        ),
        [
            dict(id="Main", eye=[2.2, -6.5, 2.45], target=[8.8, 72.0, 9.6], hfov=94.0),
            dict(id="Offset", eye=[3.8, 8.5, 2.22], target=[-10.5, 78.0, 6.2], hfov=86.0),
        ],
        origin=(-7940.0, 10032.0, 0.0),
        rotation_deg=0.0,
        context=build_context,
        match_reference_frame=True,
    )
