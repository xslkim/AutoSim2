"""Close-up facial surfaces for the R27 walkers, in R23 head coordinates.

Keep the original CC0 topology as the control cage, the R25 skin material
and the common horizontal eye axis used by the separate blink animation.
"""
from collections import Counter
from math import pi, tau
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp, _unit
from .a1_r27_costume import CAST


EYE_X, EYE_Z = .09155, .14090
CENTRES = (.028788, .028624, .029343)


def _patch(mb, mat, points, quads, uv):
    """Share one normal across coincident corners even where UVs split."""
    quads = np.asarray(quads)
    p = points[quads]
    normals = np.zeros_like(points)
    area = np.cross(p[:,2]-p[:,0], p[:,3]-p[:,1])
    for j in range(4):
        np.add.at(normals, quads[:,j], area)
    n = _unit(normals)
    n[np.linalg.norm(n,axis=1)<.5] = [0.,0.,1.]
    vi, ti, ni = len(mb._verts)+1, len(mb._uvs)+1, len(mb._normals)+1
    mb._verts.extend(map(tuple,points.tolist()))
    mb._normals.extend(map(tuple,n.tolist()))
    atlas, index = np.unique(uv.reshape(-1,2).round(6),axis=0,return_inverse=True)
    mb._uvs.extend(map(tuple,atlas.tolist()))
    rows = np.stack((vi+quads, ti+index.reshape(quads.shape), ni+quads),axis=2)
    mb._faces_by_mat[mat] = [tuple(map(tuple, tri)) for tri in
                            rows[:,[0,1,2,0,2,3]].reshape(-1,3,3).tolist()]


def _skin(mb, style, look):
    """One Catmull-Clark pass over the actual R27 quad rings.

    The sharp changes of normal at the rims of the ear and the nose in
    the older export were shading splits rather than anatomical creases.
    Weld in position space before subdivision. Keep the open neck stationary.
    """
    mat = f"r14_face_{style}"
    faces = np.asarray(mb._faces_by_mat[mat])-1
    pos = np.asarray(mb._verts)[faces[:,:,0]]
    if not np.array_equal(pos[::2, [0,2]], pos[1::2, [0,1]]):
        raise ValueError("Expected the R27 head quad ordering")
    refs = np.concatenate((faces[::2],faces[1::2,2:]),axis=1)
    xyz = np.asarray(mb._verts)[refs[:,:,0]]
    uv = np.asarray(mb._uvs)[refs[:,:,1]]
    points, ind = np.unique(xyz.reshape(-1,3), axis=0, return_inverse=True)
    q = ind.reshape(-1,4)
    x,y,z = points.T
    d = abs(y)
    a = d-CENTRES[style]
    h = z-EYE_Z
    # Upper and lower tarsal margins follow the original socket loops.
    # Ease the upper lid a little higher at the iris and the lower lid
    # down slightly at the outer corner. Preserve the medial canthus.
    orbit = _ramp(x,.091,.104)*np.exp(-(a/.0107)**4)
    upper = np.exp(-((h-.0033)/.0034)**2)*orbit
    lower = np.exp(-((h+.0036)/.0028)**2)*orbit
    lift = {"North":.00091,"Companion":.00056,"Commuter":.00095,"Steps":.00069}[look]
    forward = _ramp(x,.085,.103)
    cheek = forward*np.exp(-((d-.042)/.021)**2-((z-.116)/.013)**2)
    mouth = forward*np.exp(-((d-.017)/.009)**2-((z-(.076 if style==1 else .069))/.009)**2)
    smile = (.00096 if style==1 else -.00021)+y*.034
    wet_rim = np.exp(-((h+.0037)/.00098)**2)*orbit
    x = x + .00015*upper + .00026*lower + .00018*wet_rim + .00042*cheek
    z = z + lift*upper - .00031*lower + smile*mouth + .0006*cheek
    points = np.column_stack((x,y,z))
    original = points.copy()
    edge = np.stack((q,np.roll(q,-1,axis=1)),axis=-1).reshape(-1,2)
    edges, inverse, count = np.unique(np.sort(edge,axis=1),axis=0,return_inverse=True,
                                      return_counts=True)
    inverse = inverse.ravel()
    centers = points[q].mean(axis=1)
    mids = points[edges].mean(axis=1)
    around = np.zeros_like(mids)
    np.add.at(around,inverse,np.repeat(centers,4,axis=0))
    edges_xyz = .5*mids+.25*around
    edges_xyz[count!=2] = mids[count!=2]
    valence = np.bincount(q.ravel())[:,None]
    target = np.zeros_like(points)
    np.add.at(target,q.ravel(),np.repeat(centers,4,axis=0)+2.*mids[inverse])
    target = (target/valence+(valence-3.)*points)/valence
    weight = _ramp(z,.012,.046)
    weight[edges[count!=2].ravel()] = 0.
    points += weight[:,None]*(target-points)
    offset = len(points)
    e = offset+inverse.reshape(-1,4)
    c = np.broadcast_to((offset+len(mids)+np.arange(len(q)))[:,None],q.shape)
    out = np.stack((q,e,c,np.roll(e,1,axis=1)),axis=-1).reshape(-1,4)
    edge_uv = .5*(uv+np.roll(uv,-1,axis=1))
    charts = np.stack((uv,edge_uv,np.broadcast_to(uv.mean(axis=1,keepdims=True),uv.shape),
                       np.roll(edge_uv,1,axis=1)),axis=2).reshape(-1,4,2)
    surface = np.vstack((points,edges_xyz,centers))
    # Do not let the tucked interior of the lip sample the lighter outer
    # vermilion when the lips part. Sample the existing lip crease instead.
    if look in ("North","Companion"):
        px,py,pz = surface[out].transpose(2,0,1)
        seam = .6012 if style == 1 else .5939
        depth = .114 - .011*(py/.020)**2 - px
        inside = _ramp(depth,0.,.004)*_ramp(abs(py),.022,.015)
        inside *= _ramp(abs(pz+.525-seam),.006,.003)*_ramp(px,.075,.093)
        charts[:,:,1] += inside*((seam-.518)/.272-charts[:,:,1])
    _patch(mb,mat,surface,out,charts)
    return original[q]


def _iris(style):
    """Fine brown iris, softly shadowed sclera, tear duct and window reflection."""
    axis = np.linspace(-17.,17.,512,dtype=np.float32)
    u, v = np.meshgrid(axis, -axis)
    radius = np.hypot(u,v)
    a = np.arctan2(v,u)
    rng = np.random.default_rng(29103+style)
    def fall(x,y,w,h):
        return np.exp(-((u-x)/w)**2-((v-y)/h)**2)
    # U increases towards each outer canthus on the texture.
    edge = .18*_ramp(abs(u),4.,12.) + .20*_ramp(v,-1.,4.1)
    rgb = (1.-edge[...,None])*np.array([203.,189.,173.])
    def glaze(mask, color):
        rgb[:] += (np.asarray(color)-rgb)*mask[...,None]
    glaze(.69*_ramp(-u,6.6,10.),[152.,87.,78.])
    glaze(.36*fall(-8.17,-1.43,1.74,1.22),[167.,92.,76.])
    for j in range(14):
        z = rng.uniform(-3.,3.)+.35*np.sin(u*1.58+j)
        glaze(.105*np.exp(-((v-z)/.085)**2)*_ramp(abs(u),5.,11.),[159.,94.,81.])
    fibers = np.sin(87*a+np.sin(a*17)*2.+.92*radius)+.63*np.sin(125*a-1.24*radius)
    granules = rng.standard_normal(u.shape)
    iris = np.array(((95.,64.,41.),(104.,73.,49.),(86.,58.,37.))[style])
    ring = np.exp(-((radius-3.02-.13*np.sin(11*a))/.36)**2)
    value = (1.-.44*_ramp(radius,4.15,5.3))*(1.-.43*_ramp(v,-2.,3.))
    color = iris + (fibers*9.3 + granules*3.1 + ring*12.)[...,None]
    glaze(_ramp(radius,5.64,5.07),color*value[...,None])
    glaze(_ramp(radius,2.61,2.06),[22.,17.,16.])
    # A broad sky reflection with a broken brighter edge, never an opaque dot.
    glaze(.128*fall(-.26,1.51,3.8,1.09), [161.,189.,204.])
    # The reflections move together, while both inner corners face the nose.
    pair = []
    for side in (1,-1):
        gloss = .53*fall(-1.68*side,1.09,.76,.38)+.24*fall(-.56*side,1.19,.33,.27)
        lit = rgb + (np.array([227.,238.,246.])-rgb)*gloss[...,None]
        lit += (np.array([221.,173.,118.])-lit)*(.13*fall(1.24*side,-2.14,1.6,.55))[...,None]
        pair.append(lit)
    return Image.fromarray(np.clip(np.hstack(pair),0,255).astype(np.uint8))


def _eyes(mb,style,look):
    old = f"r14_eyes_{style}"
    mb._faces_by_mat.pop(old)
    key = f"r29_eyes_{style}"
    n, m = 48, 29
    shift, drop = {"North":(-.00072,.00012),"Companion":(.00104,-.00024),
                   "Commuter":(-.00093,-.00022),"Steps":(-.00027,-.00049)}[look]
    phi, theta = np.meshgrid(np.linspace(-pi,pi,n+1),np.linspace(-1.55,1.55,m))
    forward = np.cos(theta)*np.cos(phi)
    lateral = .015*np.cos(theta)*np.sin(phi)
    up = .015*np.sin(theta)
    indices = np.arange(m*n).reshape(m,n)
    rows = np.stack((indices[:-1],np.roll(indices[:-1],-1,axis=1),
                     np.roll(indices[1:],-1,axis=1),indices[1:]),axis=2).reshape(-1,4)
    xyz, charts = [], []
    for side in (1,-1):
        y = side*CENTRES[style]+lateral
        center = shift-side*.00020
        iris_r = np.hypot(lateral-center,up-drop)
        bulge = .00021*np.exp(-(iris_r/.005)**2)*_ramp(forward,.25,.9)
        x = EYE_X+.0151*forward+bulge
        uv = np.stack((.5-.25*side+side*(lateral-center)/.068,.5+(up-drop)/.034),axis=2)
        xyz.append(np.stack((x,y,EYE_Z+up),axis=2)[:,:-1].reshape(-1,3))
        charts.append(uv[:,:-1].reshape(-1,2)[rows])
    _patch(mb,key,np.vstack(xyz),np.vstack((rows,rows+m*n)),np.vstack(charts))


def _scalp_depth(quads, directions, heights):
    """First positive intersection with the underlying head, not the ear."""
    tri = quads[:,[0,1,2,0,2,3]].reshape(-1,3,3)-[.014,0.,0.]
    low, high = tri[:,:,2].min(axis=1), tri[:,:,2].max(axis=1)
    result = []
    for (x,y), z in zip(directions, heights):
        t = tri[(low<=z)&(high>=z)]
        # Project the triangles into the plane perpendicular to this ray.
        u = x*t[:,:,1]-y*t[:,:,0]
        v = t[:,:,2]-z
        w = u*np.roll(v,-1,axis=1)-v*np.roll(u,-1,axis=1)
        hit = (w.min(axis=1)>=-1.e-12)|(w.max(axis=1)<=1.e-12)
        hit &= abs(w.sum(axis=1))>1.e-12
        w = np.roll(w[hit],-1,axis=1)
        r = x*t[hit,:,0]+y*t[hit,:,1]
        d = (r*w).sum(axis=1)/w.sum(axis=1)
        result.append(min(d[d>.04],default=0.))
    return np.asarray(result)


def _hair(mb,style,look,skin):
    """Fit a soft temple transition. Replace the old angular lock bundles."""
    mat,root,lock = (f"r14_{key}_{style}" for key in ("hair","root","lock"))
    refs = np.asarray(mb._faces_by_mat[mat]).reshape(-1,3)-1
    uv = np.asarray(mb._uvs)[refs[:,1]]
    rows, group = np.unique(uv[:,1],return_inverse=True)
    n = 96
    ring = np.empty((len(rows),n,3))
    ring[group.ravel(),np.rint(uv[:,0]*n).astype(int)%n] = np.asarray(mb._verts)[refs[:,0]]
    # Retain R27's side part, but soften the contour over the temples.
    ring[:5] = sum(np.roll(ring[:5],j,axis=1)*w
                   for j,w in zip(range(-2,3),(.056,.229,.43,.229,.056)))
    for j,(delta,weight) in enumerate(((-.0022,1.),(.00051,1.),(.00195,.95),
                                       (.0038,.88),(.005,.67),(.0065,.47),(.006,.26))):
        radial = _unit(ring[j,:,:2]-[.014,0.])
        depths = _scalp_depth(skin,radial,ring[j,:,2])
        radius = np.linalg.norm(ring[j,:,:2]-[.014,0.],axis=1)
        depths = np.where((depths>.04)&(abs(depths-radius)<.036),depths,radius)
        # Do not wrap a triangular hair flap over the helix of either ear.
        near_ear = (abs(ring[j,:,0]-.009)<.013)&(ring[j,:,2]<.15)
        depths[near_ear] = np.minimum(.069,depths[near_ear])
        depths = .6*depths+.2*(np.roll(depths,1)+np.roll(depths,-1))
        top = np.array([.014,0.])+radial*(depths+delta)[:,None]
        ring[j,:,:2] += weight*(top-ring[j,:,:2])
    if style == 1:
        # The ponytail is swept behind the ear. Keep the low temple wisps
        # out of the concha, which sits closer to the skull on this head.
        ear = _ramp(abs(ring[:,:,0]-.013),.024,.01)*_ramp(ring[:,:,2],.168,.143)
        ring[:,:,1] *= 1.-.146*ear
    index = np.arange(len(rows)*n).reshape(-1,n)
    faces = np.stack((index[:-1],np.roll(index[:-1],-1,axis=1),
                      np.roll(index[1:],-1,axis=1),index[1:]),axis=2).reshape(-1,4)
    uv_grid = np.stack(np.meshgrid(np.linspace(0.,1.,n+1),rows),axis=-1)
    charts = np.stack((uv_grid[:-1,:-1],uv_grid[:-1,1:],
                       uv_grid[1:,1:],uv_grid[1:,:-1]),axis=2).reshape(-1,4,2)
    _patch(mb,mat,ring.reshape(-1,3),faces,charts)
    # R14 starts the dark slot with a 96-triangle cap and 47 long locks.
    # Keep the low ponytail on the Companion. Remove the thick side ribbons.
    dark = mb._faces_by_mat[root]
    retained = dark[:n]
    if style == 1:
        start = n+47*96
        retained += dark[start:start+294]
    rng = np.random.default_rng(29047+list(CAST.values()).index(look))
    # Inset tapered, combed tufts into the fitted surface. A thin elliptical
    # section catches oblique highlights without camera-facing hair cards.
    count = 222
    t = np.arange(count)[:,None]*n/count + rng.uniform(-.24,.24,(count,1))
    v = np.array([.27,.19,.124,.079,.045,.023,.016])[None,:]
    direction = np.where(t<48,1.,-1.) if style==1 else (1. if style==0 else -1.)
    v = v*rng.uniform(.84,1.16,(count,1))
    col = t + direction*(v/.27)**1.32*rng.uniform(1.5,4.8,(count,1))
    j = np.searchsorted(rows,v)-1
    frac = ((v-rows[j])/(rows[j+1]-rows[j]))[...,None]
    i = np.floor(col).astype(int)
    f = (col-i)[...,None]
    def sample(k):
        return ring[k,i%n]*(1.-f)+ring[k,(i+1)%n]*f
    xyz = sample(j)*(1.-frac)+sample(j+1)*frac
    normal = xyz-[.014,0.,.154]
    normal /= np.linalg.norm(normal,axis=2,keepdims=True)
    angle = tau*(col/n-.5)
    tangent = np.stack((-np.sin(angle),np.cos(angle),np.zeros_like(angle)),axis=-1)
    xyz += normal*np.array([-.0007,.00053,.0008,.00091,.0007,.00053,.00036])[None,:,None]
    xyz[:,-1,2] -= rng.uniform(.00063,.00335,count)
    xyz[:,-1] += tangent[:,-1]*rng.uniform(-.001,.001,(count,1))
    width = rng.uniform(.00038,.00136,(count,1))*[.61,1.,.94,.75,.54,.36,.09]
    angle = np.arange(4)*pi*.5
    sections = xyz[:,:,None,:] + width[:,:,None,None]*(
        tangent[:,:,None,:]*np.cos(angle)[:,None]+.52*normal[:,:,None,:]*np.sin(angle)[:,None])
    for mat, which in ((root,np.arange(count)%3!=0),(lock,np.arange(count)%3==0)):
        p = sections[which].reshape(-1,3)
        idx = np.arange(len(p)).reshape(-1,7,4)
        q = np.stack((idx[:,:-1],np.roll(idx[:,:-1],-1,axis=2),
                      np.roll(idx[:,1:],-1,axis=2),idx[:,1:]),axis=3).reshape(-1,4)
        _patch(mb,mat,p,q,p[q][:,:,[1,2]]*6.)
    mb._faces_by_mat[root].extend(retained)


def _compact(mb):
    for k, values in enumerate((mb._verts,mb._uvs,mb._normals)):
        used = sorted({ref[k] for fs in mb._faces_by_mat.values() for f in fs for ref in f})
        lookup = {index:i+1 for i,index in enumerate(used)}
        values[:] = [values[j-1] for j in used]
        for fs in mb._faces_by_mat.values():
            for i,f in enumerate(fs):
                fs[i] = tuple(r[:k]+(lookup[r[k]],)+r[k+1:] for r in f)


def finish_portrait(scene,folder):
    """Clone only the four close-up R27 heads. Preserve actors and gaze pivots."""
    folder = Path(folder)
    actors = {a["id"]:a for a in scene["props"]}
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    mats = scene["materials"]
    for w in scene["r08_walkers"]:
        look = CAST.get(w["id"])
        if not look or w.get("r21_cross"):
            continue
        actor = actors[w["id"]+"_head"]
        mid = f"R29_{look}_head"
        if actor["mesh_id"]==mid:
            continue
        src = specs[actor["mesh_id"]]
        mb = MeshBuilder(mid)
        _retain(mb,(folder/src["obj_path"]).read_text(encoding="utf8"),Counter())
        style = w["style"]
        key = f"r29_eyes_{style}"
        if key not in mats:
            path = f"textures/{key}.png"
            _iris(style).save(folder/path,compress_level=2)
            scene["textures"].append(dict(id=key,path=path,source="generated",srgb=True))
            mats[key] = dict(mats[f"r14_eyes_{style}"],texture_id=key,roughness=.231,specular=.384)
        skin = _skin(mb,style,look)
        _eyes(mb,style,look)
        _hair(mb,style,look,skin)
        _compact(mb)
        slots = set(mb.materials_used)
        if not slots <= mats.keys() or not actor.get("material_overrides",{}).keys() <= slots:
            raise ValueError(f"Missing head surface on {mid}")
        target = f"meshes/{mid}.obj"
        mb.export_obj(folder/target)
        scene["custom_meshes"].append(dict(src,id=mid,obj_path=target,materials=mb.materials_used))
        actor["mesh_id"] = mid
        for field in ("r29_meshes","r09_import_normals"):
            ids = scene.setdefault(field,[])
            if mid not in ids:
                ids.append(mid)
