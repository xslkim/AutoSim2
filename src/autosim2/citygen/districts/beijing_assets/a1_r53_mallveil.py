"""A single family of solar-control coatings across the Han's Plaza LED bay.

S06 and S07 show an opposite facade in reflection across the sign. Keep
the real setback, convex tower, shop interiors, and every existing triangle.
Only the film and pane deflections change. No view is baked into the maps.
Dimensions and coating properties are visual estimates.
"""
from pathlib import Path

import numpy as np
from PIL import Image

from .a1_r13_mall import GLASS, _xy
from .a1_r15_station import _texture
from .a1_r22_mall import _ACTOR, _MAIN
from .a1_r42_podium import _BANDS, _BASIS
from .roads_streetscape import RJ_ORIGIN

_TOWER = "r53_veil_office"
_FILMS = ("r53_veil_silver", "r53_veil_clear", "r53_veil_blue", "r53_veil_opal")


def _pressure(u, v, amplitude, aspect, tilt, phase):
    """Slopes of a clamped pane plus a faint heat-treatment wave."""
    u, v = np.pi*u, np.pi*v
    nx = amplitude*np.sin(2*u)*np.sin(v)**2 + tilt
    ny = amplitude*aspect*np.sin(2*v)*np.sin(u)**2
    nx += .0016*np.cos(7*u+.3*v+phase)
    ny += .0012*np.sin(6*v+.4*u-phase)
    return 127.5*(1.+np.stack((nx, ny, np.sqrt(1.-nx*nx-ny*ny)), axis=2))


def _office():
    """Match 28 facets by 24 real floor levels, counted down from the top.

    Use the existing projecting sashes, metal jambs and rain fins. The
    spandrel terminates at the modelled 0.8 m horizontal return. Blinds
    and desk lighting follow lease widths, not a checkerboard of windows.
    """
    rng = np.random.default_rng(53041)
    h, w = 80, 40
    y, x = np.mgrid[:h, :w].astype("f")
    u, v = (x+.5)/w, (y+.5)/h
    rgb = np.empty((24*h, 28*w, 3), np.uint8)
    normals = np.empty_like(rgb)
    rough = np.empty(rgb.shape[:2], np.uint8)
    for j in range(24):
        end = 0
        for i in range(28):
            if i == end:
                end += int(rng.integers(2, 7))
                room = rng.uniform(-10., 8.)
                blind = rng.choice((0., 0., 0., .19, .27, .44, .74, .92))
                daylit = rng.random() < .32
                dye = rng.choice(((23, 21, 18), (31, 26, 16), (24, 27, 26)))
            # Desaturated backing retains the sky colour from the renderer.
            val = room+rng.uniform(-2., 2.)-5.*v+1.5*u
            pane = np.array([105., 141., 161.]) + val[..., None]
            pane[:17] = [83., 116., 136.] + (val[:17]*.39)[..., None]
            pane[2:3] += 10.
            pane[16:18] *= .72
            pane[18:26] *= .89
            if daylit:
                pane[21:23, 4:34] += [48., 37., 22.]
                pane[25:26, 12:28] += 18.
            if blind:
                k = int(18+blind*61+rng.uniform(-2, 2))
                pane[18:k, 1:-1] += dye
                pane[19:k:3, 1:-1] -= 4.
                pane[k:k+1, 1:-1] *= .84
            pane[:, :1] *= .73
            pane[-1:] *= .81
            # Slight bow of the 1.5 by 2.9 m vision light, mechanically
            # independent of the shallower spandrel behind the same rail.
            pressure = rng.uniform(.006, .011)*rng.choice((-1., 1.))
            ny = np.where(y < 17, (y+.5)/17, (y-16.5)/63)
            bow = np.where(y < 17, pressure*.37, pressure)
            normals_pane = _pressure(u, ny, bow, np.where(y < 17, 1.88, .516),
                                     rng.uniform(-.002, .002), rng.uniform(0., 6.28))
            gloss = np.full((h, w), rng.uniform(.061, .086), dtype="f")
            gloss[:17] += .039
            gloss[16:18] = .174
            gloss[:, :1] = .203
            sl = np.s_[j*h:(j+1)*h, i*w:(i+1)*w]
            rgb[sl] = np.rint(pane)
            normals[sl] = np.rint(normals_pane)
            rough[sl] = np.rint(gloss*255.)
    for pixels in (rgb, normals, rough):
        result = Image.fromarray(pixels).resize((1024, 2048), Image.Resampling.LANCZOS)
        # Limit filter undershoot along the narrow rough gasket boundary.
        yield np.clip(np.asarray(result), 15, 52) if pixels is rough else np.asarray(result)


def _coatings(scene, root):
    mats = scene["materials"]
    tex = {}
    for name, suffix, pixels in zip(("texture_id", "normal_texture_id", "roughness_texture_id"),
                                    ("base", "normal", "rough"), _office()):
        tex[name] = _texture(scene, root, _TOWER+"_"+suffix, pixels, srgb=suffix == "base")
    mats[_TOWER] = dict(mats[_MAIN], **tex, texture_tint_linear=[1., 1., 1.],
                        metallic=.678, specular=.788, roughness=.077)
    # Real transparent units need a stronger film than the opaque office
    # backing. Keep the shop displays legible through the lower lights.
    y, x = np.mgrid[:128, :128].astype("f")
    for i, (color, alpha, metal, rough, bow, tilt) in enumerate((
        ([.712, .807, .851], .624, .578, .068,  .008,  .0015),
        ([.739, .823, .861], .607, .587, .061, -.009, -.0017),
        ([.663, .771, .831], .631, .559, .076,  .011, -.0013),
        ([.703, .788, .828], .652, .565, .086, -.007,  .0011),
    )):
        n = _pressure((x+.5)/128., (y+.5)/128., bow, .72, tilt, i)
        tex_id = _texture(scene, root, _FILMS[i]+"_normal", n)
        mats[_FILMS[i]] = dict(mats[_BANDS[i]], base_color=color, opacity=alpha,
                               metallic=metal, roughness=rough, specular=.801,
                               normal_texture_id=tex_id)


def _separate(spec, root, tower):
    """Split only the two street planes. Preserve all source OBJ streams."""
    text = (root/spec["obj_path"]).read_text("utf8")
    head, *parts = text.split("\nusemtl ")
    groups = dict(part.split("\n", 1) for part in parts)
    if len(groups) != len(parts) or list(groups) != spec["materials"]:
        raise ValueError("Unexpected R53 source sections on "+spec["id"])
    pos = head.split("\nv ", 1)[1].split("\nvt ", 1)[0]
    xyz = np.fromstring(pos.replace("\nv ", " "), sep=" ").reshape(-1, 3)*.01
    xyz[:, :2] = (xyz[:, :2]-RJ_ORIGIN)@_BASIS
    mapping = ((_MAIN, _TOWER),) if tower else zip(_BANDS, _FILMS)
    count = 0
    for old, new in mapping:
        block = groups[old].strip()
        lines = block.splitlines()
        faces = np.fromstring(block[2:].replace("\nf ", " ").replace("/", " "),
                              dtype=np.int32, sep=" ").reshape(-1, 2, 3, 3)
        vi = faces[..., 0]-1
        if (len(lines) != 2*len(faces) or vi.min() < 0 or
                not np.array_equal(xyz[vi[:, 0, (0, 2)]], xyz[vi[:, 1, (0, 1)]])):
            raise ValueError("Expected paired curtain wall triangles on "+old)
        p = xyz[vi].reshape(-1, 6, 3)
        r = p[:, :, 1]
        if tower:
            # The rear of the tower shares _MAIN but is 29 m farther back.
            hit = (r.min(1) > 59.71) & (r.max(1) < 61.01)
        else:
            sign = np.max(abs(r-39.70), axis=1) < .001
            upper = (np.max(abs(r-41.19), axis=1) < .001) & (p[:, :, 2].min(1) > 10.50)
            hit = sign | upper
        if not hit.any() or new in groups:
            raise ValueError("Unexpected film split on "+old)
        mask = hit.repeat(2)
        groups[old] = "\n".join(row for row, active in zip(lines, mask) if not active)
        groups[new] = "\n".join(row for row, active in zip(lines, mask) if active)
        count += int(hit.sum())
    if count != (28 if tower else 27*9+17*6):
        raise ValueError(f"Unexpected number of R53 panes on {spec['id']}: {count}")
    slots = [k for k, faces in groups.items() if faces.strip()]
    if len(slots) > 64:
        raise ValueError("R53 curtain wall exceeds the material slot limit")
    path = f"meshes/{spec['id']}_r53_veil.obj"
    out = head+"".join(f"\nusemtl {k}\n{groups[k].rstrip()}" for k in slots)
    (root/path).write_text(out+"\n", encoding="utf8", newline="\n")
    spec.update(obj_path=path, materials=slots)
    return count


def finish_mallveil(scene, folder):
    """Retain both actors, separating Nanite shell and clear retail glass."""
    if scene.get("r53_mallveil"):
        return
    root = Path(folder)
    if any(c["id"] == "MallVeil" for c in scene["cameras"]):
        raise ValueError("Duplicate MallVeil camera")
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    if _ACTOR not in scene["nanite_meshes"] or GLASS in scene["nanite_meshes"]:
        raise ValueError("Unexpected mall shell/glass Nanite assignment")
    _coatings(scene, root)
    office = _separate(specs[_ACTOR], root, True)
    retail = _separate(specs[GLASS], root, False)
    for mid in (_ACTOR, GLASS):
        for slot in specs[mid]["materials"]:
            if scene["materials"][slot].get("translucent_glass", False) != (mid == GLASS):
                raise ValueError("Incompatible film section "+slot)
        if mid not in scene.setdefault("r53_meshes", []):
            scene["r53_meshes"].append(mid)
    ref = next(c for c in scene["cameras"] if c["id"] == "MallSurvey")
    scene["cameras"].append(dict(ref, id="MallVeil", focus_id=_ACTOR,
        position_en_m=[*_xy(47.775, -23.10), 0.], height_above_surface_m=11.52,
        bearing_deg=146.874, pitch_deg=7., hfov_deg=70.,
        description="Opposite upper-storey survey of both sides of the LED fascia"))
    scene["r53_mallveil"] = dict(office_facets=office, podium_panes=retail,
                                 added_triangles=0)
