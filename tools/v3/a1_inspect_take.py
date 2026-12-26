"""Decode every frame. Flag frozen shots and rank seams for visual inspection."""
import argparse
import json
from pathlib import Path
import subprocess

import numpy as np


def inspect(path, expected, loop=False):
    spec=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height,nb_frames,avg_frame_rate,duration",
        "-of","json",str(path)]))["streams"][0]
    if int(spec["nb_frames"])!=expected or spec["avg_frame_rate"]!="24/1":
        raise ValueError(spec)
    frames=0
    first=prev=None
    change=[]
    cmd=["ffmpeg","-v","error","-xerror","-i",str(path),"-an","-vf","scale=480:270:flags=area",
         "-pix_fmt","gray","-f","rawvideo","-"]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as p:
        while True:
            data=p.stdout.read(480*270)
            if not data:
                break
            img=np.frombuffer(data,np.uint8).astype(np.float32).reshape(270,480)
            if prev is not None:
                change.append(float(np.abs(img-prev).mean()))
            else:
                first=img
            frames+=1
            prev=img
        if p.wait()!=0 or frames!=expected:
            raise ValueError(f"Decoded {frames} of {expected} frames")
    result=dict(file=path.name,stream=spec,decoded=frames,unit="Mean absolute 8-bit luma change at 480x270",
                low=float(np.min(change)),median=float(np.median(change)),p99=float(np.percentile(change,99)),
                peak=max(change),largest_transitions_to_frame=list(map(int,np.argsort(change)[-8:][::-1]+1)),
                frozen_pairs=int(np.count_nonzero(np.array(change)<.05)))
    if loop:
        result.update(seam=float(np.abs(first-prev).mean()))
        result.update(seam_as_percent_of_peak=100*result["seam"]/max(result["peak"],1.e-6))
    return result


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path",type=Path)
    take=ap.add_mutually_exclusive_group()
    take.add_argument("--loop",action="store_true")
    take.add_argument("--forecourt",action="store_true",help="Check the 48-second non-looping A1 forecourt walk")
    take.add_argument("--frames",type=int,help="Expected frame count for a fixed-step game take")
    args=ap.parse_args()
    if args.frames is not None and args.frames < 2:
        ap.error("--frames requires at least two frames for motion checks")
    result=inspect(args.path,args.frames or (1152 if args.loop or args.forecourt else 504),args.loop)
    print(json.dumps(result,indent=1))
    if result["frozen_pairs"] or result.get("seam",0)>result["peak"]*1.2:
        raise SystemExit(1)
