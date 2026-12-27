"""Rebuild the independent BJ03 A06 Xueyuan Rd CUMT East Gate & Qinghua East Rd package."""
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
        "xueyuan",
        dict(
            street=build_street,
            blocks=build_blocks,
            landmark=build_landmark,
            corridor=build_corridor,
        ),
        [
            dict(id="Main", eye=[0.0, 0.0, 2.32], target=[-9.8, 46.0, 5.8], hfov=86.0),
            dict(id="Offset", eye=[2.3, -7.5, 1.78], target=[-11.2, 38.0, 5.4], hfov=80.0),
            dict(id="Gate", eye=[3.0, -0.6, 2.32], target=[-26.5, -10.2, 6.3], hfov=108.0),
            dict(id="QinghuaEast", eye=[-440.3, 461.5, 2.32], target=[-392.0, 462.8, 4.2], hfov=86.0),
        ],
        origin=(-9389.3, 9417.2, 0.0),
        context=build_context,
        match_reference_frame=True,
    )
