"""Triangulated front of the station. Preserve all previous viewing positions.

Coordinates are approximate. Use the corner of the portal, span bearings,
the near concrete pier and the equipment case as common sightlines. The
small warning panel belongs by the end of the gold railing on the road side.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .roads_streetscape import RJ_BRG, RJ_ORIGIN
from .a1_r13_mall import _xy, _retain

POST = (151.46,10.62)
ANGLES = (
    ("PierFront",153.62,-6.21,2.47,154.02,.47,54.64,"P01"),
    ("IslandBox",138.07,-10.12,2.39,135.25,.71,65.87,"S02"),
    ("BayAcross",120.45,10.17,2.454,109.65,2.25,62.34,"P03b"),
    ("BayCurb",114.53,10.09,2.42,103.09,2.06,59.4,"P03b offset"),
    ("EastKerb",177.3,25.78,2.40,194.98,.43,72.85,"P02a"),
)


def finish_sightlines(scene, folder):
    if scene.get("r39_post"):
        return
    spec = next(m for m in scene["custom_meshes"] if m["id"]=="R19_Frontage")
    mb = MeshBuilder(spec["id"])
    root = Path(folder)
    _retain(mb,(root/spec["obj_path"]).read_text("utf8"),Counter())
    # Isolate just the original steel pole, warning, brackets and toe plate.
    b = np.radians(RJ_BRG)
    basis = np.array([[np.sin(b),np.cos(b)],[np.cos(b),-np.sin(b)]])
    points = np.asarray(mb._verts)
    sr = (points[:,:2]-RJ_ORIGIN) @ basis
    target = (abs(sr[:,0]-150.117)<.62)&(abs(sr[:,1]-10.628)<.315)
    assert target.sum()==1734
    for name,tris in mb._faces_by_mat.items():
        rows = target[np.asarray(tris)[:,:,0]-1]
        if name=="r19_no_walk":
            assert rows.all()
        assert (rows.min(1)==rows.max(1)).all()
    delta = np.subtract(POST,(150.117,10.628)) @ basis
    points[target,:2] += delta
    mb._verts = points.tolist()
    assert np.allclose(sr[target].min(0)+np.subtract(POST,(150.117,10.628)),
                       ((points[target,:2]-RJ_ORIGIN)@basis).min(0))
    rel = "meshes/R19_Frontage_r39.obj"
    mb.export_obj(root/rel)
    assert mb.materials_used==spec["materials"]
    spec["obj_path"] = rel
    scene.setdefault("r39_meshes",[]).append(mb.name)
    base = next(c for c in scene["cameras"] if c["id"]=="NorthPier")
    for uid,x,y,z,yaw,pitch,hfov,ref in ANGLES:
        assert not any(c["id"]==uid for c in scene["cameras"])
        scene["cameras"].append(dict(base,id=uid,position_en_m=[*_xy(x,y),0.],
              height_above_surface_m=z,bearing_deg=yaw,pitch_deg=pitch,hfov_deg=hfov,
              description=ref+" verification with fixed station and bridge landmarks"))
    scene["r39_post"] = dict(position_sr=list(POST),estimated=True,
                             camera_count=len(ANGLES),vertices=int(target.sum()))
