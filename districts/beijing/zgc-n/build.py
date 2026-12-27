"""Rebuild the independent BJ03 B01 North 4th Ring West Rd (zgc-n) street package."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble
from blocks import build_blocks
from road import build_road
from context import build_context
from scene import build_greenery, build_traffic


if __name__ == "__main__":
    # Unified ENU frame inside Tile [-13, 8] (bounds [-13000, 8000, -12000, 9000]).
    # Main matches ZGC_01_axis ((-12912.2, 8139.2), heading ~88.7 deg East);
    # Offset frames ZGC_01_facade (Ideal International Plaza full 19F crown,
    # curved 12F glass drum tower, T-junction zebra crosswalk & golden fence).
    assemble(
        "zgc-n",
        dict(
            road=build_road,
            blocks=build_blocks,
            greenery=build_greenery,
            traffic=build_traffic,
        ),
        [
            dict(id="Main", eye=[-12.2, -0.8, 2.45], target=[98.0, 1.6, 4.1], hfov=86.0),
            dict(id="Offset", eye=[-13.5, 3.0, 2.45], target=[-57.5, -45.5, 25.8], hfov=88.0),
        ],
        origin=(-12900.0, 8140.0, 0.0),
        context=build_context, match_reference_frame=True,
    )
