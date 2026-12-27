"""Rebuild the independent BJ03 B08 Beiyuan Rd Parallel Line 5 Viaduct (beiyuan) package."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble
from blocks import build_blocks
from context import build_context
from road import build_road
from scene import build_greenery, build_traffic


if __name__ == "__main__":
    # Unified local frame inside Tile [-4, 9] (bounds [-4000, 9000, -3000, 10000]).
    # Main matches TYG_01_axis (Beiyuan Rd looking North: continuous right-side Metro Line 5
    # concrete box-girder viaduct & white glazed sound barrier alternating piers with spring trees,
    # oncoming cars, white G-Wagon, and left-side 18-20F Sunshine Express bay-window slabs);
    # Offset matches TYG_01_facade with ~6 m SE parallax shift (framing turning red sedan, white
    # G-Wagon, SW brown-brick vertical-fin pavilion & Sunshine Express curved bay-window rhythm).
    assemble(
        "beiyuan",
        dict(
            road=build_road,
            blocks=build_blocks,
            greenery=build_greenery,
            traffic=build_traffic,
        ),
        [
            dict(id="Main", eye=[0.0, -0.6, 2.45], target=[-1.5, 92.0, 9.2], hfov=90.0),
            dict(id="Offset", eye=[5.2, -9.2, 2.38], target=[-36.5, 9.5, 16.0], hfov=95.0),
        ],
        origin=(-3875.3, 9715.3, 0.0),
        rotation_deg=0.0,
        context=build_context,
        match_reference_frame=True,
    )
