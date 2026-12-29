"""Export baked DistrictIR sections to UE Interchange OBJ files in local ENU cm.

UE's OBJ translator handles handedness. Never mirror Y a second time here.
The .npz and section.json files are read-only. No Blender or Unreal dependency.
"""
from __future__ import annotations

import json
from pathlib import Path
import re

import mapbox_earcut as earcut
import numpy as np

_MAX_TRIS = 180_000
_MAX_SLOTS = 60
_BLOCK = 90_000
_LEAF = re.compile(r"twig|pine\d|leaf|leaves|foliage|shrub|forsythia|hedge\d|needle", re.I)


def _triangulate(verts, loops, starts, sizes, slots):
    """Return vertex triplets and material numbers, retaining polygon winding."""
    tris, mids = [], []
    for n in np.unique(sizes):
        rows = np.flatnonzero(sizes == n)
        if n < 3:
            continue
        ids = loops[starts[rows, None] + np.arange(n)]
        if n == 3:
            tris.append(ids)
            mids.append(slots[rows])
            continue
        pts = verts[ids]
        edges = pts - pts[:, :1]
        fan = np.cross(edges[:, 1:-1], edges[:, 2:])
        normal = fan.sum(axis=1)
        # Use the rapid fan path only if every constituent triangle faces
        # the same way. Concave footprints get a planar earcut instead.
        good = (np.einsum("ntc,nc->nt",fan,normal) >= -1e-14).all(axis=1)
        if good.any():
            v = ids[good]
            a = np.broadcast_to(v[:, :1], v[:, 1:-1].shape)
            tris.append(np.stack((a,v[:, 1:-1],v[:, 2:]),axis=2).reshape(-1,3))
            mids.append(np.repeat(slots[rows[good]], n-2))
        ring = np.array([n], dtype=np.uint32)
        for k in np.flatnonzero(~good):
            axis = np.argmax(np.abs(normal[k]))
            xy = np.ascontiguousarray(edges[k][:,[(axis+1)%3,(axis+2)%3]])
            tri = earcut.triangulate_float64(xy,ring).reshape(-1,3)
            if normal[k,axis] < 0:
                tri = tri[:,::-1]
            tris.append(ids[k,tri])
            mids.append(np.full(len(tri),slots[rows[k]],dtype=np.int32))
    if not tris:
        return np.empty((0,3),dtype=np.int32), np.empty(0,dtype=np.int32)
    return np.concatenate(tris),np.concatenate(mids)


def _lod(verts, loops, starts, mids, materials, eyes):
    """Cull only small distant leaf clusters. Preserve all nearby shadow casters."""
    if not len(eyes):
        return slice(None)
    candidate = np.asarray([bool(_LEAF.search(m["name"])) for m in materials])[mids]
    if not candidate.any():
        return slice(None)
    pos = verts[loops[starts[candidate]],:2]
    near = np.zeros(len(pos),dtype=bool)
    for eye in eyes:
        d = pos - eye[:2]
        near |= np.einsum("ij,ij->i",d,d) < 425.**2
    keep = ~candidate
    keep[candidate] = near
    return keep


def _lines(out, rows, pattern):
    # Chunked formatting avoids NumPy savetxt's per-row Python writer.
    for i in range(0,len(rows),16384):
        data = rows[i:i+16384].tolist()
        out.write(b"".join(pattern % tuple(row) for row in data))


def _write(dest, name, verts, triangles, slots, materials):
    points = verts[triangles]
    norm = np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
    length = np.linalg.norm(norm,axis=1)
    ok = length > 1e-9
    if not ok.any():
        return None
    if not ok.all():
        points,triangles,slots,norm,length = (arr[ok] for arr in (points,triangles,slots,norm,length))
    norm /= length[:,None]
    # Each triangle gets its own hard normal. Dominant-axis planar mapping
    # is in metres, rebased by whole texture periods to avoid half-UV drift.
    axis = np.argmax(np.abs(norm),axis=1)
    uv = points[:,:,:2].copy()
    uv[axis==0,:,0] = points[axis==0,:,1]
    uv[axis!=2,:,1] = points[axis!=2,:,2]
    tile = np.array([max(float(m.get("tile_m",1.) or 1.),.01) for m in materials])
    uv /= tile[slots,None,None]
    uv -= np.floor(uv[:,:1,:])
    # Compact referenced vertices rather than writing every batch per group.
    idx = np.unique(triangles)
    remap = np.empty(len(verts),dtype=np.int32)
    remap[idx] = np.arange(1,len(idx)+1)
    faces = np.empty((len(triangles),3,3),dtype=np.int32)
    faces[:,:,0] = remap[triangles]
    faces[:,:,1] = np.arange(1,len(triangles)*3+1).reshape(-1,3)
    faces[:,:,2] = np.arange(1,len(triangles)+1)[:,None]
    path = dest / (name+".obj")
    palette = {}
    bounds = np.r_[0,np.flatnonzero(np.diff(slots))+1,len(slots)]
    with path.open("wb", buffering=1<<20) as out:
        out.write(f"o {name}\n".encode("ascii"))
        _lines(out,verts[idx]*100.,b"v %.5f %.5f %.5f\n")
        _lines(out,uv.reshape(-1,2),b"vt %.6f %.6f\n")
        _lines(out,norm,b"vn %.6f %.6f %.6f\n")
        for start,end in zip(bounds[:-1],bounds[1:]):
            mid = int(slots[start])
            mat = f"m{mid:03d}"
            palette[mat] = materials[mid]
            out.write(f"usemtl {mat}\n".encode("ascii"))
            _lines(out,faces[start:end].reshape(-1,9),b"f %d/%d/%d %d/%d/%d %d/%d/%d\n")
    return {"id":name,"obj_path":str(path),"materials":palette}


def export(section: Path, dest: Path, prefix: str, origin: list[float], cameras: list[dict]) -> list[dict]:
    """Convert one section. The caller supplies a unique prefix per section."""
    section = Path(section)
    dest = Path(dest).resolve()
    dest.mkdir(exist_ok=True,parents=True)
    prefix = re.sub(r"[^A-Za-z0-9_]","_",prefix)
    if not prefix:
        raise ValueError("Empty OBJ prefix")
    scene = json.loads((section/"section.json").read_bytes())
    if scene.get("instances"):
        raise ValueError("DistrictIR instances must be baked before mesh export")
    materials = scene["materials"]
    origin = np.asarray(origin,dtype=np.float64)
    eyes = [np.asarray(c["eye"])-origin for c in cameras or ()]
    result = []
    for part in scene["batches"]:
        with np.load(section/part["file"],allow_pickle=False) as src:
            verts = src["verts"].reshape(-1,3).astype(np.float64)-origin
            loops = src["loops"]
            starts,sizes,mids = (src[k] for k in ("loop_starts","loop_totals","mat_indices"))
        if not np.isfinite(verts).all():
            raise ValueError("Non-finite coordinates in "+part["name"])
        keep = _lod(verts,loops,starts,mids,materials,eyes)
        starts,sizes,mids = starts[keep],sizes[keep],mids[keep]
        if len(starts)==0:
            continue
        pieces = [_triangulate(verts,loops,starts[i:i+_BLOCK],sizes[i:i+_BLOCK],mids[i:i+_BLOCK])
                  for i in range(0,len(starts),_BLOCK)]
        tri,slots = [np.concatenate(arr) for arr in zip(*pieces)]
        del pieces
        order = np.argsort(slots,kind="stable")
        tri,slots = tri[order],slots[order]
        groups = np.flatnonzero(np.r_[True,np.diff(slots)!=0])
        start = 0
        while start<len(slots):
            stop = min(start+_MAX_TRIS,len(slots))
            limit = np.searchsorted(groups,start,side="right") + _MAX_SLOTS - 1
            if limit<len(groups):
                stop = min(stop,int(groups[limit]))
            name = f"{prefix}_{len(result):03d}"
            entry = _write(dest,name,verts,tri[start:stop],slots[start:stop],materials)
            if entry is not None:
                result.append(entry)
            start = stop
    return result
