"""R51 station-side corner of the Han's Plaza podium.

P01 and P05b show a continuous blue-silver curtain above a pale enclosure.
S01, S02, S04 and S06 distinguish the signed front from the pale metal
return. R28 approximated that return with a step. Retain the footprint,
its doors and the distant ribbon windows. The nearer glazed bays and the
depths of the service liners are estimates. No view is painted onto glass.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r28_return as wing
from . import a1_r42_podium as podium
from .a1_r09_storefront import _Face
from .a1_r13_mall import GLASS, SEAM, _xy, _panel, _retain
from .a1_r15_station import _texture
from .roads_streetscape import RJ_BRG, RJ_ORIGIN

_CUT = 12                       # of the 52 existing station-side bays
_PITCH = (wing._Y1-wing._Y0)/52
_TURN = wing._Y0+_CUT*_PITCH
_SILL = "r51_shadow_tray"
_BLIND = "r51_roller_screen"
_PORCELAIN = "r51_enclosure"
_CHALK = "r51_access_panel"
_OPAL = "r51_spandrel"
_DARK = podium._MATTE
_METAL = podium._WASH
_GLINT = podium._EDGE
_GLASS = ("r51_insulated", "r51_sky", "r51_lowiron", "r51_splice", "r51_tall")


def _finishes(scene, root):
    mats = scene["materials"]
    for key, rgb, metal, rough in (
        (_SILL, [.181, .237, .273], .194, .468),
        (_BLIND, [.463, .487, .478], .116, .523),
        (_OPAL, [.322, .414, .477], .354, .295),
        (_PORCELAIN, [.822, .848, .857], .113, .404),
        (_CHALK, [.751, .783, .812], .239, .307),
    ):
        mats[key] = dict(mats[SEAM], base_color=rgb, roughness=rough, metallic=metal,
                         emissive_strength=0., specular=.454)

    # Modulate the actual reflected scene through small smooth differences
    # in insulated unit pressure and a restrained machine-wave component.
    y, x = np.mgrid[:256, :256].astype("f")
    u, v = np.pi*(x+.5)/256., np.pi*(y+.5)/256.
    for i, (rgb, opacity, metal, rough, bow, tilt) in enumerate((
        ([.722, .825, .878], .623, .518, .078, .016, -.0023),
        ([.759, .864, .915], .658, .556, .062, -.011, .0027),
        ([.747, .833, .865], .594, .509, .086, .013, -.0036),
        ([.637, .752, .828], .652, .543, .092, -.017, .0016),
        ([.676, .797, .863], .549, .487, .075, .014, .0031),
    )):
        nx = tilt+bow*np.sin(2*u)*np.sin(v)**2+.0031*np.cos(8*u+.4*v+i)
        ny = .93*bow*np.sin(2*v)*np.sin(u)**2+.0037*np.sin(6*v+u-i)
        n = np.stack((nx, ny, np.sqrt(1.-nx*nx-ny*ny)), axis=2)
        tex = _texture(scene, root, _GLASS[i]+"_n", 127.5*(1.+n))
        mats[_GLASS[i]] = dict(mats[podium._BANDS[i]], base_color=rgb,
            opacity=opacity, metallic=metal, roughness=rough, specular=.803,
            normal_texture_id=tex, uv_scale=[1., 1.])


class _OldWall(_Face):
    """Match only the short return and the facing end of the long run."""

    def box(self, t, d, z, length, depth, height, material, underside=False):
        # Keep the existing continuous cover strips, tall end posts, canopy,
        # display cases, entrances and projecting sill extrusions.
        if z >= 4.76 and length < 2. and height < 12. and (not self.side or t < _TURN-.001):
            super().box(t, d, z, length, depth, height, material, underside)


def _legacy():
    """Remove by exact source-material vertices, not world-space bounds."""
    old = MeshBuilder()
    wing._facade(_OldWall(old, _xy, RJ_BRG, wing._X1, True), wing._Y0, 52, _PITCH)
    wing._facade(_OldWall(old, _xy, RJ_BRG, wing._Y0), 93.57, 7, (wing._X1-93.57)/7., True)
    verts = [None]+[f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in old._verts]
    return Counter((key, *(verts[v] for v, _, _ in face))
                   for key, group in old._faces_by_mat.items() for face in group)


def _recoat(mesh):
    """Keep the R13 signed corner and change only its R42 pane films."""
    xy = (np.asarray(mesh._verts)[:, :2]-RJ_ORIGIN)@podium._BASIS
    count = 0
    for i, key in enumerate(podium._BANDS):
        faces = mesh._faces_by_mat[key]
        ijk = np.asarray(faces)[:, :, 0]-1
        p = xy[ijk].reshape(-1, 6, 2)
        s, r = p.transpose(2, 0, 1)
        # The 11 bays below the end of the sign and 6 bays returning
        # around its corner. No hidden lights behind the R22 skin.
        front = (s.min(1) > 79.8) & (abs(r-41.19).max(1) < .001)
        side = (abs(s-93.).max(1) < .001) & (r.max(1) < 48.40)
        selected = np.repeat(front | side, 2)
        mesh._faces_by_mat[key] = [face for face, hit in zip(faces, selected) if not hit]
        mesh._faces_by_mat.setdefault(_GLASS[i], []).extend(
            face for face, hit in zip(faces, selected) if hit)
        count += int(selected.sum())//2
    if count != (11+6)*9:
        raise ValueError(f"Unexpected station corner glazing count {count}")
    return count


def _wall(solid, glass, line, side, left, right, cols, zone):
    """Recessed shadow boxes, outer IGUs and narrow folded perimeter beads."""
    f = _Face(solid, _xy, RJ_BRG, line, side)
    g = _Face(glass, _xy, RJ_BRG, line, side)
    grid = np.linspace(left, right, cols+1)
    low = 5.145 if zone == 2 else 4.795
    runs = ((low, 10.729, 4), (10.921, 15.809, 3), (16.002, 20.545, 3))
    mid, width = .5*(left+right), right-left
    # An independent rail closes the extra reveal on the inner return.
    # Its old metalwork and soffit are retained behind this double skin.
    if zone == 2:
        for bottom, top in ((5.065, low), (10.729, 10.921),
                            (15.809, 16.002), (20.545, 20.741)):
            f.box(mid, .207, bottom, width, .492, top-bottom, _METAL, True)
            f.box(mid, -.046, bottom+.018, width-.016, .027, .027, _GLINT, True)
        f.box(left-.042, .311, low, .094, .696, 20.744-low, _METAL, True)
        f.box(left-.038, -.051, low, .041, .036, 20.714-low, _GLINT, True)

    for floor, (bottom, top, count) in enumerate(runs):
        # Independent drainage cavities, continuous metal behind each
        # assembly. Keep the R28 horizontal flashings outside the glazing.
        f.box(mid, .323, bottom, width, .039, top-bottom, _SILL, True)
        f.box(mid, .213, bottom, width, .196, .079, _DARK, True)
        f.box(mid, .122, top-.063, width, .214, .063, _DARK, True)
        for i, t in enumerate(grid):
            main = i in (0, cols) or (i+zone) % 4 == 1
            w = .057 if main else .038
            f.box(t, .123, bottom, w, .286, top-bottom, _DARK, True)
            f.box(t, -.029, bottom, w-.019, .023, top-bottom, _METAL, True)
            if main:
                f.box(t-.009, -.043, bottom, .012, .013, top-bottom, _GLINT, True)
        bands = np.linspace(bottom+.039, top-.036, count+1)
        for z in bands:
            f.box(mid, .036, z-.014, width, .099, .028, _DARK, True)
            f.box(mid, -.017, z+.001, width-.036, .011, .012, _METAL, True)
        for i, (a, b) in enumerate(zip(grid, grid[1:])):
            t = .5*(a+b)
            pitch = b-a
            # Rollers at different settings sit behind the top rail.
            f.box(t, .222, top-.534, pitch-.058, .045, .502, _OPAL, True)
            if (i//2+floor*3+zone) % 5 == 1:
                h = (1.267, 1.871, 1.12)[(i//2+floor+zone) % 3]
                f.box(t, .177, top-.225-h, pitch-.11, .021, h, _BLIND, True)
                f.box(t, .176, top-.257-h, pitch-.103, .041, .032, _METAL, True)
            if i % 3 == 1:
                f.box(t, .26, bottom+.076, pitch-.086, .064, .362, _OPAL, True)
            for j, (lo, hi) in enumerate(zip(bands, bands[1:])):
                variant = (0, 2, 1, 0, 0, 2, 1, 0, 4)[(i//2+3*floor+zone) % 9]
                if (11*i+5*j+floor+3*zone) % 17 == 3:
                    variant = 3
                _panel(g, t, 0., lo+.013, pitch-.031, hi-lo-.026, _GLASS[variant])
    return sum(run[-1] for run in runs)*cols


def _sill(f, start, end, top, depth):
    """A continuous folded head, a recessed drip and short panel divisions."""
    span = end-start
    n = round(span/1.24)
    t = .5*(start+end)
    f.box(t, depth+.049, top-.156, span, .161, .115, _DARK, True)
    f.box(t, depth-.057, top-.094, span+.041, .086, .11, _METAL, True)
    f.box(t, depth-.107, top-.014, span+.055, .025, .037, _GLINT, True)
    for i in range(n):
        f.box(start+(i+.5)*span/n, depth-.033, top-.182, span/n-.014, .102, .033,
              _CHALK, True)


def _enclosure(solid):
    """Near-side service panels under the canopy. Keep the paired doors clear."""
    f = _Face(solid, _xy, RJ_BRG, wing._Y0)
    # First two R28 bays have their own door pulls. Preserve the end pier
    # and stay below the existing canopy and its strip lights.
    a, b = 96.506, 103.476
    span, t = b-a, (a+b)*.5
    f.box(t, -.388, .214, span, .099, 3.982, _DARK, True)
    f.box(t, -.451, .209, span+.036, .178, .177, _METAL, True)
    _sill(f, a, b, 4.218, -.527)
    for x in (a+.036, b-.036):
        f.box(x, -.097, .301, .078, .816, 3.873, _CHALK, True)
    pitch = (span-.162)/6
    for i in range(6):
        x = a+.081+(i+.5)*pitch
        for z, h in ((.399, 2.451), (2.869, 1.147)):
            f.box(x, -.466, z, pitch-.017, .063, h,
                  _CHALK if i in (1, 2) and z < 1. else _PORCELAIN, True)
        if i in (1, 2):
            hand = 1 if i == 1 else -1
            f.box(x, -.503, 2.161, pitch-.183, .038, .431, _DARK, True)
            for j in range(6):
                f.box(x, -.535, 2.179+.065*j, pitch-.232, .071, .028, _METAL, True)
            f.box(x+hand*.426, -.514, 1.126, .063, .042, .183, _DARK, True)
            f.box(x+hand*.436, -.549, 1.156, .024, .033, .147, _GLINT, True)
        elif i in (4, 5):
            f.box(x, -.502, .623, pitch-.175, .037, .476, _METAL, True)
            for j in range(7):
                f.box(x, -.531, .648+.061*j, pitch-.213, .055, .033, _CHALK, True)
    # The R09 pale wrap beneath the actual plaza name is still present.
    # Give its existing doorway a proper reveal, without closing the gap.
    f = _Face(solid, _xy, RJ_BRG, 41.45)
    _sill(f, 80.012, 92.367, 3.994, -.157)
    for x, hand in ((84.903, -1.), (87.497, 1.)):
        f.box(x, -.094, .213, .078, .144, 2.547, _DARK, True)
        f.box(x+hand*.027, -.17, .239, .023, .026, 2.48, _METAL, True)
        f.box(86.2+hand*.118, -.122, .983, .039, .046, .745, _METAL, True)
        for z in (.989, 1.673):
            f.box(86.2+hand*.118, -.079, z, .046, .065, .054, _GLINT, True)
    for i in range(1, 10):
        if i == 5:
            continue
        x = 79.8+1.28*i
        f.box(x, -.061, .315, .014, .044, 3.481, _METAL, True)
    f.box(86.2, -.828, 2.795, 3.138, .046, .112, _METAL, True)
    f.box(86.2, -.857, 2.876, 3.173, .027, .042, _GLINT, True)


def _camera(scene):
    ref = next(c for c in scene["cameras"] if c["id"] == "A1Crosshead")
    scene["cameras"].append(dict(ref, id="PierGlass",
        position_en_m=[*_xy(150.84, -6.36), 0.], height_above_surface_m=2.55,
        bearing_deg=181.6, pitch_deg=3.25, hfov_deg=74.6, focus_id="R14_Hans",
        description="Across the junction past the girder pier to the signed commercial return"))


def finish_pierglass(scene, folder):
    """Use the existing opaque and translucent actors. No new footprint."""
    if scene.get("r51_pierglass"):
        return
    if any(c["id"] == "PierGlass" for c in scene["cameras"]):
        raise ValueError("Duplicate PierGlass camera")
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    solid, glass = MeshBuilder(wing.NAME), MeshBuilder(GLASS)
    keys = _legacy()
    removed = sum(keys.values())
    _retain(solid, (root/specs[wing.NAME]["obj_path"]).read_text("utf8"), keys)
    if not removed or any(keys.values()):
        raise ValueError("The station-facing R28 window sections changed")
    _retain(glass, (root/specs[GLASS]["obj_path"]).read_text("utf8"), Counter())
    _finishes(scene, root)
    films = _recoat(glass)

    # Close the two corners on the existing podium step. The 64.285 joint
    # corresponds to the existing termination of R22's first ribbon window.
    joint = 41.19+6*(58.-41.19)/14.
    joint += (77.-joint)*10/18
    panels = (
        _wall(solid, glass, wing._X1+.191, True, 76.961, _TURN-.04, _CUT, 0),
        _wall(solid, glass, wing._Y0-.191, False, 94.148, 103.82, 7, 1),
        _wall(solid, glass, 94.12, True, joint+.09, 76.903, 8, 2),
    )
    _enclosure(solid)
    for mesh in (solid, glass):
        slots = mesh.materials_used
        if not slots or len(slots) > 64 or any(not faces for faces in mesh._faces_by_mat.values()):
            raise ValueError("Empty or excessive material sections on "+mesh.name)
        if any(scene["materials"][k]["translucent_glass"] != (mesh is glass) for k in slots):
            raise ValueError("Mixed translucent and opaque podium sections")
        if (mesh.name in scene["nanite_meshes"]) != (mesh is solid):
            raise ValueError("Unexpected Nanite registration on "+mesh.name)
        rel = f"meshes/{mesh.name}_r51_pier.obj"
        mesh.export_obj(root/rel)
        specs[mesh.name].update(obj_path=rel, materials=slots)
        if mesh.name not in scene.setdefault("r51_meshes", []):
            scene["r51_meshes"].append(mesh.name)
    _camera(scene)
    scene["r51_pierglass"] = dict(original_corner_igus=films, new_igus=sum(panels),
        wing_panels=list(panels), removed_triangles=removed,
        foreground_actors_changed=False)
