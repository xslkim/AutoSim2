"""Reshape the rear of the three station walkers in their R41 local frames.

The bags and folded hood replace legacy pieces, including their clasps.
The carrier's hands, head, cast, sockets, materials and motion are unchanged.
All pattern coordinates below are millimetres before application of actor scale.
"""
from collections import Counter
from math import cos, radians, sin, tau
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r16_ped import _ramp, _unit
from .a1_r27_costume import CAST, _pipe, base
from .a1_r29_portrait import _compact

WEB = "r12_webbing"
LIGHT = "r12_fleece"
YOKE = "r18_slate"
EDGE = "r12_outsole"
STEEL = "metal_silver_clad"
PANEL = "r12_denim"


def _remove(mb, key, first, last, length):
    faces = mb._faces_by_mat[key]
    if len(faces)!=length:
        raise ValueError("Unexpected R41 topology "+mb.name+" "+key)
    del faces[first:last]


def _cord(mb, key, points, radius):
    p = base.life._Part(mb, (0.,0.), 0., 90.)
    _pipe(p, key, np.asarray(points)*.001, radius*.001, sides=6)


def _rings(mb, grid, key, repeats=1):
    """Sweep the actual panel surface, with shared normals around the wrap."""
    rows, cols, _ = grid.shape
    tangents = np.roll(grid,-1,1)-np.roll(grid,1,1)
    n = _unit(np.cross(tangents,np.gradient(grid,axis=0)).reshape(-1,3))
    a,b,c = len(mb._verts)+1,len(mb._normals)+1,len(mb._uvs)+1
    mb._verts.extend(map(tuple,(grid.reshape(-1,3)*.001).tolist()))
    mb._normals.extend(map(tuple,n.tolist()))
    h = np.r_[0.,np.linalg.norm(np.diff(grid,axis=0),axis=-1).mean(1).cumsum()]
    mb._uvs.extend((repeats*j/cols, .032+z/555.) for z in h for j in range(cols+1))
    def ref(i,j):
        q = i*cols+j%cols
        return (a+q,c+i*(cols+1)+j,b+q)
    for i in range(rows-1):
        group = key(i) if callable(key) else key
        faces = mb._faces_by_mat[group]
        for j in range(cols):
            u,v,w,y = ref(i,j),ref(i,j+1),ref(i+1,j+1),ref(i+1,j)
            faces.extend(((u,v,w),(u,w,y)))
    for i in (0,rows-1):
        group = key(max(0,i-1)) if callable(key) else key
        centre = tuple(grid[i].mean(0)*.001)
        for j in range(cols):
            mb.add_triangle(centre,tuple(grid[i,j-1]*.001),tuple(grid[i,j]*.001),
                            group,flip=i==0,uv_scale_m=.4)


def _hood(mb):
    # The gathered centre hangs below the shoulders. The lip rolls in
    # toward the collar. Both colour edges follow whole transverse rings.
    data = np.array([
        (315,-133, 9, 29), (321,-133,22, 53), (331,-134,32, 77),
        (345,-136,38, 97), (359,-137,38,111), (373,-137,34,127),
        (381,-136,31,133), (386,-137,36,135), (396,-138,43,141),
        (405,-139,46,144), (414,-137,46,144), (426,-133,41,141),
        (432,-128,36,137), (437,-127,37,135), (447,-122,43,133),
        (458,-120,47,130), (469,-116,47,126), (477,-111,42,119),
        (482,-105,31,113), (480,-104,24,107), (468,-106,21, 92),
        (454,-104,16, 81), (445,-102,10, 68)],float)
    h,centre,rx,ry = data.T[:,:,None]
    t = tau*(np.arange(64)/64.-.5)[None,:]
    front,side = np.cos(t),np.sin(t)
    drape = _ramp(h,315.,353.)*_ramp(h,478.,446.)
    z = h+side**2*(22.+13.*drape)*_ramp(h,315.,360.)+4.*np.sin(3.*t+.023*h)+3.*side
    y = -ry*side+3.*np.cos(h*.043)+2.*np.cos(4.*t)
    pleat = (3.6*np.sin(9.*t+.019*h)+2.4*np.cos(14.*t-.034*h)
             +2.1*np.sin(5.*t-.13*h))
    x = centre-rx*front-pleat*drape*front
    # Keep the inward fold buried in the upper back and clear of the neck.
    grid = np.stack((x,y,z),axis=2)
    _rings(mb,grid,lambda i: YOKE if i<18 else WEB)
    _cord(mb,WEB,np.vstack((grid[18],grid[18,0])),2.3)
    for j in (25,39):
        _cord(mb,YOKE,grid[1:19,j],1.5)


def _pouch(mb, sling, commuter=False):
    """Loft a soft bag, gusset, exterior pocket, tape welt and zipper pull."""
    if sling:
        rows = [(46,-153,15,79),(51,-154,29,96),(58,-155,37,108),
                (73,-155,42,116),(96,-152,44,118),(122,-150,45,117),
                (146,-148,43,114),(166,-147,41,109),(176,-145,35,104),
                (184,-142,26,95),(189,-142,11,74)]
        pocket = [(57,-184,6,68),(62,-187,13,87),(74,-188,17,97),
                  (106,-187,18,99),(126,-184,16,97),(137,-182,13,93),
                  (143,-181,8,89),(146,-180,5,75)]
    else:
        rows = [(41,-170,31,79),(47,-181,56,116),(59,-185,69,135),
                (79,-184,75,143),(120,-183,79,146),(173,-181,78,146),
                (231,-176,82,147),(278,-173,81,147),(319,-168,78,146),
                (355,-162,76,141),(384,-157,72,136),(408,-155,65,128),
                (429,-151,56,115),(443,-146,44,97),(451,-143,24,67)]
        pocket = [(64,-238,15,79),(73,-248,28,105),(89,-248,38,119),
                  (139,-246,39,124),(185,-244,36,122),(205,-241,31,116),
                  (216,-238,25,109),(222,-236,16,94)]
    def shell(profile,power,slot):
        h,cx,rx,ry = np.asarray(profile,float).T[:,:,None]
        angle = tau*(np.arange(56)/56.-.5)[None,:]
        def curve(a):
            return np.sign(a)*abs(a)**power
        c,s = np.cos(angle),np.sin(angle)
        wave = 1.65*np.sin(7.*angle+h*.054)+1.22*np.cos(11.*angle-.031*h)
        wave *= _ramp(h,h[0,0],h[2,0])*_ramp(h,h[-1,0],h[-3,0])
        x = cx-(rx+wave)*curve(c)
        y = -(ry+wave)*curve(s)
        if sling:
            z = h+.147*y+2.1*s*c
            x = x-.102*y
            y = y-41.
        else:
            z = h+(.043 if commuter else -.026)*y+3.3*s*c
        grid = np.stack((x,y,z),axis=2)
        _rings(mb,grid,slot)
        return grid

    body = shell(rows,.74,WEB)
    flap = shell(pocket,.64,WEB if sling else PANEL)
    # Continuous gusset, raised outer lip, a recessed zipper and pull.
    for j in (16,40):
        _cord(mb,EDGE,body[1:-1,j],2.1)
    _cord(mb,EDGE,np.vstack((body[-3],body[-3,0])),2.2)
    _cord(mb,EDGE,flap[5,16:41],3.35)
    _cord(mb,WEB,flap[5,16:41]+[-1.5,0.,3.4],1.7)
    _cord(mb,EDGE,flap[1,16:41],1.7)
    for j in (16,40):
        _cord(mb,EDGE,flap[1:6,j],1.8)
    a = flap[5,22 if commuter else 34]
    _cord(mb,STEEL,a+np.array([[0,0,0],[-6,1,-3],[-9,1,-10],[-7,0,-14]]),2.65)
    _cord(mb,EDGE,a+np.array([[-7,0,-12],[-9,-2,-19],[-10,-6,-31]]),3.68)
    if not sling:
        _cord(mb,WEB,[(-145,-44,431),(-148,-36,468),(-148,-23,475),
                      (-148,22,475),(-148,35,467),(-145,44,434)],6.)
        for j in (21,35):
            _cord(mb,EDGE,body[7:-1,j],1.9)


def _shift(mb, key, shift):
    """Move an existing shell, blending only changed normals into the R41 fit."""
    faces = np.asarray(mb._faces_by_mat[key])-1
    ids,inv = np.unique(faces[:,:,0],return_inverse=True)
    tri = inv.reshape(-1,3)
    pts = np.asarray(mb._verts)[ids]*1000.
    delta = shift(*pts.T)
    pts += delta
    for i,p in zip(ids,(pts*.001).tolist()):
        mb._verts[i] = tuple(p)
    surface = pts[tri]
    normal = _unit(np.cross(surface[:,1]-surface[:,0],surface[:,2]-surface[:,0]))
    fresh = np.zeros_like(pts)
    for i in range(3):
        np.add.at(fresh,tri[:,i],normal)
    old = np.asarray(mb._normals)[faces[:,:,2]]
    alpha = .83*_ramp(np.linalg.norm(delta,axis=1),.0,1.4)
    blend = old+(_unit(fresh)[tri]-old)*alpha[tri,None]
    normals,index = np.unique(_unit(blend.reshape(-1,3)).round(6),axis=0,return_inverse=True)
    faces[:,:,2] = len(mb._normals)+index.reshape(-1,3)
    mb._normals.extend(map(tuple,normals.tolist()))
    mb._faces_by_mat[key] = [tuple(map(tuple,row)) for row in (faces+1).tolist()]


def _shell(mb):
    def drape(x,y,z):
        # Follow the pulled diagonal below the left shoulder. Interrupt
        # the old radial quilting at the strap and the seat of the bag.
        back = _ramp(x,-33.,-97.)*_ramp(z,3.,46.)*_ramp(z,391.,304.)
        pull = y-(33.+.304*(z-175.))
        pinch = 5.9*np.exp(-(pull/24.)**2)*_ramp(z,115.,182.)
        pinch += 4.6*np.exp(-((y+43.)/97.)**4-((z-105.)/64.)**4)
        q = np.zeros_like(x)
        for i,(level,slope,centre) in enumerate(((58.,.34,99.),(124.,-.41,111.),
                           (175.,.23,-96.),(236.,.39,-81.),(289.,-.23,89.))):
            dx = y-centre
            t = (z-level+slope*dx+4.*np.sin(.07*y+1.7*i))/12.
            q += (np.exp(-t*t)-.77*np.exp(-((t-1.31)/.77)**2))*np.exp(-(dx/67.)**2)
        return np.stack((back*(pinch+5.6*q),np.zeros_like(x),
                         back*(3.1*np.cos(y*.046+z*.018)-3.3*q)),axis=1)
    _shift(mb,LIGHT,drape)

    # The original tape is already sewn into the front and underarm.
    # Fit the returning edges to the actual rear surface of this wearer.
    points = np.asarray(mb._verts)*1000.
    ids = np.asarray(mb._faces_by_mat[WEB][:760])[:,:,0]-1
    ids = np.unique(ids)
    x,y,z = points[ids].T
    mask = (x<-75.) & (y>7.) & (z<465.)
    selected = ids[mask]
    tri = points[np.asarray(mb._faces_by_mat[LIGHT])[:,:,0]-1]
    tri = tri[tri[:,:,0].max(1)<-32.]
    a = tri[:,0]
    u,v = tri[:,1]-a,tri[:,2]-a
    det = u[:,1]*v[:,2]-u[:,2]*v[:,1]
    det[np.abs(det)<1.e-6] = np.nan
    for i in selected:
        x,y,z = points[i]
        dy,dz = y-a[:,1],z-a[:,2]
        bary_u = (dy*v[:,2]-dz*v[:,1])/det
        bary_v = (dz*u[:,1]-dy*u[:,2])/det
        hits = (bary_u>=0.) & (bary_v>=0.) & (bary_u+bary_v<=1.)
        if hits.any():
            rear = (a[:,0]+bary_u*u[:,0]+bary_v*v[:,0])[hits].min()
            # Maintain the original thickness. The shoulder seam tucks
            # beneath the folded hood and the bottom end into the bag.
            ideal = -155.+.20*(z-177.)
            distance = np.clip(5.+ideal-x,1.5,8.5)
            blend = _ramp(z,174.,202.)*_ramp(z,352.,314.)
            points[i,0] += blend*(rear-distance-x)
            mb._verts[i] = tuple(points[i]*.001)


def _sleeve(mb, part):
    side = 1. if part.endswith("_l") else -1.
    upper = part.startswith("upper")
    def wrinkle(x,y,z):
        a = np.arctan2(y-side*36.,x)
        t = z if upper else z-305.
        r = np.zeros_like(x)
        for i,level in enumerate((-148.,-202.,-248.,-359.,-402.,-473.,-508.,-531.)):
            beta = a+.95*i+side*.34
            fold = (t-level+18.*np.sin(beta)+4.1*np.cos(3.*a-.85*i))/9.7
            r += (3.75*np.exp(-fold**2)-2.5*np.exp(-((fold-1.43)/.85)**2))*(.6+.4*np.cos(beta))
        # Avoid moving joint caps, cuff tabs or inner glide surfaces.
        r *= (_ramp(abs(t+305.),24.,59.)*_ramp(t,-550.,-521.)*
              _ramp(t,-131.,-160.)*_ramp(side*y,17.,38.))
        return np.stack((r*np.cos(a),r*np.sin(a),.67*r*np.sin(a*2.)),axis=1)
    _shift(mb,LIGHT,wrinkle)
    if not upper:
        _remove(mb,"r12_canvas",0,160,160)
        z,rx,ry = np.array([(-270,36,34),(-268,40,37),(-265,42,39),
                             (-260,42,39),(-249,44,42),(-246,44,42),
                             (-243,46,43),(-239,43,42),(-238,42,40)],float).T[:,:,None]
        t = tau*np.arange(80)[None,:]/80.
        rib = np.cos(20.*t)*.88
        grid = np.stack((2.+(rx+rib)*np.cos(t),side*33.+(ry+rib)*np.sin(t),
                         z+1.28*np.sin(3.*t+.88*side)),axis=2)
        _rings(mb,grid,"r12_canvas")
        _cord(mb,"r12_canvas",np.vstack((grid[2],grid[2,0])),1.49)



def _return_tape(mb, sling):
    """Roll the flat strap into the underarm, then bridge to the side gusset.

    R12 transported the width vector too far round the return, leaving an
    edge standing proud and the opposite edge buried beneath the quilting.
    Fit both edges by radial intersection, preserving both bag anchors.
    """
    xyz = np.asarray(mb._verts)*1000.
    coat = LIGHT if sling else "r12_parka"
    shell = xyz[np.asarray(mb._faces_by_mat[coat])[:,:,0]-1]
    shell = shell[(shell[:,:,2].min(1)<250.)&(shell[:,:,2].max(1)>55.)]
    o = shell[:,0]
    p,q = shell[:,1]-o,shell[:,2]-o
    def hit(angle,sign,z):
        u = np.array([cos(angle),sign*sin(angle),0.])
        # Solve for the intersection of each triangle with the half line.
        axis = np.array([-u[1],u[0],0.])
        a,b,c = o@axis,p@axis,q@axis
        det = b*q[:,2]-c*p[:,2]
        det[abs(det)<1.e-6] = np.nan
        f = (-a*q[:,2]-(z-o[:,2])*c)/det
        g = ((z-o[:,2])*b+a*p[:,2])/det
        valid = (f>=0.)&(g>=0.)&(f+g<=1.)
        return float(((o+p*f[:,None]+q*g[:,None])[valid]@u).max())

    start,wrap,end = (68,81,94) if sling else (50,62,76)
    faces = mb._faces_by_mat[WEB]
    for first,sign in ([(0,-1)] if sling else [(832,-1),(1448,1)]):
        seq = np.asarray(faces[first:first+8*end])[:,:,0]-1
        rings = np.stack((seq[::8,0],seq[::8,1],seq[2::8,1],seq[4::8,1]),axis=1)
        pairs = np.stack((seq[6::8,1],seq[2::8,0],seq[4::8,0],seq[6::8,0]),axis=1)
        if not np.allclose(xyz[rings],xyz[pairs]):
            raise ValueError("R41 webbing split changed on "+mb.name)
        for i in range(start,end):
            ids = rings[i]
            prev = xyz[ids].copy()
            x,y,z = prev.mean(0)
            turn = _ramp(i,start,wrap-1)
            a = np.arctan2(abs(y),x)
            weight = _ramp(i,start,start+5)*_ramp(i,end,end-3)
            if not weight:
                continue
            # Keep two edges apart across the height. Bridge the space
            # behind the arm directly rather than following the waist in.
            toward = _ramp(i,wrap-2,end-2)
            for j,k in enumerate(ids):
                edge = sign*(1 if j in (1,2) else -1)
                h = z+edge*((11.8 if sling else 14.9)+1.2*turn)
                theta = a+edge*(1.-turn)*.082
                wall = hit(theta,sign,h)
                offset = 8.4 if j>1 else 2.6
                part = np.array([(wall+offset)*cos(theta),
                                 sign*(wall+offset)*sin(theta),h])
                frac = min(1.,max(0.,(i-wrap+1)/(end-wrap)))
                anchor = (-154.,139.) if sling else (-171.,133.)
                line = [anchor[0]*frac,sign*(187.+(anchor[1]-187.)*frac+offset),h]
                target = part+(line-part)*toward
                xyz[k] += weight*(target-xyz[k])
                mb._verts[k] = mb._verts[pairs[i,j]] = tuple(xyz[k]*.001)



def _seams(mb,old,sling):
    # Hard webbing edges and colour boundaries each have their own OBJ
    # indices. Propagate motion across every pre-existing coincident split.
    live = mb._verts
    moves = {p:q for p,q in zip(old,live) if p!=q}
    for i,p in enumerate(old):
        if p in moves:
            live[i] = moves[p]
    faces = mb._faces_by_mat[WEB]
    lo,hi = (0,760) if sling else (832,2064)
    refs = np.asarray(faces[lo:hi])-1
    pts = np.asarray(live)[refs[:,:,0]]*1000.
    normal = _unit(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]))
    # Average only on the same side of the same sharp corner.
    idx,inv = np.unique(refs[:,:,0],return_inverse=True)
    avg = np.zeros((len(idx),3))
    np.add.at(avg,inv.ravel(),np.repeat(normal,3,axis=0))
    refs[:,:,2] = len(mb._normals)+inv.reshape(-1,3)
    mb._normals.extend(map(tuple,_unit(avg).tolist()))
    faces[lo:hi] = [tuple(map(tuple,row)) for row in (refs+1).tolist()]


def _torso(mb,look):
    old = list(mb._verts)
    sling = look=="Steps"
    if sling:
        # The old hood was divided by UV height through triangle centres.
        # Remove both halves, leaving the original open collar in place.
        _remove(mb,LIGHT,3080,3240,3240)
        _remove(mb,YOKE,1432,1560,2136)
        _remove(mb,WEB,0,192,1970)
        _remove(mb,EDGE,48,60,60)
        _shell(mb)
        _hood(mb)
    else:
        _remove(mb,WEB,832,1084,3376 if look=="North" else 3334)
        _remove(mb,PANEL,0,192,1746)
        _remove(mb,STEEL,636,648,648)
    _return_tape(mb,sling)
    _seams(mb,old,sling)
    _pouch(mb,sling,look=="Commuter")


def finish_outerwear(scene,folder):
    """Bind only the R41 outer layers. Keep head and limb actors in place."""
    if scene.get("r43_outerwear"):
        return
    root = Path(folder)
    actors = {p["id"]:p for p in scene["props"]}
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    cast = []
    for uid,look in CAST.items():
        if look=="Companion":
            continue
        parts = ["torso"]
        if look=="Steps":
            parts += ["upper_l","upper_r","lower_l","lower_r"]
            target = actors[uid+"_torso"]
        for part in parts:
            actor = actors[uid+"_"+part]
            src = specs[actor["mesh_id"]]
            if src["id"]!="R41_"+look+"_"+part:
                raise ValueError("Outerwear needs R41 first for "+src["id"])
            mid = "R43_"+look+"_"+part
            mb = MeshBuilder(mid)
            _retain(mb,(root/src["obj_path"]).read_text("utf8"),Counter())
            if part=="torso":
                _torso(mb,look)
            else:
                _sleeve(mb,part)
            _compact(mb)
            if src["materials"]!=mb.materials_used:
                raise ValueError("R43 slot order changed on "+mid)
            path = f"meshes/{mid}.obj"
            mb.export_obj(root/path)
            scene["custom_meshes"].append(dict(src,id=mid,obj_path=path))
            actor["mesh_id"] = mid
            for group in ("r43_meshes","r09_import_normals"):
                scene.setdefault(group,[]).append(mid)
            cast.append(mid)

    ref = next(c for c in scene["cameras"] if c["id"]=="HeadStudy")
    e,n,h = target["position_en_m"]
    bearing = target["bearing_deg"]-13.
    a = radians(bearing)
    if any(c["id"]=="CoatBack" for c in scene["cameras"]):
        raise ValueError("CoatBack camera already in use")
    scene["cameras"].append(dict(ref,id="CoatBack",focus_id=target["id"],
        position_en_m=[e-2.38*sin(a),n-2.38*cos(a),0.],
        height_above_surface_m=h+.53,pitch_deg=-6.1,bearing_deg=bearing,hfov_deg=39.,
        description="Start pose of the light parka, hood and sling from behind"))
    scene["r43_outerwear"] = cast
