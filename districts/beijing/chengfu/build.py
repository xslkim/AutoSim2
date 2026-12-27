"""Rebuild the independent BJ03 A04 Chengfu Road TusPark Qidi Towers package."""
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
        "chengfu",
        dict(
            street=build_street,
            blocks=build_blocks,
            landmark=build_landmark,
            corridor=build_corridor,
        ),
        [
            dict(id="Main", eye=[-11.5, -1.55, 2.38], target=[10.5, 26.5, 20.6], hfov=110.0),
            dict(id="Offset", eye=[-2.2, -1.65, 1.85], target=[12.5, 26.5, 21.2], hfov=108.0),
            dict(id="Corridor", eye=[-38.0, 2.6, 2.25], target=[52.0, 8.0, 13.5], hfov=84.0),
        ],
        origin=(-11293.0, 8965.1, 0.0),
        context=build_context,
        match_reference_frame=True,
    )
