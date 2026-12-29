"""Independent BJ09 review. Read-only against the signed handoffs. Writes to verification/ only."""
import math
import sys
from pathlib import Path
import numpy as np
import shapely as sh

import beijing_bj09 as b
import beijing_bj09_join as j
from beijing_road_cover import surfaces

OUT=j.DEST/"verification"


def sections(core):
    """Horizontal cuts of building/landmark surface polygons at 1.2 m, in world XY."""
    road=surfaces(core)[0]
    material=b.read(core/"section.json")
    # Suppress small gutter / floating-point differences. Can include kiosks and walls.
    inner=road.buffer(-.25)
    lines=[]
    for row in material["batches"]:
        if not row["name"].endswith(("_landmark","_blocks")):continue
        with np.load(core/row["file"]) as f:
            v=f["verts"].reshape(-1,3)[f["loops"]].astype(float)
            starts,counts=f["loop_starts"],f["loop_totals"]
        z=1.2
        lo=np.minimum.reduceat(v[:,2],starts)
        hi=np.maximum.reduceat(v[:,2],starts)
        for i in np.flatnonzero((lo<=z)&(hi>z)):
            face=v[starts[i]:starts[i]+counts[i]]
            following=np.roll(face,-1,axis=0)
            ids=(face[:,2]>z)!=(following[:,2]>z)
            a,ab=face[ids],following[ids]-face[ids]
            cut=a[:,:2]+ab[:,:2]*((z-a[:,2])/ab[:,2])[:,None]
            if len(cut)==2 and math.dist(*cut)>.0001:lines.append(cut)
    if not lines:return []
    spans=sh.intersection(sh.linestrings(np.array(lines)),inner)
    ix=sh.length(spans)>.005
    if not ix.any():return []
    sections=sh.union_all(spans[ix])
    blobs=sh.get_parts(sections.buffer(.5,quad_segs=2))
    results=[]
    for blob in blobs:
        piece=sections.intersection(blob)
        if piece.length>.20:
            results.append(dict(length=round(piece.length,3),bbox=[round(n,2) for n in piece.bounds]))
    return sorted(results,key=lambda r:-r["length"])


def scan():
    OUT.mkdir(exist_ok=True)
    issues={}
    for job in b.tickets():
        found=sections(b.FINAL/job/"core")
        print(job,len(found),found[:2],flush=True)
        issues[job]=found
    j.save(OUT/"wall-sections.json",issues)


if __name__=="__main__":
    scan()
