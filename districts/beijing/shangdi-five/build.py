"""Rebuild BJ06 H02 Shangdi 4th-to-5th St & Gaoli 2000 R&D Campus (`shangdi-five`, cell [-14, 14])."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from beijing_pack import assemble

from context import build_context
from env_traffic import build_env, build_traffic
from landmark import build_landmark
from street import ORIGIN, build_street

# World-aligned local frame (`ORIGIN = (-13150.0, 14350.0, 0.0)`, `rotation_deg = 0.0`):
#   wx = -13150.0 + lx, wy = 14350.0 + ly
# Registered cameras sit at (-13139.0, 14340.5) -> local (11.0, -9.5).
# Main: driving view along Shangdi 5th St eastbound; Offset: shifted +8.2 m ENE & +5.0 m NNW onto gate apron.
VIEWS = [
    dict(id="Main", eye=[9.4, -10.2, 2.12], target=[62.0, 14.0, 3.20], hfov=86.0),
    dict(id="Offset", eye=[17.6, -5.2, 1.85], target=[56.0, 26.5, 6.10], hfov=86.0),
]

if __name__ == "__main__":
    assemble(
        "shangdi-five",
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
