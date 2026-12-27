"""Rebuild the independent BJ03 A08 Shangdi East 2nd Rd & Shangdi Metro Exit A package (`shangdi`)."""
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
        "shangdi",
        dict(
            street=build_street,
            blocks=build_blocks,
            landmark=build_landmark,
            corridor=build_corridor,
        ),
        [
            dict(id="Main", eye=[0.0, 0.0, 2.32], target=[0.5, 52.0, 4.3], hfov=86.0),
            dict(id="Offset", eye=[-3.4, -8.2, 1.78], target=[3.6, 42.0, 4.6], hfov=80.0),
            dict(id="Facade", eye=[0.0, 0.0, 2.32], target=[25.8, 15.3, 4.02], hfov=86.0),
        ],
        origin=(-12205.6, 13423.0, 0.0),
        rotation_deg=16.42,
        context=build_context,
        match_reference_frame=True,
    )
