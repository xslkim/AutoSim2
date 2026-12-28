"""Rebuild BJ06 C11 Gaobeidian Jingtong Expressway Corridor & Classical Furniture Street (`gaobeidian`).

Two geographically distinct stations (~912.15 m apart inside cell `[5, -2]`, `[5000, -2000, 6000, -1000]`):
  - Sub-Site A (`E12_axis` at `(5636.5, -1102.1)`, heading `83.80 deg`): Jingtong Expressway eastbound service road,
    galvanized wire-mesh barrier, expressway main lanes, Subway Batong Line elevated acoustic viaduct & white-limed winter street trees.
  - Sub-Site B (`E12_facade` at `(5183.0, -1893.5)`, heading `92.59 deg`): Gaobeidian Classical Furniture Street
    3-bay painted traditional gatehouse (`高碑店古家具街`), flanked by 2F grey-brick pitched-roof wings & through-arch antique street.
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import build_street

# World-aligned tile-center frame: origin = (5500.0, -1500.0, 0.0), rotation_deg = 0.0
# core bounds [5000, -2000, 6000, -1000] == local lx in [-500, +500], ly in [-500, +500]
# Sub-Site A camera Ref_E12_axis is at local (+136.5, +397.9); Sub-Site B Ref_E12_facade is at (-317.0, -393.5).
VIEWS = [
    dict(id="Main", eye=[139.0, 398.2, 2.45], target=[198.5, 404.7, 3.10], hfov=86.0),
    dict(id="Offset", eye=[130.0, 391.8, 1.95], target=[188.0, 408.8, 5.20], hfov=86.0),
    dict(id="Archway_Offset", eye=[-322.5, -401.2, 1.95], target=[-287.0, -393.0, 6.80], hfov=84.0),
]

if __name__ == "__main__":
    assemble(
        "gaobeidian",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=(5500.0, -1500.0, 0.0),
        rotation_deg=0.0,
        context=build_context,
        match_reference_frame=True,
    )
