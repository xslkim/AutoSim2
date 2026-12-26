"""Bind the opaque window backing normals and soften the A1 desk light."""
import math

from .a1_r26_concourse import _p


def finish_stationcoat(scene, folder):
    if scene.get("r60_stationcoat") or not scene.get("r59_retailreturn"):
        return
    # Normal maps on opaque materials require a base texture in the UE
    # importer. A white sample times the linear tint preserves base colour.
    mats = scene["materials"]
    white = mats["r59_pearl"]["texture_id"]
    panels = ("r24_window_reveal", "r34_buff", "r34_daylight")
    for key in panels:
        spec = mats[key]
        assert spec.get("normal_texture_id") and not spec.get("texture_id")
        assert not spec.get("translucent_glass")
        tint = [((x+.055)/1.055)**2.4 for x in spec["base_color"]]
        spec.update(texture_id=white, texture_tint_linear=tint)
    # Use position and radius, never a mutable index or a brightness match.
    desk = next(p for p in scene["props"] if p["id"]=="R58_ServiceDesk")
    pos = [a+b for a,b in zip(desk["position_en_m"], _p(7.07, .52, 2.414))]
    lamp, = [x for x in scene["r09_local_lights"] if x["radius_m"]==1.54
             and math.dist(x["position_en_m"], pos)<.00001]
    lamp["lumens"] = 51.
    scene["r60_stationcoat"] = dict(reveals=list(panels), desk_lumens=lamp["lumens"])
