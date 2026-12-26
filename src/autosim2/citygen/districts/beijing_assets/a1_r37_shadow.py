"""Route the large opaque casters identified by StationCut, BridgeEast,
TowerPair and SquareLink to Nanite, retaining the same materials and shadows.
"""
from pathlib import Path


def finish_shadow(scene, folder):
    if scene.get("r37_shadow"):
        return
    ids = {m["id"]:m for m in scene["custom_meshes"]}
    targets = ["R14_Shuttle","R17_Metro","R30_BikeApron"]+sorted(
        key for key in ids if key.startswith("R30_Covers_"))
    assert len(targets)==9
    for mid in targets:
        mat = ids[mid]["materials"]
        assert len(mat)<=64 and all(
            not scene["materials"][k].get("translucent_glass",False)
            for k in mat),mid
        assert (Path(folder)/ids[mid]["obj_path"]).is_file()
        for field in ("r37_meshes","nanite_meshes"):
            if mid not in scene[field]:
                scene[field].append(mid)
    scene["r37_shadow"] = targets
