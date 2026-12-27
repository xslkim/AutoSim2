"""Rebuild the independent BJ03 B05 National Stadium North Rd & Olympic Axis (oly-axis) package."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble
from blocks import build_blocks
from road import build_road
from context import build_context
from scene import build_greenery, build_traffic


if __name__ == "__main__":
    # Unified 1:1 ENU frame inside Tile [-6, 9] (bounds [-6000, 9000, -5000, 10000]).
    # Main matches OLY_01_axis (National Stadium North Rd granite-slab crossing, Linglong Tower,
    # multi-petal Olympic promenade lamps & Bird's Nest in SE background);
    # Offset matches OLY_01_facade (diagonal ice-crack irregular granite plaza paving meeting the
    # Bird's Nest 3D woven silver steel saddle bowl & inner crimson spectator bowl);
    # AxisShift shifts ~14 m onto the promenade edge for close parallax/occlusion verification.
    assemble(
        "oly-axis",
        dict(
            road=build_road,
            blocks=build_blocks,
            greenery=build_greenery,
            traffic=build_traffic,
        ),
        [
            dict(id="Main", eye=[-21.5, 4.8, 2.45], target=[68.0, -44.0, 7.8], hfov=90.0),
            dict(id="Offset", eye=[-28.5, -486.0, 1.98], target=[154.0, -288.0, 25.5], hfov=86.0),
            dict(id="AxisShift", eye=[-11.0, -2.5, 2.25], target=[76.0, -68.0, 15.5], hfov=86.0),
        ],
        origin=(-5950.0, 9560.0, 0.0),
        rotation_deg=0.0,
        context=build_context, match_reference_frame=True,
    )
