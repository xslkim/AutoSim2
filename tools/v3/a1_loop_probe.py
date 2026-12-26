"""Verify that animation resumes in the second cycle using actual -game frames.

Uses a fixed simulation tick. Never interpret frame time here as performance.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

import a1_game_bench as bench

TICKS = (120,132,576,1128,1151,1153,1176,1272,1284,1728)


EXCHANGE=(1824,1896,1920,1968,2303,2305,2424,2436,2880)


def measure(folder):
    images = {}
    for index,t in enumerate(TICKS):
        with Image.open(folder/f"tick_{t:04d}.png") as im:
            assert im.size==(1920,1080)
            images[t]=np.asarray(im.convert("RGB"),dtype=np.float32)
    def diff(a,b):
        delta=abs(images[a]-images[b])
        return dict(avg=float(delta.mean()),pct_changed=float((delta.mean(axis=2)>15.).mean()*100))
    repeats=[diff(t,t+1152) for t in (120,132,576)]
    results=dict(mode="UE -game, fixed simulation at 24 Hz. Separate from uncapped benchmark.",
                 times=TICKS,period_s=48.,repeat_pairs=repeats,first_half_second=diff(120,132),
                 second_half_second=diff(1272,1284),second_arc=diff(1272,1728),
                 first_arc=diff(120,576),two_ticks_at_wrap=diff(1151,1153))
    results["ok"]=(results["second_half_second"]["avg"]>1. and
                   results["second_arc"]["avg"]>10. and
                   max(r["avg"] for r in repeats)<results["second_half_second"]["avg"]*.65 and
                   results["two_ticks_at_wrap"]["avg"]<results["second_half_second"]["avg"]*1.15)
    if 2303 in TICKS:
        repeat = [diff(t,t+2304) for t in (120,132,576)]
        after = diff(2424,2436)
        wrap = diff(2303,2305)
        results["crossing_s"] = 96.
        results["two_cycles"] = repeat
        results["after_return"] = after
        results["wrap_after_return"] = wrap
        results["ok"] = (results["ok"] and after["avg"]>1. and
            wrap["avg"]<after["avg"]*1.15 and max(q["avg"] for q in repeat)<after["avg"]*.65)
    bench.bj.save(folder/"verification.json",results)
    print(json.dumps(results,indent=2))
    return results["ok"]


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--name",default="loop")
    ap.add_argument("--check-only",action="store_true")
    ap.add_argument("--exchange",action="store_true",help="Capture both crossing directions and test the 96 second wrap")
    a=ap.parse_args()
    if a.exchange:
        TICKS = tuple(sorted(set(TICKS+EXCHANGE)))
    with bench.bj.lock():
        if not a.check_only:
            bench.run(a.name,max(TICKS)+72,0,"",fixed_shots=TICKS)
        if not measure(bench.bj.BATCH_ROOT/"perf"/a.name):
            raise SystemExit(1)
