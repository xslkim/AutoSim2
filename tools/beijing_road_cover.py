"""Flag raised parcel slabs over ground-level asphalt. Not a collision test."""
import json
from pathlib import Path

import numpy as np
import shapely as sh


def surfaces(core):
    data = json.loads((core / "section.json").read_bytes())
    road, slabs = [], {}
    for batch in data["batches"]:
        if not batch["name"].endswith(("_street", "_road")):
            continue
        with np.load(core / batch["file"]) as f:
            coords = f["verts"].reshape(-1, 3)[f["loops"]]
            start, count, mat = (f[key] for key in ("loop_starts", "loop_totals", "mat_indices"))
        lo = np.minimum.reduceat(coords, start, axis=0)
        hi = np.maximum.reduceat(coords, start, axis=0)
        horizontal = (hi[:, 2]-lo[:, 2] < 0.002) & (lo[:, 2] >= -0.02) & (hi[:, 2] <= 0.32)
        for i in np.flatnonzero(horizontal):
            material = data["materials"][mat[i]]
            name, z = material["name"], float(hi[i, 2])
            if material["kind"] == "asphalt" and z <= .02 and not name.endswith(("Wear", "Patch")):
                dest = road
            elif z >= .025 and "apron" in name.lower():
                dest = slabs.setdefault(name, [])
            else:
                continue
            poly = sh.Polygon(coords[start[i]:start[i]+count[i], :2])
            if poly.is_valid and poly.area > .001:
                dest.append(poly)
    if not road:
        raise ValueError(f"No ground-level asphalt found in {core}")
    return sh.union_all(road), {name: sh.union_all(parts) for name, parts in slabs.items()}


def audit(folder):
    road, slabs = surfaces(Path(folder) / "core")
    covers = {name: shape.intersection(road) for name, shape in slabs.items()}
    area = sh.union_all(list(covers.values())).area
    return dict(road_m2=round(road.area, 2), covered_m2=round(area, 2),
                percent=round(100 * area / road.area, 2),
                materials={k: round(g.area, 2) for k, g in covers.items() if g.area > .01})


if __name__ == "__main__":
    import sys
    for path in sys.argv[1:]:
        print(path, audit(path))
