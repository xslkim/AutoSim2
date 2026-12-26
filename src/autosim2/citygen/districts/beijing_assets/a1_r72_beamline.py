"""Restore the visible concrete web over Rongjing's 52.5 m crossing.

The S09 silhouette and the two oblique station views constrain a continuous
shallow arch. Its dimensions are an estimate. Keep the existing street frame,
the R48 unequal seats, the transverse pipe runs and the intact station span.
Only the lower part of the clear span changes height. No extra geometry.
"""
from pathlib import Path

import numpy as np

from . import a1_r24_girder as kit
from . import a1_r32_haunch as form
from . import a1_r38_pier as pier
from . import a1_r48_viaduct as seat
from .a1_r06_surfaces import _field, _normal
from .a1_r15_rail import _xy
from .a1_r17_portal import ST_CENTER, FWD, RIGHT

_WEB, _BELLY = "r72_crossing_web", "r72_crossing_soffit"
_RISE = .41  # above the inclined chord, not above the lower bearing
_PITCH = form._LENGTH/12.
_FACES = ((seat._WEB, _WEB, 4., 2952), (seat._BOTTOM, _BELLY, 2.6, 246))


def _weather(belly):
    """Original continuous concrete charts. The two cheeks have separate runs."""
    rng = np.random.default_rng(72526 if belly else 72527)
    w, h = 4096, 512
    x = (np.arange(w, dtype="f")[None, :]+.5)*form._LENGTH/w
    y = (np.arange(h, dtype="f")[:, None]+.5)/h

    def field(nx, ny):
        return _field(rng, w, h, nx, ny)

    def fall(x, width):
        return np.exp(-np.square(x/width))

    pore = field(1565, 184)
    grain = rng.standard_normal((h, w), dtype="f")
    patches = field(119, 21)
    pits = np.clip(2.1*(pore-1.39), 0., 1.)
    joint = x-np.rint(x/_PITCH)*_PITCH
    seam = fall(joint+.005*patches, .017)
    salt_edge = fall(joint-.037+.004*pore, .021)
    edge = np.minimum(x, form._LENGTH-x)
    collectors = fall(edge-1.29, .22)
    mottling = 4.4*field(31, 6)+3.5*patches+2.4*pore+1.9*grain
    colour = 164.+mottling-14.*pits-17.*seam+5.2*salt_edge
    if belly:
        # The centre plane has an uninterrupted transverse scale. Sparse
        # form lines break up near the collectors, rather than a black grid.
        d = abs((y-.5)*5.62)
        boards = fall(d-1.216+.011*field(36, 91), .022)
        wash = fall(d-2.153+.074*field(21, 53), .194)
        runs = np.maximum(0., field(19, 193)+.5*patches)
        damp = (7.+3.2*runs)*wash+5.3*runs+16.*collectors
        damp += 22.*fall(edge, 1.56)*fall(d-1.645, .524)
        chalk = 5.5*np.maximum(0., field(48, 32)-.92)
        colour += 2.4*field(28, 61)-5.3*boards
        joint_relief = -.41*boards
    else:
        # UV islands stop short of the atlas midline. Both sides carry
        # streaks aligned to the physical formwork, at different densities.
        down = np.clip(((y*2.) % 1.-.055)/.89, 0., 1.)
        length = np.clip(.467+.174*field(137, 5), .165, .861)
        flow = np.maximum(0., field(933, 6)+.37*field(1861, 6))
        trickle = np.maximum(0., field(218, 4)+.3*patches-.29)
        joint_flow = fall(joint+.021*patches, .13)
        tail = np.exp(-np.maximum(0., down-.118)/length)
        damp = (12.+7.7*flow+5.7*trickle)*tail
        damp += (5.3+7.1*flow)*joint_flow+18.*collectors+9.*fall(edge, 1.64)
        salts = np.clip((flow-.492)*np.maximum(0., trickle+.54*joint_flow), 0., 1.25)
        chalk = 31.*salts*fall(down-.458+.024*patches, .254)
        colour += 3.1*field(464, 5)-6.3*fall(down-.879, .043)
        joint_relief = -.32*joint_flow
    rough = 207.+4.7*pore+3.*grain-.54*damp+.33*chalk
    relief = .199*grain+.43*pore-1.16*pits-2.24*seam+.73*salt_edge+joint_relief
    base = (colour-damp+chalk)[..., None]+np.array([.3, .5, -.7], dtype="f")
    return base, _normal(relief, .112), np.repeat(rough[..., None], 3, axis=2)


def _height(u, old):
    """C1 parabolic lead-ins at both original bearings, including their lands."""
    run = min(u-form._LEFT, form._RIGHT-u)
    if run <= form._SEAT+.0001:
        return old
    arc = form._curve(u)
    # Invert the old symmetric rise to retain its eased tangent at each end.
    q = .5*(1.-np.sqrt(max(0., 1.-arc)))
    if u < (form._RIGHT+form._LEFT)*.5:
        q = 1.-q
    groove = form._profile(u)[0][1]-6.4-form._RISE*arc
    return 6.4-seat._DROP*(1.-q)+_RISE*arc+groove


def _profiles(points):
    """Retain the diagonal haunch, chamfers and millimetre casting recesses."""
    atlas = {}
    u, d, z = points.T
    for station in np.unique(u):
        # ENU export rounds opposite faces independently. Keep both signed
        # columns so a rounding difference never splits the same arris.
        atlas[station] = {}
        for sign in (-1., 1.):
            keep = (u == station) & (d*sign > 0.)
            section = np.unique(np.column_stack((abs(d[keep]), z[keep])), axis=0)
            if len(section) != 7:
                raise ValueError("Unexpected transverse box section at "+str(station))
            bottom = section[0, 1]
            # Translate the four vertices of the lower arris as one. The top
            # three vertices, including the tie into the wing, remain exact.
            delta = bottom-_height(station, bottom)
            section[:4, 1] -= delta
            path = np.r_[0., np.cumsum(np.linalg.norm(np.diff(section, axis=0), axis=1))]
            for j, r in enumerate(section[:, 0]):
                atlas[station][sign*r] = (delta if j < 4 else 0., path[j]/path[-1])
    return atlas


def _rewrite(root, spec):
    # Keep all unselected index lines verbatim. In particular R62 stores
    # higher UV precision on the edge than a MeshBuilder re-export provides.
    src = (root/spec["obj_path"]).read_text("utf8")
    head, *groups = src.split("\nusemtl ")
    lines = head.splitlines()
    indices = {tag: [i for i, row in enumerate(lines) if row.startswith(tag)]
               for tag in ("v ", "vt ", "vn ")}
    p = np.array([list(map(float, lines[i].split()[1:])) for i in indices["v "]])*.01
    local = p.copy()
    local[:, :2] = (p[:, :2]-ST_CENTER)@np.array([FWD, RIGHT]).T
    local = local.round(4)
    transfer = {key: (new, width, count) for key, new, width, count in _FACES}
    moved, retained, extra = [], [], []
    for i, group in enumerate(groups):
        key, *rows = group.splitlines()
        refs = np.array([[list(map(int, word.split("/"))) for word in line.split()[1:]]
                         for line in rows], dtype=int)-1
        if key not in transfer:
            retained.append(refs)
            continue
        new, radius, count = transfer[key]
        xyz = local[refs[:, :, 0]]
        active = ((xyz[:, :, 0].min(1) > form._LEFT) &
                  (xyz[:, :, 0].max(1) < form._RIGHT) &
                  (abs(xyz[:, :, 1]).max(1) < radius))
        if active.sum() != count:
            raise ValueError("Unrecognised crossing faces on "+key)
        retained.append(refs[~active])
        moved.append((new, refs[active]))
        groups[i] = "\n".join([key]+[row for row, use in zip(rows, active) if not use])
        extra.append("\n".join([new]+[row for row, use in zip(rows, active) if use]))

    selected = np.concatenate([faces for _, faces in moved])
    other = np.concatenate(retained)
    for j, expected in enumerate((3, 3, 1)):
        pool = np.unique(selected[:, :, j])
        if len(pool) != len(selected)*expected or np.intersect1d(pool, other[:, :, j]).size:
            raise ValueError("Crossing no longer uses independent corner attributes")

    shape = _profiles(local[selected[:, :, 0].ravel()])
    if len(shape) != 124:
        raise ValueError("R32 form stations changed")
    changed = 0
    for new, faces in moved:
        for face in faces:
            for v, uv, _ in face:
                u, d, _ = local[v]
                dz, t = shape[u][d]
                if abs(dz) > .000005:
                    line = indices["v "][v]
                    height_cm = f"{(p[v, 2]-dz)*100.:.3f}"
                    p[v, 2] = float(height_cm)*.01
                    lines[line] = lines[line].rsplit(" ", 1)[0]+" "+height_cm
                    changed += 1
                x = (u-form._LEFT)/form._LENGTH
                y = (.5+d/5.62 if new == _BELLY else
                     (.0275 if d < 0. else .5275)+.445*t)
                lines[indices["vt "][uv]] = f"vt {x:.7f} {y:.7f}"
            a, b, c = p[face[:, 0]]
            n = np.cross(b-a, c-a)
            if np.linalg.norm(n) < 1.e-9 or len(set(face[:, 2])) != 1:
                raise ValueError("Invalid crossing triangle")
            n /= np.linalg.norm(n)
            lines[indices["vn "][face[0, 2]]] = "vn "+" ".join(f"{v:.7f}" for v in n)
    rel = "meshes/yizhuang_viaduct_r72_beamline.obj"
    result = "\nusemtl ".join(["\n".join(lines), *groups, *extra])+"\n"
    (root/rel).write_text(result, encoding="utf8", newline="\n")
    spec.update(obj_path=rel, materials=spec["materials"]+[key for key, _ in moved])
    return changed, {key: len(faces) for key, faces in moved}


def finish_beamline(scene, folder):
    """Keep actor, train, drain, pier and camera routes intact."""
    if scene.get("r72_beamline"):
        return
    if any(c["id"] == "BeamLine" for c in scene["cameras"]):
        raise ValueError("BeamLine camera conflict")
    root = Path(folder)
    spec = next(m for m in scene["custom_meshes"] if m["id"] == kit.BRIDGE)
    changed, counts = _rewrite(root, spec)
    if len(spec["materials"]) > 64 or set(counts) != {_WEB, _BELLY}:
        raise ValueError("Invalid crossing sections")
    for old, key, _, _ in _FACES:
        pier._bind(scene, root, key, scene["materials"][old], _weather(key == _BELLY))
    if kit.BRIDGE not in scene.setdefault("r72_meshes", []):
        scene["r72_meshes"].append(kit.BRIDGE)
    template = next(c for c in scene["cameras"] if c["id"] == "BeamJoint")
    scene["cameras"].append(dict(template, id="BeamLine",
        position_en_m=[*_xy(-121., -15.1), 0.], height_above_surface_m=2.21,
        bearing_deg=199., pitch_deg=10., hfov_deg=81.,
        description="Oblique view of the deepening web over Rongjing toward the station"))
    scene["r72_beamline"] = dict(mesh_id=kit.BRIDGE, supports_u_m=[form._LEFT, form._RIGHT],
        chord_rise_m=_RISE, nominal_midspan_belly_m=round(6.4-seat._DROP*.5+_RISE, 3),
        midspan_belly_m=round(6.4-seat._DROP*.5+_RISE+.009, 3),  # R32 mould groove
        recharted_triangles=counts, shifted_vertices=changed, measured=False)
