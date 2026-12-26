"""Regroup the plaza UV edits without losing any face-corner references."""
from pathlib import Path


def compact_obj(data):
    prefix, marker, faces = data.partition(b"\nusemtl ")
    if not marker:
        raise ValueError("No material block")
    by_material = {}
    for block in faces.split(marker):
        material, _, part = block.partition(b"\n")
        material = material.strip()
        if not material or not part.startswith(b"f ") or any(
            line and not line.startswith(b"f ") for line in part.splitlines()
        ):
            raise ValueError("Only absolute face references can be regrouped")
        by_material.setdefault(material, []).append(part.rstrip(b"\r\n"))
    content = [prefix]
    for name, parts in by_material.items():
        content.append(b"usemtl " + name)
        content.extend(parts)
    return b"\n".join(content)+b"\n", [name.decode() for name in by_material]


def finish_sections(scene, folder):
    root = Path(folder)
    road = next(m for m in scene["custom_meshes"] if m["id"] == "beijing_roads")
    data, slots = compact_obj((root/road["obj_path"]).read_bytes())
    if set(slots) != set(road["materials"]) or len(slots)>64:
        raise ValueError("Unexpected road material set")
    dest = "meshes/R16_Paving.obj"
    (root/dest).write_bytes(data)
    road.update(obj_path=dest, materials=slots)
    scene.setdefault("r16_meshes", []).append(road["id"])
