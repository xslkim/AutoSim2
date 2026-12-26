"""Read-only checks for the A1 / R06 UE render, motion and game captures.

Run in the repo root. --rebuild also checks deterministic geometry and PBR output
in an isolated CPU folder. The script never loads private street photographs.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'tools'))
import beijing as bj

D=ROOT/'outputs/a1/r06'
ARCHIVE=ROOT/"outputs/a1/r07/backup"
FROZEN=(ARCHIVE / bj.UMAP_FILE.relative_to(ROOT)).is_file()
SOURCE_ROOT=ARCHIVE if FROZEN else ROOT
TARGET=bj.BATCH_ROOT/"_checks/r06" if FROZEN else D
IR=SOURCE_ROOT/'outputs/a1/day/city_ir'/bj.TILE
MAP=SOURCE_ROOT/bj.UMAP_FILE.relative_to(ROOT)
read=bj.read
sha=bj.digest


def require(state, note):
    if not state:
        raise RuntimeError(note)


def verify_build():
    _,_,ir,data=bj.build("build",street_r07=False,out_override=TARGET/'_checks/rebuild')
    files=[m['obj_path'] for m in data['custom_meshes']]
    files.extend(t['path'] for t in data['textures'] if t['id'].startswith('r06_'))
    require(len(files)==len(set(files))==41,"R06 artifact count")
    hashes={}
    for rel in files:
        hashes[rel]=sha(ir.parent/rel)
        require(hashes[rel]==sha(IR/rel),rel)
    bj.save(TARGET/'_checks/determinism.json',hashes)
    print("Matched 20 meshes and 21 procedural texture maps")


def report(name, folder=None):
    r=read((folder or D)/(name+'.json'))
    require(r['ok'] and r['reloaded_ok'] and not r['duplicate_actor_labels'],name)
    require(r['manual_control']=='Keep_Manual_A1',name+' marker')
    require(len(r['roughness_bindings'])>=15,name+' roughness')
    log=Path(r["log_path"]).read_text("utf8",errors="replace")
    require("PCD3D_SM6" in log and ": Error:" not in log,name+' RHI/log')
    # At build time the superseded map is opened first. Inspect both stages.
    current=log.split("AS2_SEQUENCE saved")[-1]
    require("Invalid material [" not in current,name+' stale binding')
    require("Non-Nanite Marking Job Queue overflow" not in log,name+' VSM overflow')
    require('R06_TrafficSequence' in r["labels"],name+' sequence')
    return dict(saved=True,actors=r["spawned_scene_actors"],lod0=r['total_scene_triangles_lod0'],
                materials=r["total_defined_materials"],roughness_bindings=len(r["roughness_bindings"]),
                prebuild_material_warnings=log.count("Invalid material ["),
                active_material_warnings=0,vsm_overflows=0,manual_marker=r['manual_control'])


def shot_set(name, count, map_hash, scene_hash, reference, root=None, check_lighting=True):
    root=root or D
    cam=read(root/name/'camera.json')
    require(cam['map_sha256']==map_hash and cam['scene_sha256']==scene_hash, name+' identity')
    require(len(cam['images'])==count,name+' count')
    if count:
        require(cam['supersample']==2,name+' SS')
    if check_lighting and name!='../r05/after':
        require(cam['lighting']==reference['lighting'],name+' lights')
    for view,digest in cam['images'].items():
        require({'roll_deg':0.,**cam['cameras'][view]}=={'roll_deg':0.,**reference['cameras'][view]},view+' camera')
        fp=root/name/(view+'.png')
        require(sha(fp)==digest,view+' SHA')
        with Image.open(fp) as im:
            require(im.size==((960,720) if view in ['right2m','fit64'] else (1920,1080)),view+' size')
            im.verify()
    return cam


def video(t, scene, root=None, speed_mps=1.5):
    root=root or D
    folder=root/t
    record=read(folder/'frames/frames_camera.json')
    mp4=folder/('A1-'+t+'.mp4')
    require(sha(mp4)==record['video_sha256'], t+' video hash')
    probe=subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0',
        '-show_entries','stream=width,height,codec_name,avg_frame_rate,duration,nb_read_frames',
        '-of','json',str(mp4)])
    info=json.loads(probe)['streams'][0]
    require([info['width'],info['height'],int(info['nb_read_frames']),float(info['duration']),info['avg_frame_rate']]==
            [1920,1080,504,21.,'24/1'], t+' properties')
    route=read(folder/'walk_15_route_0000_0503.json')
    require(sha(root/(t+'_route.json'))==record['route_sha256'],t+' route digest')
    require(len(route)==504 and route==read(root/(t+'_route.json')),t+' exported path')
    for name,frame in record['saved_key_frames'].items():
        require(sha(folder/'frames'/(name+'.png'))==frame['sha256'],t+' keyframe')
    geometry=np.asarray(route)[:,1:3]
    speed=np.linalg.norm(np.diff(geometry,axis=0),axis=1)*24
    require(np.max(abs(speed-speed_mps))<.00006,t+' camera speed')
    actors={a['id']:np.array(a['position_en_m'][:2]) for a in scene['props']}
    velocity={a['id']:np.array(a['velocity_en_mps']) for a in scene['r06_traffic']}
    obs=read(folder/'walk_15_report_0000_0503_ss1.json')['traffic_samples']
    require(set(obs)=={'0','252','503'},t+' traffic sampling')
    errors=[]
    for fr, cars in obs.items():
        require(len(cars)==15 and set(x[0] for x in cars)==set(velocity),t+' moving car IDs')
        for aid,x,y in cars:
            expect=actors[aid]+velocity[aid]*int(fr)/24
            errors.append(float(np.linalg.norm(expect-[x/100,-y/100])))
    require(max(errors)<.001,t+' scene trajectory')
    return dict(metadata=info,sha256=record['video_sha256'],moving_cars=len(velocity),UE_samples=len(errors),
                max_error_m=max(errors),path_length_m=round(float(speed.sum()/24),3))


def main(perf):
    scene=read(IR/'scene.json')
    h=sha(MAP)
    sh=sha(IR/'scene.json')
    cam=read(D/'final/camera.json')
    old=shot_set('../r05/after',18,sha(D/'backup'/MAP.relative_to(SOURCE_ROOT)),sha(D/'backup'/IR.relative_to(SOURCE_ROOT)/'scene.json'),cam)
    shot_set('final',18,h,sh,cam)
    replay=shot_set('replay',7,h,sh,cam)
    require(set(cam['images'])==set(old['images']),"R05 / R06 pairs")
    deltas={}
    for key in replay['images']:
        with Image.open(D/'replay'/(key+'.png')) as a, Image.open(D/'final'/(key+'.png')) as b:
            diff=ImageChops.difference(a.convert('RGB'),b.convert('RGB'))
            deltas[key]=round(sum(ImageStat.Stat(diff).mean)/3,4)
    require(max(deltas.values())<3,"restored view mismatch")
    reports={n:report(n) for n in ['final/render_report','final/calibration_render_report','replay/replay_report']}
    stats=read(D/'final/render_report.json')['mesh_stats']
    for mid in scene['nanite_meshes']:
        entry=stats['SM_'+mid+'_R06']
        require('arch_glass_clear' not in entry['slot_names'],mid+' glass')
        obj=next(m['obj_path'] for m in scene['custom_meshes'] if m['id']==mid)
        with (IR/obj).open() as f:
            require(sum(1 for line in f if line.startswith("f "))==entry["triangles_lod0"],mid+' fallback')
    videos={}
    for name in ['street','traffic']:
        shot_set(name,0,h,sh,cam)
        reports[name]=report(name+'/walk_15_report_0000_0503_ss1')
        videos[name]=video(name,scene)
    results={}
    if perf:
        for k in ['high1','high2','high3']:
            p=D/'perf'/k
            r=read(p/'perf.json')
            log=(p/'game.log').read_text('utf8',errors='ignore')
            require(r['map_sha256']==h and (p/'game.csv').exists(),k+' profile dataset')
            require('Non-Nanite Marking Job Queue overflow' not in log and ': Error:' not in log,k+' game')
            require('sg.ShadowQuality = "2"' in log and 'r.ScreenPercentage = "100"' in log,k+' quality')
            r['meets_frame_target']=r['seconds']>=30 and r['p95_ms']<=16.7 and r['p99_ms']<=25 and not r['over_50ms']
            results[k]=r
    result=dict(map_sha256=h,scene_sha256=sh,version="R06",camera_pairs=len(cam['images']),
        same_lighting_as_R05=cam['lighting']==old['lighting'],replay_mean_abs_rgb_8bit=deltas,
        nanite_meshes=scene["nanite_meshes"],reports=reports,videos=videos,performance=results,
        pending=["street survey for new blocks","independent recognition test","animated people","interactive vehicle controls"])
    bj.save(TARGET/'verification_r06.json',result)
    print("Verified",len(cam['images']),"pairs,",len(deltas),"reloads,",len(videos),"movies,",len(results),"game profiles")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--rebuild",action='store_true')
    parser.add_argument("--skip-performance",action='store_true')
    args=parser.parse_args()
    if args.rebuild:
        verify_build()
    main(not args.skip_performance)
