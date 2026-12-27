"""Consume only completed BJ04-C static IR. Never run the other agent's Python or change its folder."""
import argparse
from contextlib import contextmanager
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from time import monotonic, sleep
import uuid

from beijing_city import save
from beijing_local import OUT, ROOT, BLENDER, read
from beijing_routes import load_routes
from beijing_review_paths import review_root
import beijing_first_review
import beijing_overview

INPUT = "bj04-c"
FINAL = "bj04-c-final"
STOP = OUT/"BJ04.stop"
STATE = OUT/"queue.json"


@contextmanager
def one_process():
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/"BJ04.lock").open("a+b") as stream:
        stream.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(stream.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(stream,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield


def files(base):
    result = [Path(t) for t in ("ready.md","assignment.json","views.json","shop_checks.json")]
    if not (base/"ready.md").read_text("utf8").strip():
        raise ValueError("empty release note")
    for part in ("core","context"):
        f = Path(part)/"section.json"
        result.append(f)
        for row in read(base/f)["batches"]:
            name = Path(row["file"])
            if name.parent != Path(".") or name.suffix!=".npz":
                raise ValueError("Unexpected batch filename")
            result.append(Path(part)/name)
    for f in result:
        if (base/f).resolve() != base.resolve()/f or not (base/f).is_file():
            raise ValueError("Missing or linked input "+str(f))
    return result


def digest(base, names):
    sig = hashlib.sha256()
    for f in names:
        sig.update(f.as_posix().encode())
        sig.update(hashlib.sha256((base/f).read_bytes()).digest())
    return sig.hexdigest()


def publish(ticket,src,signature,paths):
    job = ticket["id"]
    if read(src/"assignment.json")["id"] != job:
        raise ValueError("Wrong assignment")
    tag = "bj04-stage-"+uuid.uuid4().hex[:10]
    stage = review_root(ROOT,tag)/job
    target = review_root(ROOT,FINAL)/job
    if target.resolve()!=target or (target.exists() and not (target/"receipt.json").is_file()):
        raise ValueError("Existing target was not created by this queue")
    for f in paths:
        (stage/f).parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(src/f,stage/f)
    if digest(stage,paths)!=signature:
        raise ValueError("Package changed during snapshot")
    start = monotonic()
    with (stage/"blender.log").open("wb") as log:
        subprocess.run([BLENDER,"-b","--factory-startup","--python-exit-code","1","--python",
                        ROOT/"tools/beijing_pack_preview.py","--",job,"--local-review","--review-set",tag,
                        "--width","1920","--samples","32"],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,
                       check=True,timeout=900)
    save(stage/"timing.json",dict(total=round(monotonic()-start,2),scope="render_only"))
    report,rows=beijing_first_review.review(ticket,tag)
    if not rows:
        raise ValueError("; ".join(report["issues"]))
    if not (src/"ready.md").is_file() or digest(src,files(src))!=signature:
        raise ValueError("Release withdrawn or superseded")
    save(stage/"receipt.json",dict(release=signature,issues=report["issues"]))
    target.parent.mkdir(exist_ok=True,parents=True)
    old = stage.parent/(job+"-previous")
    if target.exists():
        target.rename(old)
    try:
        stage.rename(target)
    except OSError:
        if old.exists():
            old.rename(target)
        raise
    if not old.exists():
        stage.parent.rmdir()
    return report["status"]


def refresh():
    r=subprocess.run([sys.executable,"-B",ROOT/"tools/beijing_first_review.py"],cwd=ROOT,check=False)
    if r.returncode not in (0,1):
        raise ValueError("Review refresh failed")
    beijing_overview.build()


def process(minutes,now=False, *, job_ids=None, after_publish=refresh, tickets=None):
    deadline=monotonic()+minutes*60
    jobs = load_routes()["C"] if tickets is None else tickets
    if job_ids is not None:
        by_id={t["id"]:t for t in jobs}
        jobs=[by_id[j] for j in job_ids]
    failures={}
    state={"pid":os.getpid(),"jobs":{},"minutes":minutes,"input":INPUT,"output":FINAL}
    def update(task):
        state.update(status=task,updated=datetime.now().isoformat(timespec="seconds"))
        save(STATE,state)
    if now:
        after_publish()
    while True:
        for t in jobs:
            if STOP.exists() or (minutes and monotonic()>=deadline):
                break
            job=t["id"]
            src=review_root(ROOT,INPUT)/job
            marked=src/"ready.md"
            dst=review_root(ROOT,FINAL)/job
            if not marked.is_file():
                state["jobs"][job]="blocked" if (src/"blocked.md").exists() else "waiting"
                continue
            sig=None
            try:
                if src.resolve()!=src or (src/"working.md").is_file():
                    raise ValueError("Linked input or active edit")
                names=files(src)
                sig=digest(src,names)
                if (dst/"receipt.json").exists() and read(dst/"receipt.json")["release"]==sig:
                    state["jobs"][job]="rendered"
                    continue
                if sig==failures.get(job):
                    continue
                update("rendering "+job)
                print(job, publish(t,src,sig,names),flush=True)
                state["jobs"][job]="rendered"
                after_publish()
            except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as e:
                print(job,str(e),flush=True)
                if sig:
                    failures[job]=sig
                state["jobs"][job]="inspect "+str(e)[:240]
        update("waiting")
        if STOP.exists() or monotonic()>=deadline or (len(state["jobs"])==len(jobs)
                and all(s in ("rendered","blocked") for s in state["jobs"].values())):
            break
        sleep(min(45,max(0,deadline-monotonic())))
    update("stopped")


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--minutes",type=int,default=0,help="0 for a single sweep, no background service")
    ap.add_argument("--refresh",action="store_true")
    args=ap.parse_args()
    if not 0<=args.minutes<=720:
        ap.error("Expected 0-720 minutes")
    with one_process():
        process(args.minutes,args.refresh)
