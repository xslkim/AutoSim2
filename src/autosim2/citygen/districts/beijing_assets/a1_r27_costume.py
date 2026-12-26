"""Close-up winter wardrobe for the four promenade principals.

All tailoring is in the existing joint-local frames. Clone the affected
slots, including footwear, so no other walker or seated passenger changes.
The head origin is already the R23 pivot, not the original pelvis.
"""
from collections import Counter
from math import cos, exp, pi, sin, tau
from pathlib import Path

import numpy as np

from . import a1_r16_ped as tailor
from .a1_r13_mall import _retain

base = tailor.base
cut = base.cut
ramp = tailor._ramp
CAST = {"R08_Walk_00": "North", "R14_Walk_00": "Companion",
        "R14_Walk_01": "Commuter", "R08_Walk_03": "Steps"}


def _pipe(p, mat, path, radius, sides=7):
    """Rounded continuous piping with a transported cross section."""
    points = np.asarray(path, dtype=float)
    tangents = tailor._unit(np.gradient(points, axis=0))
    axis = np.eye(3)[np.argmin(abs(tangents[0]))]
    rings = []
    for point, tangent in zip(points, tangents):
        axis = axis - np.dot(axis, tangent)*tangent
        axis /= np.linalg.norm(axis)
        right = np.cross(tangent, axis)
        rings.append([tuple(point + radius*(cos(a)*axis + sin(a)*right))
                      for a in (tau*j/sides for j in range(sides))])
    p.mb.add_loft(rings, mat, cap_start=True, cap_end=True)


def _beanie(p, pale):
    """Close-fitting folded brim with knitted ribs and a gathered crown."""
    wool = "r18_oat" if pale else "r18_rust"
    # Radii in mm, measured relative to the combed hair under the turn-up.
    rows = [(171, 92, 67), (165, 111, 82), (166, 116, 87),
            (171, 118, 90), (178, 119, 91), (192, 119, 91),
            (199, 118, 90), (201, 116, 88), (200, 113, 85),
            (205, 114, 86), (221, 112, 85), (238, 105, 80),
            (254, 95, 74), (268, 81, 66), (280, 65, 54),
            (288, 46, 40), (292, 30, 26), (293, 16, 14), (291, 4, 4)]
    n = 160
    def stitch(t, i, bias=0.):
        z, rx, ry = rows[i]
        h = (z-165)/128.
        roll = (.021*cos(t) + .0037*sin(t))*(1.-h)**1.3
        rib = (1.45 if i < 9 else .61)*cos(40*t + .36*h)
        pleat = (4.6*cos(6*t + 1.8*h) + 2.8*sin(9*t - 3*h))*h**3
        dr = (rib + pleat)*min(1., ry/32.) + bias
        if pale:
            rx -= 3.
            ry += 4.
            z += 9*h - 3*sin(3*t)*h*(1-h)
        x = (16 if pale else 13) + (rx+dr)*cos(t) - (17 if pale else 4)*h*h
        y = (ry+dr)*sin(t) + (15 if pale else 5)*h*h
        return x*.001, y*.001, z*.001 + roll
    for i, (row, following) in enumerate(zip(rows, rows[1:])):
        for j in range(n):
            a, b = tau*j/n, tau*(j+1)/n
            u, v = 3.*j/n, 3.*(j+1)/n
            l, r = row[0]/183., following[0]/183.
            p.mb.add_quad(stitch(a,i), stitch(b,i), stitch(b,i+1), stitch(a,i+1),
                          wool, uvs=((u,l),(v,l),(v,r),(u,r)))
    center = tuple(np.mean([stitch(0., -1), stitch(pi, -1)], axis=0))
    for j in range(n):
        p.mb.add_triangle(stitch(tau*j/n,-1), stitch(tau*(j+1)/n,-1), center, wool)
    # Small stitched leather tab on the outer side of the rust-coloured hat.
    if not pale:
        for i in range(2, 7):
            for j in range(20, 26):
                a, b = tau*j/n, tau*(j+1)/n
                p.mb.add_quad(stitch(a,i,2), stitch(b,i,2), stitch(b,i+1,2),
                              stitch(a,i+1,2), cut.TAN)
        for j in (21, 25):
            _pipe(p, "r18_oat", [stitch(tau*j/n, i, 2.5) for i in range(3, 7)], .00048)


def _mask(p, mat):
    """Curved nose bridge, three cloth tucks and folded edge bindings.

    Retain the original ear-loop endpoints and the clearance at the chin.
    """
    def point(t, v, offset=0.):
        u = abs(t)
        spread = sin(1.35*u)/sin(1.35)
        top = .127 - .017*spread**1.5
        low = .011 + .053*u**2
        z = low + (top-low)*v
        depth = .069 + .070*(1-u**2) - (.014-.015*v)*u**4
        depth -= (.071*(1.-v)**7 + .014*v**8)*(1.-u)
        dart = .0031*sin(6*pi*v + .45*sin(4*t))*sin(pi*v)**.65
        x = depth + dart*(1-u**3) + offset
        y = (.063+.008*v)*spread*(1 if t >= 0 else -1)
        return x, y, z
    rings = [[point(i/12., j/26.) for i in range(-12, 13)] for j in range(27)]
    p.mb.add_loft(rings, mat, closed_v=False, uv_scale_m=.22)
    for row in (rings[0], rings[-1]):
        _pipe(p, mat, row, .00165)
    for side in (0, -1):
        _pipe(p, mat, [row[side] for row in rings], .00175)
    _pipe(p, mat, [point(t/12., .946, .00085) for t in range(-6, 7)], .00125)


def _portrait(mb, p, look, style):
    """Refit the brow chart and eyelid contours, retaining the R25 skin set."""
    face, eyes = f"r14_face_{style}", f"r14_eyes_{style}"
    def expression(pts):
        x, y, z = pts.T
        front = ramp(x, .083, .101)
        zone = np.exp(-((abs(y)-.029)/.013)**4)*front
        lids = np.exp(-((z-.147)/.0039)**2)*zone
        cheeks = np.exp(-((z-.122)/.015)**2-((abs(y)-.046)/.022)**2)*front
        lips = np.exp(-((z-(.076 if style == 1 else .069))/.008)**2
                      - ((abs(y)-.018)/.009)**2)*front
        relaxed = {"North": .00108, "Companion": .00053, "Commuter": .00134,
                   "Steps": .00077}[look]
        z = z - lids*(relaxed + .005*y) + cheeks*(.0007 if style == 1 else .00034)
        z -= lips*(.00166 if look == "North" else .00039)
        return np.column_stack((x+.00065*lids+.0005*cheeks, y, z))
    tailor._surface(mb, face, expression)
    # Fit the existing colour, normal and roughness maps together. Flatten
    # the arch a little without moving the neighbouring lid or cheek UVs.
    uv = mb._uvs
    for idx in {t-1 for f in mb._faces_by_mat[face] for _,t,_ in f}:
        u, v = uv[idx]
        y, z = (u-.5)*.192, .518+v*.272
        d = abs(y)
        if not (.006 < d < .062 and .674 < z < .709):
            continue
        arch = .685+.0053*sin((d-.013)*77)+.0012*sin(68*y)+.001*style
        blend = exp(-((z-arch)/.011)**2 - ((d-.032)/.027)**6)
        lift = .0025*sin((d-.013)*77) + .44*(z-arch)
        uv[idx] = u + blend*(y - np.sign(y)*.032)*.085/.192, v+blend*lift/.272
    shifts = {"North": (.011, -.008), "Companion": (-.017, .008),
              "Commuter": (.022, .008), "Steps": (-.009, .016)}
    du, dv = shifts[look]
    for idx in {t-1 for f in mb._faces_by_mat[eyes] for _,t,_ in f}:
        u, v = uv[idx]
        uv[idx] = u+du, v+dv
    if look in ("North", "Companion"):
        pale = look == "Companion"
        mb._faces_by_mat.pop("r18_oat")
        mb._faces_by_mat.pop("r18_rust", None)
        def tuck(pts):
            x, y, z = pts.T
            hood = ramp(z, .158, .229)
            center = .016 if pale else .013
            return np.column_stack((x-(x-center)*hood*.088, y*(1.-hood*.097), z-.009*hood))
        for mat in ("hair", "lock", "root"):
            tailor._surface(mb, f"r14_{mat}_{style}", tuck)
        _beanie(p, pale)
    else:
        mask = "r18_night" if look == "Steps" else "r18_mask"
        mb._faces_by_mat.pop(mask)
        _mask(p, mask)
        def part(pts):
            x, y, z = pts.T
            # Groom the two uncovered cuts in opposite directions. Tuck
            # pointed ends near the brow back into the fringe.
            d = 1. if look == "Commuter" else -1.
            f = ramp(z, .149, .18)*ramp(x, .035, .1)
            top = ramp(z, .167, .257)
            wave = np.sin(35*y-.47*d)*.007 + np.sin(68*y+1.4*d)*.0027
            hem = ramp(z, .211, .18)*f
            return np.column_stack((x-.003*hem, y+d*.005*top,
                                    z + wave*f*(1.-top) + .003*hem))
        for mat in ("hair", "lock", "root"):
            tailor._surface(mb, f"r14_{mat}_{style}", part)
    if base.FRAME in mb._faces_by_mat:
        # Slightly flattened lenses and visible temple hinges.
        def spectacles(pts):
            x, y, z = pts.T
            front = ramp(x, .075, .107)
            return np.column_stack((x-.0028*front, y, z-(z-.142)*.155*front))
        tailor._surface(mb, base.FRAME, spectacles)
        for side in (-1, 1):
            p.link(base.FRAME, (.108,side*.058,.142), (.103,side*.059,.143), .00215)
            p.link(cut.STEEL, (.104,side*.059,.141), (.104,side*.059,.145), .00082)


def _wrist(mb, p, look, style, d):
    """Vary wrist turn, arch and finger flex while preserving the cuff socket."""
    curl, turn = {"North": (.68, .32), "Companion": (.38, -.23),
                  "Commuter": (.94, .18), "Steps": (.77, -.13)}[look]
    glove = {"Commuter": cut.WEB, "Steps": cut.TAN}.get(look)
    skin, nails = f"r14_skin_{style}", f"r14_nail_{style}"
    def gesture(pts):
        x, y, z = pts.T
        angle = d*(turn+.07*d)*ramp(z, -.263, -.347)
        # Progressive curl from index to little finger. The existing nail
        # beds follow exactly the same warp as the distal finger segments.
        bend = (curl + .065*d)*ramp(z, -.328, -.411)*(1.-5.*x)
        tips = np.clip((-z-.35)/.061, 0., 1.)
        x = x + .004*bend
        y = y - d*(.021 + .026*bend)
        z = z + (.016+.014*tips*tips)*bend
        if glove:
            x, y = 1.057*x, 1.14*y
        return np.column_stack((x*np.cos(angle)-y*np.sin(angle),
                                x*np.sin(angle)+y*np.cos(angle)+d*.021, z))
    tailor._surface(mb, skin, gesture)
    if glove:
        mb._faces_by_mat.pop(nails)
        mb._faces_by_mat.setdefault(glove, []).extend(mb._faces_by_mat.pop(skin))
    else:
        tailor._surface(mb, nails, gesture)
    cuff = glove or (cut.WEB if style == 0 else cut.TAN)
    def roll(z, x, y):
        return z, .002, d*.021, x, y
    cut._cloth(p, cuff, [roll(-.282, .032, .025), roll(-.279, .035, .028),
                         roll(-.267, .036, .032), roll(-.258, .038, .035)], n=28)
    # A rolled edge, a fabric tab and a single recessed snap.
    edge = (.067, .065, .069)[style]
    rings = []
    for i in range(-5,6):
        x, y = .002+.0056*i, edge - .009*(i/5)**2
        corners = [(x,d*(y+dy),z) for dy,z in ((-.002,-.246),(.002,-.229),
                                                 (-.004,-.229),(-.008,-.246))]
        rings.append(corners[::d])
    p.mb.add_loft(rings, cuff, cap_start=True, cap_end=True, uv_scale_m=.24)
    p.link(cut.SOLE, (.016,d*(edge-.006),-.237), (.016,d*edge,-.237), .0049, n=12)
    if look == "North" and d == 1:
        cut._cloth(p, cut.SOLE, [roll(-.293, .032, .025), roll(-.29, .034, .027),
                                roll(-.274, .037, .032), roll(-.272, .035, .031)])
        p.link(cut.SOLE, (.006,.048,-.283), (.006,.056,-.283), .017, n=24)
        p.link(base.PHONE, (.006,.055,-.283), (.006,.057,-.283), .0148, n=24)
        for i in range(12):
            a = tau*i/12
            p.link(cut.STEEL, (.006+.011*cos(a),.057,-.283+.011*sin(a)),
                   (.006+.013*cos(a),.057,-.283+.013*sin(a)), .00042)


def _shoe(p, look, d):
    """Vamp stitching, lace loops and heel tape above the untouched sole."""
    trim, lace = {"North": (cut.WEB, cut.WEB), "Companion": (cut.TAN, cut.SOLE),
                  "Commuter": (cut.TAN, cut.WEB), "Steps": (cut.SOLE, cut.BONE)}[look]
    # Trace the original 24-column lower sidewall cross section. Keep all
    # added points inside its ground support hull for heel and toe rotation.
    def power(x):
        return (1 if x >= 0 else -1)*abs(x)**.65
    for side in (-1, 1):
        path = [(.061 + .1293*power(cos(t)), d*.002 + side*.0573*power(sin(t)), -.059)
                for t in (j*pi/12 for j in range(1, 12))]
        _pipe(p, trim, path, .0013)
        _pipe(p, trim, [(-.059,side*.026,-.047), (-.057,side*.035,-.029),
                        (-.043,side*.043,-.009), (-.037,side*.042,.014)], .0022)
        # Loops are fastened around the uppermost crossing. Angle the
        # trailing ends towards the instep instead of sticking them upright.
        _pipe(p, lace, [(.063,0.,.04), (.059,side*.012,.043),
                        (.054,side*.024,.042), (.058,side*.028,.038),
                        (.065,side*.021,.036), (.066,0.,.038)], .00165)
        _pipe(p, lace, [(.065,0.,.038), (.073,side*.014,.032),
                        (.079,side*.024,.022), (.084,side*.029,.011)], .00146)
    p.oval(lace,.064,0.,.039,.0058,.0057,.0044,10)
    # Follow the original upper's 0.74-power section around the toe box.
    if look in ("North", "Commuter"):
        seam = [(.045+.113*cos(t)**.74,
                 .051*abs(sin(t))**.74*(-1 if t<0 else 1), -.0227)
                for t in (j*pi/12 for j in range(-4,5))]
        _pipe(p, cut.BONE if look == "North" else trim, seam, .0013)


def _straps(mb, p):
    """Seat woven piping and hardware on the *deformed* backpack straps."""
    idx = np.asarray(mb._faces_by_mat[cut.WEB])[:,:,0]-1
    tri = np.asarray(mb._verts)[idx]
    tri = tri[(tri[:,:,0].min(axis=1)>.061) & (abs(tri[:,:,1]).min(axis=1)>.04)]
    o = tri[:,0]
    u, v = tri[:,1]-o, tri[:,2]-o
    det = u[:,1]*v[:,2]-u[:,2]*v[:,1]
    det[abs(det)<1.e-10] = np.nan
    def at(y, z, lift=.0009):
        a, b = y-o[:,1], z-o[:,2]
        m, n = (a*v[:,2]-b*v[:,1])/det, (b*u[:,1]-a*u[:,2])/det
        x = (o[:,0] + m*u[:,0] + n*v[:,0])[(m>=0.) & (n>=0.) & (m+n<=1.)]
        return (float(x.max())+lift,y,z) if len(x) else None
    for d in (-1, 1):
        for inset in (-.014, .014):
            path = []
            for i in range(30):
                z = .269 + .0058*i
                y = d*(.094 + .014*float(ramp(z,.345,.437)) + inset)
                point = at(y,z)
                if point is not None:
                    path.append(point)
            if len(path) >= 4:
                _pipe(p, cut.DENIM, path, .00112)
        for z in (.276, .284):
            path = [at(d*(.094+.004*i), z) for i in range(-4, 5)]
            if all(path):
                _pipe(p, cut.SOLE, path, .00155)


def finish_costume(scene, folder):
    """Bind only the selected actors. No changes to skin maps, rig or transforms."""
    folder = Path(folder)
    actors = {a["id"]: a for a in scene["props"]}
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    for w in scene["r08_walkers"]:
        look = CAST.get(w["id"])
        if not look or w.get("r21_cross"):
            continue
        style = w["style"]
        parts = ["head", "lower_l", "lower_r", "shoe_l", "shoe_r"]
        if look in ("North", "Commuter"):
            parts.append("torso")
        for part in parts:
            actor = actors[w["id"]+"_"+part]
            name = f"R27_{look}_{part}"
            if actor["mesh_id"] == name:
                continue
            source = specs[actor["mesh_id"]]
            mb = base.MeshBuilder(name)
            _retain(mb, (folder/source["obj_path"]).read_text(encoding="utf8"), Counter())
            extra = base.MeshBuilder("trimmings")
            p = base.life._Part(extra, (0.,0.), 0., 90.)
            sign = 1 if part.endswith("_l") else -1
            if part == "head":
                _portrait(mb, p, look, style)
            elif part.startswith("lower"):
                _wrist(mb, p, look, style, sign)
            elif part.startswith("shoe"):
                _shoe(p, look, sign)
            else:
                _straps(mb, p)
            base.rig._smooth(extra)
            base._append(mb, extra, (0.,0.,0.))
            base.share_smooth_vertices(mb)
            tailor._compact(mb)
            slots = set(mb.materials_used)
            if not slots <= scene["materials"].keys() or not actor.get("material_overrides", {}).keys() <= slots:
                raise ValueError(f"Missing material binding on {name}")
            rel = f"meshes/{name}.obj"
            mb.export_obj(folder/rel)
            scene["custom_meshes"].append(dict(source, id=name, obj_path=rel, materials=mb.materials_used))
            actor["mesh_id"] = name
            for key in ("r27_meshes", "r09_import_normals"):
                ids = scene.setdefault(key, [])
                if name not in ids:
                    ids.append(name)
