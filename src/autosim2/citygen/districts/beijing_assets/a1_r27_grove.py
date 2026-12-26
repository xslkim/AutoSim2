"""Keep exact leaf silhouettes, shrink the VSM bounds of the two long planting runs."""
from pathlib import Path
from collections import defaultdict
from math import radians,sin,cos

import numpy as np

from .roads_streetscape import RJ_BRG,RJ_ORIGIN


def _read(obj):
    header,*groups=obj.read_text("utf8").split("\nusemtl ")
    points,uvs,normals=[None],[None],[None]
    for line in header.splitlines():
        if line.startswith("v "):
            points.append(line)
        elif line.startswith("vn "):
            normals.append(line)
        elif line.startswith("vt "):
            uvs.append(line)
    points[0]="v 0 0 0"
    positions=np.array([list(map(float,line[2:].split())) for line in points])*.01
    a=radians(RJ_BRG)
    grid=(positions[:,:2]-RJ_ORIGIN)@np.array([[sin(a),cos(a)],[cos(a),-sin(a)]])
    faces={}
    for part in groups:
        key,_,data=part.partition("\n")
        tri=np.fromstring(data.replace("f ","").replace("/"," "),sep=" ",dtype=np.int64).reshape(-1,3,3)
        assert len(tri)==data.count("f ") and key not in faces
        faces[key]=tri
    return (points,uvs,normals),grid,faces


def _write(target,name,fields,groups):
    # Remap only referenced indices. Reuse every original value, also at
    # bucket boundaries, so no tangents, normals or UV coordinates are lost.
    data=np.concatenate(list(groups.values()),axis=0)
    lines=["# A1 winter planting","o "+name]
    out=np.empty_like(data)
    for k,source in enumerate(fields):
        ids,inv=np.unique(data[:,:,k],return_inverse=True)
        assert ids[0]>0 and ids[-1]<len(source)
        lines.extend(source[i] for i in ids)
        out[:,:,k]=inv.reshape(-1,3)+1
    count=0
    for mat,arr in groups.items():
        lines.append("usemtl "+mat)
        for tri in out[count:count+len(arr)].reshape(-1,9).tolist():
            lines.append("f %d/%d/%d %d/%d/%d %d/%d/%d"%tuple(tri))
        count+=len(arr)
    target.write_text("\n".join(lines)+"\n","utf8")
    return count


def partition(scene,folder):
    if scene.get("r27_groves"):
        return
    root=Path(folder)
    specs={v["id"]:v for v in scene["custom_meshes"]}
    record={}
    for prefix,src in enumerate(("R17_WinterGardens","R22_PocketGardens")):
        orig=specs[src]
        actor=next(a for a in scene["vegetation"] if a["mesh_id"]==src)
        fields,grid,faces=_read(root/orig["obj_path"])
        static={}
        leaves=defaultdict(dict)
        for key,tri in faces.items():
            if not scene["materials"][key].get("masked"):
                static[key]=tri
                continue
            cells=np.floor(grid[tri[:,:,0]].mean(axis=1)/13.).astype(int)
            ids=cells[:,0]*128+cells[:,1]
            for uid in np.unique(ids):
                leaves[uid][key]=tri[ids==uid]
        assert leaves and static
        count=0
        largest=0.
        for index,(key,group) in enumerate([(None,static)]+sorted(leaves.items())):
            name=src if key is None else f"R27_Foliage_{prefix}_{index:02d}"
            path="meshes/"+name+"_r27.obj"
            count+=_write(root/path,name,fields,group)
            if key is None:
                orig.update(obj_path=path,materials=list(group))
                if name not in scene["nanite_meshes"]:
                    scene["nanite_meshes"].append(name)
            else:
                arr=grid[np.concatenate(list(group.values()))[:,:,0].ravel()]
                largest=max(largest,float(np.ptp(arr,axis=0).max()))
                scene["custom_meshes"].append(dict(orig,id=name,obj_path=path,materials=list(group)))
                scene["vegetation"].append(dict(actor,id=name,mesh_id=name))
            for tag in ("r27_meshes","r09_import_normals"):
                if name not in scene.setdefault(tag,[]):
                    scene[tag].append(name)
        assert count==sum(map(len,faces.values())) and largest<17.
        record[src]=dict(batches=len(leaves),largest_width_m=largest,triangles=count)
    scene["r27_groves"]=record
