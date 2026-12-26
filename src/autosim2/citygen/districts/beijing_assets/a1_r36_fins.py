"""Reprofile the A1 entrance fins within their original R15 envelopes.

The portal has real blades, not the distant wall's repeating fold texture.
At 1920 px the outer right pier projects to only 0.82–1.61 px per blade
from Workday and GateMatch. A rectangular nose puts two strongly differing
surface normals into that tiny interval. A folded leading edge lets a
grazing ray see a continuous row of similarly oriented cheeks instead.
Section dimensions are visual estimates, not survey data.
"""
from collections import Counter
from pathlib import Path

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r13_mall import _retain
from .a1_r15_station import FIN, FWD, RIGHT, SHELL, ST_CENTER, _local
from .a1_r17_portal import _check


_COAT = "r36_portal_oxide"


def _section(mesh, tip, rear, center, width, fold, low, high):
    """Closed extruded section with a folded nose and a flat mounting heel."""
    h = .5*width
    plan = ((tip, center), (tip+fold, center-h), (rear, center-h),
            (rear, center+h), (tip+fold, center+h))
    def vertex(u, d, z):
        return (ST_CENTER[0]+u*FWD[0]-d*RIGHT[0],
                ST_CENTER[1]+u*FWD[1]-d*RIGHT[1], z)
    bottom, top = [[vertex(u, d, z) for u, d in plan] for z in (low, high)]
    # Match the non-periodic R15 oxide wash. Give both cheeks real width
    # on the chart, including the narrow heel and the cut edges of the slots.
    t = (center+.61*tip)/6.4
    v0, v1 = (low-.751)/15.31, (high-.751)/15.31
    for i, (u, d) in enumerate(plan):
        j = (i+1) % len(plan)
        u1, d1 = plan[j]
        t1 = t+np.hypot(u1-u, d1-d)/6.4
        mesh.add_quad(bottom[i], bottom[j], top[j], top[i], _COAT,
                      uvs=((t, v0), (t1, v0), (t1, v1), (t, v1)))
        t = t1
    for edge, order in ((top, (0, 1)), (bottom, (1, 0))):
        for i in range(1, len(plan)-1):
            ids = (0, i+order[0], i+order[1])
            chart = tuple((plan[k][0]/6.4, plan[k][1]/6.4) for k in ids)
            mesh.add_triangle(*(edge[k] for k in ids), _COAT, uvs=chart)


def _replace(mesh):
    # Recover each vertical span from its exposed front. This preserves
    # the right-hand windows and seven ventilation cuts without closing a
    # single opening. The recessed secondary baffles are in a different slot.
    faces = mesh._faces_by_mat[FIN]
    p = _local(mesh).round(4)[np.asarray(faces)[:, :, 0]-1]
    lo, hi = p.min(1), p.max(1)
    remove = np.zeros(len(p), dtype=bool)
    count = []
    # At the most oblique crossing, tan(theta) >= 2.79. A 44 mm fold
    # projects across 14 + 44 * 2.79 > 122 mm on the facade. At normal
    # incidence the section still occupies just 28 out of 122 mm.
    for tip, rear, width, fold, low, high, blades, spans in (
        (-60.844, -60.796, .028, .044, .76, 12.45, 94, 101),
        (-60.980, -60.760, .068, .104, 12.45, 15.8, 91, 91),
    ):
        sel = ((lo[:, 0] >= tip) & (hi[:, 0] <= rear)
               & (lo[:, 2] >= low) & (hi[:, 2] > low) & (hi[:, 2] <= high)
               & ((hi[:, 1]-lo[:, 1]) < width+.0001))
        front = sel & (hi[:, 0] == tip) & (lo[:, 2] < hi[:, 2])
        panels, hits = np.unique(np.column_stack((
            (lo[front, 1]+hi[front, 1])*.5, lo[front, 2], hi[front, 2]
        )).round(4), axis=0, return_counts=True)
        if (len(panels) != spans or len(np.unique(panels[:, 0])) != blades
                or np.any(hits != 2) or sel.sum() != 10*spans
                or np.any(abs(hi[front, 1]-lo[front, 1]-width) > .0001)):
            raise ValueError("R36 cannot identify the original A1 fin spans")
        for center, z0, z1 in panels:
            _section(mesh, tip, rear, center, width, fold, z0, z1)
        remove |= sel
        count.append(len(panels))
    mesh._faces_by_mat[FIN] = [f for f, drop in zip(faces, remove) if not drop]
    return count


def finish_fins(scene, folder):
    """Only change the entrance blades on the current opaque station mesh."""
    if scene.get("r36_fins"):
        return
    root = Path(folder)
    spec = next(s for s in scene["custom_meshes"] if s["id"] == SHELL)
    mesh = MeshBuilder(SHELL)
    _retain(mesh, (root/spec["obj_path"]).read_text(encoding="utf8"), Counter())
    wings, frieze = _replace(mesh)
    _check(mesh)
    # Keep the same three PBR maps and pigment as the adjacent return.
    # A slightly less metallic baked finish limits the grazing highlight
    # without introducing an emissive panel or changing the distant LOD.
    mats = scene["materials"]
    mats[_COAT] = dict(mats[FIN], metallic=.123, specular=.34)
    if len(mesh.materials_used) > 64 or set(mesh.materials_used)-mats.keys():
        raise ValueError("R36 station material slots")
    path = "meshes/rongjing_station_r36.obj"
    mesh.export_obj(root/path)
    spec.update(obj_path=path, materials=mesh.materials_used)
    changed = scene.setdefault("r36_meshes", [])
    if SHELL not in changed:
        changed.append(SHELL)
    scene["r36_fins"] = dict(wing_segments=wings, frieze_segments=frieze,
                             pitches_mm=[122, 240], measured=False)
