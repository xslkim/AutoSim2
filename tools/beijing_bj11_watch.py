"""One local BJ11 observer. Runs Blender serially only for frozen releases and complete groups."""
from collections import Counter
from contextlib import contextmanager
from datetime import datetime
import json
import os
from time import monotonic, sleep
import traceback

import beijing_bj11 as b
import beijing_bj11_join as join
import beijing_bj11_pages as pages

STATE=b.OUT/"progress.json"
STOP=b.OUT/"STOP"
RETRIES=2


@contextmanager
def single_observer():
    with (b.OUT/"watch.lock").open("a+b") as f:
        f.seek(0)
        if os.name=="nt":
            import msvcrt
            msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield


def save(work,state,label):
    state.update(status=label,updated=datetime.now().isoformat(timespec="seconds"))
    tmp=STATE.with_suffix(".tmp")
    for attempt in range(3):
        try:
            tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2),"utf8")
            tmp.replace(STATE)
            break
        except OSError:
            if attempt==2:
                traceback.print_exc()
            else:
                sleep(.25)
    try:
        pages.dashboard(work,state)
    except Exception:
        # An open file in a desktop viewer must not interrupt serial rendering.
        traceback.print_exc()


def render(t):
    job=t["id"]
    p,d=b.BASE/job,b.FINAL/job
    b.verify(t)
    paths=b.q.files(p)
    sig=b.q.digest(p,paths)
    expected=len(b.expected_views(t))
    rows=[]
    if (d/"receipt.json").is_file() and b.read(d/"receipt.json")["release"]==sig:
        review,rows=b.prev.old.prev.old.review.review(t,b.FINAL.name)
    if not rows or len(rows)!=expected:
        with b.gpu_slot():
            b.q.publish(t,p,sig,paths)
        review,rows=b.prev.old.prev.old.review.review(t,b.FINAL.name)
    b.need(b.q.digest(d,b.q.files(d))==sig==b.read(d/"receipt.json")["release"],"Stale snapshot")
    b.need(len(rows)==expected and bool(rows),"Incomplete render")
    b.q.save(b.OUT/job/"auto.json",review)
    return review["issues"]


def joint(group):
    join.prepare([group])
    p=join.DEST/group
    result=b.read(p/"check.json")
    flags=[]
    for k in ("runs","fixed"):
        for row in result[k]:
            if row["bad"] or row["hits"]:
                flags.append(f'{k} {row["id"]} 地面 {row["bad"]}，净空 {row["hits"]}')
    for k in ("walk","static_walk","turn","static_turn"):
        row=result.get(k)
        if row and (row["bad"] or row.get("hits",0)):
            flags.append(k+" 需复核")
    for key,row in b.read(p/"edges.json").items():
        if row.get("merged"):
            flags.append(key+" 路面合幅，需分方向核验")
        elif row["side_m"]>.20 or row["heading_deg"]>2:
            flags.append(key+" 边缘或方向差异")
    return flags


def dispatch(work,state,deadline):
    complete=set()
    blocked=set()
    finished_groups=set()
    errors={}
    attempts=Counter()

    def update(label):
        state["errors"]=[f"{key} · {value}" for key,value in errors.items()]
        save(work,state,label)

    def attempt(key,title,table,done,func):
        task=title+" · "+key
        attempts[task]+=1
        table[key]="检查中"
        update(task)
        try:
            flags=func()
        except b.QueueBusy:
            attempts[task]-=1
            table[key]="等待其他渲染释放资源"
            return
        except Exception as exc:
            traceback.print_exc()
            errors[task]=str(exc)[:300]
            if attempts[task]<RETRIES:
                table[key]="将自动重试"
                return
            table[key]="异常待查"
            if done is complete:
                blocked.add(key)
        else:
            table[key]="有异常待复核" if flags else "已出图，待目视"
            errors.pop(task,None)
            if flags:
                errors[task]="，".join(flags)[:480]
                if done is complete:
                    blocked.add(key)
        done.add(key)

    def stopped():
        return STOP.exists() or monotonic()>=deadline

    while not stopped():
        for job,t in work.items():
            if stopped():break
            if job in complete:continue
            folder=b.BASE/job
            if (folder/"blocked.md").exists():
                state["jobs"][job]="有阻塞记录"
                complete.add(job)
                blocked.add(job)
                errors[job]="请看本段 blocked.md"
            elif (folder/"ready.md").is_file() and not (folder/"working.md").exists():
                attempt(job,"单段渲染",state["jobs"],complete,lambda:render(t))
            else:
                state["jobs"][job]=next((desc for name,desc in [
                    ("deferred.md","待回补"),("check.json","已组装"),("assignment.json","组装中")]
                    if (folder/name).is_file()),"待交")
        for group,members in join.GROUPS.items():
            if stopped():break
            if group in finished_groups:continue
            current=set(members).intersection(work)
            if current & blocked:
                state["groups"][group]="缺有效单段，保留其他组"
                finished_groups.add(group)
            elif current <= complete:
                attempt(group,"联合复测",state["groups"],finished_groups,lambda:joint(group))
        if len(complete)==len(work) and len(finished_groups)==len(join.GROUPS):
            update("自动检查已结束，存在待核项" if errors else "自动出图结束，待目视验收")
            return
        update("等待下一份交付")
        sleep(min(35,max(0,deadline-monotonic())))
    update("已按标记停止" if STOP.exists() else "本次监听时间已到，已有交付保留")


def watch(work,minutes):
    b.need(0<minutes<=1440,"1..1440 minutes")
    b.need(not STOP.exists(),"BJ11 STOP exists")
    with single_observer():
        b.q.INPUT,b.q.FINAL=b.BASE.name,b.FINAL.name
        state=dict(pid=os.getpid(),minutes=minutes,started=datetime.now().isoformat(timespec="seconds"),
                   jobs={j:"待交" for j in work},groups={g:"等待本组交付" for g in join.GROUPS},errors=[])
        dispatch(work,state,monotonic()+60*minutes)
