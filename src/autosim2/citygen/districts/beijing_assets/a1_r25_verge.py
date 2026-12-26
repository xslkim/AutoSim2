"""Local dry-weather wear at Rongjing East Street and Hongda Middle Road.

All marks are generated in road coordinates. Cast iron, kerb and crossing
locations follow the existing mesh. No overlay polygons or camera decals.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .a1_r06_surfaces import _cast, _field, _normal
from .a1_r10_hongda import ORIGIN, cross
from .a1_r11_pavement import _COVERS, _DOMAIN, _HD, _PAINT, _RJ
from .a1_r22_road import _ironwork
from .roads_streetscape import (
    HD_BRG, INT_HONGDA_S, INT_RONGHUA_S, RH_BRG, RH_W, RJ_BRG, RJ_ORIGIN,
    _line_point, bearing_right_en, bearing_unit_en,
)

_ROAD = "beijing_roads"
_GRANITE = "r25_kerbstone"
_TILE = "r25_guidance_tiles"
_CROSS = "r25_crossing"
_AMBER = "r25_amber"
_BOND = .924  # Match the joints of the R24 drainage run on the station side.
_AXES = ((3.28, 6.13, 8.98), (1.85, 5.53))


def _write(scene, root, name, data, color=False):
    path = f"textures/{name}.png"
    image = Image.fromarray(_cast(data+.5)).convert("RGB")
    image.save(root/path, compress_level=1)
    scene["textures"].append(dict(id=name, path=path, srgb=color, source="generated"))
    return name


def _surface(scene, root, name, rgb, relief, roughness, strength):
    base = _write(scene, root, name+"_base", rgb, True)
    normal = _write(scene, root, name+"_nrm", _normal(relief, strength))
    rough = _write(scene, root, name+"_rough", roughness)
    mats = scene["materials"]
    mats[name] = dict(mats["curb_granite"], base_color=[1., 1., 1.], texture_id=base,
                      normal_texture_id=normal, roughness_texture_id=rough,
                      texture_tint_linear=[1., 1., 1.], uv_scale=[1., 1.],
                      specular=.32, metallic=0.)


def _kerb(scene, root):
    # Continuous profile: road-facing toe, crown, then rear face. Joints
    # cross both edges of the stone rather than restarting at each quad.
    w, h = 2048, 128
    rng = np.random.default_rng(25001)
    x = (np.arange(w, dtype="f")[None, :]+.5)*12/w
    y = (np.arange(h, dtype="f")[:, None]+.5)*.72/h-.02
    grain = rng.standard_normal((h, w), dtype="f")
    pits = _field(rng, w, h, 651, 47)
    broad = _field(rng, w, h, 49, 8)
    bleed = _field(rng, w, h, 313, 6)
    tint = rng.uniform(-8., 7., 12).astype("f")[x.astype(int)]
    line = abs((x+.5) % 1.-.5)*_BOND
    joint = np.clip((.009+.0014*pits-line)/.006, 0., 1.)
    bevel = np.exp(-((line-.011)/.005)**2)
    side = np.minimum(y, .68-y)
    foot = np.clip((.119+.013*bleed-side)/.115, 0., 1.)
    rim = np.exp(-((side-.177)/.007)**2)
    streak = np.clip(.54*bleed+.34*broad+.37, 0., 1.)
    dirt = np.minimum(1., foot*(.75+.46*streak)+.31*np.exp(-line/.036)*streak)
    chips = np.clip(pits+.41*grain-1.44+.51*rim+.44*joint, 0., 1.)
    value = (143.+grain*8.2+pits*5.6+broad*4.9+tint-42.*dirt-11.*streak
             -57.*joint+6.*bevel+9.*rim-21.*chips)
    rgb = np.stack([value+5.*dirt, value-2., value-7.-4.*dirt], axis=-1)
    relief = .105*grain+.084*pits-.61*joint-.22*chips-.085*rim
    _surface(scene, root, _GRANITE, rgb, relief, 182.+20.*dirt+8.*pits, .34)


def _guidance(scene, root):
    # Directional strips parallel to the walk. Rounded rib ends stop short
    # of the mortar bed. Foot polish follows the crowns, not the whole tile.
    w, h = 2048, 256
    rng = np.random.default_rng(25002)
    x = (np.arange(w, dtype="f")[None, :]+.5)*14/w
    y = (np.arange(h, dtype="f")[:, None]+.5)/h
    grain = rng.standard_normal((h, w), dtype="f")
    broad = _field(rng, w, h, 34, 8)
    sand = _field(rng, w, h, 733, 125)
    age = rng.uniform(-10., 6., 14).astype("f")[x.astype(int)]
    joint_x = abs((x+.5) % 1.-.5)
    joint_y = np.minimum(y, 1.-y)
    border = np.minimum(joint_x, joint_y)
    gap = np.clip((.020+.002*sand-border)*86., 0., 1.)
    shoulder = np.exp(-joint_y/.057)
    dx = np.maximum(.119-joint_x, 0.)
    dy = abs((y*6.) % 1.-.5)/6.
    rib = np.clip((.042-np.hypot(dx, dy)+.0019*sand)*62., 0., 1.)
    scuff = np.clip(.43+.35*broad+.17*sand, 0., 1.)
    chip = np.clip(sand+.33*grain-1.61+.28*scuff, 0., 1.)
    value = (age+4.8*grain+4.3*sand+7.8*broad+rib*(15.-13.*scuff)
             -21.*shoulder-8.*scuff-23.*chip)
    rgb = value[..., None]+np.array([191., 153., 68.], dtype="f")
    mortar = np.array([95., 86., 73.], dtype="f")
    rgb += (mortar-rgb)*gap[..., None]*.87
    relief = .074*grain+.045*sand+1.37*rib-.47*gap-.17*chip
    _surface(scene, root, _TILE, rgb, relief, 197.-rib*33.+6.*grain+gap*15., .57)


def _crossing(scene, root):
    """Four independent crossing charts, including their upstream stop bars."""
    w, h = 2048, 256
    rng = np.random.default_rng(25003)
    r = ((np.arange(w, dtype="f")[None, :]+.5)/w-.5)*28.
    u = ((np.arange(h, dtype="f")[:, None]+.5)/h)*6.8-.8
    blocks = []
    for row in range(4):
        hd = row//2
        # The inner zebra edge is the longitudinal origin of each chart.
        offset, stop_pos = ((8.2, 5.) if hd else (12.4, 5.2))
        broad = _field(rng, w, h, 86, 22)
        chips = _field(rng, w, h, 871, 126)
        grit = rng.standard_normal((h, w), dtype="f")
        slip = _field(rng, w, h, 128, 5)
        drift = .034*_field(rng, w, h, 27, 2)
        tire = np.zeros_like(grit)
        for lane in _AXES[hd]:
            d = abs(abs(abs(r+drift)-lane)-.792)
            tire += .59*np.exp(-(d/.14)**2)+.41*np.exp(-(d/.32)**2)
        # The edge is more friable than the body. Wear increases in a pair
        # of tracks across each lane at the stop bar and through each stripe.
        stop = u > 4.65
        dist = np.where(stop, abs(abs(u-stop_pos)-(.2 if hd else .21)),
                        np.minimum(abs(abs((r+offset+.45) % .9-.45)-.225),
                                   np.minimum(abs(u), abs(u-4.4))))
        edge = np.exp(-dist/.033)
        wear = tire*np.clip(.79+.23*slip+.18*broad, .25, 1.1)*(1.+.48*stop)
        loss = np.clip((chips+.43*grit+.37*broad+.79*wear+.58*edge-1.56)*2.7, 0., 1.)
        value = 173.+7.8*grit+4.*chips-5.2*broad-21.*wear-9.*edge
        value += (74.+4.*grit-value)*loss
        blocks.append((value, .21*grit-.71*loss, 163.+29.*loss-11.*wear+6.*grit))
    value, relief, rough = (np.concatenate(a) for a in zip(*blocks))
    rgb = value[..., None]+np.array([3., 1., -4.], dtype="f")
    _surface(scene, root, _CROSS, rgb, relief, rough, .18)


def _amber(scene, root):
    rng = np.random.default_rng(25004)
    w, h = 2048, 64
    sand = _field(rng, w, h, 872, 24)
    grain = rng.standard_normal((h, w), dtype="f")
    scuff = _field(rng, w, h, 29, 6)
    y = (np.arange(h, dtype="f")[:, None]+.5)/h
    side = np.exp(-np.minimum(y, 1.-y)*14.)
    chips = np.clip((sand+.41*grain+.32*scuff+.53*side-1.62)*2.4, 0., 1.)
    value = 8.*grain+6.*sand+7.*scuff-8.*side
    rgb = value[..., None]+np.array([165., 114., 39.], dtype="f")
    rgb += (np.array([78., 75., 74.], dtype="f")-rgb)*chips[..., None]
    _surface(scene, root, _AMBER, rgb, .12*grain-.73*chips, 168.+26.*chips, .17)


def _repairs(key, caps, w, h, rng):
    """S01 mineral-filled paving joints, interrupted at the open crossing.
    Each patterned cut has a thin seal and a little dirty runoff on one side.
    """
    rj = key == _RJ
    begin, span, half = _DOMAIN[key]
    seal = Image.new("L", (w, h))
    fill = Image.new("L", (w, h))
    ink, film = ImageDraw.Draw(seal), ImageDraw.Draw(fill)

    def pt(x, y):
        return round((x-begin)*w/span), round((y+half)*h/(2*half))

    def fissure(x, y, dx, dy, value):
        # Uneven contraction joint with a low-frequency wander, then fine chips.
        count = max(4, int(np.hypot(dx, dy)/.105))
        points = [pt(x, y)]
        shift = 0.
        for j in range(1, count+1):
            t = j/count
            shift = shift*.90+rng.normal(0., .016)
            nx = x+t*dx+(shift if abs(dx)<abs(dy) else 0.)
            ny = y+t*dy+(shift if abs(dx)>=abs(dy) else 0.)
            q = pt(nx, ny)
            if rng.random() > .065:
                ink.line((points[-1], q), fill=int(value*rng.uniform(.49, 1.)), width=1)
            points.append(q)
        film.line(points, fill=int(value*.36), width=2 if rj else 1)

    runs = ((41., -2.35, 58.), (101., -2.39, 47.), (82., 4.87, 32.),
            (129.4, 7.72, 19.4), (96., 13.46, 54.), (190., -8.07, 21.)) if rj else (
            (-89., 7.21, 66.), (-58., -3.92, 35.), (22., 7.26, 35.),
            (36., 4.12, 47.), (28., -1.12, 52.), (89., -9.31, 44.))
    for x, y, dx in runs:
        fissure(x, y, dx, rng.uniform(-.13, .13), 183)
        for _ in range(round(dx/9.)):
            a = x+rng.uniform(1., dx-1.)
            b = rng.choice([-1., 1.])*rng.uniform(.38, 1.24)
            fissure(a, y, rng.uniform(-.65, .65), b, 152)
    for x, y in caps:
        scale = 1. if rj else 10./cross(x)[1]
        # The casting itself remains unchanged, with its hardware exposed.
        for i in range(2):
            a = rng.uniform(0., np.pi)+i*np.pi
            d = rng.uniform(.45, 1.3)
            fissure(x+.417*np.cos(a), y+.417*scale*np.sin(a),
                    d*np.cos(a), d*scale*np.sin(a), 181)
        film.ellipse((pt(x-.55, y-.55*scale), pt(x+.55, y+.55*scale)),
                     outline=194, width=2)
        film.ellipse((pt(x-.43, y-.43*scale), pt(x+.43, y+.43*scale)), fill=135)
    if rj:
        for side in (-1, 1):
            for x in range(15, 214, 13):
                if 150 < x < 188:
                    continue
                left = x-(1.27 if side > 0 and 106 <= x <= 145 else .434)
                film.rectangle((pt(left, side*13.68-.271), pt(x+.44, side*13.68+.271)),
                               outline=201, width=3)
                fissure(left, side*13.45, -.53, -side*.22, 137)
    return (np.asarray(seal, dtype="f")/255.,
            np.asarray(fill.filter(ImageFilter.GaussianBlur(1.52)), dtype="f")/255.)


def _asphalt(scene, root, key, caps):
    """Keep the R22 aggregate. Accumulate wear along the two tyre paths in
    each lane and concentrate braking just upstream of the actual stop bars.
    """
    hd = key == _HD
    rng = np.random.default_rng(25130+hd)
    tag = "r25_hongda" if hd else "r25_rongjing"
    mat = scene["materials"][key]
    tex = {t["id"]: t for t in scene["textures"]}
    with Image.open(root/tex[mat["texture_id"]]["path"]) as im:
        w, h = im.size
    begin, span, half = _DOMAIN[key]
    x = (np.arange(w, dtype="f")[None, :]+.5)*span/w+begin
    y = (np.arange(h, dtype="f")[:, None]+.5)*(2*half)/h-half
    seal, fill = _repairs(key, caps, w, h, rng)
    stone = _field(rng, w, h, 1142, h//2)
    drift = .068*_field(rng, w, h, 21, 10)
    dust = _field(rng, w, h, 116, 28)
    long = _field(rng, w, h, 92, 256)
    delta = x-(0. if hd else INT_HONGDA_S)
    # Positive lateral offset travels up-chainage. Negative travels down.
    stop = -(np.sign(y)*delta)-(19.6 if hd else 15.6)
    approach = np.exp(-((stop-5.3)/7.8)**2)
    keep = np.clip((abs(delta)-(14. if hd else 11.))/4., .18, 1.)
    lane = abs(y+drift)
    track = np.zeros_like(stone)
    for axis in _AXES[int(hd)]:
        gap = abs(lane-axis)-.792
        track += .82*np.exp(-(gap/.18)**2)+.18*np.exp(-(gap/.46)**2)
    track *= np.clip(.74+.23*long+.18*dust, .21, 1.19)*keep
    if not hd:
        # The RJ top face is what the camera sees across the intersection.
        # Carry the perpendicular tracks through it with a softer weight.
        for off in _AXES[1]:
            track += .49*np.exp(-((abs(abs(delta)-off)-.79)/.23)**2)
    # Suppress shoulder dust on the junction itself, vary its width with
    # runoff and let the residual dust lighten the outer contact strip.
    yedge = half-abs(y)
    reveal = np.clip((abs(delta)-(18.9 if hd else 15.8))/2.3, 0., 1.)
    width = np.clip(.224+.070*dust+.036*stone, .078, .449)
    sand = np.exp(-yedge/width)*reveal
    toe = np.exp(-(yedge/.062)**2)*reveal
    scuff = np.exp(-((yedge-.57+.035*long)/.068)**2)*reveal
    dust_line = sand*np.clip(.92+.39*stone+.19*long, .04, 1.67)
    # Gentle differential colour and sheen at the sealed strip.
    delta_l = (-27.*seal-15.*fill-13.*toe-6.2*scuff
               -track*(6.8+8.6*approach)+long*1.9+1.4*dust)
    delta_r = (-8.*track-16.*seal-5.*fill+13.*sand+3.4*long+4.1*stone)
    del stone, drift, dust, long, lane, keep, track, seal, fill, toe, scuff, width, sand
    for field, suffix in (("texture_id", "_base"), ("roughness_texture_id", "_rough")):
        with Image.open(root/tex[mat[field]]["path"]) as im:
            data = np.asarray(im.convert("RGB")).astype("f")
        if field == "texture_id":
            for j, tint in enumerate((16., 12., 7.)):
                data[..., j] = np.clip(data[..., j]+delta_l+tint*dust_line, 34., 132.)
        else:
            data = np.clip(data[..., 0]+delta_r, 110., 229.)
        mat[field] = _write(scene, root, tag+suffix, data, field == "texture_id")


def _coordinate(verts, origin, brg):
    mat = np.array([bearing_unit_en(brg), bearing_right_en(brg)])
    return (verts[:, :2]-origin)@mat.T


def _profiles(vertices):
    """Per-vertex road coordinates. The Hongda kerb follows its eased taper."""
    rj = _coordinate(vertices, RJ_ORIGIN, RJ_BRG)
    hd = _coordinate(vertices, ORIGIN, HD_BRG)
    rh = _coordinate(vertices, _line_point(RJ_ORIGIN, RJ_BRG, INT_RONGHUA_S), RH_BRG)
    c, w = np.asarray([cross(t) for t in hd[:, 0]]).T
    return (np.column_stack((rj, abs(rj[:, 1])-14., np.zeros(len(rj)))),
            np.column_stack((hd, abs(hd[:, 1]-c)-w, hd[:, 1]-c)),
            np.column_stack((rh, abs(rh[:, 1])-RH_W*.5, rh[:, 1])))


def _kerb_uv(rj, hd, rh, z):
    if abs(z.max()-.18) > .0001:
        return
    road = min((rj, hd, rh), key=lambda a: abs(a[:, 2]-.16).max())
    s, y, off = road[:, 0], road[:, 1], road[:, 2]
    top = z.min() > .179
    if max(abs(abs(off-.16)-.16)) < .002 and np.ptp(s) > .048:
        # Align both faces to the crown. For the central R24 run, start
        # the bond precisely at the first authored physical joint.
        x = s-(104.04 if road is rj and y.mean() > 0. else 7.325)
        d = .18+off if top else (z if off.mean() < .16 else .68-z)
    else:
        # Follow the eight stones through the quarter-turn in curb offset
        # space, where the radii are 5.00 and 4.68 metres on both streets.
        other = hd if rj[:, 0].mean() > 0. else rh
        a, b = 5.-rj[:, 2], 5.-other[:, 2]
        phi = np.arctan2(b, a)
        across = 5.-np.hypot(a, b)
        if abs(across-.16).max() < .162 and np.ptp(phi) > .01:
            x = phi*(16./np.pi)*_BOND
            d = .18+across if top else (z if across.mean() < .16 else .68-z)
        else:
            # Short vertical end caps.
            x = across if abs(across-.16).max() < .162 else off
            d = z
    return np.column_stack((x/(_BOND*12), 1.-(d+.02)/.72))


def _tile_uv(p, hd):
    if (abs(hd[:, 2]-2.94).max() < .211 and np.ptp(hd[:, 2]) > .418
            and np.ptp(hd[:, 0]) > .5):
        # Across the Hongda taper the transverse shift over one strip can
        # exceed the width of a tile. Use offsets from the moving kerb.
        return np.column_stack((hd[:, 0]/(14.*.42), .012+.976*(hd[:, 2]-2.73)/.42))
    # The short edge of each triangle spans one tile across the entire
    # run. Its perpendicular supplies a consistent rib direction in ENU.
    vec = np.roll(p, -1, axis=0)-p
    lengths = np.linalg.norm(vec, axis=1)
    edge = int(np.argmin(abs(lengths-.427)))
    if abs(lengths[edge]-.427) > .033:
        return
    d = vec[edge]/lengths[edge]
    if d[np.argmax(abs(d))] < 0.:
        d = -d
    u = p@np.array([-d[1], d[0]])
    y = p@d
    v = (y-y.min())/np.ptp(y)
    return np.column_stack((u/(14.*.42), .012+.976*v))


def _chart(key, xyz, rj, hd, rh):
    z = xyz[:, 2]
    if key == "curb_granite":
        return _GRANITE, _kerb_uv(rj, hd, rh, z)
    if np.ptp(z) > .0001:
        return None
    if key in ("tactile_paving_yellow", "a1_tactile_ochre_weathered"):
        if .165 < z[0] < .167:
            return _TILE, _tile_uv(xyz[:, :2], hd)
    elif key == "road_marking_yellow":
        if .020 < z[0] < .026:
            road = hd if abs(z[0]-.021) < .0001 else rj
            x = road[:, 0]
            if road is hd:
                # Account for the lateral shift of the central double line.
                y = road[:, 3]-.028*np.sign(road[:, 3])*np.array([cross(t)[1] for t in x])
            else:
                y = road[:, 1]
            if .086 < np.ptp(y) < .19 and np.ptp(x) > .55:
                side = road[:, 3] if road is hd else road[:, 1]
                u = x/19.6 + (.38 if side.mean() < 0. else .04)
                v = .014+.972*(y-y.min())/np.ptp(y)
                return _AMBER, np.column_stack((u, v))
    elif key == _PAINT:
        for j, p in enumerate((rj, hd)):
            t = p[:, 0]-(0. if j else INT_HONGDA_S)
            r = p[:, 1]
            start = 14.6 if j else 10.4
            if abs(r).max() > 13. or abs(t).min() < start-.01 or abs(t).max() > start+5.5:
                continue
            dx, dy = np.ptp(t), np.ptp(r)
            zebra = abs(dx-4.4) < .001 and abs(dy-.45) < .001
            stop = .39 < dx < .43 and 6.7 < dy < 8.6
            if zebra or stop:
                row = j*2+int(t.mean() > 0.)
                v = 1.-(row+(abs(t)-start+.8)/6.8)/4.
                return _CROSS, np.column_stack((.5+r/28., v))


def _rechart(text):
    """Keep every original v/vt/vn record verbatim. Only selected corners
    acquire new texture indices. No change to shape, normals or winding.
    """
    head, *sections = text.split("\nusemtl ")
    v = np.array([line.split()[1:] for line in head.splitlines() if line.startswith("v ")],
                 dtype=float)*.01
    rj, hd, rh = _profiles(v)
    tc = head.count("\nvt ")
    new_uv = []
    groups = {}
    source = {"curb_granite", "tactile_paving_yellow", "a1_tactile_ochre_weathered",
              _PAINT, "road_marking_yellow"}
    for block in sections:
        name, *lines = block.splitlines()
        keep = groups.setdefault(name, [])
        if name not in source:
            keep.extend(lines)
            continue
        for line in lines:
            if not line.startswith("f "):
                keep.append(line)
                continue
            tri = [corner.split("/") for corner in line.split()[1:]]
            ix = [int(corner[0])-1 for corner in tri]
            pair = _chart(name, v[ix], rj[ix], hd[ix], rh[ix])
            if pair is None or pair[1] is None:
                keep.append(line)
                continue
            mat, uv = pair
            if abs(np.linalg.det(uv[1:]-uv[:1])) < 1.e-10:
                keep.append(line)
                continue
            face = []
            for (vert, _, normal), (x, y) in zip(tri, uv):
                tc += 1
                new_uv.append(f"vt {x:.8f} {y:.8f}")
                face.append(f"{vert}/{tc}/{normal}")
            groups.setdefault(mat, []).append("f "+" ".join(face))
    lines = [head, *new_uv]
    for name, faces in groups.items():
        lines.extend(["usemtl "+name, *faces])
    return "\n".join(lines)+"\n", list(groups)


def finish_verge(scene, folder):
    """Called after R24. Reuse all road geometry and the R16 detail normals."""
    if scene.get("r25_verge"):
        return
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"] == _ROAD)
    data, names = _rechart((root/spec["obj_path"]).read_text(encoding="utf-8"))
    if len(names) > 60 or not {_GRANITE, _TILE, _CROSS, _AMBER}.issubset(names):
        raise ValueError("R25 requires the Rongjing / Hongda road surface layout")
    caps = _ironwork(root, scene)
    _asphalt(scene, root, _RJ, caps)
    _asphalt(scene, root, _HD, _COVERS)
    _kerb(scene, root)
    _guidance(scene, root)
    _crossing(scene, root)
    _amber(scene, root)
    target = "meshes/R25_Paving.obj"
    (root/target).write_text(data, encoding="utf-8", newline="\n")
    spec.update(obj_path=target, materials=names)
    changed = scene.setdefault("r25_meshes", [])
    if _ROAD not in changed:
        changed.append(_ROAD)
    scene["r25_verge"] = {"rj_covers": len(caps), "hd_covers": len(_COVERS)}
