"""Rebuild the independent BJ03 A07 Xueqing Rd & Shengxi 8 Shopping Mall package (`xueqing`)."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble
from blocks import build_blocks
from context import build_context
from corridor import build_corridor
from landmark import build_landmark
from street import build_street

if __name__ == "__main__":
    assemble(
        "xueqing",
        dict(
            street=build_street,
            blocks=build_blocks,
            landmark=build_landmark,
            corridor=build_corridor,
        ),
        [
            dict(id="Main", eye=[0.0, 0.0, 2.32], target=[-0.7, 48.0, 3.6], hfov=86.0),
            dict(id="Offset", eye=[5.4, -7.8, 1.78], target=[-2.0, 40.0, 4.0], hfov=80.0),
            dict(id="Facade", eye=[106.9, -50.6, 2.32], target=[104.5, -18.5, 5.2], hfov=132.0),
        ],
        origin=(-9406.4, 10702.7, 0.0),
        context=build_context,
        match_reference_frame=True,
    )
