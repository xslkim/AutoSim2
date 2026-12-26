"""Rear stop lights taken from the same curved lenses as the R35 vehicles.

Only the driving cars that actually brake at the junction need these actors.
No extra lights, images, changes to the car chassis or wheel attachments.
"""
from __future__ import annotations

from copy import deepcopy
from math import ceil
from pathlib import Path

import numpy as np

from . import a1_r22_traffic as car
from . import a1_r35_optics as optics

GLOW = "r41_stop_optics"
CORE = "r41_stop_diode"


class _Cover(car.MeshBuilder):
    def __init__(self):
        super().__init__("R41_LensTool")
        self.strips = []

    def add_quad(self, p0, p1, p2, p3, material, *args, **kwargs):
        if material == optics._RUBY:
            self.strips.append(np.array([p0, p1, p2, p3]))
        super().add_quad(p0, p1, p2, p3, material, *args, **kwargs)


def _light_section(out, family, side):
    mold = _Cover()
    optics._lamp(car._Car(mold, family), side, -1)
    assert len(mold.strips) == 48
    for i in range(1, 11):
        # Each segment spans four quad rows. Follow the inner two and
        # retain the upper and lower red marker stripes as dark surrounds.
        low, high = mold.strips[i * 4 + 1:i * 4 + 3]
        assert np.allclose(low[[3,2]], high[[0,1]])
        corners = np.concatenate((low[:2], high[2:]))
        a, b, c, d = corners
        ab, ad = b-a, d-a
        normal = np.cross(ab, ad) * (-side)
        normal /= np.linalg.norm(normal)
        assert np.dot(normal, [-1,side,0]) > .6

        def q(u, t, inset):
            return tuple(((a*(1-u)+b*u)*(1-t)+(d*(1-u)+c*u)*t) + normal * inset)

        # Continuous diffuser plus short discrete LED chips. Place above
        # the curved surface by enough to avoid depth flicker at distance.
        def band(lo, hi, u, v, offset, slot):
            out.add_quad(q(u,lo,offset), q(v,lo,offset), q(v,hi,offset),
                         q(u,hi,offset), slot, flip=side>0)

        band(.08, .93, 0., 1., .003, GLOW)
        count = max(1,round(np.linalg.norm(ab)/.024))
        for j in range(count):
            band(.24,.72,(j+.15)/count,(j+.85)/count,.0045,CORE)


def _emit(family):
    name = "R41_Stop_%d" % family
    m = car.MeshBuilder(name)
    for side in (-1,1):
        _light_section(m,family,side)
    # Existing spoiler channels for families 2, 3 and 4. The other
    # three have the repeater just behind the lower rear window.
    x,z,width = ((-1.404,1.066,.364),(-1.847,.995,.370),(-2.008,1.577,.432),
                 (-2.145,1.778,.432),(-1.753,1.644,.432),(-1.930,1.143,.402))[family]
    m.add_box(x,0,z-.010,.009,width,.020,GLOW,bottom=True)
    for j in range(15):
        m.add_box(x-.0055,(j-7)*width/15,z-.006,.003,width/19,.012,CORE,bottom=True)
    return m


def _ticks(plan):
    # Unwrap once at the instant of approach. Inbound cars with a stop
    # after t=48 s are already decelerating at the beginning of the take.
    start = plan["stop"] - plan["ramp"]
    interval = (plan["depart"] - start) % 48
    assert 1.0 < interval < 36
    return [ceil(start*24-1e-8) % 1152, ceil((start+interval)*24-1e-8) % 1152]


def finish_brakes(scene, folder):
    if "r41_brakes" in scene:
        return
    m = scene["materials"]
    for slot,strength,tint in ((GLOW,3.15,[.99,.006,.002]),(CORE,7.25,[1.,.035,.008])):
        m[slot] = dict(m["r08_auto_tail"], base_color=tint, emissive_color=tint,
                       emissive_strength=strength, roughness=.213, metallic=.13)
    props = {p["id"]: p for p in scene["props"]}
    attached = []
    done = set()
    for obj in scene["r06_traffic"] + scene.get("r39_north",[]):
        plan = obj.get("plan",{})
        if "depart" not in plan:
            continue
        src = props[obj["id"]]
        vehicle = src["mesh_id"]
        if not vehicle.startswith("R08_Car_"):
            continue
        assert src["size_m"] == [1,1,1]
        n = 3*int("_SUV_" in vehicle)+int(vehicle[-1])
        mesh_id = "R41_Stop_%d" % n
        if mesh_id not in done:
            mesh = _emit(n)
            path = "meshes/" + mesh_id + ".obj"
            mesh.export_obj(Path(folder) / path)
            scene["custom_meshes"].append(dict(id=mesh_id, category="prop", source="generated",
                  materials=mesh.materials_used, obj_path=path))
            scene.setdefault("r41_meshes",[]).append(mesh_id)
            done.add(mesh_id)
        name = "R41_Brake_" + src["id"]
        light = deepcopy(src)
        light.update(id=name, material=GLOW, material_overrides={}, cast_shadow=False,
                     mesh_id=mesh_id, tags=["R41_StopLight"])
        scene["props"].append(light)
        attached.append(dict(id=name,parent=src["id"],ticks=_ticks(plan)))
    assert len(done)==6 and len(attached)==21
    scene["r41_brakes"] = attached
