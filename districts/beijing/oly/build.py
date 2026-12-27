"""Rebuild the independent BJ03 B04 Beichen West Rd Pangu & Water Cube (oly) package."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble
from blocks import build_blocks
from road import build_road
from context import build_context
from scene import build_greenery, build_traffic


if __name__ == "__main__":
    # Unified ENU frame inside Tile [-7, 8] (bounds [-7000, 8000, -6000, 9000]).
    # Main matches OLY_02_facade (Pangu Plaza white granite colonnade, diamond glass,
    # flying-eave towers & 6-lantern Olympic lamp); Offset checks Beichen West Rd
    # northbound corridor (OLY_02_axis inside Y<=9000); WaterCube checks East 1 Gate
    # Voronoi ETFE bubble facade & sky-blue portal frame (OLY_03_WaterCube).
    assemble(
        "oly",
        dict(
            road=build_road,
            blocks=build_blocks,
            greenery=build_greenery,
            traffic=build_traffic,
        ),
        [
            dict(id="Main", eye=[11.2, -5.5, 2.45], target=[-40.0, 11.5, 32.2], hfov=95.0),
            dict(id="Offset", eye=[-1.4, -50.0, 2.40], target=[-0.8, 58.0, 7.2], hfov=86.0),
            dict(id="WaterCube", eye=[282.0, 5.5, 1.95], target=[230.0, 5.0, 10.6], hfov=86.0),
        ],
        origin=(-6450.0, 8880.0, 0.0),
        rotation_deg=0.0,
        context=build_context, match_reference_frame=True,
    )
