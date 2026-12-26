"""Separate the lit R10 information signs from the vestibule light hotspots.

Only the front pair of R09 rectangular lights moves. All existing glazing,
letter geometry, colours and the placement of the service desks stay intact.
"""
from math import dist

from .a1_r13_mall import _xy


def finish_lobbywash(scene, folder):
    if scene.get("r71_lobbywash") or not scene.get("r69_entrysigns"):
        return
    lights = scene["r09_local_lights"]
    delta = []
    for center, depth, flux in ((46., 44., 850), (71., 43.9, 890)):
        old = [*_xy(center, depth), 3.62]
        match = [v for v in lights if dist(v["position_en_m"], old) < .001]
        if len(match) != 1 or match[0]["lumens"] != flux:
            raise ValueError("R09 entrance light has changed")
        light = match[0]
        # Put the soft source below the front ceiling rather than 0.6 m
        # from the hanging letters. The light now skims the steel threshold.
        new = [*_xy(center, 42.61), 3.773]
        light.update(position_en_m=new, lumens=round(.83*flux), radius_m=4.86)
        delta.append(dict(index=lights.index(light), previous=old, previous_lm=flux,
                          now=new, lumens=light["lumens"]))
    scene["r71_lobbywash"] = dict(adjusted=delta)
