"""Paired street photography for BJ13. Source releases and camera registrations are read-only."""
from pathlib import Path
import json, math, sys
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/beijing_show/BJ13'
SRC=ROOT/'outputs/beijing_local/versions/bj13-final'
read=lambda path:json.loads(path.read_bytes())
def save(p,obj):
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=1),'utf8')
def shots():
    data=[]
    def add(key,job,title,eye,to,lens,az,el=29,exp=0):
        data.append(dict(id=key,job=job,title=title,eye=eye,target=to,hfov=lens,sun=az,alt=el,ev=exp))
    add('P01','fengke','丰台 · 丰科路商务区',[-14051,-9732,149],[-14232,-9340,9],80,132,25)
    add('P02','taiyanggong','朝阳 · 太阳宫中路',[-1464,6544,46],[-1334,6712,18],52,133,26)
    add('P03','tiancun','海淀 · 田村路京粮广场',[-17682,1955,4.2],[-17625,1983,4.1],59,158,31)
    add('P04','taiyanggong','朝阳 · 太阳宫街头',[-1358.2,6666.5,1.18],[-1351.54,6667.893,1.065],49,211,32,.18)
    for i,(job,title,az,el,exp) in enumerate([
        ('fengke','丰台 · 丰科路',197,38,.1),('taiyanggong','朝阳 · 太阳宫中路',207,31,0),
        ('tiancun','海淀 · 田村路',156,34,.05),('nanyuan-brt','丰台 · 南苑路快速公交',118,29,0),
        ('shangdi-ten','海淀 · 上地十街',155,30,0),('fushi-brt','海淀 · 阜石路高架',156,27,.65),
        ('fengtai-abp','丰台 · 总部基地',157,33,0),('jinchan','朝阳 · 金蝉西路',132,26,0),
        ('shangdi-five','海淀 · 上地五街',155,34,.32),('xingong','丰台 · 槐房西路新宫站',118,25,0)
    ],1):
        ref={6:'Ref_W21_axis',7:'Route_01'}.get(i,'Main')
        v=next(v for v in read(SRC/job/'views.json') if v['id']==ref)
        x,y=v['eye'][:2]
        a=math.atan2(v['target'][0]-x,v['target'][1]-y)
        if i==3: x,y,a=-17670.893,1958.865,math.radians(89.)
        if i==6: x,y,a=-18070.,1619.30,math.radians(114.53)
        if i==8: x,y,a=3217.2,-5051.5,math.radians(354)
        add(f'D{i:02}',job,title,[x,y,1.45],[x+50*math.sin(a),y+50*math.cos(a),.55],75,az,el,exp)
    return data

def sections(job,traffic=True):
    parts=[SRC/job/'core']
    if job!='fengke':parts.append(SRC/job/'context')
    for key in ['surround','detail','actors','ego']:
        folder=OUT/key/job
        if (folder/'section.json').exists() and (traffic or key not in ('actors','ego')):
            parts.append(folder)
    return parts

if __name__=='__main__':
    for s in ['QA','Cycles','UE','draft','export']: (OUT/s).mkdir(exist_ok=True,parents=True)
    save(OUT/'cameras.json',shots())
