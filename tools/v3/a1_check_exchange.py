"""Exercise both halves of the distinct walkers' 96 s sequence at display rate."""
from pathlib import Path
from math import dist
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from autosim2.citygen.ue_scripts import a1_r38_exchange as exchange
from a1_check_motion import SCENE


def verify(scene):
    pairs = exchange.members(scene)
    # R53 gives the second pair independent wardrobe and head meshes too.
    # Check identities as well as counts so a missing return track is visible.
    groups = (0, 1, 2) if "r72_crosspair" in scene else (0, 1) if "r53_crossers" in scene else (1,)
    expected = {f"R21_Walk_{g}_{end}" for g in groups for end in (0, 1)}
    assert set(pairs) == expected, (sorted(pairs), sorted(expected))
    walkers = {w['id']:w for w in scene['r08_walkers']}
    props = {w['id']:w for w in scene['props']}
    half = round(24*scene["r12_loop_s"])
    pos = angle = step = turn = 0.
    for uid,mate in pairs.items():
        w = walkers[uid]
        first = prev = None
        parts = exchange.motion.parts(w)
        changed = []
        for part in parts:
            one,two = (props[k["id"]+"_"+part] for k in (w,mate))
            assert one["size_m"]==two["size_m"]
            if one["mesh_id"]!=two["mesh_id"] or one["material_overrides"]!=two["material_overrides"]:
                changed.append(part)
        assert "torso" in changed and "head" in changed
        for f,out in exchange.keys(w,mate,half):
            if not f:
                first = out
            if prev:
                for part,p in out.items():
                    step = max(step,dist(p[:3],prev[part][:3]))
                    turn = max(turn,abs(p[4]-prev[part][4]))
            if f==half or f==2*half:
                other = exchange.motion.sample(mate,0.) if f==half else first
                for part,p in out.items():
                    q = other[part]
                    pos = max(pos,dist(p[:3],q[:3]))
                    angle = max(angle,abs(p[3]-q[3]),abs((p[4]-q[4]+180.)%360.-180.))
            prev = out
        assert f==2*half
    assert pos<.0001 and angle<.001 and step<.30 and turn<60.
    bindings = sum(len(exchange.motion.parts(walkers[uid])) for uid in pairs)
    return dict(poses=2*half+1,people=len(pairs),limbs=len(parts),bindings=bindings,position_seam_m=pos,
                rotation_seam_deg=angle,max_step_m=step,max_yaw_step_deg=turn)


if __name__=="__main__":
    print(json.dumps(verify(json.loads(SCENE.read_bytes())),indent=2))
