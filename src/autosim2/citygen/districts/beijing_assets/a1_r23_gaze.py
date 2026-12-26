"""Separate rigid neck pivots for walking figures, preserving the fixed crowd."""
from pathlib import Path
from autosim2.citygen.ue_scripts import a1_motion
from autosim2.citygen.ue_scripts.a1_r23_gaze import PIVOT


def _split(folder,scene,mid):
    source=next(m for m in scene["custom_meshes"] if m["id"]==mid)
    data=(folder/source["obj_path"]).read_text(encoding="utf8")
    arrays={"v":[None],"vt":[None],"vn":[None]}
    sections={}
    for line in data.splitlines():
        tag,_,values=line.partition(" ")
        if tag in arrays:
            arrays[tag].append(values)
        elif tag=="usemtl":
            sections.setdefault(values,[])
            key=values
        elif tag=="f":
            sections[key].append(tuple(tuple(map(int,t.split("/"))) for t in values.split()))
    head={k for k in sections if k.startswith("r14_") or k in
          {"r18_mask","r18_elastic","r18_rust","r18_oat"}}
    if mid=="R18_Steps_torso":
        head.add("r18_night")  # Here the dark fabric is a mask, not a hood.
    assert any(k.startswith("r14_face") for k in head)
    out=[]
    for moving in (False,True):
        selected=[k for k in sections if (k in head)==moving]
        name="R23_"+mid.removesuffix("_torso")+("_gaze" if moving else "_coat")
        path="meshes/"+name+".obj"
        # Keep separate OBJ indices. Smoothing groups, UV splits and hard
        # edges should not change when a head turns relative to its scarf.
        lines=["# AutoSim2 street character","o "+name]
        remaps=[]
        for axis,tag in enumerate(arrays):
            ids=sorted({ref[axis] for k in selected for tri in sections[k] for ref in tri})
            assert ids[0]>0
            remaps.append({previous:idx+1 for idx,previous in enumerate(ids)})
            for ref in ids:
                v=arrays[tag][ref]
                if moving and tag=="v":
                    x,y,z=v.split()
                    v=f"{x} {y} {float(z)-PIVOT*100.:.4f}"
                lines.append(tag+" "+v)
        vi,ti,ni=remaps
        for k in selected:
            lines.append("usemtl "+k)
            for tri in sections[k]:
                lines.append("f "+" ".join(f"{vi[v]}/{ti[t]}/{ni[n]}" for v,t,n in tri))
        (folder/path).write_text("\n".join(lines)+"\n",encoding="utf8")
        scene["custom_meshes"].append(dict(source,id=name,obj_path=path,materials=selected))
        for k in ("r09_import_normals","r23_meshes"):
            scene.setdefault(k,[]).append(name)
        out.append((name,set(selected)))
    return out


def finish_gaze(scene,folder):
    if scene.get("r23_heads"):
        return
    folder=Path(folder)
    props={a["id"]:a for a in scene["props"]}
    built={}
    for idx,w in enumerate(scene["r08_walkers"]):
        name=w["id"]
        body=props[name+"_torso"]
        mid=body["mesh_id"]
        if mid not in built:
            built[mid]=_split(folder,scene,mid)
        (coat,clothing),(head,face)=built[mid]
        w["r23_gaze"]=idx
        changes=body.get("material_overrides",{})
        if not changes.keys()<=clothing|face:
            raise ValueError(f"unknown character slot on {name}")
        body.update(mesh_id=coat,material_overrides={k:v for k,v in changes.items() if k in clothing})
        e,n,z,pitch,yaw=a1_motion.sample(w,0.)["head"]
        scene["props"].append(dict(body,mesh_id=head,id=name+"_head",
                              material_overrides={k:v for k,v in changes.items() if k in face},
                              position_en_m=[e,n,z],pitch_deg=pitch,bearing_deg=yaw))
    scene["r23_heads"]=len(scene["r08_walkers"])
