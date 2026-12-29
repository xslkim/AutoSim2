"""Check the four solid orange stripes of Huaifang West Road on baked ENU core faces.

Keep the existing *_BikeOrangeStripe material. Build each .15 m ribbon by
interpolating X at BOTH ends, splitting at every centreline station and junction.
At Y=-11000 use the exact four seam coordinates, without the old .2 m inset.
All tolerances describe this model's geometry in metres, not survey accuracy.
"""
import json
from pathlib import Path

import numpy as np
import shapely as sh


SEAM = -11000.
# Frozen BJ11 alignment, intentionally independent of the author's new modules.
# Each pair of arrays is (world Y, world X), sorted by increasing Y.
_Y = (-11000., -10982.95, -10969.51, -10884.40, -10864.79, -10812., -10785.,
      -10722.3, -10599., -10474., -10436.2)
AXES = {
    "xingong": {
        "sb": (_Y, (-8308.678, -8310.784, -8312.350, -8322.310, -8324.600, -8330.700,
                    -8333.840, -8341.080, -8358.050, -8365.300, -8363.730)),
        "nb": (_Y, (-8285.976, -8287.822, -8289.280, -8300.880, -8303.530, -8309.780,
                    -8312.870, -8319.980, -8335.420, -8342.410, -8340.840)),
    },
    "xingong-south": {
        "sb": ((-12000., -11873.64, -11698.15, -11494.10, -11151.27, -11101.91, -11092.66, -11075.01, -11000.),
               (-8195.800, -8208.630, -8227.050, -8250.270, -8290.870, -8296.230, -8297.230, -8299.410, -8308.678)),
        "nb": ((-12000., -11884., -11698.15, -11494.10, -11151.27, -11101.91, -11088.30, -11071.52, -11000.),
               (-8175.200, -8187.280, -8206.150, -8229.350, -8269.750, -8275.050, -8276.420, -8278.230, -8285.976)),
    },
}
# Permit breaks at the station crossing, Nanyuan West Rd, residential gate,
# median turns, Huaifang South Rd, Commercial 2nd St and southern turn bays.
# Endpoints are measured on the Y axis; skip the unregistered far ends.
SPANS = {
    "xingong": ((SEAM, -10942.), (-10924., -10882.), (-10848., -10831.),
                (-10780., -10738.), (-10706., -10448.)),
    "xingong-south": ((-11920., -11502.), (-11478., -11280.),
                      (-11256., -11111.), (-11071., SEAM)),
}
OFFSETS = {"sb-inner": -2.25, "sb-outer": -6.25, "nb-inner": 2.25, "nb-outer": 6.25}


def _faces(core):
    """Extract horizontal paint and pavement. Ignore context, cuts, wear and decals."""
    scene = json.loads((core / "section.json").read_bytes())
    paint, road = [], []
    groups = {}
    for i, m in enumerate(scene["materials"]):
        if m["name"].endswith("_BikeOrangeStripe"):
            groups[i] = paint
        elif m["name"].endswith(("_AsphaltMain", "_AsphaltBranch")):
            groups[i] = road
    for part in scene["batches"]:
        if not part["name"].endswith("_road"):
            continue
        with np.load(core / part["file"], allow_pickle=False) as data:
            xyz, loops = data["verts"].reshape(-1, 3).astype(float), data["loops"]
            starts, sizes, mats = (data[k] for k in ("loop_starts", "loop_totals", "mat_indices"))
            for i in np.flatnonzero(np.isin(mats, list(groups))):
                dest = groups[mats[i]]
                face = xyz[loops[starts[i]:starts[i]+sizes[i]]]
                z = face[:, 2]
                if np.ptp(z) > .001 or not (.0001 < z.min() < .02 if dest is paint else abs(z.min()) < .001):
                    continue
                poly = sh.Polygon(face[:, :2])
                if poly.is_valid and poly.area > 1e-7:
                    dest.append(poly)
    return sh.union_all(paint), sh.union_all(road)


def _line(job, key, low, high):
    y, x = AXES[job][key[:2]]
    ys = [low, *(v for v in y if low < v < high), high]
    return sh.LineString(np.column_stack((np.interp(ys, y, x) + OFFSETS[key], ys)))


def _point(geom):
    return np.round(sh.get_coordinates(geom)[0], 3).tolist()


def check(job: str, model_dir: Path) -> dict:
    """Independent per-job certification against the same four shared endpoints."""
    report = dict(job=job, issues=[], warnings=[], stripes={})
    if job not in AXES:
        return report
    core = Path(model_dir)
    paint, road = _faces(core if core.name == "core" else core/"core")
    if paint.is_empty or road.is_empty:
        report["issues"].append("Missing visible *_BikeOrangeStripe or *_AsphaltMain road faces")
        return report
    # Use exact projected lengths so that a short break cannot fall between samples.
    asphalt = road.buffer(.012)
    for key, offset in OFFSETS.items():
        y, x = AXES[job][key[:2]]
        seam_x = float(np.interp(SEAM, y, x) + offset)
        row = dict(target_x=round(seam_x, 3), seam_x=None, length_m=0., missing_m=0.,
                   off_axis_m2=0., off_road_m2=0., width_m=0., examples={})
        report["stripes"][key] = row
        problems = []
        cut_y = SEAM + (.015 if job == "xingong" else -.015)
        cut = paint.intersection(sh.LineString([(seam_x-1.8, cut_y), (seam_x+1.8, cut_y)]))
        if not cut.is_empty:
            row["seam_x"] = round(cut.centroid.x, 4)
        if (cut.is_empty or not .115 <= cut.length <= .185 or
                abs(cut.centroid.x-seam_x) > .02 or cut.bounds[2]-cut.bounds[0] > .19):
            problems.append(f"seam Y={SEAM:g} expected X={seam_x:.3f} (got {row['seam_x']})")
        area = 0.
        for low, high in SPANS[job]:
            axis = _line(job, key, low, high)
            # Limit ownership to this stripe. Parallel pairs are four metres apart.
            band = axis.buffer(1.82, cap_style="square").intersection(sh.box(-9000, low, -8000, high))
            actual = paint.intersection(band)
            row["length_m"] += axis.length
            area += actual.area
            missing = axis.difference(actual.buffer(.003))
            drift = actual.difference(axis.buffer(.16, cap_style="square"))
            exposed = actual.difference(asphalt)
            for label, geom, value in (("missing_m", missing, missing.length),
                                       ("off_axis_m2", drift, drift.area),
                                       ("off_road_m2", exposed, exposed.area)):
                row[label] += value
                if value > .001 and label not in row["examples"]:
                    row["examples"][label] = _point(geom)
        row["width_m"] = area / row["length_m"]
        for label, limit in (("missing_m", .04), ("off_axis_m2", .025), ("off_road_m2", .025)):
            if row[label] > limit:
                problems.append(f"{label}={row[label]:.3f} at {row['examples'].get(label, 'multiple cuts')}")
        if not .12 <= row["width_m"] <= .18:
            problems.append(f"mean width {row['width_m']:.3f} m, expected 0.15")
        junctions = (-10865., -10722.) if job == "xingong" else (-11090.,)
        for junction in junctions:
            through = _line(job, key, junction - 2., junction + 2.)
            if paint.covers(through):
                report["warnings"].append(f"{key} solid stripe through junction Y={junction:g}; check turn opening")
        for k in ("length_m", "missing_m", "off_axis_m2", "off_road_m2", "width_m"):
            row[k] = round(row[k], 4)
        if problems:
            report["issues"].append(key + " " + ", ".join(problems))
    return report
