"""R53. Give the western R21 crossing partners distinct winter silhouettes.

Reuse the R38 return-trip binding to keep each identity across the 48 s
handoff. All shaping is in joint-local millimetres. No walking path, speed,
timing, gaze or articulation key is changed.
"""
from collections import Counter
from math import cos, radians, sin, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp
from .a1_r29_portrait import _compact
from .a1_r43_outerwear import _cord
from .a1_r45_waiting import _rotation
from .a1_r49_commuters import _satchel, _sweep
from .a1_r50_coat import _panel, _roll

_WEST = ("R21_Walk_0_0","R21_Walk_0_1")
_BODY = "r53_ultramarine"
_ARM = "r53_overcoat"
_SKIRT = "r53_slating"
_WELT = "r53_turnback"
_SCARF = "r53_ecru"
_EARS = "r53_earwarmers"
_BAG = "r53_clay"
_HANDLE = "r53_saddle"
_EDGE = "r53_ochre"
_TRIM = "r53_snap"


def _palette(mats):
    for key,sample,tint in (
        (_BODY,"r41_wool_r33_R14_Walk_00_coat",(.072,.112,.166)),
        (_ARM,"r41_overcoat_r33_R14_Walk_00_coat",(.082,.129,.185)),
        (_SKIRT,"r33_r12_wool",(.082,.122,.177)),
        (_WELT,"r33_r12_suede",(.052,.074,.099)),
        (_SCARF,"r33_r16_plum",(.781,.682,.506)),
        (_EARS,"r33_r18_oat",(.366,.268,.203)),
        (_BAG,"r33_r12_canvas",(.439,.272,.128)),
        (_HANDLE,"r33_r12_webbing",(.18,.09,.049)),
        (_EDGE,"r33_r12_suede",(.624,.392,.149)),
    ):
        mats[key] = dict(mats[sample],texture_tint_linear=list(tint))
    mats[_SKIRT]["two_sided"] = True
    mats[_TRIM] = dict(mats["r38_clasp"],base_color=[.371,.268,.172],roughness=.37)


def _hair(m):
    """Swap the original pom-pom hat, tail and fastening for a wrapped bun."""
    del m._faces_by_mat["r18_oat"]
    root = m._faces_by_mat["r14_root_1"]
    q = np.asarray(m._verts)[np.asarray(root[4608:4902])[:,:,0]-1]
    if q[:,:,0].max()>0. or q[:,:,0].min()>-.14:
        raise ValueError("R23 tied hair changed")
    del root[4608:4902]
    a = np.arange(44)*tau/44.
    c,s = np.cos(a),np.sin(a)
    bun = []
    for z,x,rx,ry in ((118,-77,10,22),(123,-84,21,36),(135,-92,32,42),
                       (151,-99,37,49),(170,-101,39,52),(185,-96,39,49),
                       (197,-89,33,42),(207,-87,24,31),(210,-86,10,14)):
        w = 2.1*np.cos(12.*a+.096*z)+.96*np.cos(17.*a-.11*z)
        bun.append(np.column_stack((x+(rx+w)*c,-5.+(ry+w)*s,z+2.1*np.sin(3.*a))))
    uv = np.stack(np.meshgrid(np.linspace(0.,1.,45),np.linspace(0.,1.,len(bun))),axis=2)
    _panel(m,np.asarray(bun),["r14_root_1"]*(len(bun)-1),uv,True)
    for k in range(9):
        phase = k*tau/9.
        q = np.linspace(0.,1.,17)
        t = phase+q*1.8
        radius = 18.+21.*np.sin(q*np.pi)
        path = np.column_stack((-88.-12.*np.sin(q*np.pi)+radius*np.cos(t),
                                -5.+1.32*radius*np.sin(t),123.+81.*q))
        _sweep(m,"r14_lock_1",path,[1.8]*len(q),steps=6)
    # A softly padded arch and oval knitted pads break the head outline.
    t = np.linspace(-np.pi*.5,np.pi*.5,45)
    arc = np.column_stack((2.+17.*np.cos(t),94.*np.sin(t),142.+137.*np.cos(t)))
    _sweep(m,_WELT,arc,[(10.,5.2)]*len(t),steps=12)
    for d in (-1,1):
        a = np.arange(36)*tau/36.
        pad = []
        for y,rx,rz in ((61,23,32),(70,37,44),(82,43,52),
                        (96,45,53),(106,39,47),(114,29,38),(116,14,22)):
            rip = 1.6*np.sin(7.*a+.023*y)+.86*np.sin(15.*a)
            pad.append(np.column_stack((1.+(rx+rip)*np.cos(a),d*y+1.3*np.sin(a*3.),
                                        128.-d*(rz+rip)*np.sin(a))))
        uv = np.stack(np.meshgrid(np.linspace(0.,1.,37),np.linspace(0.,.49,len(pad))),axis=2)
        _panel(m,np.asarray(pad),[_EARS]*(len(pad)-1),uv,True)
        _sweep(m,_WELT,[(4.,d*100.,176.),(5.,d*109.,153.),(6.,d*116.,138.)],
               [(7.,4.),(7.,4.),(6.,3.)],steps=9)
        _sweep(m,_TRIM,[(6.,d*112.,137.),(6.,d*118.,137.),(6.,d*120.,137.)],
               [6.,6.5,5.5],steps=12)


def _tail(m,d):
    """Split front and rear vents travel on the two existing thigh joints.

    A flared hem attached rigidly to the pelvis would cut through the knees
    at the kerb. The two leaves dip under the torso's overlap up to the hip.
    """
    a = np.linspace(-np.pi,np.pi,49)[None,:-1]
    c,s = np.cos(a),np.sin(a)
    outside = _ramp(d*s,-.41,.86)
    u = np.sign(c)*abs(c)**(.32+.57*outside)
    v = np.sign(s)*abs(s)**.72
    stations = np.array([[-282,121,101],[-279,129,107],[-273,131,108],
                         [-246,132,108],[-180,136,105],[-121,141,103],
                         [-78,147,102],[-40,144,101],[-20,138,98],
                         [0,126,91],[19,103,82],[36,67,68]])
    h = np.unique(np.r_[stations[:,0],np.arange(-261.,-34.,13.)])[:,None]
    rx,ry = [np.interp(h,stations[:,0],col) for col in stations.T[1:]]
    z = h+_ramp(h,-123.,-274.)*(6.*np.cos(2.*a)+9.*c+6.*np.sin(a+.4*d))
    crease = 3.7*np.sin(6.*a+.009*h)+1.6*np.sin(11.*a+.017*h+d)
    pinch = np.exp(-((h+81.+21.*np.sin(3.*a))/17.)**2)
    x = -3.+(rx+crease-5.4*pinch)*u+26.*np.maximum(0.,-u)
    y = d*(_ramp(h,0.,-261.)*3.-3.)+(ry-8.*outside+1.42*np.cos(7.*a+.014*h))*v
    grid = np.stack((x,y,z),axis=2)
    keys = [_WELT if t< -278. else _SKIRT for t in h[:-1,0]]
    uv = np.stack(np.meshgrid(np.linspace(0.,1.63,49),h[:,0]/387.),axis=2)
    _panel(m,grid,keys,uv,True)
    _cord(m,_WELT,np.vstack((grid[2],grid[2,:1])),1.2)


def _coat(m):
    """Belted wool upper with an overlapping lower facing and scarf end."""
    suede = m._faces_by_mat["r12_suede"]
    if len(suede)!=2204:
        raise ValueError("R41 Companion coat changed")
    del suede[1276:]
    del suede[:240]
    # The cross-body bag and strap are replaced by the hand-held shopper.
    del m._faces_by_mat["r12_outsole"]
    q = np.asarray(m._verts)*1000.
    x,y,z = q.T
    # The R41 standing collar peeks through the back of a thin scarf.
    # Lower just its back edge and pad the knit around it.
    for slot,offset in (("r12_wool",7.),("r12_knit",-10.)):
        ids = np.unique(np.asarray(m._faces_by_mat[slot])[:,:,0])-1
        q[ids,0] += offset*_ramp(z[ids],439.,474.)*_ramp(x[ids],-37.,-89.)
    seam = _ramp(z,121.,-39.)
    q[:,0] += seam*(2.4*np.sin(.021*y+.042*z)-4.2*np.sign(x))
    q[:,1] *= 1.+.031*seam
    q[:,2] -= (25.+5.*np.cos(y*.031)+2.*np.sin(x*.023))*seam
    m._verts = list(map(tuple,(q*.001).tolist()))
    # Single travelling back and side skirt, with a deep opening in
    # front of the hips for the two articulated leaves. Its lower hem
    # trails the planted leg rather than wrapping each leg separately.
    a = tau*np.arange(80)/80.
    c,s = np.cos(a),np.sin(a)
    front = np.maximum(0.,c)
    u,v = np.sign(c)*abs(c)**.80,np.sign(s)*abs(s)**.83
    rim = -295.+9.*np.sin(a*3.1)+8.*np.cos(a*5.)
    rim += 121.*_ramp(front,.38,.97)+19.*front
    skirt = []
    for t in np.linspace(0.,1.,24):
        z = rim*(1.-t)+132.*t
        curl = (3.5*np.sin(a*8.-z*.009)+2.1*np.sin(a*12.+z*.017))
        fall = _ramp(z,-116.,124.)
        rx = 198.-79.*fall+17.*front*(1.-fall)
        x = (rx+curl)*u-1.8
        y = (196.-47.*_ramp(z,-71.,142.)+curl)*v
        skirt.append(np.column_stack((x,y,z)))
    skirt = np.asarray(skirt)
    _roll(m,skirt,[_SKIRT]*23,2.65)
    _cord(m,_WELT,skirt[:21,0]+[1.,0.,0.],3.7)
    for row in (3,10,17):
        x,y,z = skirt[row,2]
        _sweep(m,_TRIM,[(x-4.,y,z),(x+3.6,y,z),(x+5.,y,z)],
               [8.5,8.7,7.],basis=(0.,1.,0.),steps=12)
    # Leave the open edge unpiped, as the facing overlaps the front legs.
    # Soft cream scarf with the loose end tucked under the belt and a
    # narrower fold wound towards the shoulder.
    path = [(98.,16.,508.),(128.,18.,473.),(121.,17.,431.),(127.,17.,392.),
            (132.,16.,357.),(131.,15.,315.),(130.,14.,271.),(120.,7.,234.),
            (117.,3.,207.),(116.,0.,174.),(113.,1.,159.)]
    size = [(22.,47.),(17.,44.),(17.,41.),(15.,40.),(13.,38.),(14.,39.),
            (9.,38.),(8.,39.),(8.,37.),(6.,38.),(5.,37.)]
    _sweep(m,_SCARF,path,size,steps=24)
    trim = [(x+dx*.61,y-ry*.68,z) for (x,y,z),(dx,ry) in zip(path,size)]
    _sweep(m,_EARS,trim,[1.94]*len(trim),steps=7)


def _shopper(m):
    """Re-cut the R49 fitted hand loops into a shorter, gusseted canvas bag."""
    _satchel(m)
    groups = (("r49_satchel",_BAG),("r49_straps",_HANDLE),
              ("r49_welt",_EDGE),("metal_silver_clad",_TRIM))
    q = np.asarray(m._verts)*1000.
    pivot = np.array([4.,-21.,-350.])
    axes = _rotation(radians(-11.))
    for old,new in groups:
        faces = m._faces_by_mat.pop(old)
        ids = np.unique(np.asarray(faces)[:,:,0])-1
        x,y,z = ((q[ids]-pivot)@axes.T).T
        k = _ramp(z,-47.,-145.)
        x = x*(1.-.183*k)
        y = y-k*(13.+3.*np.cos(x*.039))
        z = z+_ramp(z,-169.,-355.)*51.
        q[ids] = np.column_stack((x,y,z))@axes+pivot
        m._faces_by_mat[new] = faces
    m._verts = list(map(tuple,(q*.001).tolist()))


def finish_crossers(scene,folder):
    """Fit the northbound partner and extend the 96 s R38 handoff set."""
    if scene.get("r53_crossers"):
        return
    root = Path(folder)
    actors = {a["id"]:a for a in scene["props"]}
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    mats = scene["materials"]
    crew = scene["r38_crossers"]
    mates = {uid:scene["r21_pairs"][uid] for uid in _WEST}
    if tuple(mates.values())!=_WEST[::-1] or crew["period_s"]!=2.*scene["r12_loop_s"]:
        raise ValueError("R53 requires the original west pair and R38 return leg")
    _palette(mats)
    uid = _WEST[1]
    changed = []
    for part in ("head","torso","thigh_l","thigh_r","upper_l","upper_r","lower_l","lower_r"):
        actor = actors[uid+"_"+part]
        old = specs[actor["mesh_id"]]
        donor = old if part=="head" else specs["R41_Companion_"+part]
        mid = "R53_Indigo_"+part
        m = MeshBuilder(mid)
        _retain(m,(root/donor["obj_path"]).read_text("utf8"),Counter())
        overrides = dict(actor.get("material_overrides",{}))
        if part=="head":
            _hair(m)
        elif part=="torso":
            _coat(m)
            overrides.update(r12_wool=_BODY,r12_suede=_WELT,r12_knit=_SCARF)
        elif part.startswith("thigh"):
            _tail(m,1 if part.endswith("_l") else -1)
            overrides["r12_twill"] = "r41_denim_r33_r16_graphite"
        else:
            overrides.update(r12_wool=_ARM)
            if part.startswith("lower"):
                if part=="lower_r":
                    _shopper(m)
                # Add a few millimetres of clearance over the flared coat.
                q = np.asarray(m._verts)
                q[:,1] += (.013 if part=="lower_l" else -.013)*_ramp(q[:,2],-.083,-.277)
                m._verts = list(map(tuple,q.tolist()))
                overrides.update(r12_suede=_WELT,r14_skin_1="r49_palm",r14_nail_1="r49_nails")
        _compact(m)
        if not (set(m.materials_used)<=mats.keys() and set(overrides)<=set(m.materials_used)
                and set(overrides.values())<=mats.keys()):
            raise ValueError("Unbound R53 material on "+mid)
        path = "meshes/"+mid+".obj"
        m.export_obj(root/path)
        actor.update(mesh_id=mid,material_overrides=overrides)
        scene["custom_meshes"].append(dict(old,id=mid,obj_path=path,materials=m.materials_used))
        for group in ("r53_meshes","r09_import_normals"):
            scene.setdefault(group,[]).append(mid)
        changed.append(mid)
    base = next(c for c in scene["cameras"] if c["id"]=="HeadStudy")
    if any(c["id"]=="Crossers" for c in scene["cameras"]):
        raise ValueError("Crossers already exists")
    torso = actors[uid+"_torso"]
    x,y,h = torso["position_en_m"]
    view = torso["bearing_deg"]+58.
    a = radians(view)
    scene["cameras"].append(dict(base,id="Crossers",focus_id=torso["id"],
        position_en_m=[x+4.13*sin(a),y+4.13*cos(a),0.],height_above_surface_m=h+.46,
        bearing_deg=(view+180.)%360.,pitch_deg=-6.65,hfov_deg=51.,
        description="West zebra, navy overcoat at the forecourt kerb"))
    crew["pairs"].update(mates)
    scene["r53_crossers"] = dict(pairs=mates,meshes=changed,period_s=crew["period_s"])
