"""Remove the two R06 lane placeholders and park R35 sedans in marked bays.

Only the old triangles in the mixed street-life mesh change. The parked
assemblies reuse existing interiors, glazing, lamp optics and separate rims.
The lane coordinates and parking assignments are scenic estimates.
"""
from collections import Counter
from copy import deepcopy
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r06_life as life
from . import a1_r11_showroom as dealer
from . import a1_r22_parking as court
from .a1_r08_cars import AXLE, TRACK
from .a1_r12_trim import PAINT, PLATE, _draw_sample
from .a1_r13_mall import _retain
from .roads_streetscape import HD_BRG, RJ_BRG, _line_point


STREET = "beijing_street_life"


def _without_lane_cars(source):
    # R14 suppresses the old static commuters, leaving the RH and HD cars
    # alone. Match exact exported material and winding, including the two
    # ground pads. Other street fixtures share the same metals and rubber.
    ref = MeshBuilder()
    life.add_life(ref, r14=True)
    vertices = [f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x, y, z in ref._verts]
    discard = Counter((mat, *(vertices[i-1] for i, _, _ in face))
                      for mat, faces in ref._faces_by_mat.items() for face in faces)
    street = MeshBuilder(STREET)
    _retain(street, source, discard)
    if any(discard.values()) or street.triangle_count + ref.triangle_count != source.count("\nf "):
        raise ValueError("R06 placeholder geometry changed")
    if not 0 < len(street.materials_used) <= 60:
        raise ValueError("Invalid retained street sections")
    return street, ref.triangle_count


def _parked(actors, master, name, origin, yaw, paint, plate):
    # Use the unoccupied parked variants. Their lamp overrides and tyre
    # contact heights have already been set by the vehicle finishing passes.
    prototype = actors[master]
    if "_Sedan_" not in prototype["mesh_id"] or "_Park" not in prototype["mesh_id"]:
        raise ValueError("Expected a parked sedan template")
    z = prototype["position_en_m"][2]
    body = deepcopy(prototype)
    body.update(id=name, position_en_m=[*origin, z], bearing_deg=yaw, tags=["R38_Parked"])
    body["material_overrides"].update({PAINT: paint, PLATE: plate})
    parts = [body]
    for end, x in (("F", AXLE), ("B", -AXLE)):
        for side, y in (("L", -TRACK), ("R", TRACK)):
            suffix = "_" + end + side
            rim = deepcopy(actors[master + suffix])
            centre = _line_point(origin, yaw, x, y)
            rim.update(id=name + suffix, bearing_deg=yaw, tags=["R38_Parked"],
                       position_en_m=[*centre, rim["position_en_m"][2]])
            parts.append(rim)
    return parts


def finish_curbcars(scene, folder):
    if scene.get("r38_curbcars"):
        return
    folder = Path(folder)
    actors = {a["id"]: a for a in scene["props"]}
    spec = next(m for m in scene["custom_meshes"] if m["id"] == STREET)
    street, removed = _without_lane_cars((folder / spec["obj_path"]).read_text("utf8"))

    # R11 display row, between -59.2 and -53.0. R22 fourth bay, midway
    # between 42.3 and 48.1. Both have existing painted lines and stops.
    spaces = (
        ("R11_Dealer_00", dealer._xy(-56.10, -19.65), HD_BRG + 90.65, "garnet"),
        ("R22_Park_01", court._xy(112.927, 45.20), RJ_BRG + 179.95, "silver"),
    )
    additions = []
    for i, (template, origin, yaw, color) in enumerate(spaces):
        paint = "r22_r12_auto_" + color
        plate = f"r38_guest_{i:02d}"
        if paint not in scene["materials"] or plate in scene["materials"]:
            raise ValueError("Invalid R38 car material")
        parts = _parked(actors, template, f"R38_Park_{i:02d}", origin, yaw, paint, plate)
        if any(a["id"] in actors for a in parts):
            raise ValueError("R38 car actor already exists")
        additions.extend(parts)
        rel = f"textures/{plate}.png"
        (folder / rel).parent.mkdir(parents=True, exist_ok=True)
        _draw_sample(318 + i).save(folder / rel)
        scene["textures"].append(dict(id=plate, path=rel, srgb=True, source="generated"))
        scene["materials"][plate] = dict(scene["materials"][PLATE], texture_id=plate)

    path = f"meshes/{STREET}_r38.obj"
    street.export_obj(folder / path)
    spec.update(obj_path=path, materials=street.materials_used)
    scene["props"].extend(additions)
    changed = scene.setdefault("r38_meshes", [])
    if STREET not in changed:
        changed.append(STREET)
    scene["r38_curbcars"] = dict(removed_triangles=removed,
                                 parked=[a["id"] for a in additions if "_Park" in a["mesh_id"]])
