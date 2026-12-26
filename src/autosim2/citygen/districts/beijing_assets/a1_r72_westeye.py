"""A view beyond the near zebra on the westbound approach.

Perspective estimated from the far pair of heads, rail and concrete girder.
Keep the old AxisCheck camera for regression and the original street clock.
"""

from .a1_r13_mall import _xy

_EYE = (179.8395, 1.4491, 2.2326, 244.2578, -1.8123, 77.4386)


def westwalk_rows():
    s, r, h, angle, pitch, _ = _EYE
    e, n = _xy(s, r)
    return [[i, round(e, 6), round(n, 6), h, angle, pitch] for i in range(864)]


def finish_westeye(scene, folder):
    if scene.get("r72_westeye") or not scene.get("r72_beamline"):
        return
    template = next(c for c in scene["cameras"] if c["id"] == "AxisCheck")
    scene["cameras"].append(dict(
        template, id="WestEye", position_en_m=[*_xy(*_EYE[:2]), 0.],
        height_above_surface_m=_EYE[2], bearing_deg=_EYE[3], pitch_deg=_EYE[4],
        hfov_deg=_EYE[5], description="The far crossing, beneath the shallow box girder arch"))
    scene["r72_westeye"] = dict(estimated=True, eye=list(_EYE),
                               anchors=["WestMast", "IslandLight", "BeamLine"],
                               frame_interval=[648, 864])
