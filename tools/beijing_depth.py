"""Re-cast misses on multi-level streets. Run from Blender background, -- path/to/review/job."""
from collections import Counter
from pathlib import Path
import json
import sys

import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import beijing_pack_preview as preview


def audit(folder):
    shots = json.loads((folder / "views.json").read_bytes())
    original = json.loads((folder / "coverage.json").read_bytes())["combined"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    preview.load_section(scene, folder/"core", True)
    preview.load_section(scene, folder/"context", True, preview=True)
    graph = bpy.context.evaluated_depsgraph_get()
    records = {}
    for cam in shots:
        hits, end = [], Counter()

        class Probe:
            def ray_cast(self, dg, eye, direction, distance):
                result = scene.ray_cast(dg, eye, direction, distance=distance)
                if not result[0]:
                    hit, pos, _, _, obj, _ = scene.ray_cast(graph, eye, direction, distance=220.)
                    if hit:
                        hits.append(tuple(round(a,2) for a in pos))
                    end[obj.name if hit else "open"] += 1
                return result
        row = preview.coverage(Probe(), [cam])[cam["id"]]
        if row != original[cam["id"]]:
            raise ValueError("Changed geometry / ray measurements")
        records[cam["id"]] = dict(**row, within_220m=dict(end), positions=hits)
        print(cam["id"],row,dict(end),hits[:2])
    (folder/"depth_audit.json").write_text(json.dumps(records,indent=2),"utf8")


if __name__ == "__main__":
    audit(Path(sys.argv[sys.argv.index("--")+1]))
