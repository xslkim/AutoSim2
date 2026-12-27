"""Rebuild the independent BJ03 B06 Anli Rd BRT & Huizhong Beili (anli) package."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble
from blocks import build_blocks
from context import build_context
from road import build_road
from scene import build_greenery, build_traffic


if __name__ == "__main__":
    # Unified local frame inside Tile [-5, 10] (bounds [-5000, 10000, -4000, 11000]).
    # Main matches YYC_01_axis (Anli Rd northbound vista: sky-blue enclosed BRT island station,
    # white round-arch central guardrail, oncoming traffic, Beijing taxi & receding high-rises);
    # Offset matches YYC_01_facade with ~7 m SE parallax shift (framing BRT island, 3F grey
    # granite SPD Bank / Quanjude podium setback, and 24F 1990s curved-balcony residential towers).
    assemble(
        "anli",
        dict(
            road=build_road,
            blocks=build_blocks,
            greenery=build_greenery,
            traffic=build_traffic,
        ),
        [
            dict(id="Main", eye=[0.0, -2.5, 2.45], target=[-0.3, 95.0, 8.2], hfov=90.0),
            dict(id="Offset", eye=[4.2, -9.5, 2.38], target=[-44.0, 14.0, 21.6], hfov=96.0),
        ],
        origin=(-4691.4, 10219.2, 0.0),
        rotation_deg=0.0,
        context=build_context,
        match_reference_frame=True,
    )
