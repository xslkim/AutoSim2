"""R70. Dress the two eastern crosswalk travellers without re-keying them.

The bag, phone and clothing are interpretations. In particular the S09
silhouettes give useful values for the dark winter fabrics, not a legible
view of carried items. All tailoring below is in joint-local millimetres.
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
from .a1_r48_grip import _digit, _section
from .a1_r49_commuters import _sweep
from .a1_r50_coat import _panel, _roll
from .a1_r59_commuters import _finish_portrait

_EAST = ("R21_Walk_1_0", "R21_Walk_1_1")
_SKIN = "r48_Wait_14_hand"
_NAIL = "r48_Wait_14_hand_nail"


def _palette(mats):
    for label, source, colour in (
        ("chestnut", "r38_cinnamon", (.534, .176, .075)),
        ("felt", "r41_overcoat_r33_R14_Walk_00_coat", (.549, .184, .081)),
        ("shell", "r38_sage_chest", (.083, .194, .201)),
        ("baffle", "r41_sleeve_r33_R14_Walk_01_coat", (.097, .212, .211)),
        ("yoke", "r38_teal", (.033, .062, .084)),
        ("arm", "r41_sleeve_r33_r18_night", (.038, .074, .095)),
        ("glove", "r33_r12_webbing", (.063, .059, .066)),
        ("rib", "r38_linen", (.126, .113, .103)),
        ("satchel", "r38_hide", (.214, .094, .042)),
        ("flap", "r38_hide", (.341, .152, .071)),
        ("welt", "r38_hide", (.582, .32, .152)),
        ("tweed", "r38_heather", (.174, .167, .145)),
        ("boot", "r41_shoe_r33_r12_canvas", (.148, .069, .051)),
        ("suede", "r41_shoe_r33_r12_suede", (.105, .046, .037)),
        ("trail", "r41_shoe_r33_r12_canvas", (.219, .238, .227)),
        ("heel", "r41_shoe_r33_r12_suede", (.089, .105, .101)),
    ):
        mats["r70_"+label] = dict(mats[source], texture_tint_linear=list(colour))
    mats["r70_case"] = dict(mats["r38_enamel"], base_color=[.28, .372, .341],
                             roughness=.39, metallic=.12)
    mats["r70_lens"] = dict(mats["r38_cap"], base_color=[.014, .018, .029],
                             roughness=.173, metallic=.32)


def _dress(m, q):
    """Rotate the authored normals along with the moving seam lines."""
    old = np.asarray(m._verts)*1000.
    normal = np.asarray(m._normals)
    acc = np.zeros_like(normal)
    for rows in m._faces_by_mat.values():
        refs = np.asarray(rows)-1
        def direction(points):
            a, b, c = points[refs[:,:,0]].transpose(1,0,2)
            return np.cross(b-a, c-a)
        before, after = direction(old), direction(q)
        ratio = np.linalg.norm(after, axis=1)/np.maximum(np.linalg.norm(before, axis=1), 1.e-9)
        diff = after-before*ratio[:,None]
        for j in range(3):
            ids = refs[:,j,2]
            np.add.at(acc, ids, diff+np.linalg.norm(after, axis=1)[:,None]*normal[ids])
    size = np.linalg.norm(acc, axis=1)
    valid = size>1.e-8
    normal[valid] = acc[valid]/size[valid,None]
    m._normals[:] = map(tuple, normal.tolist())
    m._verts[:] = map(tuple, (q*.001).tolist())


def _purse(m):
    # Keep the diagonal strap. The old box had a straight zip extending
    # beyond its rounded side. Replace that whole pocket and the clasp.
    suede = m._faces_by_mat["r12_suede"]
    if len(suede) != 2204 or len(m._faces_by_mat["r12_outsole"]) != 12:
        raise ValueError("R38 shoulder bag topology changed")
    del suede[1276:1468]
    for k in ("r12_outsole", "r38_hide", "r38_clasp"):
        del m._faces_by_mat[k]
    a = tau*np.arange(56)/56.
    u, v = np.cos(a), np.sin(a)
    u = np.sign(u)*abs(u)**.57
    v = np.sign(v)*abs(v)**.68
    rows = []
    for h, centre, rx, ry in ((32.,-181.,28.,91.), (36.,-178.,40.,106.),
                              (41.,-176.,45.,114.), (48.,-175.,45.,116.),
                              (76.,-172.,44.,117.), (101.,-169.,44.,118.),
                              (119.,-167.,42.,118.), (134.,-166.,43.,117.),
                              (160.,-164.,42.,114.), (188.,-160.,38.,111.),
                              (194.,-158.,35.,107.), (198.,-157.,31.,103.)):
        x = centre + u*rx + 2.4*np.cos(5.*a + h*.043)
        y = 48.+ry*v + 1.7*np.sin(8.*a - .033*h)
        z = h + 5.4*v - 5.1*u + 1.7*np.cos(3.*a)
        rows.append(np.stack((x, y, z), axis=1))
    grid = np.array(rows)
    uv = np.stack(np.meshgrid(np.linspace(0., 1.8, 57), np.arange(12)/18.), axis=2)
    _panel(m, grid, ["r70_satchel"]*6+["r70_flap"]*5, uv, True)
    for row in (2, 6, 10):
        _cord(m, "r38_hide", np.vstack((grid[row], grid[row][0])), 2.1)
    # Tab bends over the contrasting flap, with a recessed brass snap.
    points = grid[4:11, 28].copy()
    points[:,0] -= 1.5
    _sweep(m, "r38_hide", points, [(13., 4.)]*len(points), basis=(0.,1.,0.), steps=16)
    _sweep(m, "r38_clasp", points[1]+np.array([[-2.,0.,0.],[-6.,0.,0.],[-7.,0.,0.]]),
           [7., 7., 6.], basis=(0.,1.,0.), steps=16)


def _zipper(m):
    """Follow the actual pack bulge instead of bridging it with a bar."""
    del m._faces_by_mat["r12_webbing"][1072:1084]
    del m._faces_by_mat["metal_silver_clad"][636:]
    del m._faces_by_mat["r38_clasp"]
    faces = np.asarray(m._faces_by_mat["r12_denim"][:168])[:,:,0]-1
    tri = 1000.*np.asarray(m._verts)[faces]
    a, b, c = tri.transpose(1,0,2)
    b, c = b-a, c-a
    det = b[:,1]*c[:,2]-b[:,2]*c[:,1]
    det[abs(det)<1.e-9] = np.nan
    def surface(y, z):
        dy, dz = y-a[:,1], z-a[:,2]
        t = (dy*c[:,2]-dz*c[:,1])/det
        u = (dz*b[:,1]-dy*b[:,2])/det
        x = (a[:,0]+b[:,0]*t+c[:,0]*u)[(t>=0.)&(u>=0.)&(t+u<=1.)]
        return np.array([x.min()-1.4, y, z])
    line = [surface(y, 170.+3.4*np.cos(y*.026)) for y in np.linspace(-82., 83., 27)]
    _sweep(m, "r38_tape", line, [(2.6,6.)]*len(line))
    _sweep(m, "r38_hinge", np.array(line)-[2.1,0.,0.], [1.3]*len(line), steps=8)
    p = line[20]
    tab = [p+[-3.,0.,2.], p+[-8.,1.,-2.], surface(p[1]+2.,p[2]-14.)-[4.,0.,0.],
           surface(p[1]+6.,p[2]-28.)-[3.,0.,0.]]
    _sweep(m, "r38_clasp", tab, [(3.1,5.),(3.6,5.),(2.2,6.),(1.9,5.)])


def _body(m, wool):
    # An asymmetric hem tucked up by the bag strap. Keep the shoulder,
    # belt and hood sockets intact. On the parka soften the pack corners.
    q = np.array(m._verts)*1000.
    x, y, z = q.T.copy()
    skirt = _ramp(z, 91., -34.)
    q[:,0] += skirt*(np.sign(x)*6.1 + 2.8*np.cos(.061*y+.042*z))
    q[:,1] += skirt*np.sin(.045*x+.031*z)*2.3
    q[:,2] -= skirt*((51. if wool else 67.)+7.*np.sin(.03*y)-.074*x)
    # Scoop the front of the hem over the raised knee. At the kerb
    # the thigh pitches up to 64 degrees relative to the hip frame.
    front = _ramp(x, -54., 96.)
    q[:,2] += skirt*front*62.
    q[:,0] += skirt*_ramp(x, 2., 89.)*18.
    if not wool:
        pack = _ramp(x, -182., -262.)*_ramp(z, 381., 194.)
        q[:,0] += pack*(.0013*y*y-7.)
        q[:,2] += pack*(6.*np.sin(.022*y+.011*z)-8.)
        # Draw in the top lip at the jaw, leaving the neck untouched.
        edge = _ramp(z, 464., 536.)*_ramp(np.hypot(x,y), 76., 104.)
        q[:,0] *= 1.-.096*edge
        q[:,2] -= edge*(15.+3.7*np.cos(.063*y))
    _dress(m, q)
    if wool:
        _purse(m)
    else:
        _zipper(m)


def _rounded(m, key, x, z, width, height, corner, courses):
    # Extrude in -Y. The local +X axis follows the long side of the case.
    rows = []
    for y, inset in courses:
        side = []
        for j, (sx, sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            a = np.linspace(j*tau/4., (j+1)*tau/4., 7)
            side.extend(zip(x+sx*(width/2.-corner)+(corner-inset)*np.cos(a),
                            np.full_like(a, y),
                            z+sz*(height/2.-corner)+(corner-inset)*np.sin(a)))
        rows.append(side)
    uv = np.stack(np.meshgrid(np.linspace(0.,1.,29), np.linspace(0.,1.,len(rows))), axis=2)
    _panel(m, np.array(rows), [key]*(len(rows)-1), uv, True)


def _phone(m):
    """Phone held sideways at rest, thumb on the screen, fingers below."""
    # The turned cuff ends at z=-284. Bend the grip away from the
    # approaching thigh, keeping the wrist centre inside the rolled cuff.
    del m._faces_by_mat["r14_skin_1"]
    del m._faces_by_mat["r14_nail_1"]
    start = len(m._verts)
    _rounded(m, "r70_case", 3., -362., 145., 69., 9.,
             ((7.,1.9),(6.,.65),(4.8,0.),(-1.4,0.),(-2.6,.7),(-3.,1.7)))
    _rounded(m, "r70_lens", 3., -362., 140., 64., 7., ((7.4,.6),(7.,0.),(6.5,0.)))
    _rounded(m, "r38_hinge", -51., -378., 24., 31., 6.,
             ((-2.,0.),(-3.5,0.),(-4.6,.8)))
    for z in (-371., -384.):
        _sweep(m, "r70_lens", [(-51., y, z) for y in (-4.,-5.9,-6.2)],
               [5.5,5.7,5.1], steps=16)
    m._faces_by_mat[_SKIN] = []
    m._faces_by_mat[_NAIL] = []
    palm = [(1.,-22.,-251.),(2.,-22.,-272.),(4.,-23.,-295.),
            (5.,-22.,-315.),(4.,-19.,-329.),(4.,-18.,-342.),(3.,-17.,-355.)]
    _section(m, _SKIN, palm, [(29.,20.),(29.,19.),(32.,19.),(37.,19.),
                              (41.,17.),(39.,15.5),(33.,10.)], (1.,0.,0.), 24, False)
    for i, (x, depth) in enumerate(((-25.,-389.),(-6.,-396.),(13.,-396.),(32.,-396.))):
        # The pinky rests against the case. Longer digits turn the corner
        # and end under the screen. Guide the nail around the distal joint.
        if not i:
            yz = [(-20.,-339.),(-21.,-350.),(-17.,-360.),(-13.,-368.),
                  (-12.,-373.),(-11.,-378.),(-11.,-382.),(-10.,-386.),(-10.,depth)]
        else:
            yz = [(-18.,-342.),(-20.,-355.),(-17.,-368.),(-13.,-379.),
                  (-11.,-390.),(-9.,-398.),(-5.,-402.),(1.,-403.),
                  (6.,-403.),(10.,-401.),(13.,-398.),(14.,depth+3.)]
        path = [(x+(i-1.5)*j*.19, y, z) for j, (y,z) in enumerate(yz)]
        r = np.interp(np.linspace(0.,1.,len(path)), [0.,.29,.68,.92,1.], [10.,9.4,8.2,6.7,3.4])
        _digit(m, _SKIN, _NAIL, path, r*(.895 if i==0 else 1.), (0.,-1.,0.))
    thumb = [(19.,-23.,-293.),(28.,-16.,-301.),(33.,-10.,-308.),(38.,-1.,-311.),
             (42.,8.,-314.),(43.,15.,-321.),(44.,17.,-330.),(43.,17.,-339.),
             (42.,16.,-345.),(41.,16.,-349.),(40.,16.,-352.)]
    _digit(m, _SKIN, _NAIL, thumb, [18.,18.,16.,14.,12.,11.,10.,9.,8.4,7.2,4.7], (0.,1.,0.))
    q = np.array(m._verts[start:])*1000.
    # A single rigid offset through every contact surface. Only the
    # wrist-to-palm bridge flexes into the cuff.
    q[:,1] -= 27.*_ramp(q[:,2], -260., -316.)
    m._verts[start:] = map(tuple, (q*.001).tolist())


def _sleeve(m, part, wool, d):
    upper = part.startswith("upper_")
    q = np.array(m._verts)*1000.
    x, y, z = q.T.copy()
    # Compress the panels facing the inside of the elbow. Leave both
    # moving sockets and the shoulder-to-coat overlap on their sewn edges.
    h = z if upper else z-305.
    crease = _ramp(abs(h+305.), 16., 62.)*_ramp(h,-552.,-475.)*_ramp(h,-18.,-99.)
    outer = _ramp(y*d, 2., 48.)
    q[:,0] += crease*(3.7*np.sin(.062*h+.013*y)+.032*x)
    q[:,1] += d*outer*crease*(3.8*np.cos(.08*h+.015*x)+2.)
    if not upper:
        # Relax the hanging fingers asymmetrically into the palm. Key the
        # nail and glove panels by position, independent of UV duplicates.
        t = _ramp(z, -332.+.08*x, -411.)
        q[:,1] += d*(9.*_ramp(z, -247., -344.)-t*(17.5+4.*np.cos(.072*x+d)))
        q[:,0] += t*(.077*x+2.1*np.sin(.129*x))
        q[:,2] += t*t*(9.+2.7*np.cos(.14*x))
        q[:,0] += (8. if d>0 else -5.)*_ramp(z, -138., -342.)
    _dress(m, q)
    if upper:
        return
    if d<0 and wool:
        _phone(m)
    # Knit showing between the rolled shell and the wrist.
    a = np.arange(32)*tau/32.
    edge = []
    for h, rx, ry in ((-297.,28.,22.),(-296.,31.,24.),(-292.,33.,25.),
                       (-285.,34.,26.),(-268.,37.,32.),(-253.,37.,34.)):
        edge.append(np.stack(((8. if d>0 else 0.)+rx*np.cos(a),
                              d*(26. if wool else 31.)+ry*np.sin(a),
                              h+1.7*np.cos(3.*a+d)), axis=1))
    _roll(m, np.array(edge), ["r70_rib"]*5, 1.2)


def _shoe(m, wool, d):
    # Two uppers on the common R08 last. The toe contact and the sole
    # vertices below -68 mm remain bit-identical at OBJ precision.
    q = np.array(m._verts)*1000.
    x, y, z = q.T.copy()
    taper = _ramp(z, -68., -28.)*_ramp(x, 30., 130.)
    if wool:
        q[:,1] *= 1.-.073*taper
        q[:,2] -= 4.5*taper
    else:
        q[:,2] += 4.3*taper
    # Seat both suede quarter seams on the hollow just below the heel.
    # The unshaped stripe crossed open air between z=-48 and z=-23.
    seam = np.unique(np.asarray(m._faces_by_mat["r12_suede"])[:,:,0])-1
    tuck = _ramp(-x, 43., 57.)*_ramp(z, -59., -45.)*_ramp(z, -12., -26.)
    q[seam,0] += 4.7*tuck[seam]
    m._verts[:] = map(tuple, (q*.001).tolist())
    del m._faces_by_mat["r12_webbing"][:32]
    loop = [(-59.,0.,-46.),(-61.,0.,-33.),(-66.8,0.,-23.),
            (-63.9,0.,-13.),(-61.5,0.,17.),(-57.8,0.,34.),(-45.,0.,36.)]
    _sweep(m, "r12_webbing", loop, [(7.,2.3)]*len(loop), basis=(0.,1.,0.))
    m._faces_by_mat["r12_denim"].clear()
    a = np.arange(40)*tau/40.
    grid = []
    for h, cx, rx, ry in ((9.,-2.,46.,41.),(17.,-3.,51.,44.),
                           (26.,-4.,54.,45.),(35.,-4.,54.,45.),
                           (44.,-3.,51.,44.),(52.,-2.,50.,43.),
                           (54.,-2.,43.,39.),(76.,0.,42.,38.),(86.,0.,41.,38.)):
        w = _ramp(h, 12., 43.)*_ramp(h, 84., 51.)
        angle = a+d*.32
        z = h+w*((17.5 if wool else -12.)+5.1*np.cos(a)+2.3*np.sin(angle*3.))
        grid.append(np.stack((cx+rx*np.cos(a), ry*np.sin(a), z), axis=1))
    _roll(m, np.array(grid), ["r12_suede"]*4+["r70_rib"]*2+["r12_denim"]*2, 1.34)
    for row in ((2,4) if wool else (3,)):
        _cord(m, "r38_hide" if wool else "r70_rib", np.vstack((grid[row],grid[row][0])), 1.25)


def _finish_part(m, part, wool, actor):
    d = 1 if part.endswith("_l") else -1
    if part == "torso":
        _body(m, wool)
        palette = dict(r12_wool="r70_chestnut", r12_parka="r70_shell",
                       r18_night="r70_yoke", r38_teal="r70_yoke", r38_sage="r70_shell")
    elif part.startswith("thigh_"):
        # Taper the hidden top of the trouser front inside the scoop,
        # retaining both joint origins and the full calf and knee width.
        q = np.array(m._verts)*1000.
        x, y, z = q.T.copy()
        h = _ramp(z, -276., -161.)
        q[:,0] -= h*(.31*np.maximum(x, 0.)+7.*_ramp(x, -21., 50.))
        q[:,1] -= d*h*.18*np.maximum(0., d*y)
        _dress(m, q)
        palette = dict(r12_denim="r41_denim_r33_r16_graphite" if wool else "r70_tweed")
    elif part.startswith("shoe_"):
        _shoe(m, wool, d)
        palette = dict(r12_canvas="r70_boot" if wool else "r70_trail",
                       r12_suede="r70_suede" if wool else "r70_heel",
                       r12_webbing="r38_hide" if wool else "r70_rib",
                       r12_denim="r33_r16_graphite" if wool else "r70_tweed")
    else:
        _sleeve(m, part, wool, d)
        palette = dict(r12_wool="r70_felt", r12_parka="r70_baffle",
                       r18_night="r70_arm", r35_commuter_back="r70_glove",
                       r12_webbing="r70_rib", r14_skin_1="r49_palm", r14_nail_1="r49_nails")
    _finish_portrait(m)
    _compact(m)
    palette = {**actor.get("material_overrides", {}), **palette}
    return {s:palette[s] for s in m.materials_used if s in palette}


def finish_crosswear(scene, folder):
    if scene.get("r70_crosswear") or not scene.get("r69_shoppers"):
        return
    if any(c["id"]=="CrossWear" for c in scene["cameras"]):
        raise ValueError("Duplicate CrossWear camera")
    root = Path(folder)
    actors = {a["id"]:a for a in scene["props"]}
    specs = {m["id"]:m for m in scene["custom_meshes"]}
    clips = scene["r38_crossers"]
    if tuple(clips["pairs"][key] for key in _EAST) != _EAST[::-1]:
        raise ValueError("Eastern crossing exchange required")
    mats = scene["materials"]
    _palette(mats)
    changes = []
    for uid, look in zip(_EAST, ("Companion", "Commuter")):
        wool = uid == _EAST[0]
        for part in ("torso", "upper_l", "upper_r", "lower_l", "lower_r",
                     "thigh_l", "thigh_r", "shoe_l", "shoe_r"):
            actor = actors[uid+"_"+part]
            name = "R70_"+look+"_"+part
            old = specs[actor["mesh_id"]]
            # R41 rebuilt the sleeve, UV seams and laces on this R08 rig.
            # Both eastern walkers have the figure 0 thigh and shoe last.
            cut = "Commuter" if part.startswith(("shoe_", "thigh_")) else look
            donor = old if part == "torso" else specs["R41_"+cut+"_"+part]
            m = MeshBuilder(name)
            _retain(m, (root/donor["obj_path"]).read_text("utf8"), Counter())
            palette = _finish_part(m, part, wool, actor)
            if not (set(m.materials_used)|set(palette.values())) <= mats.keys():
                raise ValueError("Unbound material on "+name)
            path = "meshes/"+name+".obj"
            m.export_obj(root/path)
            actor.update(mesh_id=name, material_overrides=palette)
            scene["custom_meshes"].append(dict(old, id=name, obj_path=path, materials=m.materials_used))
            for key in ("r70_meshes", "r09_import_normals"):
                scene.setdefault(key, []).append(name)
            changes.append(name)
        if not wool:
            for part in ("shin_l", "shin_r"):
                actors[uid+"_"+part]["material_overrides"]["r12_denim"] = "r70_tweed"
    base = next(c for c in scene["cameras"] if c["id"]=="CrossingWide")
    torso = actors[_EAST[0]+"_torso"]
    x, y, h = torso["position_en_m"]
    view = torso["bearing_deg"]+54.
    a = radians(view)
    scene["cameras"].append(dict(
        base, id="CrossWear", focus_id=torso["id"],
        position_en_m=[x+4.26*sin(a), y+4.26*cos(a), 0.],
        height_above_surface_m=h+.39, bearing_deg=(view+180.)%360.,
        pitch_deg=-6., hfov_deg=50.,
        description="Eastern zebra, winter clothing and phone on the approach",
    ))
    scene["r70_crosswear"] = dict(estimated=True, walkers=list(_EAST),
                                  period_s=clips["period_s"], meshes=changes)
