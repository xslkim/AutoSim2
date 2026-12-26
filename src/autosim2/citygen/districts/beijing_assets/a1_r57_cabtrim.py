"""R57. Continuous roof rails and soft trim for the seven occupied cars.

Match only R22 post sections. Reuse each surviving paint corner's original
UV and material. Glass, wheels, cabin occupants and traffic are untouched.
"""
from collections import Counter
from math import cos, radians, sin
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r22_traffic as fleet
from .a1_r06_life import _Part
from .a1_r12_trim import TRIM
from .a1_r13_mall import _retain
from .a1_r20_delivery import _band
from .a1_r27_coach import _append
from .a1_r29_portrait import _compact
from .a1_r47_cabins import _FELT, _REVEAL
from .a1_r55_drivers import _MODELS, _POSES, _Y


def _key(p):
    # OBJ stores centimetres at 3 decimal places.
    return tuple(round(x*100.,3) for x in p)


def _splice(car,side):
    """Return a face-level correspondence between isolated tube sections and
    a single sweep. Adjacent segments used to intersect at their end caps.
    """
    xs = []
    for (x,_),(u,_) in zip(car.rise,car.rise[1:]):
        xs.append(x)
        if u-x>.193:
            xs.append((x+u)*.5)
    xs.append(car.front)
    screen = fleet._GLAZING[car.family][2]
    cap = fleet.PIANO if car.family in (1,4,5) else fleet.PAINT
    axes = [car.roof_point(x,side) for x in xs]
    pieces = []
    rings = [[] for _ in xs]
    for i,(p,q) in enumerate(zip(axes,axes[1:])):
        part = MeshBuilder()
        front = p[0]>=screen
        mat = fleet.PAINT if front else cap
        _Part(part,(0.,0.),0.,90.).link(mat,p,q,.026 if front else .019,n=8)
        faces = [[part._verts[j-1] for j,_,_ in tri] for tri in part._faces_by_mat[mat]]
        # Each even triangle starts on ring A, each odd one ends on ring B.
        a = [tri[0] for tri in faces[:16:2]]
        b = [tri[-1] for tri in faces[1:16:2]]
        rings[i].append(a)
        rings[i+1].append(b)
        pieces.append((mat,faces,a,b))
    target = np.asarray([np.mean(r,axis=0) for r in rings])
    normal = target-np.asarray(axes)[:,None,:]
    normal /= np.linalg.norm(normal,axis=2,keepdims=True)
    change = {}
    for i,(mat,faces,a,b) in enumerate(pieces):
        corners = {p:(tuple(target[k,j]),tuple(normal[k,j]))
                   for k,ring in ((i,a),(i+1,b)) for j,p in enumerate(ring)}
        for k,tri in enumerate(faces):
            if (16<=k<24 and i==0) or (k>=24 and i==len(pieces)-1):
                continue
            key = (mat,tuple(_key(p) for p in tri))
            change[key] = [corners[p] for p in tri] if k<16 else None
    return change


def _join(body,car):
    patches = _splice(car,1)
    patches.update(_splice(car,-1))
    points = [_key(p) for p in body._verts]
    cache = {}
    count = 0
    for mat in (fleet.PAINT,fleet.PIANO):
        result = []
        for face in body._faces_by_mat[mat]:
            sig = (mat,tuple(points[j-1] for j,_,_ in face))
            if sig not in patches:
                result.append(face)
                continue
            vals = patches.pop(sig)
            if vals is None:
                count += 1
                continue
            tri = []
            for (p,n),(_,uv,_) in zip(vals,face):
                if p not in cache:
                    body._verts.append(p)
                    body._normals.append(n)
                    cache[p] = len(body._verts),len(body._normals)
                vi,ni = cache[p]
                tri.append((vi,uv,ni))
            result.append(tuple(tri))
        body._faces_by_mat[mat] = result
    if patches:
        raise ValueError(f"R57 unmatched roof faces {len(patches)}: {next(iter(patches))}")
    return count


def _headrest(b,car,i,d):
    x,e = _POSES[i][:2]
    x -= .214 if d>0 else .185
    e += car.h-(.016 if d<0 else 0.)
    profile = ((-.102,.032,.064),(-.099,.049,.095),(-.092,.059,.113),
               (-.079,.067,.131),(-.063,.071,.139),(-.026,.073,.144),
               (.013,.072,.145),(.045,.069,.143),(.062,.065,.137),
               (.077,.061,.126),(.087,.052,.111),(.092,.038,.088),
               (.094,.022,.056))
    rows = [(e+z,x-.17*z,d*_Y,rx,ry) for z,rx,ry in profile]
    b.shell(f"r55_seat_{i}",rows,32,.69)
    # Follow the actual padded cushion sections at 45 degrees. Return the
    # welts under the bottom edge, inside the last two rings.
    q = .5**.345
    for edge in (-1,1):
        a = [(u+q*rx,v+edge*q*ry,z) for z,u,v,rx,ry in rows[1:-1]]
        rear = [(u-q*rx,v+edge*q*ry,z) for z,u,v,rx,ry in rows[1:-1]]
        top = (x-.016,d*_Y+edge*.047,e+.094)
        bottom = (x+.017,d*_Y+edge*.053,e-.102)
        _band(b,fleet.SEAT,a+[top]+rear[::-1]+[bottom,a[0]],.0017)


def _visor(b,car,d):
    # Retain the old felt panel's lower plane and eye clearance. The padded
    # return curls towards the roof lining. Two clips anchor the folded blade.
    _,lo,z0 = car.roof_point(.221,.225)
    _,hi,z1 = car.roof_point(.221,.832)
    def height(x,y):
        return z0+(z1-z0)*(abs(y)-lo)/(hi-lo)-.052-.12*(x-.223)
    rings = []
    for dz,inset in ((0.,.006),(.0015,.0025),(.005,0.),(.011,0.),(.015,.004)):
        row = []
        for i,(x,y) in enumerate(((.278,hi-.019),(.164,hi-.019),
                                  (.164,lo+.019),(.278,lo+.019))):
            for j in range(5):
                a = radians(90*i+22.5*j)
                u = x+(.019-inset)*cos(a)
                v = d*(y+(.019-inset)*sin(a))
                row.append((u,v,height(u,v)+dz))
        rings.append(row if d>0 else row[::-1])
    b.mb.add_loft(rings,_FELT,cap_start=True,cap_end=True)
    x = .266
    for y in (d*(lo+.04),d*(hi-.04)):
        a = (x,y,height(x,y)+.011)
        z = car.roof_point(x,y/car.roof_point(x,1.)[1])[2]
        b.link(_REVEAL,a,(x,y,z-.014),.009,.013,10)


def _liners(b,car):
    """Line only the opaque side panels. Trace R22's own section seams
    including the angled rear quarter, leaving all panes uncovered.
    """
    class SidePanels:
        # R22 emits the glass canopy and ceiling as lofts, the four side
        # bands as direct quads, and all pipes through its separate Part.
        def add_loft(self,*args,**kwargs):
            pass

        def add_quad(self,p,q,r,s,mat,flip=False):
            if mat not in (fleet.PAINT,fleet.PIANO):
                return
            d = 1 if p[1]>0 else -1
            def inside(v):
                x,y,z = v
                return x,y-.014*d,z
            l = [inside(v) for v in (p,q,r,s)]
            b.mb.add_quad(*l,_REVEAL,flip=not flip)
            if abs(p[2]-car.deck(p[0]))<1e-6 and abs(q[2]-car.deck(q[0]))<1e-6:
                # Bridge from the lower window edge to the top of the door
                # card or cargo blind. Close the gap below the far sill.
                def sill(v):
                    return v[0],d*min(.732,abs(v[1])-.012),car.h-.044
                b.mb.add_quad(sill(p),sill(q),l[1],l[0],_REVEAL,flip=not flip)

    probe = fleet._Car(MeshBuilder(),car.family)
    probe.mb = SidePanels()
    probe.roof()
    # Cover the narrow upright exposed above the R47 parcel shelf.
    x = car.rear
    edge = [car.roof_point(x,j/12.) for j in range(-12,13)]
    b.mb.add_loft([[(x+.025,y*.981,car.h-.025) for _,y,_ in edge],
                   [(x+.004,y*.981,z-.003) for _,y,z in edge]],
                  _REVEAL,closed_v=False)
    # Lower halves of the door cards finish inside the existing floor pan.
    for d in (-1,1):
        b.box(-.075,d*.75,car.h-.453,1.874,.056,.291,_REVEAL)


def _rear_caps(car):
    # R14 rear head restraints are pairs of intersecting ellipsoids.
    # Match both by exact OBJ facets, keeping their original guide posts.
    old = MeshBuilder()
    b = _Part(old,(0.,0.),0.,90.)
    z = car.h-(.002 if car.suv else .042)-.065
    for d in (-1,1):
        b.oval(fleet.SEAT,-.841-.079,.387*d,z+.318,.069,.128,.093,12)
        b.oval(TRIM,-.841-.053,.387*d,z+.319,.062,.118,.085,10)
    cuts = Counter()
    for key,fs in old._faces_by_mat.items():
        for tri in fs:
            pts = (old._verts[j-1] for j,_,_ in tri)
            cuts[(key,*(f"v {x*100:.3f} {y*100:.3f} {t*100:.3f}" for x,y,t in pts))] += 1
    return cuts


def _trim(body,car,i):
    # The two visor quads are the only R47 felt above the parcel shelf
    # and dash. R55 seat upholstery has a clear break at the metal guides.
    parts = MeshBuilder()
    b = _Part(parts,(0.,0.),0.,90.)
    for key,limit,total in ((_FELT,car.h+.3,4),
                            (f"r55_seat_{i}",car.h+_POSES[i][1]-.136,560)):
        fs = body._faces_by_mat[key]
        keep = [tri for tri in fs if any(body._verts[j-1][2]<limit for j,_,_ in tri)]
        if len(fs)-len(keep)!=total:
            raise ValueError("R57 unexpected cabin layers: "+key)
        body._faces_by_mat[key] = keep
    for d in (-1,1):
        _headrest(b,car,i,d)
        _visor(b,car,d)
        z = car.h-(.002 if car.suv else .042)-.065+.318
        b.shell(f"r55_seat_{i}",[(z+t,-.91-.18*t,d*.387,rx,ry) for t,rx,ry in (
            (-.086,.038,.078),(-.081,.052,.102),(-.067,.063,.12),
            (-.036,.067,.127),(.026,.065,.128),(.057,.06,.12),
            (.076,.051,.104),(.084,.037,.07))],20,.68)
    _liners(b,car)
    fleet._smooth(parts)
    fleet.share_smooth_vertices(parts)
    _compact(body)
    _append(body,parts)


def _camera(scene):
    car = next(a for a in scene["props"] if a["id"]=="R06_Traffic_31")
    pos = car["position_en_m"]
    a = radians(car["bearing_deg"])
    dx,dy = 1.698*sin(a)-2.476*cos(a),1.698*cos(a)+2.476*sin(a)
    view = next(c for c in scene["cameras"] if c["id"]=="DriversView")
    scene["cameras"].append(dict(view,id="CabinEdge",focus_id=car["id"],
        position_en_m=[pos[0]+dx,pos[1]+dy,0.],height_above_surface_m=1.392,
        bearing_deg=(car["bearing_deg"]+125.)%360.,pitch_deg=-5.4,hfov_deg=45.,
        description="Three-quarter taxi, roof reveal, visor clips and head restraints"))


def finish_cabtrim(scene,folder):
    if scene.get("r57_cabtrim"):
        return
    root = Path(folder)
    specs = {a["id"]:a for a in scene["custom_meshes"]}
    changes = {}
    for i,mid in enumerate(_MODELS):
        spec = specs[mid]
        body = MeshBuilder(mid)
        car = fleet._Car(MeshBuilder(),i if i<6 else 1)
        cuts = _rear_caps(car)
        _retain(body,(root/spec["obj_path"]).read_text("utf8"),cuts)
        if any(cuts.values()):
            raise ValueError("R57 mismatched rear seats: "+mid)
        pts = np.asarray(body._verts)
        bounds = np.array([pts.min(0),pts.max(0)])
        count = _join(body,car)
        _trim(body,car,i)
        pts = np.asarray(body._verts)
        if (not np.array_equal(bounds,[pts.min(0),pts.max(0)]) or
                body.materials_used!=spec["materials"]):
            raise ValueError("R57 changed bounds or slots: "+mid)
        rel = "meshes/R57_"+mid+".obj"
        body.export_obj(root/rel)
        spec["obj_path"] = rel
        for key in ("r57_meshes","r09_import_normals"):
            mids = scene.setdefault(key,[])
            if mid not in mids:
                mids.append(mid)
        changes[mid] = dict(roof_joints=count//16,headrests=4,visors=2)
    _camera(scene)
    scene["r57_cabtrim"] = changes
