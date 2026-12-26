"""North-side yards along Rongjing East Street, beyond the pavement.

S08/S09 and P05b constrain the open road axis and setback. The showroom
return follows the existing R11 shell. Yard boundaries, low outbuildings
and winter planting are inferred, with no panorama pixels in the assets.
"""
from math import atan2, degrees, hypot
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_greenery import _evergreen
from .a1_r11_showroom import _Street
from .a1_r15_district import far_tree
from .a1_r18_skyline import _Frame
from .a1_r25_citywall import _Face
from .a1_r39_backdrop import _plant
from .roads_streetscape import RJ_BRG, RJ_ORIGIN, _line_point

_PALE, _DARK = "r28_panel", "portal_metal_dark"
_SILL, _LIME = "r16_basalt", "r16_limestone"
_TIN, _CHROME = "r22_hans_flash", "metal_silver_clad"
_SEAM, _WARM = "igu_spacer_silver", "r39_baked_enamel"
_STRIP = "r23_workshop_glass"


def _yard(frame, a, b, back, front, z=.126):
    """Low foundation and a fine stone nosing at the path end."""
    box = frame.box
    c = (a+b)*.5
    box(c, (back+front)*.5, -.071, b-a, front-back, z+.071, "sidewalk_paver")
    box(c, front-.102, z-.028, b-a-.05, .22, .047, "curb_granite")


def _wall(frame, a, b, r, style=0):
    """Short lengths end at an opening. Alternate solid and open bays."""
    box = frame.box
    center = (a+b)*.5
    bays = max(2, round((b-a)/4.21))
    step = (b-a)/bays
    base = .461 if style == 1 else .593
    head = (1.92, 1.63, 1.837)[style]
    stone = (_LIME, _PALE, _SILL)[style]
    box(center, r, .098, b-a, .321, base-.098, _SILL)
    box(center, r, base, b-a, .384, .082, _TIN)
    for i in range(bays+1):
        t = a+i*step
        wide = i in (0, bays)
        h = head + (.267 if wide else .041)
        w = .479 if wide else .236
        box(t, r, .116, w, w+.217, h-.116, stone)
        box(t, r, h, w+.074, w+.29, .077, _TIN)
        if wide:
            box(t, r, h+.077, w-.144, w-.028, .086, "r09_mall_opal")
        if not i:
            continue
        mid = t-step*.5
        if style != 1 and (i+style) % 5 in (1, 2):
            box(mid, r, base+.075, step-.142, .203, head-base-.204, stone)
            box(mid, r, head-.13, step-.194, .268, .075, _TIN)
            box(mid, r+.105, base+.226, step-.369, .034, .113, _SEAM)
        else:
            # Horizontal rails pick up the low winter sun above dark infill.
            for j, level in enumerate((base+.126, head-.213, head-.084)):
                box(mid, r, level, step-.071, .081, .063, _TIN if j==2 else _DARK)
            count = 13 if style == 1 else 9
            for k in range(1, count):
                box(t-step*k/count, r, base+.102, .045, .059, head-base-.142, _DARK)


def _hall(mb, s, r, length, width, height, index):
    """Low workshop with loading leaves, tall strips and a setback plant."""
    f = _Frame(mb, s, r, RJ_BRG)
    box = f.box
    cladding = (_LIME, _PALE, _PALE)[index]
    box(0, 0, .106, length+.11, width+.11, .572, _SILL)
    box(0, 0, .678, length, width, height-.678, cladding)
    box(0, 0, height, length+.284, width+.276, .188, _TIN)
    box(0, 0, height+.188, length-.61, width-.658, .317, _SEAM)
    _plant(f, -.20*length, -.153*width, height+.507,
           .355*length, .316*width, 1.732+index*.296, cladding,
           ((1.13, .333), (-1.119, .446)) if index != 1 else ())
    # The continuous high-level band returns on both narrow ends. The
    # two street directions see different combinations of shafts and bays.
    for side in (0, 1, 3):
        face = _Face(f, side, length, width)
        count = max(2, round(face.span/5.86))
        step = (face.span-.26)/count
        head = height-.848
        base = height-2.902
        for j in range(count):
            t = (j+.5-.5*count)*step
            w = step-.279
            face.glass(t-w*.5, t+w*.5, .046, base, head, _STRIP, 1, index*7+j*3)
            face.box(t, .075, base-.173, w+.103, .295, .177, _SEAM)
            face.box(t, .079, head, w+.161, .271, .107, _TIN)
            for k in (-1, 0, 1):
                face.box(t+w*.25*k, .071, base, .071, .149, head-base, _CHROME)
            if side == 0 and j in (index, index+1):
                face.box(t, .081, .154, w-.072, .302, 4.594, _DARK)
                face.box(t, .216, .172, w-.419, .146, 4.428, _TIN)
                for k in range(9):
                    face.box(t, .295, .473+k*.427, w-.472, .038, .042, _SEAM)
                face.glass(t-w*.412, t+w*.412, .332, 2.665, 3.261, _STRIP, 1, j*6)
                face.box(t, .838, 4.738, step-.079, 1.784, .181, _CHROME)
                face.box(t, 1.719, 4.684, step-.088, .114, .257, _WARM)
            else:
                face.box(t, .111, .985, w-.226, .241, .159, _TIN)
                face.glass(t-.464*w, t+.464*w, .052, 1.144, 3.954, _STRIP, 1, 3*j+side)
                face.box(t, .124, 3.954, w-.085, .344, .178, _SILL)
                for k in (-1, 0, 1):
                    face.box(t+k*w*.233, .033, 1.136, .113, .237, 2.832, _TIN)
            if j:
                face.box(t-step*.5, .067, .657, .134, .223, height-.665, _CHROME)
        face.box(0, .091, 5.035, face.span-.312, .239, .146, _TIN)


def _lodge(frame, x, r, sign):
    """A glazed watch room beside a clear driveway."""
    box = frame.box
    box(x, r, .116, 4.173, 3.419, .561, _SILL)
    box(x, r, .677, 3.96, 3.188, 2.478, "r23_smoked_igu")
    for u in (-1, 1):
        for v in (-1, 1):
            box(x+1.939*u, r+1.56*v, .64, .264, .283, 2.626, _CHROME)
        box(x+.752*u, r+1.604, .68, .084, .082, 2.473, _SEAM)
        box(x+1.98*u, r+.266, .676, .098, .096, 2.501, _TIN)
    box(x, r, 3.155, 5.353, 4.251, .257, _DARK)
    box(x, r, 3.412, 5.438, 4.339, .143, _PALE)
    box(x-.618, r-.327, 3.555, 1.065, .768, .677, _TIN)
    box(x, r+1.642, 2.376, 4.15, .093, .143, _WARM)
    # An open barrier with a raised arm. Remain inside the yard.
    t = x+sign*2.641
    box(t, r, .126, .441, .411, .992, _WARM)
    box(t, r, 1.118, .493, .451, .116, _DARK)
    box(t+.203*sign, r+.216, 1.005, .107, .091, 3.025, _PALE)
    for j in range(3):
        box(t+.203*sign, r+.217, 1.377+.795*j, .116, .102, .289, "r13_rear")

def _workshop(mb):
    """Finish the R11 white crossing facade without filling its open bays."""
    f = _Street(mb)
    b = f.box
    # R11's north yard ends at d=-33.414. Use the same coordinate basis
    # here so paving, vents and sills align with the 0.5 degree street skew.
    b(-22.99, -44.218, -.069, 4.466, 21.564, .211, "sidewalk_paver")
    b(-20.793, -44.218, .094, .136, 21.552, .092, "curb_granite")
    for j in range(6):
        d = -27.31-5.02*j
        b(-24.969, d, 5.677, .519, 4.83, .15, _TIN, True)
        b(-24.978, d, 7.694, .471, 4.891, .159, _SEAM, True)
        b(-25.093, d, 4.236, .203, 4.908, 1.418, _PALE)
        b(-24.961, d, 5.023, .079, 4.923, .051, _SEAM)
        # Thin pilasters and projecting returns between paired glazing strips.
        if j:
            u = d+2.51
            b(-25.011, u, .153, .342, .215, 8.909, _PALE)
            b(-24.825, u, .328, .056, .135, 8.521, _TIN)
        if j in (0, 2, 3, 5):
            b(-24.752, d, 7.829, .958, 4.86, .126, _CHROME, True)
            b(-24.284, d, 7.779, .093, 4.859, .19, _WARM)
        if j in (1, 4):
            b(-24.913, d, 4.467, .255, 3.611, .914, _DARK)
            for k in range(5):
                b(-24.755, d, 4.528+k*.175, .179, 3.587, .046, _TIN)
    b(-25.093, -39.889, 8.861, .527, 30.21, .116, _SEAM, True)
    for d in (-32.333, -47.391):
        f.pipe((-24.503, d, .234), (-24.503, d, 8.781), .076, _TIN)
        f.pipe((-24.503, d, 8.781), (-25.01, d, 8.917), .076, _TIN)
        for z in (.683, 3.085, 5.581, 7.375):
            b(-24.669, d, z, .542, .17, .069, _DARK, True)
    # A small bank of louvers above the extended rolling doors.
    for i in range(3):
        t = -41.44+6.24*i
        b(t, -24.753, 4.731, 4.817, .174, .662, _SILL)
        for j in range(4):
            b(t, -24.665, 4.809+j*.147, 4.731, .166, .053, _CHROME, True)
    b(-25.982, -46.113, 9.214, 1.245, 5.143, .38, _SILL)
    b(-25.982, -46.113, 9.594, 1.382, 5.22, .069, _CHROME)


def _buildings(mb):
    f = _Frame(mb, 0., 0., RJ_BRG)
    # Beyond Ronghua, retain the R09 road and its full 22.295 m reserve.
    _yard(f, -263., -153., -38.7, -22.487)
    _hall(mb, -239.5, -32.165, 36.2, 12.16, 9.71, 0)
    _hall(mb, -168.2, -32.686, 24.54, 11.76, 11.48, 1)
    for a, b in ((-262.48, -258.35), (-244.89, -201.2), (-188., -175.3), (-161.4, -153.5)):
        _wall(f, a, b, -23.142, 2)
    _lodge(f, -204.67, -26.577, 1)

    # Retain the axis into the existing R16 lobby at s=-62.64 and the
    # entrance to the R23 chamfered block. No new slabs on the crossing.
    _yard(f, -106.55, 43.1, -39.78, -19.643)
    _hall(mb, -26.3, -32.282, 31.36, 13.66, 9.29, 2)
    for a, b, style in ((-105.9, -69.4, 0), (-55.5, -31.6, 1),
                        (-16.73, 12.5, 0), (27.4, 42.4, 1)):
        _wall(f, a, b, -20.57, style)
    _lodge(f, -72.34, -24.23, 1)
    _lodge(f, 30.47, -24.018, -1)

    # Beyond the bridge stair the original undercroft, return path and
    # existing planting beds stay intact. Set the boundary behind the stair.
    _yard(f, 64.1, 131.32, -27.53, -23.365)
    _wall(f, 64.7, 84.1, -24.07, 1)
    _wall(f, 96.8, 130.7, -24.07, 1)
    _workshop(mb)
    _yard(f, 224.27, 261.11, -43.98, -19.67)
    _wall(f, 225.09, 239.7, -20.479, 1)
    _wall(f, 249.6, 260.51, -20.479, 1)
    _lodge(f, 236.481, -23.897, 1)


# Trunks stand on private yards, behind the public avenue trees. Use small
# separate bounds for the masked branches; never one city-wide shadow caster.
_ROWS = (
    (-261.24, -26.48, 1, 4.34), (-241.93, -24.68, 4, 4.57),
    (-216.23, -31.16, 3, 4.068), (-186.51, -24.89, 2, 3.77),
    (-159.89, -24.52, 2, 4.46), (-103.8, -24.91, 3, 4.66),
    (-90.88, -28.61, 3, 4.88), (-86.37, -23.718, 2, 4.414),
    (-54.19, -25.476, 3, 4.67), (-39.4, -22.97, 2, 3.78),
    (-14.83, -22.82, 2, 3.94), (-5.165, -27.39, 3, 4.83),
    (5.18, -26.94, 2, 4.67), (33.67, -24.61, 3, 3.93),
    (67.06, -26.13, 3, 5.088), (106.14, -26.108, 2, 5.105),
    (121.8, -26.07, 2, 4.507), (227.76, -25.53, 2, 4.49),
    (250.86, -26.133, 3, 4.302),
)


def _trees(mb, i, s, r, n, step):
    rng = Random(43811+i)
    for k in range(n):
        u, v = s+k*step+rng.uniform(-.31, .31), r+rng.uniform(-.466, .466)
        x, y = _line_point(RJ_ORIGIN, RJ_BRG, u, v)
        # Narrow aprons carry clipped conifers rather than spreading crowns.
        if i in (0, 1, 3, 4, 9, 10):
            _evergreen(mb, rng, x, y, .121, rng.uniform(3.71, 5.45), rng.uniform(.659, .868))
        elif (k+2*i) % 3 == 0:
            _evergreen(mb, rng, x, y, .121, rng.uniform(4.44, 7.21), rng.uniform(1.19, 1.859))
        else:
            far_tree(mb, x, y, .119, rng.uniform(7.47, 12.99), rng.uniform(2.286, 3.11))
        # Square stone collars flush to the apron interior.
        mb.add_box(x, y, .107, 1.701, 1.701, .136, "curb_granite", bearing_deg=RJ_BRG)
        mb.add_box(x, y, .241, 1.487, 1.487, .011, "r10_soil", bearing_deg=RJ_BRG)


def finish_horizon(scene, folder):
    """Register north-side campus details and a survey view of the return."""
    if scene.get("r43_horizon"):
        return
    root = Path(folder)
    (root / "meshes").mkdir(parents=True, exist_ok=True)
    counts = {}
    for i in range(-1, len(_ROWS)):
        yard = i < 0
        key = "R43_Works" if yard else f"R43_Yard_{i:02d}"
        mb = MeshBuilder(key)
        if yard:
            _buildings(mb)
            scene.setdefault("nanite_meshes", []).append(key)
        else:
            _trees(mb, i, *_ROWS[i])
            if np.ptp(mb._verts, axis=0).max() > 21.:
                raise ValueError(f"Split R43 shadow group {key}")
        if set(mb.materials_used) - scene["materials"].keys() or len(mb.materials_used)>60:
            raise ValueError(f"Invalid R43 material slots on {key}")
        group = "buildings" if yard else "vegetation"
        source = "R28_HongdaWorks" if yard else "R28_YardTrees"
        actor = next(a for a in scene[group] if a.get("mesh_id")==source)
        mesh = next(m for m in scene["custom_meshes"] if m["id"]==source)
        path = f"meshes/{key}.obj"
        mb.export_obj(root / path)
        scene[group].append(dict(actor, id=key, mesh_id=key, tags=["north_works"]))
        scene["custom_meshes"].append(dict(mesh, id=key, obj_path=path, materials=mb.materials_used))
        scene.setdefault("r43_meshes", []).append(key)
        scene.setdefault("r09_import_normals", []).append(key)
        counts[key] = mb.triangle_count
    ref = next(c for c in scene["cameras"] if c["id"]=="Signal")
    eye = _line_point(RJ_ORIGIN, RJ_BRG, 183.42, 7.76)
    u, v = _line_point(RJ_ORIGIN, RJ_BRG, 206.61, -25.57)
    x, y = u-eye[0], v-eye[1]
    scene["cameras"].append(dict(ref, id="AcrossWorks", position_en_m=[*eye, 0.],
        height_above_surface_m=2.43, bearing_deg=degrees(atan2(x, y)) % 360.,
        pitch_deg=degrees(atan2(4.41-2.43, hypot(x, y))), hfov_deg=69.,
        description="White workshop return facing the Rongjing crossing"))
    scene["r43_horizon"] = dict(meshes=counts, trees=sum(row[2] for row in _ROWS),
                                 triangles=sum(counts.values()))
