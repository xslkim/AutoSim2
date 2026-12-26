"""R41 close winter clothing. Keep the R39 rig, actors and joint-local axes.

Use a common cut in physical millimetres on both sides of the colour split.
Only the four foreground walkers get the replacement meshes and materials.
"""
from collections import Counter
from math import tau
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_surfaces import _normal
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp, _unit
from .a1_r27_costume import CAST
from .a1_r29_portrait import _compact

# Perimeter, lower and upper elevations, map resolution. Offset the two
# halves of each limb relative to their common shoulder / hip reference.
_CHART = {
    "jacket": (1060,-72,596,1536,1024),
    "wool": (1060,-72,596,1536,1024),
    "sleeve": (410,-620,82,768,1024),
    "overcoat": (410,-620,82,768,1024),
    "denim": (510,-890,112,768,1536),
    "shoe": (630,-95,108,1024,384),
    "tape": (390,-70,610,512,1024),
}


def _noise(rng,w,h,n,m):
    f = rng.standard_normal((m,n),dtype="f")
    a = Image.fromarray(np.pad(f,2,mode="wrap"))
    return np.asarray(a.resize((w,h),Image.Resampling.BICUBIC,box=(2,2,n+2,m+2)))


def _fabric(kind):
    """Coarse drape below the stitch scale, per-panel seams and fine yarn."""
    span,lo,hi,w,h = _CHART[kind]
    rng = np.random.default_rng(41020+list(_CHART).index(kind))
    u = (np.arange(w,dtype="f")[None,:]+.5)/w-.5
    x = span*u
    z = hi-(np.arange(h,dtype="f")[:,None]+.5)*((hi-lo)/h)
    a = u*tau
    d = abs(x)
    grain = rng.standard_normal((h,w),dtype="f")
    slub = _noise(rng,w,h,span//3,16)
    fern = _noise(rng,w,h,span//12,max(6,h//28))
    cloud = _noise(rng,w,h,span//69,max(4,h//125))
    warm = kind in ("wool","overcoat")
    # Mid-scale roughness should vary across a fold even when the fibres
    # themselves are already smaller than a pixel in the walking shot.
    tone = 177.+grain*3.9+slub*1.9+fern*2.45+cloud*3.25
    rough = 172.+slub*3.6+grain*6.+cloud*8.+fern*7.
    bump = grain*.056+slub*.037+fern*.112
    def stitched(gap, along, gain=1., width=1.22):
        line = np.exp(-(gap/width)**2)*gain
        raised = np.exp(-((abs(gap)-2.4)/1.63)**2)*gain
        stitch = np.exp(-((gap-2.34)/.61)**2)*gain*(.55+.45*np.sin(along*1.68+.19*slub))
        bump[:] += .30*raised-.84*line+.42*stitch
        rough[:] += 13.*line+6.*stitch-12.*raised
        tone[:] += 5.*raised-43.*line+38.*stitch
    def wrinkle(gap, width, weight):
        crest = np.exp(-(gap/width)**2)
        dip = np.exp(-((gap-width*1.14)/(.69*width))**2)
        roll = (crest-.8*dip)*weight
        tone[:] += 10.5*roll
        rough[:] -= 11.5*roll
        bump[:] += 1.38*roll
    if kind in ("jacket","wool"):
        # Compress the body below the straps, with a curved raglan seam
        # running from the underarm up towards the base of the collar.
        placket = _ramp(z,496.,460.)
        stitched(d-15.6,z,placket*.92)
        stitched(d-124.-.61*(458.-z)-6.*np.sin(z*.037),z,
                 _ramp(z,294.,368.)*_ramp(z,499.,467.)*.92)
        stitched(d-259.-4.*np.sin(.033*z),z,.74)
        stitched(z-462.+5.*np.cos(a*4),x,_ramp(d,140.,103.)*.57)
        stitched(d-14.,z,_ramp(z,462.,488.)*.66)
        stitched(z-509.-12.*(1.-np.cos(a))+15.*np.maximum(0.,np.cos(a))**4,
                 x,_ramp(z,456.,491.)*.79)
        # Limit the interrupted channel quilting to the parka panels.
        if not warm:
            baffle = z-16.+15.*np.sin(a)**2+3.*np.sin(3.*a+.029*z)
            seams = (baffle+38.)%76.-38.
            band = _ramp(z,2.,32.)*_ramp(z,383.,323.)*_ramp(d,14.,44.)
            stitched(seams+.31*fern,x,.93*band)
            bump += .51*band*np.cos(tau*(seams-38.)/76.)
            rough += 6.*band*np.cos(tau*seams/76.)
            tone -= 14.*band*np.exp(-(seams/5.)**2)
        else:
            stitched(d-54.-.32*(z-145.),z,_ramp(z,95.,173.)*_ramp(z,471.,403.))
        # Folds pull away from the underarm, pack and pocket corners.
        for i,(level,angle,length) in enumerate(((84.,.46,121.),(165.,-.35,86.),
                      (236.,.19,121.),(348.,.61,102.),(390.,.34,71.),(442.,-.49,78.))):
            center = 160.+26.*np.cos(i*4.+np.sign(x))
            weight = np.exp(-((d-center)/length)**2)*_ramp(d,15.,63.)
            gap = z-level+angle*(d-center)+6.*np.sin(a*11.+.18*i)+1.52*fern
            wrinkle(gap,5.6+i%3,weight)
            wrinkle(gap+11.+3.*np.sin(a*9.),3.,.63*weight)
        for k in range(9):
            gather = np.sin(13.*a+.029*z+1.7*k)*1.4
            path = (a*tau*26.-k*113.+.37*(z-221.)+gather+530.)%1060.-530.
            wrinkle(path+1.9*fern,2.6,np.exp(-((z-75.-42.*k)/55.)**2)*.67)
    elif kind in ("sleeve","overcoat"):
        stitched(d-102.+.018*z+6.*np.sin(z*.013),z,.85)
        stitched(z+118.-5.7*np.cos(a),x,.85)
        stitched(z+526.+2.9*np.sin(a),x,.86)
        if not warm:
            channel = (z+19.+10.*np.sin(a)+3.*np.cos(a*3.)+34.5)%69.-34.5
            band = _ramp(z,-550.,-504.)*_ramp(z,-33.,-111.)*_ramp(abs(z+305.),9.,52.)
            stitched(channel+.45*fern,x,band*.86)
            tone -= 9.*band*np.exp(-(channel/4.8)**2)
        for i,level in enumerate((-36.,-84.,-171.,-233.,-263.,-294.,-332.,-362.,-445.,-493.)):
            tilt = 23.*np.sin(a+1.63*i)+5.6*np.cos(2*a-.33*i)
            t = z-level+tilt+1.37*fern
            weight = .5+.49*np.cos(a+2.48*i)
            wrinkle(t,5.4,weight)
            wrinkle(t+10.+4.*np.sin(3.*a-i),2.45,weight*.68)
    elif kind=="denim":
        # Two rows of lockstitch down the outseam, the back of the knee
        # in compression and softer worn colour over the kneecap.
        seam = d-126.+8.*np.cos(.009*z)+.7*fern
        stitched(seam,z,1.)
        stitched(seam+5.6,z,.67)
        stitched(z+836.,x,.86)
        worn = np.exp(-((z+427.)/97.)**2-(d/85.)**2)
        tone += 18.*worn+8.*np.exp(-((z+166.)/117.)**2-(d/71.)**2)
        rough += 18.-10.*worn
        twill = np.sin(tau*(x*.34-z*.48)+.34*slub)
        bump += .126*twill
        tone += 5.*twill
        for i,level in enumerate((-58.,-97.,-171.,-264.,-342.,-386.,-417.,-456.,
                                  -498.,-538.,-689.,-743.,-792.,-811.)):
            angle = 1.91*i+.28
            tilt = (31.-7.*(i%3))*np.sin(a*2.+angle)+7.*np.sin(a*3.+.072*level)
            t = z-level+tilt+.9*fern
            weight = (.56+.44*np.cos(a-angle))*(1.-.8*worn)
            wrinkle(t,4.9+i%4,weight)
            wrinkle(t+13.+6.*np.cos(a*2.+1.4),3.55,.66*weight)
        wrinkle(d-28.+11.*np.cos(.024*z)+fern,6.,.5*np.exp(-((z+248.)/183.)**2))
    elif kind=="tape":
        # Tight warp-faced webbing. The two long stitch rows remain visible
        # between the backpack buckle and the shoulder.
        rib = np.cos(3.19*z+slub*.16)
        tone += 7.*rib+3.*np.sin(x*1.41)
        bump += .19*rib
        path = d-96.-18.*_ramp(z,350.,446.)
        for edge in (-14.,14.):
            stitched(path-edge,z,.85*_ramp(z,235.,275.)*_ramp(z,476.,437.),.98)
        stitched(z-331.,x,.42*_ramp(abs(path),22.,13.))
    else:
        # Ground-contact rubber, scuffed welt, suede and inset eyelet seam.
        stitched(z+49.,x,.86)
        stitched(z+64.,x,.54)
        stitched(z+31.-7.*np.cos(2.*a)+.63*fern,x,.84)
        stitched(d-222.-.75*z,z,_ramp(z,-54.,-26.)*.9)
        vamp = _ramp(z,-41.,-19.)*_ramp(d,130.,71.)
        pores = np.exp(-((x+2.5)%5.-2.5)**2-((z+3.)%6.-3.)**2)*vamp
        bump -= .59*pores
        dust = _ramp(z,-41.,-72.)
        tone -= 45.*pores+dust*(18.+13.*fern-2.*grain)
        rough += 19.*dust-16.*_ramp(z,-44.,-20.)
        bump += .19*dust*np.cos(1.41*x)
    if warm:
        rough += 35.
        bump += .057*grain
        tone += grain*4.5
    def image(a):
        return Image.fromarray(np.clip(a+.5,0.,255.).astype("uint8")).convert("RGB")
    return image(tone),image(_normal(bump,.52)),image(rough)


def _cut(mb,part,look,main,yoke):
    """Reshape the padded shell and its carried fittings together.

    This is a displacement of the old garment, not an extra garment over
    the old surface. Do not move the gloves, neck, shoes or joint sockets.
    """
    p = np.asarray(mb._verts)*1000.
    x,y,z = p.T.copy()
    sign = 1 if part.endswith("_l") else -1
    d = abs(y)
    seed = list(CAST.values()).index(look)*1.16+.52*sign
    wool = look=="Companion"
    if part=="torso":
        front = _ramp(x,31.,99.)
        band = _ramp(z,117.,194.)*_ramp(z,492.,400.)
        # Let the long vertical straps lie over the fill, instead of
        # corrugating them in sympathy with every padded panel.
        strap = np.exp(-((d-98.-17.*_ramp(z,343.,448.))/32.)**2)*band*front
        pack = look in ("North","Commuter")
        track = (z-16.+15.*(d/172.)**2+3.*np.sin(y*.022+z*.029)+38.)%76.-38.
        if pack:
            p[:,0] += strap*(4.2*np.exp(-(track/9.4)**2)-4.8)
            # Slope the yoke under the weight of a rucksack.
            p[:,2] -= 4.2*np.exp(-((d-127.)/43.)**2-((z-495.)/45.)**2)
            # Take up excess webbing where the return runs behind the
            # elbow. Only compress the outer edge, retaining the anchors
            # and the sleeve's complete swing on both sides of the body.
            web = np.unique(np.asarray(mb._faces_by_mat["r12_webbing"])[:,:,0])-1
            take = 7.3*np.exp(-((x+33.)/85.)**2-((z-131.)/43.)**2)
            p[web,1] -= np.sign(y[web])*take[web]*_ramp(d[web],170.,210.)
        # Diagonal tension from the pocket and the underside of the arm.
        over = np.clip(d/167.,0.,1.)
        t = (z-369.+.41*(d-99.)+7.*np.sin(.039*y+seed))/12.5
        dart = (np.exp(-t*t)-.55*np.exp(-((t-1.43)/.87)**2))*over
        t = (z-136.+.52*(d-110.)+6.*np.cos(.051*y))/13.5
        dart += (np.exp(-t*t)-.57*np.exp(-((t-1.28)/.96)**2))*over
        p[:,0] -= 3.9*dart*front*_ramp(d,12.,58.)
        if not wool:
            # R12's old closed 24-column neck ring pokes up through the
            # R29 open collar. Tuck the support down inside the new welt.
            faces = np.asarray(mb._faces_by_mat[yoke])-1
            start = len(faces)-576-192-(128 if look=="Steps" else 0)
            ring = np.unique(faces[start:start+192,:,0])
            if z[ring].min()<430. or z[ring].max()>553.:
                raise ValueError("R12 collar layout changed on "+look)
            fold = _ramp(z[ring],466.,530.)
            p[ring,0] *= 1.-.265*fold
            p[ring,1] *= 1.-.205*fold
            p[ring,2] -= 30.*fold
            # Pucker all local collar trim together. Do not shift the
            # inner neck wall, or the attachment to the scarf / hood.
            a = np.arctan2(y,x)
            cuff = _ramp(z,469.,496.)*_ramp(np.hypot(x,y),77.,98.)
            ripple = 2.1*np.sin(a*9.+z*.069)+1.2*np.cos(a*15.-.08*z+seed)
            p[:,0] += cuff*np.cos(a)*ripple
            p[:,1] += cuff*np.sin(a)*ripple
            p[:,2] += cuff*(2.27*np.cos(a*4.-.99)+1.32*np.sin(a*7.))
    elif part.startswith(("upper","lower")):
        upper = part.startswith("upper")
        slots = (main,yoke) if upper and yoke else (main,)
        ids = np.unique(np.concatenate([np.asarray(mb._faces_by_mat[k])[:,:,0].ravel()-1 for k in slots]))
        h = z if upper else z-305.
        center = sign*(37.-32.*_ramp(h,-218.,-43.))
        a = np.arctan2(y-center,x)
        outer = _ramp(sign*y,14.,41.)
        taper = _ramp(h,-533.,-468.)*_ramp(h,31.,-45.)*_ramp(abs(h+305.),35.,78.)
        # Remove a little fill on the outside of the upper sleeve. The
        # inside seam, elbow overlap and cuff are all reserved by R39.
        arm = _ramp(h,-252.,-182.)*_ramp(h,42.,-28.)
        r = (-5.4*arm+1.85*np.cos(4.*a+.052*h+seed)*taper)*outer
        t = (h+148.+16.*np.sin(2.*a+seed))/13.
        r -= 2.9*np.exp(-t*t)*outer
        p[ids,0] += (r*np.cos(a))[ids]
        p[ids,1] += (r*np.sin(a))[ids]
        if upper:
            p[ids,2] -= (outer*3.9*_ramp(h,-53.,8.))[ids]
    elif part.startswith(("thigh","shin")):
        thigh = part.startswith("thigh")
        h = z if thigh else z-435.
        a = np.arctan2(y,x)
        # Relax the cylindrical thigh, fold in from the side at the knee
        # and gather the trouser break just above the original heel.
        ease = _ramp(h,-827.,-773.)*_ramp(h,-31.,-134.)*_ramp(abs(h+435.),50.,82.)
        r = -4.9*np.exp(-((h+240.)/139.)**2)+1.61*np.sin(4.*a+.018*h+seed)
        for i,c in enumerate((-133.,-325.,-379.,-510.,-735.,-778.)):
            t=(h-c-26.*np.cos(a*2.+i+seed))/15.
            r += 3.14*(np.exp(-t*t)-.62*np.exp(-((t-1.27)/.69)**2))
        r *= ease
        p[:,0] += r*np.cos(a)
        p[:,1] += r*np.sin(a)
    mb._verts[:] = map(tuple,(p*.001).tolist())


def _chart(mb,slot,part,kind):
    """A shared seam frame preserves the cut through each colour split."""
    span,lo,hi,_,_ = _CHART[kind]
    faces = np.array(mb._faces_by_mat[slot])-1
    xyz = np.asarray(mb._verts)*1000.
    p = xyz[faces[:,:,0]]
    x,y,z = p.transpose(2,0,1)
    z = z.copy()
    if part.startswith("lower"):
        z -= 305.
    if part.startswith("shin"):
        z -= 435.
    if kind=="tape":
        u = .5+y/span
    else:
        if kind in ("sleeve","overcoat"):
            side = 1 if part.endswith("_l") else -1
            y = y-side*(37.-32.*_ramp(z,-218.,-43.))
        if kind=="shoe":
            x = (x-54.)*.46
        u = .5+np.arctan2(y,x)/tau
        u += ((u.max(1)-u.min(1))>.5)[:,None] & (u<.5)
    uv = np.stack((u,(z-lo)/(hi-lo)),axis=2)
    # Give horizontal caps a usable tangent even on a cylindrical chart.
    a,b,c = uv.transpose(1,0,2)
    a = a-b
    c = c-b
    flat = abs(a[:,0]*c[:,1]-a[:,1]*c[:,0])<1.e-8
    uv[flat] += .00031*p[flat,:,:2]
    unique,index = np.unique(uv.reshape(-1,2).round(6),axis=0,return_inverse=True)
    faces[:,:,1] = len(mb._uvs)+index.reshape(-1,3)
    mb._uvs.extend(map(tuple,unique.tolist()))
    # Smooth only across coincident textile vertices. Keep the carefully
    # blended shoulder, elbow and lower arm normals at the joint caps.
    if kind not in ("tape","shoe"):
        v,inv = np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
        indices = inv.reshape(-1,3)
        normals = np.asarray(mb._normals)[faces[:,:,2]]
        old = np.zeros_like(v)
        fresh = np.zeros_like(v)
        fn = _unit(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
        for i in range(3):
            np.add.at(old,indices[:,i],normals[:,i])
            np.add.at(fresh,indices[:,i],fn)
        old = _unit(old)
        fresh = _unit(fresh)
        height = v[:,2]
        alpha = np.full(len(v),.57)
        if kind=="denim":
            t = height + (435. if part.startswith("thigh") else 0.)
            # The two leg pieces share a knee. Blend their opposing end
            # caps into one cylindrical normal instead of a horizontal lip.
            knee = .75*_ramp(abs(t),65.,16.)
            axis = _unit(np.column_stack((v[:,0]-2.,v[:,1],.28*t)))
            fresh = _unit(fresh*(1.-knee[:,None])+axis*knee[:,None])
            alpha = .78+.22*knee
        elif kind in ("sleeve","overcoat"):
            alpha *= (_ramp(height,-278.,-186.)*_ramp(height,15.,-72.)
                      if part.startswith("upper") else _ramp(height,-13.,-78.))
        else:
            alpha *= _ramp(height,454.,369.)+_ramp(height,461.,513.)
        out = _unit(old+(fresh-old)*alpha[:,None])
        valid = np.linalg.norm(out,axis=1)>.7
        # A fully cancelling cap fan can occur at the base of a cuff.
        out[~valid] = [0.,0.,1.]
        faces[:,:,2] = len(mb._normals)+indices
        mb._normals.extend(map(tuple,out.tolist()))
    mb._faces_by_mat[slot] = [tuple(map(tuple,row)) for row in (faces+1).tolist()]


def finish_tailoring(scene,folder):
    if scene.get("r41_tailoring"):
        return
    root = Path(folder)
    actors = {p["id"]:p for p in scene["props"]}
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    mats = scene["materials"]
    charts = {}
    generated = scene.setdefault("r41_meshes",[])
    normals = scene.setdefault("r09_import_normals",[])
    def material(original,kind):
        ident = f"r41_{kind}_{original}"
        if ident in mats:
            return ident
        if kind not in charts:
            maps = {}
            for field,tag,im in zip(("texture_id","normal_texture_id","roughness_texture_id"),
                                    ("base","n","r"),_fabric(kind)):
                tid = f"r41_{kind}_{tag}"
                path = f"textures/{tid}.png"
                im.save(root/path,compress_level=2)
                scene["textures"].append(dict(id=tid,path=path,source="generated",srgb=tag=="base"))
                maps[field] = tid
            charts[kind] = maps
        mats[ident] = dict(mats[original], **charts[kind], uv_scale=[1.,1.])
        return ident

    cast = []
    for w in scene["r08_walkers"]:
        uid = w["id"]
        if uid not in CAST or not w.get("r39_stride"):
            continue
        look,style = CAST[uid], w["style"]
        main = ("r12_parka","r12_wool","r12_fleece")[style]
        yoke = ("r18_night",None,"r18_slate")[style]
        parts = ["torso"]+[k+"_"+s for k in ("upper","lower","thigh","shin","shoe") for s in ("l","r")]
        for part in parts:
            actor = actors[uid+"_"+part]
            src = specs[actor["mesh_id"]]
            mid = "R41_"+look+"_"+part
            mb = MeshBuilder(mid)
            _retain(mb,(root/src["obj_path"]).read_text("utf8"),Counter())
            _cut(mb,part,look,main,yoke)
            slots = {}
            if part.startswith(("thigh","shin")):
                slots = {("r12_denim" if style==0 else "r12_twill"):"denim"}
            elif part.startswith("shoe"):
                upper = ("r12_canvas","r12_suede","r12_webbing")[style]
                slots[upper] = "shoe"
            else:
                kind = ("wool" if style==1 else "jacket") if part=="torso" else (
                    "overcoat" if style==1 else "sleeve")
                slots[main] = kind
                if yoke and yoke in mb._faces_by_mat:
                    slots[yoke] = kind
                if part=="torso" and style==0:
                    slots["r12_webbing"] = "tape"
            overrides = dict(actor.get("material_overrides",{}))
            for slot,kind in slots.items():
                _chart(mb,slot,part,kind)
                overrides[slot] = material(overrides.get(slot,slot),kind)
            _compact(mb)
            rel = f"meshes/{mid}.obj"
            mb.export_obj(root/rel)
            scene["custom_meshes"].append(dict(src,id=mid,obj_path=rel,materials=mb.materials_used))
            actor.update(mesh_id=mid,material_overrides=overrides)
            generated.append(mid)
            normals.append(mid)
        cast.append(uid)
    if set(cast)!=set(CAST):
        raise ValueError("R41 requires all four R39 stride actors")
    scene["r41_tailoring"] = cast
