"""Refit the existing R14 hand loops of the four walking principals.

The R27 wrist warp turns a finger down by moving its centre but leaves the
last cross sections close to horizontal. Turn those same sections with the
phalanges instead. The elbow pivots, coat, watch, R32 motion and the fixed
poses holding phones and bags are unaffected.
"""

from collections import Counter
from pathlib import Path

import numpy as np

from .a1_r13_mall import _retain
from .a1_r27_costume import CAST, base, cut, tailor


# Size, finger flexion, hand yaw, glove slot and slight left/right extension.
# Dimensions below are millimetres in the unscaled R14 forearm. The actor
# already carries the character scale.
_POSE = {
    "North":     (1.00, .91,  .241, None,    (.125, .064)),
    "Companion": ( .94, .69, -.152, None,    (.044, .091)),
    "Commuter":  (1.04, 1.04, .131, cut.WEB, (.141, .086)),
    "Steps":     (1.05, .85, -.092, cut.TAN, (.113, .089)),
}


def _unit(v):
    return v / np.maximum(1.e-12, np.linalg.norm(v, axis=-1, keepdims=True))


def _ease(value, a, b):
    t = np.clip((value - a)/(b - a), 0., 1.)
    return t*t*(3.-2.*t)


def _fit(mb, slot, first, rings, accent=None, cloth=False):
    """Map a capped R14 loft back to its source indices, including UV splits.

    Every original face in this range keeps its vertex and UV indices. Join
    the shading normals *across* those UV splits. Preserve the actual UV seam
    along the little-finger side when laying out the R33 fabrics.
    """
    rows, n, _ = rings.shape
    end = first + 2*n*rows
    faces = mb._faces_by_mat[slot]
    raw = np.asarray(faces[first:end], dtype=int)
    labels = np.arange(n*rows).reshape(rows, n)
    nxt = np.roll(labels, -1, axis=1)
    panels = np.stack((labels[:-1], nxt[:-1], nxt[1:], labels[1:]), axis=-1)
    sides = panels[:, :, (0, 1, 2, 0, 2, 3)].reshape(-1, 3)
    caps = np.concatenate((
        np.column_stack((np.full(n, n*rows), nxt[0], labels[0])),
        np.column_stack((np.full(n, n*rows+1), labels[-1], nxt[-1])),
    ))
    if cloth:
        # R12 winds its cloth caps starting one panel before the UV seam.
        caps = np.roll(caps.reshape(2, n, 3), 1, axis=1).reshape(-1, 3)
    grid = np.vstack((sides, caps))
    if grid.shape != raw.shape[:2]:
        raise ValueError(f"Unexpected hand sections on {mb.name}/{slot}")
    old = np.asarray(mb._verts)[raw[:, :, 0]-1]
    source = np.empty((n*rows+2, 3))
    source[grid] = old
    if not np.allclose(source[grid], old, atol=1.e-7):
        raise ValueError(f"Unexpected hand topology on {mb.name}/{slot}")
    centres = rings.mean(axis=1)
    xyz = np.vstack((rings.reshape(-1, 3), centres[[0, -1]]))*.001
    # Smooth each cross section using its two geometric tangents. Normalise
    # on both sides of a joint before averaging, so short distal segments
    # carry as much weight as the longer proximal ones.
    radial = np.roll(rings, -1, axis=1)-np.roll(rings, 1, axis=1)
    step = _unit(np.diff(rings, axis=0))
    along = np.vstack((step[:1], step[:-1]+step[1:], step[-1:]))
    normals = _unit(np.cross(radial, along))
    axis = _unit(np.diff(centres, axis=0))
    normals[0] = _unit(normals[0]-.49*axis[0])
    normals[-1] = _unit(normals[-1]+.31*axis[-1])
    if rows == 8 and n == 10:
        # Blend the proximal knuckles with the back of the hand, including
        # the webs between adjacent fingers. Keep the creases at the sides.
        dorsal = _unit(rings[-1, 2:4].mean(0)-centres[-1])*np.sign(centres[-1, 1])
        strength = np.maximum(0., normals[-3:] @ dorsal)
        strength *= np.array([.05, .61, .86])[:, None]
        normals[-3:] = _unit(normals[-3:] + strength[:, :, None]*dorsal)
    normals = np.vstack((normals.reshape(-1, 3), -axis[0], axis[-1]))
    n0 = len(mb._normals)+1
    mb._normals.extend(map(tuple, normals.tolist()))
    for i, j in zip(raw[:, :, 0].ravel(), grid.ravel()):
        mb._verts[i-1] = tuple(xyz[j].tolist())
    distance = np.r_[0., np.cumsum(np.linalg.norm(np.diff(centres, axis=0), axis=1))]
    circumference = np.linalg.norm(np.roll(rings, 1, axis=1)-rings, axis=2).sum(1).mean()
    for i, (tri, ids) in enumerate(zip(raw, grid)):
        # The R14 shell used a new 3 m chart for each tiny triangle. Carry
        # a continuous weave along each finger, with planar charts on caps.
        if i < len(sides):
            columns = ids % n
            if columns.max()-columns.min() > 1:
                columns = np.where(columns == 0, n, columns)
            chart = np.column_stack((columns*circumference/n, distance[ids//n]))
        else:
            chart = xyz[ids, :2]*1000.
        for t, pt in zip(tri[:, 1], chart):
            mb._uvs[t-1] = tuple((pt/146.+.12).tolist())
        faces[first+i] = tuple((int(v), int(t), int(n0+k)) for (v,t,_), k in zip(tri, ids))
    if accent is not None:
        # A continuous back-of-hand panel. Reassign original triangles,
        # never layer a second shell on top of the fingers.
        sign, mask = accent
        offset = 0 if sign > 0 else n//2
        mask.extend(first+i for i in range(len(sides))
                    if offset < (i//2) % n < offset+n//2-1)
    return end


class _Hand:
    def __init__(self, look, sign):
        self.w, curl, turn, self.glove, rolls = _POSE[look]
        self.roll = rolls[0 if sign > 0 else 1]
        self.d = sign
        self.curl = curl + sign*.053
        self.turn = turn + sign*.057

    def _wrist(self, r):
        x, y, z = np.moveaxis(r, -1, 0)
        # Centre the wrist in the existing knitted roll, then gradually
        # rotate the palm. No extra bone or change of animated transforms.
        z = -267. + (z+267.) * (.97 if self.w < 1. else 1.)
        q = _ease(-z, 276., 352.)
        a = self.turn*q
        y = y-21. + 4.*q
        # Ease the hand away from the trouser leg on the R32 backswing.
        # The R08 rig has no roll channel. Pivot just inside the cuff.
        r = self.roll*_ease(-z, 266., 299.)
        v = x*np.sin(a)+y*np.cos(a)
        return np.stack((x*np.cos(a)-y*np.sin(a),
                         self.d*(21.+v*np.cos(r)-(z+269.)*np.sin(r)),
                         (z+269.)*np.cos(r)+v*np.sin(r)-269.), axis=-1)

    def _profile(self, n, power=1.):
        a = np.arange(n)*(self.d*2.*np.pi/n)
        v = np.array([np.cos(a), np.sin(a)])
        return np.sign(v)*abs(v)**power

    def palm(self):
        u, v = self._profile(18, .84)
        rows = []
        for i, (h, cx, cy, rx, ry) in enumerate((
            (356., 3., 21., 35., 7.8), (346., 4., 23., 42., 14.),
            (327., 4., 23., 43., 18.), (304., 3., 21., 38., 21.),
            (277., 1., 21., 29., 19.), (250., 1., 21., 30., 21.),
        )):
            x = cx + self.w*rx*u
            y = cy + self.w*ry*v
            z = np.full_like(u, -h)
            if i < 3:
                # Arch across the metacarpals. Stagger the small knuckles,
                # with the little finger rooting higher than the index.
                z += (1.-i*.37)*(6.*u*u - 2.5*u)
                y += np.maximum(0., v)*(1.6*np.cos((x-14.)*.304) - 2.4*u*u)
            if i in (2, 3):
                y -= 3.8*np.maximum(u, 0.)*np.maximum(-v, 0.)
            rows.append(np.stack((x, y, z), axis=-1))
        return self._wrist(np.asarray(rows))

    def finger(self, k):
        # Carry the original eight loops along a bent centre line. The
        # distal section is perpendicular to the tangent, so fingertips
        # keep their pads even at the strongest bend.
        f = np.array([0., .211, .397, .492, .677, .784, .939, 1.])
        angle = self.curl*np.radians(
            (15.-2.4*k) + (27.-2.2*k)*_ease(f,.22,.535)
            + (32.-3.1*k)*_ease(f,.55,.805))
        radius = (8.87, 9.67, 9.96, 9.41)[k] * self.w * (1.044 if self.glove else 1.)
        length = (64., 80., 87., 79.)[k]
        tangent = np.stack((np.full_like(f, (k-1.35)*.009), -np.sin(angle), -np.cos(angle)), axis=-1)
        base_point = (4.+(k-1.5)*20.2*self.w, (20., 23., 24., 21.)[k], (-333., -338., -339., -337.)[k])
        path = _unit(tangent[1:]+tangent[:-1])*np.diff(f)[:, None]*length
        centres = base_point + np.vstack((np.zeros(3), np.cumsum(path, axis=0)))
        centres[:, 1] += 2.6*(1.-_ease(f, .14, .47))
        size = radius*np.array([1.075, 1.015, 1.036, .93, .947, .874, .772, .414])
        u, v = self._profile(10, .944)
        rings = []
        for centre, a, r in zip(centres, angle, size):
            dy = r*(v-.072*(v<0.))
            rings.append(centre + np.stack((r*u, dy*np.cos(a), -dy*np.sin(a)), axis=-1))
        finger = self._wrist(np.asarray(rings)[::-1])
        if self.glove:
            return finger, None
        # Nail beds track the taper and pitch of the actual distal pads.
        # Seat both long edges inside the skin at every row.
        u, v = self._profile(8)
        nails = []
        for q, span in ((.969,.22), (.942,.82), (.879,1.), (.815,.81), (.786,.27)):
            centre = np.array([np.interp(q, f, row) for row in centres.T])
            a = np.interp(q, f, angle)
            r = np.interp(q, f, size)
            dx = r*span*.667*u
            dy = r*(.928*np.sqrt(1.-(dx/r)**2) + .161*span*v)
            nails.append(centre + np.stack((dx, dy*np.cos(a), -dy*np.sin(a)), axis=-1))
        return finger, self._wrist(np.asarray(nails))

    def thumb(self):
        # Oblique thumb, separate from the proximal index instead of pointing
        # forward like a hook. The base is buried within the thenar pad.
        centres = np.array(((49., -10., -368.), (50., -8., -363.),
                            (50., -3., -350.), (47., 3., -337.),
                            (36., 12., -317.), (21., 18., -301.)))
        centres[:, 0] *= self.w
        centres[:3, 1] -= 8.*(self.curl-.78)
        axis = _unit(np.gradient(centres, axis=0))
        across = _unit(np.cross(axis, (1., 0., 0.)))
        radial = np.cross(across, axis)
        u, v = self._profile(12)
        rings = []
        for i, r in enumerate((5.2, 9.4, 10.4, 12.3, 16.2, 13.5)):
            delta = u[:, None]*radial[i] + v[:, None]*across[i]
            rings.append(centres[i] + r*self.w*delta)
        return self._wrist(np.asarray(rings))

    def cuff(self):
        u, v = self._profile(28, .94)
        rings = []
        for i, (z, rx, ry) in enumerate(((-282., 32., 25.), (-278., 35., 28.),
                                         (-267., 36., 32.), (-258., 38., 35.))):
            fold = (1.-i*.26)*np.sin(4.*u+1.32*v)
            rings.append(np.stack((2.+u*(rx+1.13*fold), self.d*(21.+v*(ry+fold)),
                                   z+fold*1.5+.9*u), axis=-1))
        return np.asarray(rings)

    def refit(self, mb, style, panel):
        cuff = self.glove or (cut.WEB if style == 0 else cut.TAN)
        slot = self.glove or f"r14_skin_{style}"
        # R27 merged the gloved hands into the cuff material, after the
        # original sleeve hem and before the 224-face roll and 88-face tab.
        count = len(mb._faces_by_mat[cuff])
        start = count-312-1000 if self.glove else 0
        patch = []
        mask = (self.d, patch) if self.glove else None
        index = _fit(mb, slot, start, self.palm(), mask)
        for k in range(4):
            finger, nail = self.finger(k)
            index = _fit(mb, slot, index, finger, mask)
            if nail is not None:
                _fit(mb, f"r14_nail_{style}", k*80, nail)
        _fit(mb, slot, index, self.thumb(), mask)
        _fit(mb, cuff, count-312, self.cuff(), cloth=True)
        if patch:
            faces = mb._faces_by_mat[slot]
            selected = set(patch)
            mb._faces_by_mat[panel] = [faces[i] for i in patch]
            mb._faces_by_mat[slot] = [face for i, face in enumerate(faces) if i not in selected]
        tailor._compact(mb)


def finish_hands(scene, folder):
    """Keep all transforms and the original R27 mesh and material bindings."""
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    actors = {a["id"]: a for a in scene["props"]}
    mats = scene["materials"]
    uses = Counter(a["mesh_id"] for a in actors.values())
    for w in scene["r08_walkers"]:
        look = CAST.get(w["id"])
        if not look or not w.get("r32_gait") or w.get("r21_cross"):
            continue
        for side, sign in (("l", 1), ("r", -1)):
            actor = actors[w["id"]+"_lower_"+side]
            key = actor["mesh_id"]
            spec = specs[key]
            rel = f"meshes/R35_{look}_lower_{side}.obj"
            if spec["obj_path"] == rel:
                continue
            if uses[key] != 1 or key != f"R27_{look}_lower_{side}":
                raise ValueError(f"Unexpected shared hand mesh {key}")
            mb = base.MeshBuilder(key)
            _retain(mb, (root/spec["obj_path"]).read_text(encoding="utf8"), Counter())
            hand = _Hand(look, sign)
            panel = f"r35_{look.lower()}_back"
            if hand.glove:
                target = actor["material_overrides"][hand.glove]
                original = mats[target]
                tint = np.asarray(original["texture_tint_linear"])
                mats[panel] = dict(original, texture_tint_linear=(tint*1.44).tolist())
            hand.refit(mb, w["style"], panel)
            if not set(actor["material_overrides"]) <= set(mb.materials_used) <= mats.keys():
                raise ValueError(f"Invalid R35 material map on {key}")
            mb.export_obj(root/rel)
            spec.update(obj_path=rel, materials=mb.materials_used)
            scene.setdefault("r35_meshes", []).append(key)
