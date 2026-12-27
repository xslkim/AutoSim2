"""Rebuild the independent BJ03 B07 Datunludong Viaduct & Transfer Skybridge (datun) package."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble
from blocks import build_blocks
from context import build_context
from road import build_road
from scene import build_greenery, build_traffic


if __name__ == "__main__":
    # Unified local frame inside Tile [-4, 10] (bounds [-4000, 10000, -3000, 11000]).
    # Main matches YYC_02_axis (Datun Rd looking East: central white U-arch guardrail ending early
    # at Keep-Right sign, Metro Line 5 concrete viaduct, X-braced glass transfer corridor & turning
    # cross-street skybridge); Offset matches YYC_02_facade with ~6 m SW parallax shift (framing
    # green hoarding, black QM box, police booth, sloped station glass gallery & skybridge turn).
    assemble(
        "datun",
        dict(
            road=build_road,
            blocks=build_blocks,
            greenery=build_greenery,
            traffic=build_traffic,
        ),
        [
            dict(id="Main", eye=[-0.2, -0.4, 2.45], target=[85.0, 1.2, 4.2], hfov=88.0),
            dict(id="Offset", eye=[-7.5, -5.2, 2.40], target=[30.0, 44.0, 9.5], hfov=96.0),
        ],
        origin=(-3920.0, 10102.0, 0.0),
        rotation_deg=0.0,
        context=build_context,
        match_reference_frame=True,
    )
