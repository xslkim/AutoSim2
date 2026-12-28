"""Build BJ06 F05 `xingong` (Huaifang West Rd Arterial, Bus Shelters & Wanda Cross-Tile Placement Proposal)."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import OX, OY, build_street

# Origin is anchored at registered `S17_axis` (-8321.8, -10884.4). Both `Ref_S17_axis` and `Ref_S17_facade` are preserved
# verbatim by `assemble(..., match_reference_frame=True)`. `Main` & `Offset` inspect the true northbound Huaifang West Rd
# (`w1301437532`, lx = +21.5 m) with left fenced green median + high-rise residential & right bus stop shelter + tree belt.
VIEWS = [
    dict(id="Main", eye=[21.5, 0.0, 2.45], target=[17.20, 49.80, 2.30], hfov=86.0),
    dict(id="Offset", eye=[28.5, -8.5, 2.05], target=[15.80, 46.00, 3.10], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "xingong",
        dict(
            road=build_street,
            blocks=build_landmark,
            greenery=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(OX, OY, 0.0),
        rotation_deg=0.0,
        context=build_context,
        match_reference_frame=True,
    )
