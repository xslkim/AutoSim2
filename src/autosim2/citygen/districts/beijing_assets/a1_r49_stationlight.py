"""Rongjing A1 sign, silver-blue gallery and folded oxide screen.

A1 owns separate letter caps and returns. Only the Hongda curtain glazing,
its undertray and the pressed screen get a new finish. P02a, P02b and S10
constrain the daylight appearance. The maps below encode surface properties,
never a photographed view or an environment image.
"""
from pathlib import Path

import numpy as np

from . import a1_r33_letters as letters
from . import a1_r41_galleria as gallery
from . import a1_r45_stationfinish as oxide
from . import a1_r47_flank as flank
from .a1_r06_surfaces import _field
from .a1_r15_station import (
    FIN, FRAME, FWD, NAME, PANES, RIGHT, SHELL, ST_CENTER, WINDOW, _texture,
)
from .a1_r34_side import _WALL
from .a1_r36_fins import _COAT as _PORTAL

_UPPER = "r49_hongda_high_lights"
_CORNER = "r49_hongda_side_lights"
_TRAY = "r49_hongda_undertray"
_GLASS = (gallery._CLEAR, gallery._END, gallery._TOE, gallery._CAP, flank._PANE)
_PAD = .052


def _sign(mats):
    # Keep the R33 typeface, bevel, mounting rails and blue-grey folded sides.
    # The return catches skylight. The only luminous surface remains the
    # shallow opal cap; match its former low photopic output in neutral white.
    mats[NAME] = dict(mats[NAME], base_color=[.922, .951, .982], roughness=.384,
                      specular=.417, metallic=.038, emissive_strength=.042,
                      emissive_color=[.789, .89, .964])
    if letters.RETURN in mats and letters.EDGE in mats:
        mats[letters.RETURN] = dict(mats[letters.RETURN], base_color=[.315, .419, .539],
                                    roughness=.415, metallic=.379, specular=.449)
        mats[letters.EDGE] = dict(mats[letters.EDGE], base_color=[.663, .747, .813],
                                  roughness=.341, metallic=.448, specular=.521)


def _panels(scene, root):
    """16 shallow pressure bows. A whole pane gets one cell including its border."""
    rng = np.random.default_rng(49153)
    n = 256
    atlas = np.empty((4*n, 4*n, 3), dtype="f")
    y, x = np.mgrid[:n, :n].astype("f")
    def axis(t):
        return np.clip(((t+.5)/n-.5)/(.5-_PAD), -1., 1.)
    u, v = axis(x), axis(y)
    for i in range(16):
        # Deflections stay small. The edge seal constrains the long and
        # short dimensions differently. Shallow roller waves vary by sheet.
        a, b = rng.uniform(.009, .018), rng.uniform(.007, .012)
        du, dv = rng.uniform(-.008, .008, 2)
        phase = rng.uniform(-np.pi, np.pi)
        dx = du+a*u*(1.-v*v)+.0037*np.sin(4.*np.pi*u+.31*v+phase)
        dy = dv+b*v*(1.-u*u)+.0032*np.cos(6.*np.pi*v+.17*u+phase)
        normal = np.stack((dx, dy, np.sqrt(1.-dx*dx-dy*dy)), axis=2)
        row, col = divmod(i, 4)
        atlas[row*n:(row+1)*n, col*n:(col+1)*n] = 127.5*(1.+normal)
    tex = _texture(scene, root, "r49_igu_normal", atlas)
    mats = scene["materials"]
    # The top and sill reflect more than the visible stair flight. Keep the
    # narrow side faces dark enough for the inner rail to survive at a turn.
    for key, rgb, opacity, roughness, metal in (
        (flank._PANE,    [.787, .877, .929], .507, .078, .396),
        (gallery._CAP,   [.742, .836, .896], .546, .097, .377),
        (gallery._TOE,   [.679, .776, .848], .434, .131, .312),
        (gallery._CLEAR, [.723, .824, .882], .341, .092, .309),
        (gallery._END,   [.641, .738, .798], .266, .107, .237),
        (_CORNER,        [.611, .712, .77],  .343, .126, .244),
        (_UPPER,         [.679, .789, .862], .489, .115, .349),
    ):
        source = mats[key] if key in _GLASS else mats[WINDOW]
        mats[key] = dict(source, base_color=rgb, opacity=opacity,
                         normal_texture_id=tex, uv_scale=[1., 1.],
                         roughness=roughness, metallic=metal, specular=.79)


def _screen(scene, root):
    """A rolled shoulder on the existing R45 blade chart, with a satin heel."""
    rng = np.random.default_rng(49461)
    w, h, count = 1024, 2048, oxide._LANES
    phase = ((np.arange(w, dtype="f")[None, :]+.5)*count/w)
    lane = phase.astype(int)
    # The R45 material uses the central 79% of each lane to allow mip bleed.
    # Begin the rolled highlight just inside that chart, leaving the deeper
    # cheeks matte. Both narrow lips respond to the actual lighting direction.
    u = (phase-lane.astype("f")-.5)/.395
    z = oxide._BOTTOM+oxide._HEIGHT*(1.-(np.arange(h, dtype="f")[:, None]+.5)/h)

    def field(nx, ny):
        return _field(rng, w, h, nx, ny)

    grain = rng.standard_normal((h, w), dtype="f")
    wash = field(175, 13)
    sheet = field(42, 5)
    tint = rng.uniform(-1., 1., count).astype("f")[lane]
    pressure = rng.uniform(.88, 1.12, count).astype("f")[lane]
    radius = np.clip((abs(u)-.708)*3.58, 0., 1.)
    lip = radius*radius*(3.-2.*radius)
    shoulder = np.exp(-np.square((abs(u)-.879)/.115))
    foot = np.exp(-np.maximum(z-.765+.017*wash, 0.)*4.9)
    streaks = np.maximum(field(353, 15)-.81, 0.)
    splash = np.exp(-np.square((z-.945-.021*sheet)/.073))
    age = np.clip((z-2.85)/12., 0., 1.)
    dirt = 16.*foot+5.1*streaks
    for level in (4.076, 7.846, 8.8, 12.45, 15.62):
        dirt += 10.7*np.exp(-np.abs(z-level+.064)*8.4)*(.52+.5*streaks)
        dirt += 7.4*np.exp(-np.square((z-level)/.022))

    base = 8.*tint+4.85*sheet+1.48*grain+1.96*wash-dirt+3.5*age+4.6*splash
    polish = (9.8*lip+8.3*shoulder)*pressure
    rgb = np.stack((126.+base+.85*polish,
                    76.+.78*base+2.5*tint+polish+1.8*age,
                    64.+.65*base+polish+2.75*age+3.*foot), axis=2)
    # The horizontal tangent reverses around each real blade. A smooth
    # shoulder rolls the reflection around the corner without extra polygons.
    dy, dx = np.gradient(.23*grain+.58*wash-.056*dirt)
    nx = .355*u*lip*pressure+.017*sheet-.032*dx
    ny = .041*dy
    normal = np.stack((nx, ny, np.ones_like(nx)), axis=2)
    normal *= 127.5/np.linalg.norm(normal, axis=2, keepdims=True)
    rough = np.clip(.428-.042*tint+.014*grain+.036*wash+.0052*dirt
                    -.054*shoulder-.056*lip, .241, .823)
    maps = dict(texture_id=_texture(scene, root, "r49_oxide_rgb", rgb, True),
                normal_texture_id=_texture(scene, root, "r49_oxide_normal", normal+127.5),
                roughness_texture_id=_texture(scene, root, "r49_oxide_rough",
                                              np.repeat((255.*rough)[..., None], 3, axis=2)))
    mats = scene["materials"]
    for key, spec, metal in ((FIN, .55, .241), (_PORTAL, .39, .161)):
        mats[key] = dict(mats[key], **maps, specular=spec, metallic=metal)


def _write(root, spec, head, groups):
    if len(groups) > 64 or any(not section for section in groups.values()):
        raise ValueError(f"Invalid station sections on {spec['id']}")
    out = head+"".join(f"\nusemtl {key}\n{block.rstrip()}" for key, block in groups.items())
    path = f"meshes/{spec['id']}_r49_finish.obj"
    (root/path).write_text(out+"\n", encoding="utf8", newline="\n")
    spec.update(obj_path=path, materials=list(groups))


def _glazing(root, spec):
    """Assign UV cells to paired triangles. No duplicate or offset glass."""
    head, groups, positions = gallery._station_obj(root, spec)
    xyz, tail = head.split("\nvt ", 1)
    chart, normals = tail.split("\nvn ", 1)
    rows = chart.split("\nvt ")
    uv = np.fromstring(chart.replace("\nvt ", " "), sep=" ").reshape(-1, 2)
    used = np.zeros(len(rows), dtype=bool)
    counts = {}
    corners, upper = [], []
    for number, key in enumerate((*_GLASS, WINDOW)):
        source = groups[key].strip().splitlines()
        indices = oxide._indices(groups[key]).reshape(-1, 6, 3)
        remaining = []
        kept = 0
        for j, pane in enumerate(indices):
            p = positions[pane[:, 0]]
            lo, hi = p.min(0), p.max(0)
            pair = source[2*j:2*j+2]
            target = remaining
            if key == WINDOW:
                # Only high sidelights in the A1 return, above doors and ramp.
                if not (lo[0] > -60. and hi[0] < -42. and lo[1] > 10. and lo[2] > 7.8):
                    remaining.extend(pair)
                    continue
                target = upper
            elif key in (gallery._CAP, gallery._TOE) and hi[0]-lo[0] < .0001:
                target = corners
            ids = pane[:, 1]
            if len(np.unique(p, axis=0)) != 4 or used[ids].any():
                raise ValueError("Unrecognised Hongda insulated glass unit")
            used[ids] = True
            # Adjacent panes follow distinct curvature, with a phase shift
            # between transom, sill, vision strip and return.
            cell = (5*j+7*number+j//7) % 16
            tile = np.array((cell % 4, 3-cell//4))
            coords = (tile+_PAD+uv[ids]*(1.-2.*_PAD))/4.
            for i, (u, v) in zip(ids, coords):
                rows[i] = f"{u:.7f} {v:.7f}"
            target.extend(pair)
            kept += int(target is remaining)
        groups[key] = "\n".join(remaining)
        if kept:
            counts[key] = kept
    if len(upper) != 46 or len(corners) != 32:
        raise ValueError("Missing upper lights or glass corner rows")
    counts[_CORNER], counts[_UPPER] = len(corners)//2, len(upper)//2
    groups[_CORNER] = "\n".join(corners)
    groups[_UPPER] = "\n".join(upper)
    chart = "\nvt ".join(rows)
    _write(root, spec, xyz+"\nvt "+chart+"\nvn "+normals, groups)
    return counts


def _tray(scene, root, spec):
    """Satin underside only on exterior floors of projecting bays and stair."""
    key = "portal_metal_dark"
    head, groups, positions = gallery._station_obj(root, spec)
    ix = oxide._indices(groups[key])
    pts = positions[ix[:, :, 0]].round(4)
    u, d, z = pts.transpose(2, 0, 1)
    floor = np.where(u < -42., flank._NEW[2], np.interp(u, *zip(*gallery._FLIGHT)))
    # Six underside triangles and six front drip-edge triangles. The horizontal
    # shoe at pavement level, window caps, mullions and door frames stay as is.
    face = ((u.min(1) > -50.36) & (u.max(1) < -9.08) & (np.ptp(u, axis=1) > 3.)
            & (d.min(1) >= 10.66) & (d.max(1) == 13.62) & (z.max(1) > 4.)
            & (abs(z-floor).max(1) < .169) & (abs(z-floor).min(1) < .0001))
    if face.sum() != 12:
        raise ValueError("The R47 Hongda tray profile has changed")
    lines = groups[key].strip().splitlines()
    groups[key] = "\n".join(row for row, hit in zip(lines, face) if not hit)
    groups[_TRAY] = "\n".join(row for row, hit in zip(lines, face) if hit)
    mats = scene["materials"]
    mats[_TRAY] = dict(mats[FRAME], texture_tint_linear=[1.52, 1.63, 1.71],
                       metallic=.273, specular=.436)
    _write(root, spec, head, groups)
    return int(face.sum())


def _camera(scene):
    ref = next(c for c in scene["cameras"] if c["id"] == "StationCut")
    actor = next(a for a in scene["landmarks"] if a["mesh_id"] == SHELL)
    origin = np.asarray(ST_CENTER)+actor["position_en_m"][:2]
    eye = origin-77.12*np.asarray(FWD)-28.7*np.asarray(RIGHT)
    scene["cameras"].append(dict(ref, id="GlassReturn",
        position_en_m=[float(eye[0]), float(eye[1]), 0.], height_above_surface_m=2.28,
        bearing_deg=191.8, pitch_deg=15.5, hfov_deg=63., focus_id=SHELL,
        description="A1 channel letters, projecting glass and Hongda folded return"))


def finish_stationlight(scene, folder):
    """Station-only surface changes. Keep the global light rig and exposures."""
    if scene.get("r49_stationlight"):
        return
    if any(c["id"] == "GlassReturn" for c in scene["cameras"]):
        raise ValueError("Duplicate GlassReturn camera")
    root = Path(folder)
    specs = {m["id"]: m for m in scene["custom_meshes"]}
    targets = (SHELL, PANES, _WALL)
    private = {NAME, letters.EDGE, letters.RETURN, FIN, _PORTAL, *_GLASS}
    for name, spec in specs.items():
        if name not in targets and private.intersection(spec["materials"]):
            raise ValueError(f"Station finish unexpectedly shared with {name}")
    _sign(scene["materials"])
    _panels(scene, root)
    _screen(scene, root)
    panes = _glazing(root, specs[PANES])
    tray = _tray(scene, root, specs[SHELL])
    for key in targets:
        if set(specs[key]["materials"])-scene["materials"].keys():
            raise ValueError("Missing R49 station material")
        if key not in scene.setdefault("r49_meshes", []):
            scene["r49_meshes"].append(key)
    _camera(scene)
    scene["r49_stationlight"] = dict(
        panes=panes, undertray_triangles=tray, pressure_profiles=16, light_rig_changed=False)
