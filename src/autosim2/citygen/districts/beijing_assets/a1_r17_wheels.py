"""Detach the moving parts of both R16 scooters. Local +X forward, +Y left.

The wheel axis and sign are identical to R08 road vehicles. The forks,
axles, caliper, shock absorbers and mudguards remain fixed to the frame.
"""
from __future__ import annotations

from collections import Counter
from math import cos, hypot, isfinite, radians, sin
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r13_cycles as cycle
from .a1_r16_rider import HALF_WB, MID, _Rolling

RADIUS = .222
OFFSETS = {"F":HALF_WB, "B":-HALF_WB}


class _Rotors(MeshBuilder):
    """Select complete R13 primitives before smoothing, never individual vertices."""
    def add_loft(self,rings,material,*args,**kwargs):
        # Closed annuli are the tyre, alloy rim and front brake disc. The
        # mudguards use open arcs. Only the motor and hub use 14-sided links.
        hoop=kwargs.get("closed_u",False) and material in (cycle.TIRE,cycle.ALLOY)
        hub=material==cycle.GRAPHITE and len(rings)==2 and len(rings[0])==14
        blade=(material==cycle.GRAPHITE and len(rings)==2 and len(rings[0])==5
               and all(abs(y)<.016 for row in rings for _,y,_ in row))
        if hoop or hub or blade:
            super().add_loft(rings,material,*args,**kwargs)


def _keys():
    source=_Rotors()
    cycle._wheels(_Rolling(source,(0.,0.),0.,90.),True,2)
    # Wheel geometry is translated rigidly by the longer R16 footboard.
    # Compare in the same centimetre precision as MeshBuilder.export_obj.
    def original(v):
        x,y,z=source._verts[v-1]
        x+=.054 if x>0 else -.054
        return tuple(float(f"{k*100:.3f}") for k in (x,y,z))
    expected=Counter()
    for mat,faces in source._faces_by_mat.items():
        for face in faces:
            expected[mat,tuple(original(i) for i,_,_ in face)]+=1
    if sum(expected.values())!=2*(392+336+56+60)+128:
        raise ValueError("Unexpected R13 wheel topology")
    return expected


def _split(path):
    """Read the exact R16 OBJ, retaining the original per-corner normals and UVs."""
    expected=_keys()
    meshes={"":MeshBuilder(MID),**{k:MeshBuilder("R17_RiderWheel_"+k) for k in OFFSETS}}
    lookup={k:({}, {}, {}) for k in meshes}
    vertices,uvs,normals=[None],[None],[None]
    mat=None
    with Path(path).open(encoding="utf8") as src:
        for line in src:
            if line.startswith(("v ","vt ","vn ")):
                kind,*fields=line.split()
                values=tuple(map(float,fields))
                if len(values)!=(2 if kind=="vt" else 3) or not all(map(isfinite,values)):
                    raise ValueError("Invalid R16 OBJ coordinates")
                (vertices if kind=="v" else uvs if kind=="vt" else normals).append(values)
            elif line.startswith("usemtl "):
                mat=line.split()[1]
            elif line.startswith("f "):
                inds=[tuple(map(int,token.split("/"))) for token in line.split()[1:]]
                if len(inds)!=3 or not mat:
                    raise ValueError("Expected triangular R16 mesh")
                group=""
                if mat in (cycle.TIRE,cycle.ALLOY,cycle.GRAPHITE):
                    coords=tuple(vertices[i] for i,_,_ in inds)
                    key=mat,coords
                    if expected[key]:
                        group="F" if coords[0][0]>0 else "B"
                        expected[key]-=1
                mb=meshes[group]
                vi,ti,ni=lookup[group]
                new=[]
                for v,t,n in inds:
                    if v not in vi:
                        x,y,z=vertices[v]
                        vi[v]=mb._add_v((x*.01-OFFSETS.get(group,0.),y*.01,
                                          z*.01-(RADIUS if group else 0.)))
                    if t not in ti:
                        ti[t]=mb._add_vt(uvs[t])
                    if n not in ni:
                        ni[n]=mb._add_vn(normals[n])
                    new.append((vi[v],ti[t],ni[n]))
                mb._faces_by_mat.setdefault(mat,[]).append(tuple(new))
    if sum(expected.values()):
        raise ValueError("The original R16 rider no longer matches the R13 wheel geometry")
    for key,off in OFFSETS.items():
        wheel=meshes[key]
        radius=max(hypot(x,z) for x,_,z in wheel._verts)
        if abs(radius-RADIUS)>1e-5 or max(abs(y) for _,y,_ in wheel._verts)>.04601:
            raise ValueError(f"Invalid spinning envelope {key}")
    if min(z for _,_,z in meshes[""]._verts)<.01:
        raise ValueError("R16 frame retains a ground contact")
    return meshes


def finish_wheels(scene,folder):
    """Call after finish_rider and add_riders. No changes to the R08 wheel list."""
    folder=Path(folder)
    model=next(m for m in scene["custom_meshes"] if m["id"]==MID)
    target="meshes/R17_RiderFrame.obj"
    if model["obj_path"]==target:
        return
    riders=[p for p in scene["props"] if p.get("mesh_id")==MID]
    traffic={c["id"] for c in scene["r06_traffic"] if c.get("kind")=="rider"}
    if len(riders)!=2 or {p["id"] for p in riders}!=traffic:
        raise ValueError("R17 needs both R16_Commuter actors and their movement tracks")
    meshes=_split(folder/model["obj_path"])
    if meshes[""].materials_used!=model["materials"]:
        raise ValueError("R16 frame material slot order changed")
    actors=[]
    specs=[]
    for parent in riders:
        e,n,z=parent["position_en_m"]
        az=radians(parent["bearing_deg"])
        if not all(map(isfinite,(e,n,z,az))) or parent["pitch_deg"] or parent["roll_deg"]:
            raise ValueError("Expected a level R16 rider with finite coordinates")
        for key,x in OFFSETS.items():
            uid="R17_Wheel_"+parent["id"].split("_")[-1]+"_"+key
            pos=[e+x*sin(az),n+x*cos(az),z+RADIUS]
            actors.append(dict(parent,id=uid,mesh_id=meshes[key].name,
                               position_en_m=pos,material=cycle.TIRE,material_overrides={},
                               tags=["R17_Wheel"]))
            specs.append(dict(id=uid,car=parent["id"],radius_m=RADIUS))
    if {a["id"] for a in actors}&{p["id"] for p in scene["props"]}:
        raise ValueError("R17 wheel actor IDs are already in use")
    for group,mesh in meshes.items():
        rel=f"meshes/{mesh.name}.obj" if group else target
        mesh.export_obj(folder/rel)
        if group:
            scene["custom_meshes"].append(dict(id=mesh.name,obj_path=rel,category="prop",
                                               materials=mesh.materials_used,source="generated"))
        for name in ("r17_meshes","r09_import_normals"):
            ids=scene.setdefault(name,[])
            if mesh.name not in ids:
                ids.append(mesh.name)
    model["obj_path"]=target
    scene["props"].extend(actors)
    scene.setdefault("r17_wheels",[]).extend(specs)
