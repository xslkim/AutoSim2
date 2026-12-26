"""R50. Tailor the orange-hat walker's existing five coat actors.

Pattern dimensions below are local millimetres, before actor scale. Both
elbow halves move about the original R08 pivot with an overlapping return.
The inner knit turns under the neck, below the animated jaw. Neither the
head nor any animation channel is retargeted.
"""
from collections import Counter
from math import cos, radians, sin, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp, _unit
from .a1_r27_costume import CAST
from .a1_r29_portrait import _compact
from .a1_r35_hands import _Hand, _fit
from .a1_r43_outerwear import _cord
from .a1_r45_waiting import _normals

_YOKE = "r18_night"
_MAIN = "r12_parka"
_WEB = "r12_webbing"
_RIB = "r50_rib"
_EDGE = "r50_binding"
_FLAP = "r50_flap"
_INNER = "r50_lining"


def _materials(mats):
    # The base charts are the R41 woven nylon, brushed tape and knit.
    # Use a darker reverse for the turnback and a closer knit at the neck.
    for key,source,tone,specular in (
        ("r50_chest","r41_jacket_r33_r12_parka_chest",(.102,.174,.295),.259),
        ("r50_yoke","r41_jacket_r33_r18_night",(.078,.120,.182),.265),
        ("r50_arm","r41_sleeve_r33_r12_parka",(.105,.18,.304),.254),
        ("r50_shoulder","r41_sleeve_r33_r18_night",(.079,.122,.185),.269),
        (_RIB,"r33_r16_plum",(.125,.162,.188),.222),
        (_EDGE,"r33_r12_webbing",(.048,.069,.092),.217),
        (_FLAP,"r33_r18_night",(.089,.136,.203),.267),
        (_INNER,"r33_r12_webbing",(.059,.084,.112),.226),
    ):
        mats[key] = dict(mats[source],texture_tint_linear=list(tone),specular=specular)


def _panel(m,grid,groups,uv,caps=False,elbow=None):
    """Shared tangent shading for all courses, even across colour breaks."""
    rows,n,_ = grid.shape
    around = np.roll(grid,-1,axis=1)-np.roll(grid,1,axis=1)
    normal = _unit(np.cross(around,np.gradient(grid,axis=0)).reshape(-1,3))
    if elbow is not None:
        # Blend the outward field across the overlapping pieces at the
        # crook, avoiding a bright sphere at the end of each mesh.
        h = grid[:,:,2]-elbow
        x,y = grid[:,:,0],grid[:,:,1]
        wall = _unit(np.stack((x,y-y.mean(1)[:,None],h*.12),axis=2).reshape(-1,3))
        fade = (_ramp(abs(h),60.,13.)*_ramp(abs(h),45.,27.)).reshape(-1,1)
        normal = _unit(normal+.73*fade*(wall-normal))
    v,t,k = len(m._verts)+1,len(m._uvs)+1,len(m._normals)+1
    m._verts.extend(map(tuple,(grid.reshape(-1,3)*.001).tolist()))
    m._normals.extend(map(tuple,normal.tolist()))
    m._uvs.extend(map(tuple,uv.reshape(-1,2).tolist()))
    def ref(i,j):
        a = i*n+j%n
        return v+a,t+i*(n+1)+j,k+a
    for i in range(rows-1):
        faces = m._faces_by_mat.setdefault(groups[i],[])
        for j in range(n):
            a,b,c,d = ref(i,j),ref(i,j+1),ref(i+1,j+1),ref(i+1,j)
            faces.extend(((a,b,c),(a,c,d)))
    if caps:
        for i,key in ((0,groups[0]),(-1,groups[-1])):
            centre = tuple(grid[i].mean(0)*.001)
            for j in range(n):
                m.add_triangle(centre,tuple(grid[i,j-1]*.001),tuple(grid[i,j]*.001),
                               key,flip=i==0,uv_scale_m=.27)


def _roll(m,grid,groups,period):
    height = np.r_[0.,np.linalg.norm(np.diff(grid,axis=0),axis=2).mean(1).cumsum()]
    u,v = np.meshgrid(np.linspace(0.,period,grid.shape[1]+1),height/242.)
    _panel(m,grid,groups,np.stack((u,v),axis=2))


def _collar(m):
    """Cut out both the original capped neck and its separate R29 welt."""
    yoke = m._faces_by_mat[_YOKE]
    tape = m._faces_by_mat[_WEB]
    if len(yoke)!=2168 or len(tape)!=5176:
        raise ValueError("Expected North's R43 shoulder and pack")
    p = np.asarray(m._verts)
    ids = np.unique(np.asarray(tape[2064:3124])[:,:,0])-1
    if p[ids,2].min()<.46 or p[ids,2].max()>.58:
        raise ValueError("R29 collar trim moved")
    del yoke[1400:]
    del tape[2064:3124]
    # Narrow the shoulder return where the old neck used to start. Bring
    # the intact tape, teeth and slider out together onto the new overlap.
    ids = np.unique(np.asarray(yoke)[:,:,0])-1
    take = _ramp(p[ids,2],.450,.495)
    p[ids,:2] *= 1.-.18*take[:,None]
    p[ids,2] -= .006*take
    _normals(m,p,_YOKE)
    front = (abs(p[:,1])<.024)&(p[:,2]>.431)&(p[:,0]>.078)
    front[ids] = False
    p[front,0] += np.interp(p[front,2],[.431,.442,.451,.462,.471,.479],
                           [0.,.004,.014,.0193,.0215,.020])
    m._verts = list(map(tuple,p.tolist()))

    # Keep the zipper base in contact with the jacket. Fold one side out
    # around the slider, rolling the other slightly higher around the neck.
    a = np.arange(88)*tau/88.
    x,y = np.cos(a),np.sin(a)
    f = np.maximum(0.,x)
    rim = 529.-13.*x-38.*f**5+5.7*np.sin(3.*a+.51)+3.1*np.cos(5.*a-.47)
    rim += 8.5*y+9.*np.sin(2.*a)*f**2
    rows = []
    for rx,ry,q,dx in (
        (115.,113.,0.,-5.),(118.,112.,.14,-6.),(119.,112.,.29,-6.),
        (115.,111.,.44,-5.),(116.,111.,.53,-5.),(118.,110.,.65,-5.),
        (113.,107.,.79,-6.),(108.,103.,.92,-7.),(101.,99.,.99,-7.),
        (94.,94.,1.,-7.),(88.,89.,.958,-6.),(83.,84.,.841,-5.),
        (81.,78.,.61,-5.),(78.,74.,.28,-4.),(77.,72.,.09,-3.),
    ):
        phase = 6.4*q+3.*a
        r = 3.5*np.sin(phase)+1.2*np.sin(a*9.-4.3*q)+1.4*np.cos(13.*a+2.*q)
        r += (9.*f**5+3.*y)*q
        h = (441.+7.*y)*(1.-q)+rim*q+1.7*np.sin(phase+.3)
        rows.append(np.column_stack((dx+(rx+r)*x,(ry+r)*y,h)))
    edge = np.array(rows)
    _roll(m,edge,[_FLAP]*8+[_EDGE]+[_INNER]*5,2.)
    _cord(m,_EDGE,np.vstack((edge[8],edge[8,:1])),1.43)

    # The mock neck fills the old broad cavity. Its inner return dives
    # below z=510 before narrowing to the moving neck. Front rim lowered
    # for the maximum downward nod and the leftward glance on the route.
    rows = []
    for rx,ry,z in ((98.,89.,460.),(96.,89.,479.),(94.,85.,491.),
                    (91.,83.,496.),(87.,78.,502.),(89.,81.,507.),
                    (88.,79.,512.),(82.,74.,517.),(83.,73.,521.),
                    (80.,71.,526.),(74.,68.,529.),(69.,64.,529.),
                    (66.,62.,525.),(63.,59.,517.),(57.,55.,507.),
                    (46.,44.,492.),(37.,37.,480.)):
        k = _ramp(z,485.,530.)
        fold = np.cos(5.*a-.04*z)+.72*np.sin(8.*a+.03*z)
        slope = -5.*f**3+4.*y-2.4*x+1.12*np.sin(3.*a+1.5)
        rows.append(np.column_stack(((rx+fold)*x,(ry+fold)*y,
                                     z+k*slope+1.7*np.sin(2.*a-.075*z))))
    _roll(m,np.array(rows),[_RIB]*16,2.)


def _sleeve(m,upper,sign):
    """Reshape the entire sleeve with the original cuff and watch sockets."""
    m._faces_by_mat[_MAIN].clear()
    if upper:
        m._faces_by_mat[_YOKE].clear()
        # Height, forward and side offsets, depth and width radii.
        profile = [(-350,0,38,8,7),(-342,0,38,39,30),(-330,-1,38,53,39),
            (-313,-2,38,60,46),(-299,-3,38,62,47),(-276,-6,38,63,46),
            (-244,-3,37,62,46),(-206,0,32,62,49),(-168,1,24,63,51),
            (-118,0,9,66,53),(-91,-2,-3,65,55),(-61,-2,-21,65,57),
            (-34,-3,-39,65,60),(-13,-4,-52,63,60),(8,-7,-67,57,53),
            (23,-8,-80,48,44),(35,-9,-93,35,30),(43,-9,-100,16,16),
            (46,-10,-101,6,6)]
        offset = 0.
    else:
        profile = [(-255,1,31,38,34),(-247,2,31,43,39),(-238,2,34,47,41),
            (-221,1,35,47,42),(-202,2,37,50,43),(-178,3,39,51,44),
            (-146,4,41,51,44),(-113,4,43,53,45),(-81,2,43,56,46),
            (-49,0,41,57,45),(-18,0,39,59,45),(0,0,38,57,44),
            (18,-1,38,54,42),(32,-1,38,47,37),(44,-1,38,30,24),
            (48,-1,38,6,6)]
        offset = 305.
    p = np.asarray(profile)
    levels = np.unique(np.r_[np.arange(p[0,0]+5.,p[-1,0]-4.,7.),p[:,0]])
    a = np.linspace(-np.pi,np.pi,41)[:-1][None,:]
    c,s = np.cos(a),np.sin(a)
    z = levels[:,None]
    h = z-offset
    cx,cy,rx,ry = [np.interp(z,p[:,0],col) for col in p.T[1:]]
    free = _ramp(h,-556.,-520.)*_ramp(h,18.,-37.)
    joint = _ramp(abs(h+305.),18.,56.)
    shape = 1.85*np.cos(3.*a+.033*h+.4*sign)+1.18*np.sin(6.*a-.016*h)
    baffle = (h+19.+10.*s+3.*np.cos(3.*a)+34.5)%69.-34.5
    shape += (1.8-6.3*np.exp(-(baffle/7.3)**2))*joint
    for i,level in enumerate((-36.,-84.,-171.,-233.,-263.,-294.,-332.,-362.,-445.,-493.)):
        t = h-level+23.*np.sin(a+1.63*i)+5.6*np.cos(2.*a-.33*i)
        crease = np.exp(-(t/8.1)**2)-.85*np.exp(-((t-8.5)/6.)**2)
        shape += (3.1+1.6*np.cos(a+i*2.48))*crease
    r = shape*free*(.25+.75*joint)
    z = z+free*(1.7*np.sin(3.*a+h*.035+sign)+.92*np.cos(5.*a-.017*h))
    grid = np.stack((cx+(rx+r)*c,sign*cy+(ry+r)*s,z),axis=2)
    groups = [_YOKE if upper and lev>=-118. else _MAIN for lev in levels[:-1]]
    u = np.broadcast_to(np.linspace(0.,1.,41),(len(z),41))
    v = (np.column_stack((z,z[:,0]))-offset+620.)/702.
    _panel(m,grid,groups,np.stack((u,v),axis=2),True,-305. if upper else 0.)


def _hand(m,sign):
    """Relax the finger fan and wrap a fitted knitted cuff under the watch."""
    skin,nail = "r14_skin_0","r14_nail_0"
    hand = _Hand("North",sign)
    hand.roll = .17 if sign>0 else .123
    hand.turn = .148 if sign>0 else .216
    hand.w = .96

    def refit(first,rows,finger=False):
        end = _fit(m,skin,first,rows)
        n = rows.shape[1]
        # The R48 palm chart is parameterised wrist-to-knuckle, and
        # base-to-tip on each digit. The R35 loft starts at the distal end.
        f = np.array(m._faces_by_mat[skin][first:end])
        tube = f[:-2*n]
        i,j = np.divmod(np.arange(len(tube)//2),n)
        u = (j[:,None]+np.array([0.,1.,1.,0.,1.,0.]))/n+.23
        v = 1.-(i[:,None]+np.array([0.,0.,1.,0.,1.,1.]))/(len(rows)-1)
        v = .41+.348*v if finger else .046+.306*v
        uv = np.stack((u,v),axis=2).reshape(-1,3,2)
        tex = np.full((len(f),3,2),[.31,.843])
        tex[:len(tube)] = uv
        tex[len(tube):] += np.asarray(m._verts)[f[len(tube):,:,0]-1,:2]*.7
        chart,index = np.unique(tex.reshape(-1,2).round(6),axis=0,return_inverse=True)
        f[:,:,1] = len(m._uvs)+1+index.reshape(-1,3)
        m._uvs.extend(map(tuple,chart.tolist()))
        m._faces_by_mat[skin][first:end] = [tuple(map(tuple,face)) for face in f.tolist()]
        return end

    first = refit(0,hand.palm())
    for k in range(4):
        hand.curl = (1.19,1.11,.94,.76)[k]+.072*sign
        finger,bed = hand.finger(k)
        for patch in (finger,bed):
            t = _ramp(patch[:,:,2],-347.,-402.)
            patch[:,:,0] += (k-1.56)*2.6*t
            patch[:,:,2] -= (1.7,-1.6,1.7,-1.8)[k]*t
        first = refit(first,finger,True)
        _fit(m,nail,k*80,bed)
    hand.curl = .73
    thumb = hand.thumb()
    thumb[:,:,0] -= 4.8*_ramp(thumb[:,:,2],-313.,-356.)
    refit(first,thumb,True)

    # The elastic lives inside the parka mouth and underneath the watch;
    # never shift the watch, buckle or strap relative to its wrist.
    a = np.arange(36)*tau/36.
    rows = []
    for z,rx,ry,centre in ((-298.,28.,21.,26.),(-296.,31.,24.,26.),
                           (-291.,33.,26.,25.),(-278.,35.,27.,24.),
                           (-265.,37.,31.,25.),(-246.,39.,32.,27.)):
        rows.append(np.stack((2.+rx*np.cos(a),centre*sign+ry*np.sin(a),
                              z+1.3*np.sin(a*3.+sign)),axis=1))
    _roll(m,np.array(rows),[_INNER]*5,1.)


def finish_coat(scene,folder):
    """Rebind five R43/R41 pieces of North's existing R39 skeleton."""
    if scene.get("r50_coat"):
        return
    root = Path(folder)
    specs = {x["id"]:x for x in scene["custom_meshes"]}
    props = {a["id"]:a for a in scene["props"]}
    uid = next(k for k,v in CAST.items() if v=="North")
    changed = []
    mats = scene["materials"]
    _materials(mats)
    mats["r50_palm"] = dict(mats["r48_Bench_hand"],texture_tint_linear=[1.08,1.17,1.18])
    mats["r50_nail"] = dict(mats["r14_nail_0"],base_color=[.741,.506,.413],roughness=.427)
    for part in ("torso","upper_l","upper_r","lower_l","lower_r"):
        actor = props[uid+"_"+part]
        old = specs[actor["mesh_id"]]
        prefix = "R43_" if part=="torso" else "R41_"
        if old["id"]!=prefix+"North_"+part:
            raise ValueError("Expected "+prefix+"North_"+part)
        m = MeshBuilder("R50_North_"+part)
        _retain(m,(root/old["obj_path"]).read_text("utf8"),Counter())
        slots = actor["material_overrides"]
        if part=="torso":
            _collar(m)
            slots.update(r12_parka="r50_chest",r18_night="r50_yoke")
        else:
            upper = part.startswith("upper")
            side = 1 if part.endswith("_l") else -1
            _sleeve(m,upper,side)
            slots[_MAIN] = "r50_arm"
            if upper:
                slots[_YOKE] = "r50_shoulder"
            else:
                _hand(m,side)
                slots.update(r14_skin_0="r50_palm",r14_nail_0="r50_nail")
        _compact(m)
        if not (set(m.materials_used)<=mats.keys() and set(slots)<=set(m.materials_used)
                and set(slots.values())<=mats.keys()):
            raise ValueError("R50 material mismatch on "+m.name)
        path = f"meshes/{m.name}.obj"
        m.export_obj(root/path)
        scene["custom_meshes"].append(dict(old,id=m.name,obj_path=path,materials=m.materials_used))
        actor["mesh_id"] = m.name
        changed.append(m.name)
        for group in ("r50_meshes","r09_import_normals"):
            scene.setdefault(group,[]).append(m.name)
    cam = next(c for c in scene["cameras"] if c["id"]=="HeadStudy")
    if any(c["id"]=="WinterCoat" for c in scene["cameras"]):
        raise ValueError("WinterCoat already exists")
    torso = props[uid+"_torso"]
    e,n,h = torso["position_en_m"]
    view = torso["bearing_deg"]-24.
    az = radians(view)
    e += 2.38*sin(az)
    n += 2.38*cos(az)
    scene["cameras"].append(dict(cam,id="WinterCoat",focus_id=torso["id"],
        position_en_m=[e,n,0.],height_above_surface_m=h+.575,
        bearing_deg=(view+180.)%360.,pitch_deg=-7.9,hfov_deg=53.5,
        description="Parka collar, knitted neck, sleeve bends and watch at rest"))
    scene["r50_coat"] = changed
