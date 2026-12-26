"""Cabin visibility from the kerb and the stop line.

The six existing bodies keep their own R22 glass curvature, wheel tracks,
R35 optics and R41 sequencer bindings. All dimensions are scenic estimates.
"""
from collections import Counter
from math import atan2, degrees, hypot
from pathlib import Path

import numpy as np

from . import a1_r22_traffic as fleet
from .a1_r08_cars import AXLE, TRACK, _radius
from .a1_r13_mall import _retain
from .a1_r27_coach import _append
from .a1_r42_sidewalk import _xy
from .roads_streetscape import HD_BRG, _line_point

_FELT = "r47_parcel_felt"
_FRIT = "r47_bond"
_TRACE = "r47_heater"
_REVEAL = "r47_jamb"
_PREFIX = ("R08_Car_Sedan_R12_", "R08_Car_SUV_R12_")


class _Panel:
    """Distances along the crown in metres, lateral position in half widths."""

    def __init__(self, car, front):
        self.car = car
        header, _, screen, _ = fleet._GLAZING[car.family]
        rows = []
        for (x, _), (u, _) in zip(car.rise, car.rise[1:]):
            rows.append(x)
            if u - x > .193:
                rows.append((x + u) * .5)
        rows.append(car.front)
        # Both charts start at the lower edge, even on the front window.
        xs = rows[:rows.index(header)+1] if not front else rows[rows.index(screen):][::-1]
        self.nodes = [0.]
        self.rows = []
        for x in xs:
            centre = car.roof_point(x, 0.)
            if self.rows:
                prev = self.rows[-1][12]
                self.nodes.append(self.nodes[-1] + hypot(x-prev[0], centre[2]-prev[2]))
            self.rows.append(np.array([car.roof_point(x, j/12) for j in range(-12, 13)]))
        self.length = self.nodes[-1]
        self.front = front

    def sample(self, h, u):
        # Interpolate the same two triangles that add_loft places in the
        # exported pane. Using the analytical curve alone lifts narrow strips
        # off the triangulated glass near the tailgate shoulder.
        row = min(len(self.nodes)-2, max(0, int(np.searchsorted(self.nodes, h))-1))
        r = (h-self.nodes[row])/(self.nodes[row+1]-self.nodes[row])
        a = (u+1)*12
        k = min(23, int(a))
        t = a-k
        lo, hi = self.rows[row:row+2]
        if not self.front:
            lo, hi, r = hi, lo, 1.-r
        v = (1.-max(t, r))*lo[k] + min(t, r)*hi[k+1]
        v += (t-r)*lo[k+1] if t >= r else (r-t)*hi[k]
        # Inside the laminate, towards the mid-plane of the passenger cell.
        return (v[0]+(-.0027 if self.front else .0027), v[1]*.999, v[2]-.0026)

    def band(self, low, high, left, right, mat):
        # Sample shared glass edges so the surround stays continuous, and
        # avoid very narrow cuts at the ends.
        us = [left] + [j/12 for j in range(-11, 12) if left+.0006 < j/12 < right-.0006] + [right]
        hs = [low] + [h for h in self.nodes if low+.0006 < h < high-.0006] + [high]
        rings = [[self.sample(h, u) for u in us] for h in hs]
        self.car.mb.add_loft(rings, mat, closed_v=False, flip=not self.front)

    def detail(self):
        limit = self.length
        end = limit-(.056 if self.front else .045)
        foot = .071 if self.front else .053
        self.band(.001, foot, -1., 1., _FRIT)
        self.band(end, limit-.001, -1., 1., _FRIT)
        for d in (-1, 1):
            a, b = sorted((d*.937, d*1.))
            self.band(foot, end, a, b, _FRIT)
        if self.front:
            # Mirror mount and camera pod under the opaque top edge.
            self.band(end-.09, end, -.103, .103, _FRIT)
            for d in (-1, 1):
                u0, u1 = sorted((d*.103, d*.145))
                self.band(end-.039, end, u0, u1, _FRIT)
            # Toll transponder. The mount is partly hidden by the headliner.
            px, py, pz = self.sample(end-.051, -.33)
            self.car.b.box(px-.027, py, pz-.032, .023, .11, .045, fleet.BLACK)
            self.band(end-.061, end-.041, -.385, -.277, fleet.SATIN)
        else:
            # Narrow printed traces and collector bars on the cabin face.
            n = max(7, round((end-foot)/.057))
            for j in range(n):
                h = foot+(end-foot)*(j+.5)/n
                self.band(h-.00106, h+.00106, -.905, .905, _TRACE)
            for a, b in ((-.914, -.905), (.905, .914)):
                self.band(foot+.008, end-.008, a, b, _TRACE)


def _cabin(c):
    h, b, family = c.h, c.b, c.family
    rear = c.rear
    # The undertray alone leaves an open view through the wheel wells and
    # the back of the fascia at the high angle of the refuge camera.
    shelf = h-.011
    b.box((rear-1.01)/2, 0., shelf-.054, -1.01-rear, 1.53, .054, _FELT)
    b.box(-1.03, 0., h-.32, .082, 1.51, .308, _FELT)
    b.box(rear+.028, 0., h-.312, .048, 1.46, .302, _FELT)
    if family in (2, 3, 4, 5):
        # Pull handle and scuff strip on a retractable cargo blind.
        b.box(rear+.113, 0., shelf, .026, 1.436, .009, _REVEAL)
        b.box(rear+.15, 0., shelf+.002, .065, .181, .014, fleet.BLACK)
        b.box(rear+.153, 0., shelf+.015, .026, .114, .005, fleet.PIANO)
    else:
        for d in (-1, 1):
            b.shell(_REVEAL, [(shelf, -1.253, d*.47, .107, .14),
                              (shelf+.017, -1.253, d*.47, .101, .134)], 14)
            for j in range(-3, 4):
                b.box(-1.253+j*.021, d*.47, shelf+.017, .009,
                      .19-.006*j*j, .003, fleet.BLACK)
    # Rear centre backrest, low centre head restraint and two belt guides.
    b.shell(fleet.SEAT, [(h-.278, -.823, 0., .09, .23),
                         (h+.026, -.878, 0., .086, .215),
                         (h+.096, -.901, 0., .071, .179)], 12, .39)
    for d in (-1, 1):
        b.link(fleet.SATIN, (-.91, d*.063, h+.085), (-.929, d*.063, h+.147), .007)
    b.shell(fleet.SEAT, [(h+.126, -.933, 0., .043, .099),
                         (h+.158, -.937, 0., .064, .118),
                         (h+.235, -.941, 0., .057, .115),
                         (h+.253, -.935, 0., .037, .097)], 12, .49)
    for d in (-1, 1):
        b.box(-.44, d*.75, h-.14, 2.56, .071, .126, _REVEAL)
        b.box((rear-1.)/2, d*.737, h-.135, -1.-rear, .073, .129, _FELT)
        # Complete inner B-pillar in front of the rear seats.
        x, w, z = c.roof_point(-.235, 1.)
        b.link(_REVEAL, (-.218, d*.776, h-.074), (x-.021, d*(w-.024), z-.023),
               .037, .029, 8)
        b.link(fleet.BLACK, (-.86, d*.615, h-.014), (-.92, d*.615, h+.095), .022, .016)
        # Inside sun visor follows the roof and stays out of the driver's face.
        inner = c.roof_point(.221, .225)
        outer = c.roof_point(.221, .832)
        line = []
        for shift in (-.078, .074):
            x = .223 + shift
            line.append([(x, d*y, t-.052-shift*.12)
                         for y, t in ((inner[1], inner[2]), (outer[1], outer[2]))])
        c.mb.add_loft(line, _FELT, closed_v=False)
    # Dash cover behind the cowl. Shaped, lowered at the base of the glass.
    b.box(.847, 0., h+.076, .264, 1.406, .01, _FELT)
    for d in (-1, 1):
        b.box(.804, d*.389, h+.086, .05, .414, .006, _REVEAL)
        for i in range(4):
            b.box(.787+i*.011, d*.389, h+.092, .006, .397, .004, fleet.BLACK)
    for front in (False, True):
        _Panel(c, front).detail()


# The first bay is adjacent to the stair. Use a utility facing the two
# sedans and a smaller crossover for the angled white car (S10).
# index, family, uniform scale, metres along the road, inset, local heading
_ROW = (
    (0, 3, .947, 68.29, 6.87, 1.4),
    (1, 0, .976, 79.34, 5.68, 180.7),
    (2, 1, .933, 80.38, 8.20, 180.),
    (3, 4, .923, 85.12, 6.92, 116.),
    (4, 0, .934, 88.49, 6.96, 121.5),
)


def _side_street(actors, specs):
    for i, family, scale, t, inset, local in _ROW:
        suv = family >= 3
        model, variant = ("SUV" if suv else "Sedan"), family % 3
        name = f"R10_Park_{i:02d}"
        car = actors[name]
        if "R10_Parking" not in car["tags"]:
            raise ValueError("Expected the R45 parking layout")
        model_id = f"R08_Car_{model}_R12_Park" + (f"_{variant}" if variant else "")
        if set(car["material_overrides"]) - set(specs[model_id]["materials"]):
            raise ValueError(f"Unbound parked vehicle materials for {name}")
        if i in (0, 1):
            car["material_overrides"][fleet.PAINT] = "r22_r12_auto_" + ("slate" if i == 0 else "black")
        pos, yaw = _xy(t, inset), (HD_BRG + local) % 360.
        z = car["position_en_m"][2]
        car.update(mesh_id=model_id, position_en_m=[*pos, z],
                   bearing_deg=yaw, size_m=[scale]*3)
        for axle, x in (("F", AXLE), ("B", -AXLE)):
            for side, y in (("L", -TRACK), ("R", TRACK)):
                tyre = actors[f"{name}_{axle}{side}"]
                rim = (f"R22_Rim_{model}_{variant}_{side}" if variant
                       else f"R08_Rim_{model}_{side}")
                if rim not in specs:
                    raise ValueError(f"Missing wheel {rim}")
                centre = _line_point(pos, yaw, x*scale, y*scale)
                tyre.update(mesh_id=rim, bearing_deg=yaw, size_m=[scale]*3,
                            position_en_m=[*centre, z+scale*_radius(suv)])


def finish_cabins(scene, folder):
    if scene.get("r47_cabins"):
        return
    root = Path(folder)
    mats = scene["materials"]
    for key, rgb, rough, metallic in (
        (_FELT, (.19, .184, .174), .86, .0),
        (_REVEAL, (.114, .121, .129), .47, .024),
        (_FRIT, (.047, .058, .061), .33, .01),
        (_TRACE, (.333, .223, .179), .41, .43),
    ):
        mats[key] = dict(mats[fleet.SEAT], base_color=list(rgb), roughness=rough,
                         metallic=metallic, two_sided=key in (_FRIT, _FELT, _TRACE))
    specs = {o["id"]: o for o in scene["custom_meshes"]}
    actors = {o["id"]: o for o in scene["props"]}
    _side_street(actors, specs)
    details = {}
    changed = {}
    for mid, spec in specs.items():
        if not mid.startswith(_PREFIX):
            continue
        family = 3 * int("_SUV_" in mid) + (int(mid[-1]) if mid[-1].isdigit() else 0)
        if family not in details:
            trim = fleet.MeshBuilder()
            _cabin(fleet._Car(trim, family))
            fleet._smooth(trim)
            fleet.share_smooth_vertices(trim)
            details[family] = trim
        body = fleet.MeshBuilder(mid)
        _retain(body, (root/spec["obj_path"]).read_text("utf8"), Counter())
        original = np.array(body._verts)
        added = np.array(details[family]._verts)
        if (added.min(0) < original.min(0)).any() or (added.max(0) > original.max(0)).any():
            raise ValueError(f"Cabin outside original body bounds on {mid}")
        _append(body, details[family])
        slots = body.materials_used
        if len(slots) > 60 or slots[:len(spec["materials"])] != spec["materials"]:
            raise ValueError(f"Cabin material sections changed on {mid}")
        dest = f"meshes/R47_{mid}.obj"
        body.export_obj(root/dest)
        spec.update(obj_path=dest, materials=slots)
        changed[mid] = details[family].triangle_count
        scene.setdefault("r47_meshes", []).append(mid)
    if len(details) != 6 or len(changed) != 13 or "R08_Car_Sedan_R12_Cab_Drive1" not in changed:
        raise ValueError("Expected six passenger body families, parked, moving, and a taxi")
    template = next(c for c in scene["cameras"] if c["id"] == "BayStripe")
    t, d = 86.68, 2.15
    yaw = (HD_BRG + degrees(atan2(6.92-d, 85.12-t))) % 360.
    scene["cameras"].append(dict(template, id="ParcelShelf", focus_id="R10_Park_03",
        position_en_m=[*_xy(t, d), 0.], height_above_surface_m=1.98,
        bearing_deg=yaw, pitch_deg=-9.4, hfov_deg=61.,
        description="Parked crossover and rear cabin viewed across the bollards"))
    scene["r47_cabins"] = dict(added=changed, parked=len(_ROW), measured=False)
