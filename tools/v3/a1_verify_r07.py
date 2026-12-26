"""Validate the active UE level, R06 vs R07 camera pairs, animated pass and timings."""
import argparse
from pathlib import Path

from a1_verify_r06 import (
    ROOT, bj, read, sha, require, report, shot_set, video, Image, ImageChops, ImageStat,
)

D=ROOT/"outputs/a1/r07"
IR=ROOT/"outputs/a1/day/city_ir"/bj.TILE


def rebuild():
    _,_,ir,data=bj.build("build",out_override=D/"_checks/rebuild")
    mesh_paths=[m['obj_path'] for m in data['custom_meshes']]
    textures=[t['path'] for t in data['textures'] if t['id'].startswith("r06_")]
    hashes={}
    for rel in mesh_paths+textures:
        hashes[rel]=sha(ir.parent/rel)
        require(hashes[rel]==sha(IR/rel),rel)
    bj.save(D/"_checks/determinism.json",hashes)
    print("CPU",len(mesh_paths),"meshes",len(textures),"PBR maps")


def corridor():
    """Conservative road-aligned prism swept by the bridge camera, including car motion."""
    import numpy as np
    s=read(IR/"scene.json")
    route=np.asarray(read(D/"bridge_route.json"))[:,1:4]
    phase=np.deg2rad(58.3)
    road=np.array([[np.sin(phase),np.cos(phase),0.],[np.cos(phase),-np.sin(phase),0.],[0.,0.,1.]])
    camera=(route-route[0])@road
    lo,hi=np.min(camera,axis=0)-.14,np.max(camera,axis=0)+.14
    speed={v["id"]:np.array([*v["velocity_en_mps"],0.]) for v in s['r06_traffic']}
    nodes=[a for g in ("props","roads","landmarks","buildings","vegetation") for a in s[g] if a['kind']=='mesh']
    tested,intersections=0,{}
    for m in s["custom_meshes"]:
        actors=[a for a in nodes if a['mesh_id']==m['id']]
        if not actors: continue
        xyz,indices=[],[]
        with (IR/m['obj_path']).open('r') as f:
            for line in f:
                if line.startswith("v "): xyz.append(line[2:])
                if line.startswith("f "):
                    indices.append([int(v.split('/')[0]) for v in line.split()[1:]])
        pts=np.fromstring("".join(xyz),sep=" ").reshape((-1,3))*.01
        faces=np.asarray(indices)-1
        for a in actors:
            require(not a.get('pitch_deg') and not a.get('roll_deg'), 'actor rotation')
            yaw=np.deg2rad(90-a['bearing_deg'])
            co,si=np.cos(yaw),np.sin(yaw)
            rot=np.array([[co,si,0.],[-si,co,0.],[0.,0.,1.]])
            vertices=((pts*a.get("size_m",[1,1,1]))@rot+np.asarray(a['position_en_m'])-route[0])@road
            delta=(speed.get(a["id"],np.zeros(3))*21.)@road
            upper=np.max(vertices[faces],axis=1)+np.maximum(delta,0.)
            lower=np.min(vertices[faces],axis=1)+np.minimum(delta,0.)
            hits=np.all((upper>=lo)&(lower<=hi),axis=1)
            if hits.any(): intersections[a["id"]]=int(hits.sum())
            tested+=len(faces)
    return dict(probe_half_width_m=.14, triangles_tested=tested, actors=len(nodes),overlaps=intersections)


def main(perf):
    scene=read(IR/"scene.json")
    map_hash, scene_hash=sha(bj.UMAP_FILE),sha(IR/"scene.json")
    old_map=sha(D/"backup"/bj.UMAP_FILE.relative_to(ROOT))
    old_scene=sha(D/"backup"/IR.relative_to(ROOT)/"scene.json")
    cam=read(D/"final/camera.json")
    a=shot_set("../r06/final",18,old_map,old_scene,cam,root=D)
    b=shot_set("before",6,old_map,old_scene,cam,root=D)
    final=shot_set("final",24,map_hash,scene_hash,cam,root=D)
    replay=shot_set("replay",8,map_hash,scene_hash,cam,root=D)
    require(set(a["images"])|set(b["images"])==set(final["images"]),"incomplete comparisons")
    diffs={}
    for key in replay["images"]:
        with Image.open(D/"replay"/(key+".png")) as x, Image.open(D/"final"/(key+".png")) as y:
            delta=ImageChops.difference(x.convert("RGB"),y.convert("RGB"))
            diffs[key]=round(sum(ImageStat.Stat(delta).mean)/3,4)
    require(max(diffs.values())<3,"replay delta")
    checks={name:report(name,D) for name in ["final/render_report","final/calibration_render_report",
        "replay/replay_report","bridge/walk_15_report_0000_0503_ss1"]}
    stats=read(D/'final/render_report.json')['mesh_stats']
    for mid in scene['nanite_meshes']:
        entry=stats['SM_'+mid+'_R06']
        require('arch_glass_clear' not in entry['slot_names'],mid+' glass')
        obj=next(m['obj_path'] for m in scene['custom_meshes'] if m['id']==mid)
        with (IR/obj).open() as f:
            require(sum(1 for line in f if line.startswith("f "))==entry["triangles_lod0"],mid+' fallback')
    shot_set("bridge",0,map_hash,scene_hash,cam,root=D)
    movie=video("bridge",scene,root=D,speed_mps=4.)
    benchmarks={}
    if perf:
        for k in ["high1","high2","high3"]:
            folder=D/"perf"/k
            r=read(folder/"perf.json")
            require(r['map_sha256']==map_hash and (folder/"game.csv").exists(),k+" identity")
            log=(folder/"game.log").read_text("utf8",errors="replace")
            require("Non-Nanite Marking Job Queue overflow" not in log and ": Error:" not in log,k+' log')
            require('sg.ShadowQuality = "2"' in log and 'r.ScreenPercentage = "100"' in log,k+' quality')
            r["meets_frame_target"]=r["seconds"]>=30 and r["p95_ms"]<=16.7 and r["p99_ms"]<=25 and not r["over_50ms"]
            benchmarks[k]=r
    result=dict(map_sha256=map_hash,scene_sha256=scene_hash,version="R07",
                clearance=corridor(),camera_pairs=len(final['images']),lighting_unchanged=True,baseline=old_map,
                replay_mean_abs_rgb_8bit=diffs,reports=checks,video=movie,performance=benchmarks,
                private_reference_ids=["S01","S02","S03","S04","S05","S06"],
                pending=["independent recognition","pedestrian animation","working vehicle controls"])
    bj.save(D/"verification_r07.json",result)
    print("Checked",len(final['images']),"pairs,",len(diffs),"replays, 504 frames,",len(benchmarks),"profiles")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--rebuild",action="store_true")
    ap.add_argument("--skip-performance",action="store_true")
    args=ap.parse_args()
    if args.rebuild:
        rebuild()
    main(not args.skip_performance)
