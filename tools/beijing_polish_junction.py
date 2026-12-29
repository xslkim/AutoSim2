"""Agent 1, Q01-H03-F review in an isolated supplement to frontage. No release writes."""
from pathlib import Path
import sys,math,shutil,subprocess,runpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import beijing_polish as p
import beijing_polish_frontage as previous
SRC = p.SOURCE/'shangdi-ten/junction'
BASE = p.QA/'junction'
SHOW = p.SHOW/'junction'
CPU = p.CPU/'junction'
JOB = 'shangdi-ten'
ORIG = previous.CPU/'after'
PIC = p.ROOT.parent/'AutoSim2-input/BJ03/polish/01/Q01-H03-F.png'
KEYS = ['BJ13_H03_01','BJ13_H03_02','NorthApproach']

def build():
    for name,h in p.read(previous.BASE/'checks.json')['source'].items():
        if p.sha(p.ROOT/name)!=h: raise ValueError(name)
    source=BASE/'layer'/JOB
    source.mkdir(parents=True,exist_ok=True)
    for folder in (p.SOURCE/JOB,p.SOURCE/JOB/'building-study',p.SOURCE/JOB/'frontage',SRC):
        for f in folder.glob('*.py'):
            shutil.copyfile(f,source/f.name)
    p.SOURCE=BASE/'layer'
    p.CPU=CPU
    p.build('after','H03')
    for name in ('shangdi-info/core','joined/shangdi/tower'):
        shutil.copytree(ORIG/name,CPU/'after'/name,dirs_exist_ok=True)
    import numpy as np
    for part in ('core','context'):
        a,b=[folder/JOB/part for folder in (ORIG,CPU/'after')]
        for row in p.read(a/'section.json')['batches']:
            if row['name']==JOB+'_street':continue
            with np.load(a/row['file']) as old,np.load(b/row['file']) as new:
                if old.files!=new.files or any(not np.array_equal(old[k],new[k]) for k in old.files):
                    raise ValueError(row['name'])

def blender(step,version):
    p.CPU=previous.CPU if version=='before' else CPU
    p.SHOW=SHOW/version
    if step=='proof':
        frozen=p.cameras
        def cameras(k):
            cams=frozen(k)
            # Estimated longitudinal position. Pano bearing and pitch are recorded, FOV estimated.
            h=math.radians(158.)
            eye=[-13507.1,15393.6,2.15]
            cams.append(dict(id='NorthApproach',eye=eye,target=[eye[0]+50*math.sin(h),eye[1]+50*math.cos(h),
                eye[2]+50*math.tan(math.radians(-1.21))],job=JOB,hfov=79.2,frame_wh=[1015,938],
                sun=161.,alt=29.,ev=0.,traffic_s=0.))
            return cams
        p.cameras=cameras
        p.TARGET={'H03':KEYS}
    sys.argv=['blender','--',step,'after','H03']
    runpy.run_path(str(p.ROOT/'tools/beijing_polish_cycles.py'))

def render():
    for stage,rev in [('proof','before'),('proof','after'),('preview','after'),('join','after')]:
        with (BASE/(stage+'-'+rev+'.log')).open('wb') as log:
            subprocess.run([p.BLENDER,'-b','--factory-startup','--python-exit-code','1','--python',__file__,
                            '--',stage,rev],cwd=p.ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)

def check():
    import os
    from PIL import Image
    import beijing_polish_audit as qa
    p.CPU=CPU
    h01='shangdi-info/assignment.json'
    shutil.copyfile(ORIG/h01,CPU/'after'/h01)
    before=p.read(previous.BASE/'geometry.json')['geometry']['H03']
    now=qa.segment('after','H03',JOB)
    joined=qa.joint('after')
    assert before['paint']['turn_heads']==2 and not now['paint']['turn_heads']
    assert not any(now['paint'][k] for k in ('straight_faces','turn_faces','stop_m2','crosswalk_m2'))
    assert not any(now[k]['issues'] for k in ('view_checks','vehicles','collisions'))
    assert not now['strip_hits'] and not now['shops']['blocked'] and min(now['camera_clearance_m'].values())>0
    assert all(not c['misses'] for c in now['coverage']['combined'].values())
    assert len(joined['edges'])==7 and all(e['delta_m']<.005 for e in joined['edges'].values())
    for run,n in [(joined,11),(now['routes'],3)]:
        for key in ('runs','fixed'):
            assert len(run[key])==n and all(not r['bad'] and not r['hits'] for r in run[key])
    hashes={}
    for k in KEYS:
        pair=[]
        for v in ('before','after'):
            file=SHOW/v/'proof/after/H03'/(k+'.png')
            r=p.read(file.with_suffix('.json'))
            pair.append([r[key] for key in ('camera','exposure','samples','device','version')])
            with Image.open(file) as im: im.verify()
            hashes[p.relative(file)]=p.sha(file)
        assert pair[0]==pair[1]
    p.save(BASE/'checks.json',dict(prior=before['paint'],current=now,joint=joined,frames=hashes,
        source=p.sha(SRC/'street.py'),reference=p.sha(PIC)))
    def uri(f):
        assert f.is_file()
        return os.path.relpath(f,BASE).replace(chr(92),'/')
    page="""<!doctype html><html lang="zh-CN"><meta charset=utf-8><meta name="viewport" content="width=device-width,initial-scale=1">
<title>上地九街 · 北进口复核</title><style>
body{background:#f4f5f1;color:#182c2e;font:16px/1.6 system-ui;margin:2% 3%}h1{font-size:26px}h2{font-size:19px;margin-bottom:6px}
p{max-width:85ch}a{color:#075854}section{display:flex;gap:12px;align-items:flex-start}
figure{margin:0;flex:1;background:white}figcaption{padding:8px}img{width:100%;display:block}
@media(max-width:730px){section{display:block}figure{margin-bottom:12px}}</style>
<h1>创业北路进入上地九街</h1><p>2023 年 1 月的北进口补拍中能看到西侧慢行道白线。画面没有清楚显示左右转箭头或中心分道线，车辆也遮住了部分路面。试改范围限于停止线上游约 30 米，保留停止线和斑马线，收回两侧红色铺装。模型的绿带仍稀，南侧园区楼体偏近。</p>
<p>第一组为估算站位，后两组保留登记相机。前后均为同参数 Cycles 小图。只供本机复核，未替换已验收版本。</p>"""
    for k,label in [('NorthApproach','北进口补拍对照'),('BJ13_H03_01','原机位 · 面向丁字口'),('BJ13_H03_02','原机位 · 西侧接近路口')]:
        page+='<h2>'+label+'</h2><section>'
        images=[('百度街景 · Q01-H03-F',PIC)] if k=='NorthApproach' else []
        images.extend((s,SHOW/v/'proof/after/H03'/(k+'.png')) for s,v in [('上一版','before'),('试改','after')])
        for caption,f in images:
            page+=f'<figure><figcaption>{caption}</figcaption><a href="{uri(f)}"><img src="{uri(f)}" alt="{caption}"></a></figure>'
        page+='</section>'
    page+='<p>9 个原机位、3 条单段路线、11 条联合路线和 7 个接头复查通过。旧版检查要求保留两枚转向箭头，本次单列新证据判据。东侧白栏范围缺少连续侧视，保持原状。UE 未复拍。</p><p><a href="checks.json">检查记录</a>　<a href="../frontage/index.html">建筑对照</a></p></html>'
    (BASE/'index.html').write_text(page,'utf8')
    print('OK',len(hashes),now['paint'],len(joined['edges']))

if __name__=='__main__':
    if '--' in sys.argv:blender(*sys.argv[sys.argv.index('--')+1:])
    else:
        if 'build' in sys.argv:build()
        if 'render' in sys.argv:render()
        if 'check' in sys.argv:check()

