"""Articulated upper lids and padded collars for the near A1 winter cast."""
from math import cos, sin, pi, tau, sqrt, radians
from pathlib import Path
from collections import Counter
from .a1_r27_costume import _pipe, CAST, base, tailor
from .a1_r13_mall import _retain
from ...ue_scripts import a1_motion

# First closing frame. The brief pairs are specific to one actor each.
STARTS = {
    "North":(46,121,253,341,349,458,562,646,763,878,1037,1110),
    "Companion":(84,194,292,411,500,604,681,696,778,903,998,1092),
    "Commuter":(53,151,253,380,468,512,643,750,828,958,1022,1108),
    "Steps":(38,129,196,264,361,459,561,702,804,817,930,1013,1129),
}
SEPARATION={"North":.028788,"Commuter":.028788,"Companion":.028624,"Steps":.029343}


def eyelids(name,style):
    # Rotation axis lies along local Y through both eyes. A continuously
    # curved surface stays a fraction of a millimetre above each eyeball.
    m=base.MeshBuilder("R29_"+name+"_Lids")
    for side in (-1,1):
        axis=side*SEPARATION[name]
        def point(i,j):
            lateral=.01238*(i/12.-1.)
            radius=.01555-.00019*(lateral/.01238)**4
            xz=sqrt(radius**2-lateral**2)
            lower=radians(22.-1.95*(lateral/.01238)**2+1.3*side*lateral/.01238)
            angle=lower+(1.492-lower)*j/10.
            xyz=(xz*cos(angle),axis+lateral,xz*sin(angle))
            uv=(.5+(axis+lateral)/.192,(.675+.0048*j/10.-.518)/.272)
            return xyz,uv
        for i in range(24):
            for j in range(10):
                ps,uv=zip(point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1))
                m.add_quad(*ps,"r14_face_"+str(style),uvs=uv)
    base.rig._smooth(m)
    base.share_smooth_vertices(m)
    tailor._compact(m)
    return m


def _welt(p,look):
    # Knit storm flap behind the existing front zip. Low at the chin so
    # the respirator, the lower jaw and the scarf can still turn freely.
    main="r18_slate" if look=="Steps" else "r18_night"
    trim="r12_webbing"
    def point(t,j):
        f=cos(t)
        m=(1.-f)*.5
        depth,width,height=(
            (.109,.102,.484),(.116,.104,.501),(.110,.099,.516),
            (.102,.094,.531),(.096,.089,.537),(.089,.084,.539),
            (.081,.075,.534),(.077,.071,.517),(.076,.071,.492)
        )[j]
        soft=sin(t*3.+.65)*.002 + .001*sin(t*6.-.2)
        offset=min(j/4.,1.)
        return ((depth+soft)*f-.009+.010*f,
                (width+.003*cos(4.*t))*sin(t),
                height+offset*(m*.028-.022*max(0.,f)**4+.0036*sin(3.*t+.8)+.002*cos(6.*t)))
    for i in range(48):
        a,b=tau*i/48.,tau*(i+1)/48.
        for j in range(8):
            p.mb.add_quad(point(a,j),point(b,j),point(b,j+1),point(a,j+1),
                          main if j<6 else trim,uvs=((i*.04,j*.021),((i+1)*.04,j*.021),
                                                   ((i+1)*.04,(j+1)*.021),(i*.04,(j+1)*.021)))
    _pipe(p,trim,[point(tau*i/48.,4) for i in range(49)],.00137)
    for side in (-1,1):
        _pipe(p,trim,[point(.141*side,j) for j in range(5)],.0021)
    if look=="North":
        _pipe(p,"r12_webbing",[(.102,-.014,.501),(.115,-.017,.488),(.118,-.016,.477)],.00218)


def finish_blink(scene,folder):
    props={p["id"]:p for p in scene["props"]}
    specs={m["id"]:m for m in scene["custom_meshes"]}
    folder=Path(folder)
    def register(m,source):
        if not set(m.materials_used)<=scene["materials"].keys():
            raise ValueError(m.name+" material")
        rel="meshes/"+m.name+".obj"
        m.export_obj(folder/rel)
        scene["custom_meshes"].append(dict(source,id=m.name,obj_path=rel,materials=m.materials_used))
        for group in ("r29_meshes","r09_import_normals"):
            scene.setdefault(group,[]).append(m.name)
    for w in scene["r08_walkers"]:
        uid=w["id"]
        if uid not in CAST or w.get("r29_lids"):
            continue
        look=CAST[uid]
        head=props[uid+"_head"]
        lids=eyelids(look,w["style"])
        register(lids,specs[head["mesh_id"]])
        w["r29_lids"]=[x/24. for x in STARTS[look]]
        e,n,z,tilt,yaw=a1_motion.sample(w,0.)["lids"]
        scene["props"].append(dict(head,id=uid+"_lids",mesh_id=lids.name,material_overrides={},
                              material=lids.materials_used[0],cast_shadow=False,
                              position_en_m=[e,n,z],pitch_deg=tilt,bearing_deg=yaw))
        if look=="Companion":  # her existing folded wool scarf already reaches the chin
            continue
        prop=props[uid+"_torso"]
        source=specs[prop["mesh_id"]]
        coat=base.MeshBuilder("R29_"+look+"_torso")
        _retain(coat,(folder/source["obj_path"]).read_text("utf8"),Counter())
        extra=base.MeshBuilder("welt")
        _welt(base.life._Part(extra,(0.,0.),0.,90.),look)
        base.rig._smooth(extra)
        base._append(coat,extra,(0.,0.,0.))
        base.share_smooth_vertices(coat)
        tailor._compact(coat)
        register(coat,source)
        prop["mesh_id"]=coat.name
