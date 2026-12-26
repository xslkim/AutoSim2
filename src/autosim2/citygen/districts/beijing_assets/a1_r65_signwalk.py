"""Look back at the station from its opposite sidewalk and the stop line.

The road pair keeps a single estimated eye above the incoming traffic, near
the end of the gold rail. It deliberately retains any discrepancy between the
footbridge island and the station. The short walking route is on the pavement.
"""
from math import atan2, degrees, sin, tau

from .a1_r13_mall import _xy
from .roads_streetscape import RJ_BRG


def signwalk_rows():
    """Five seconds at walking pace, including seven gentle head-height cycles."""
    rows = []
    for i in range(120):
        t = i / 119.
        s = 98.35 + 4.10*t
        step = tau * 7 * t
        e, n = _xy(s, -18.38 + .012*sin(.5*step))
        z = 1.77 + .011*sin(step)
        # Track a fixed point beside the lettering at the reference elevation.
        angle = RJ_BRG + degrees(atan2(57.5, 37.42 + 100.54 - s))
        pitch = 3.71 + .035*(s-100.54) + .025*sin(step-.33)
        rows.append([i, round(e, 6), round(n, 6), round(z, 6),
                     round(angle, 6), round(pitch, 6)])
    return rows


def finish_signwalk(scene, folder):
    if scene.get("r65_signwalk") or not scene.get("r65_treeoutline"):
        return
    light = scene["lighting"]
    # Keep the sky fill of R63. Move the low sun away from the long axis
    # of the Hongda crossing, separating long shadows from direct glare.
    chosen = dict(sun_azimuth_deg=183.5, sun_elevation_deg=22.05,
                  sun_intensity=14.92, source_angle=1.23, exposure_bias=.594)
    previous = {k: light[k] for k in chosen}
    light.update(chosen)
    ref = next(c for c in scene["cameras"] if c["id"] == "RefugeGate")
    pos = (152.38, 3.31, 2.42)
    for name, yaw, pitch, hfov, note in (
        ("CrossGate", 156.78, -1.99, 72.34, "Stop line toward A1 and the rail soffit"),
        ("CrossWest", 215.82, -5.35, 77.93, "Same stop line toward the bridge and outer island"),
    ):
        scene["cameras"].append(dict(ref, id=name, position_en_m=[*_xy(*pos[:2]), 0.],
                                      height_above_surface_m=pos[2], bearing_deg=yaw,
                                      pitch_deg=pitch, hfov_deg=hfov, description=note))
    scene["r65_signwalk"] = dict(estimated=True, eye_sr_m=list(pos), prior=previous,
                                frames=120, walk_hfov_deg=52.8, walk_m=4.1)
