"""Supplemental BJ10 checks on the frozen local geometry. Never executes model code."""
import math
from collections import defaultdict

import numpy as np
import shapely as sh

import beijing_bj10 as b
from beijing_bj10_clearance import _intersections

DEST = b.ROOT/"outputs/beijing_city/bj10"


def sections(core, z):
    """Intersect mesh faces with a horizontal plane and retain the source material."""
    scene = b.read(core/"section.json")
    names = np.asarray([r["name"] for r in scene["materials"]])
    for part in scene["batches"]:
        with np.load(core/part["file"]) as m:
            v = m["verts"].reshape(-1,3)[m["loops"]]
            s, n, mat = m["loop_starts"], m["loop_totals"], m["mat_indices"]
        keep = (np.minimum.reduceat(v[:,2],s)<z) & (np.maximum.reduceat(v[:,2],s)>z)
        for size in np.unique(n[keep]):
            ix = np.flatnonzero(keep & (n==size))
            p = v[s[ix,None]+np.arange(size)].astype(float)
            q = np.roll(p,-1,axis=1)
            mask = (p[:,:,2]<z) != (q[:,:,2]<z)
            ok = mask.sum(axis=1)==2
            if not ok.any():
                continue
            a = p[ok][mask[ok]]
            d = q[ok][mask[ok]]-a
            xy = a[:,:2]+d[:,:2]*((z-a[:,2])/d[:,2])[:,None]
            yield part["name"].endswith("_traffic"), sh.linestrings(xy.reshape(-1,2,2)), names[mat[ix[ok]].ravel()]


def crossings(core):
    # Spatial candidates only. Examples include people against railings as well as vehicles.
    hits = defaultdict(set)
    for z in (.53,.87,1.15):
        parts = list(sections(core,z))
        def merge(traffic):
            rows = [(line,mat) for flag,line,mat in parts if flag==traffic]
            return [np.concatenate(values) for values in zip(*rows)]
        moving, mmat = merge(True)
        fixed, fmat = merge(False)
        a,c = sh.STRtree(fixed).query(moving,predicate="crosses")
        for i,k,point in zip(a,c,sh.intersection(moving[a],fixed[c])):
            hits[round(point.x/3),round(point.y/3)].add(
                (str(fmat[k]),str(mmat[i]),z,round(point.x,3),round(point.y,3)))
    return [sorted(g)[:25] for g in sorted(hits.values(),key=lambda x:(-len(x),min(x)))]


def grade(core):
    # Use vertical rays through the actual road surface. Four width samples and centre.
    specs = {"east":(-4645.,-4592.5,[(-4645.92,3214.24),(-4592.46,3212.14)]),
             "west":(-4629.,-4592.7,[(-4652.39,3200.18),(-4592.66,3198.73)]),
             "east_aux":(-4645.,-4586.,[(-4664.,3223.78),(-4624.,3227.30),(-4585.,3230.28)]),
             "west_aux":(-4645.,-4586.,[(-4691.92,3177.93),(-4634.,3175.6),(-4585.,3173.48)])}
    out={}
    for name,(start,end,xy) in specs.items():
        ys=np.linspace(start-1,end-.01,math.ceil((end-start+1)*5)+1)
        xs=np.interp(ys,*np.asarray(xy).T)
        origins=np.array([[x+d,y,3.2] for x,y in zip(xs,ys) for d in (-2.,-1.,0.,1.,2.)])
        rays=np.stack([origins, origins-[0,0,3.3]],axis=1)
        frac=np.full(len(rays),np.inf)
        for part,ix,t in _intersections(core,rays):
            if part.endswith("_road"):
                np.minimum.at(frac,ix,t)
        heights=(3.2-3.3*frac).reshape(-1,5)
        good=np.isfinite(heights)
        center=heights[:,2]
        # Report actual peak longitudinal slope of the model between samples (not surveying data).
        valid=np.isfinite(center[1:]) & np.isfinite(center[:-1])
        slope=np.diff(center)[valid]/np.diff(ys)[valid]
        out[name]=dict(count=int(good.size),missing=int((~good).sum()),
                       end_z=round(float(center[-1]),3) if np.isfinite(center[-1]) else None,
                       max_pct=round(float(100*slope.max()),2),min_pct=round(float(100*slope.min()),2))
    return out


if __name__=="__main__":
    DEST.mkdir(parents=True,exist_ok=True)
    b.q.save(DEST/"grade.json",grade(b.BASE/"jinchan-north/core"))
    print(b.read(DEST/"grade.json"))
    report={}
    for job,t in b.tickets().items():
        p=b.BASE/job
        if not (p/"ready.md").is_file():continue
        b.verify(t)
        r=report[job]=crossings(p/"core")
        print(job,len(r),[x[0] for x in r[:3]],flush=True)
    b.q.save(DEST/"crossings.json",report)
