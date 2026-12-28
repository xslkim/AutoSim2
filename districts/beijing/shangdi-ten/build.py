"""Rebuild BJ06 H03 Shangdi 10th St & Huihuang International Plaza (`shangdi-ten`, cell [-14, 15])."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import ORIGIN, build_street

# World-aligned local frame (`ORIGIN = (-13800.0, 15620.0, 0.0)`, `rotation_deg = 0.0`):
#   wx = -13800.0 + lx, wy = 15620.0 + ly
# Registered cameras sit at (-13810.4, 15608.5) -> local (-10.4, -11.5).
# Main: driving perspective along Shangdi 10th St eastbound; Offset: shifted +8.5 m ENE & +7.2 m NNW across centerline.
VIEWS = [
    dict(id="Main", eye=[-12.0, -12.0, 2.15], target=[45.0, 5.5, 4.20], hfov=86.0),
    dict(id="Offset", eye=[-3.5, -4.8, 1.95], target=[38.0, 28.0, 11.50], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "shangdi-ten",
        dict(
            street=build_street,
            landmark=build_landmark,
            env=build_env,
            traffic=build_traffic,
        ),
        VIEWS,
        origin=ORIGIN,
        rotation_deg=0.0,
        context=build_context,
        match_reference_frame=True,
    )
