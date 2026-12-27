"""Rebuild the independent BJ03 A01 Zhongguancun Avenue & Danleng Street package."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]/"tools"))
from beijing_pack import assemble
from bridge import build_bridge
from blocks import build_blocks
from context import build_context
from danleng import build_danleng
from traffic import build_traffic
from trees import build_trees
from street import build_street

if __name__ == "__main__":
    # The source panorama constrains the camera, not the real bridge centroid.
    # Origin is 15 metres south of the camera in this approximate frame.
    assemble("zgc", dict(street=build_street, blocks=build_blocks, trees=build_trees,
                         traffic=build_traffic, bridge=build_bridge, danleng=build_danleng),
             [dict(id="Main", eye=[0.,15.,2.5], target=[-4.4,-35,5.05], hfov=88.),
              dict(id="Offset", eye=[-6.4,24.,1.74], target=[-9.,-13.,4.32], hfov=77.),
              dict(id="Danleng", eye=[-138.0,-494.8,2.45], target=[-88.0,-489.5,6.2], hfov=86.)],
             origin=(-12478.8,7926.6,0.),
             context=build_context,
             match_reference_frame=True)
