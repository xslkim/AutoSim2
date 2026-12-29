"""Read only the frozen handoffs and this round's rendered packages. Write to agent1 only."""
from itertools import combinations
from pathlib import Path
import json
import math
import os
import re
from unittest.mock import patch
import numpy as np
import shapely as sh
from PIL import Image
import beijing_bj08 as roads
import beijing_bj11_join as join
from beijing_bj10_screen import sections
from beijing_bj11_traffic import _vehicles
import beijing_bj12_traffic as traffic
import beijing_bj13 as bj13
import beijing_view_checks
import beijing_polish as p

VERSIONS=('before','after')

def require(condition,message):
    if not condition:raise ValueError(message)

def sweep(core,lines):
    strips={name:sh.LineString(pts).buffer(1.05,cap_style='flat') for name,pts,_ in lines}
    contacts=[]
    for height in (.18,.53,.78,1.15,1.88):
        for mobile,curves,mats in sections(core,height):
            for name,footprint in strips.items():
                ids=np.flatnonzero(sh.intersects(curves,footprint))
                if len(ids):
                    contacts.append(dict(id=name,height=height,traffic=mobile,count=len(ids),
                        materials=sorted(set(mats[ids].tolist())),first=list(curves[ids[0]].centroid.coords[0])))
    return contacts

def markings(core,code,body):
    sec=p.read(core/'section.json')
    mats=sec['materials']
    patch=[]; slow=[]; crosses=[]; stop=[]; straight=[]; turns=[]
    with np.load(core/sec['batches'][0]['file']) as buf:
        verts=buf['verts'].reshape(-1,3)[buf['loops']].astype(float)
        starts,counts,idx=(buf[k] for k in ('loop_starts','loop_totals','mat_indices'))
    for s,n,m in zip(starts,counts,idx):
        if not mats[m]['name'].endswith(('WhiteLine','FadedArrow','BikeLaneDarkRed')):continue
        pts=verts[s:s+n]
        z=round(float(pts[0,2]),6)
        if z>.009 or np.ptp(pts[:,2])>.0001:continue
        poly=sh.Polygon(pts[:,:2])
        if poly.area<.00001 or not poly.is_valid:continue
        if mats[m]['name'].endswith('BikeLaneDarkRed'):
            slow.append(poly)
            continue
        x,y=poly.centroid.coords[0]
        if code=='H03' and -13508<x<-13494 and 15373<y<15387 and z==.0038:
            (straight if y>15380 else turns).append(poly)
        if poly.distance(body)>12.:continue
        patch.append(poly)
        if code=='H03':
            # The signed exporter triangulates buffered line strips.
            if z==.0036 and 15032<y<15033 and 2.80<poly.area<2.95:stop.append(poly)
            if z==.0038 and 15034<y<15036 and .94<poly.area<1.01:crosses.append(poly)
    def overlap(polys):
        return round(float(body.intersection(sh.union_all(polys)).area),6)
    data=dict(paint_m2=overlap(patch),slow_m2=overlap(slow))
    if code=='H03':
        require(stop and crosses,'Missing stop or crosswalk')
        data.update(stop_m2=overlap(stop),crosswalk_m2=overlap(crosses),
                    stop_clearance_m=round(body.distance(sh.union_all(stop)),3),
                    crosswalk_clearance_m=round(body.distance(sh.union_all(crosses)),3),
                    straight_faces=len(straight),turn_faces=len(turns),
                    turn_heads=sum(len(a.exterior.coords)==4 for a in turns))
    return data

def tower_projection(folder):
    """Unoccluded material bounds. Compare top/left edges against the registered view."""
    cam=next(v for v in p.cameras('H01') if v['id']=='Ref_SD_01_facade')
    w,h=cam['frame_wh']
    eye=np.array(cam['eye'])
    front=np.array(cam['target'])-eye
    front/=np.linalg.norm(front)
    right=np.cross(front,[0.,0.,1.])
    right/=np.linalg.norm(right)
    up=np.cross(right,front)
    focal=w/(2*math.tan(math.radians(cam['hfov'])*.5))
    sec=p.read(folder/'section.json')
    names=[m['name'] for m in sec['materials']]
    result={}
    with np.load(folder/sec['batches'][0]['file']) as batch:
        pts=batch['verts'].reshape(-1,3)[batch['loops']].astype(float)
        mats=np.repeat(batch['mat_indices'],batch['loop_totals'])
        for name in ['SC_W_TerraMain','SC_W_RibbonGlass','SC_W_PodiumWhite']:
            d=pts[mats==names.index(name)]-eye
            horizontal=.5+focal*(d@right)/(d@front)/w
            vertical=.5-focal*(d@up)/(d@front)/h
            result[name]=[round(float(z),4) for z in
                          (horizontal.min(),vertical.min(),horizontal.max(),vertical.max())]
    return result

def segment(version,code,job):
    d=p.CPU/version/job
    core=d/'core'
    t=p.read(d/'assignment.json')
    cams=p.read(d/'views.json')
    require(cams==p.read(p.OLD/job/'views.json'),job+' camera drift')
    cars=list(_vehicles(core))
    origin=(-13026.,13978.5) if code=='H01' else (-13498.,15033.33)
    center,_,body=min(cars,key=lambda c:math.dist(c[0],origin))
    road,masks=roads.surfaces(core)
    clearance={v['id']:round(min(sh.Point(v['eye'][:2]).distance(b) for _,_,b in cars),3)
               for v in cams+[p.holdout()[code]]}
    stats=p.read(d/'build.json')
    if code=='H01':stats['facade_bounds_ltrb']=tower_projection(d/'context')
    stats.update(camera_clearance_m=clearance,
        car_xy=center.round(4).tolist(),body_m2=round(body.area,4),
        other_car_gap_m=round(min(body.distance(v) for _,_,v in cars if v is not body),4),
        min_pair_m=round(min(u.distance(v) for (_,_,u),(_,_,v) in combinations(cars,2)),4),
        off_asphalt_m2=round(body.difference(road).area,6),
        paint=markings(core,code,body),surfaces=roads.audit(d),probes=roads.probe(t,road,masks),
        shops={k:p.read(d/'shop_checks.json')[k] for k in ['total','blocked']},
        vehicles=traffic.check(job,d),collisions=bj13.driving(t,d),view_checks=beijing_view_checks.check(d),
        coverage=p.read(d/'coverage.json'),routes=p.read(d/'drive.json'),lines=p.lines(code),
        strip_hits=sweep(core,p.lines(code)))
    return stats

def joint(version):
    base=p.CPU/version
    with patch.multiple(join.prior.previous,GROUPS=join.GROUPS,probes=lambda jobs:p.read(p.JOIN/'plan.json')['seams']):
        edges=join.prior.edges(['shangdi'],lambda job:(base if job in p.JOBS.values() else p.OLD)/job)
    results=p.read(base/'joined/shangdi/check.json')
    results['edges']=edges
    tower=p.read(base/'joined/shangdi/tower/section.json')
    results['standalone']=len(tower['batches'])
    for job in p.read(p.JOIN/'sources.json'):
        d=(base if job in p.JOBS.values() else p.OLD)/job
        require(not any(m['name'].startswith('SC_W_') for m in p.read(d/'core/section.json')['materials']),'tower in core')
    return results

def validates(data):
    errors=[]
    def expect(test,label):
        if not test:errors.append(label)
    for c in p.JOBS:
        a,b=(data[v][c] for v in VERSIONS)
        expect(a.get('arrays_identical'),c+' replay')
        expect(min(b['camera_clearance_m'].values())>0,c+' camera')
        expect(not b['paint']['paint_m2'] and not b['paint']['slow_m2'] and not b['off_asphalt_m2'],c+' vehicle')
        expect(not b['vehicles']['issues'] and not b['collisions']['issues'] and b['vehicles']['vehicles']==a['vehicles']['vehicles'],c+' collisions')
        expect(not b['strip_hits'],c+' strip')
        expect(not b['shops']['blocked'] and b['shops']['total']==a['shops']['total'],c+' shops')
        expect(not b['view_checks']['issues'],c+' view checks')
        expect(not any(row['miss'] for row in b['probes'].values()) and b['surfaces']['covered_m2']<=1,c+' probes')
        expect(not any(row['misses'] for row in b['coverage']['combined'].values()),c+' coverage')
        expect(all(x['bad']==x['hits']==0 for k in ('fixed','runs') for x in b['routes'][k]),c+' local drive')
    a,b=(data[v]['H03']['paint'] for v in VERSIONS)
    expect(a['stop_m2']>.7 and a['crosswalk_m2']>1.8 and b['stop_m2']==b['crosswalk_m2']==0,'white car')
    expect(a['straight_faces']==2 and b['straight_faces']==0 and b['turn_heads']==a['turn_heads']==2,'arrows')
    expect(data['before']['H01']['camera_clearance_m']['Route_01']==0,'original camera conflict')
    for v in VERSIONS:
        rows=data[v]['joint']
        expect(len(rows['edges'])==7 and rows['standalone']==1 and rows['traffic_layers']==4,v+' joint')
        expect(all(x['delta_m']<.005 for x in rows['edges'].values()),v+' seams')
        for run in ('fixed','runs'):
            expect(len(rows[run])==11 and all(x['bad']==x['hits']==0 for x in rows[run]),v+' '+run)
    return errors

def audit():
    p.lock('verify')
    data={}
    for version in VERSIONS:
        data[version]={c:segment(version,c,j) for c,j in p.JOBS.items()}
        data[version]['joint']=joint(version)
        for c in p.JOBS:
            r=data[version][c]
            print(version,c,r['paint'],r['strip_hits'][:2],r['vehicles']['warnings'],flush=True)
    data['issues']=validates(data)
    data['hashes']=p.read(p.QA/'hash-check.json')
    p.save(p.QA/'checks.json',data)
    require(not data['issues'],data['issues'])


NOTES={
'H01':{
'Ref_SD_01_facade':('SD_01_facade','先看弧形窗带两端，再看蓝灰玻璃筒与白色门廊。右翼受单段裁界限制，水平展开仍小于街景。'),
'Route_01':('N01-SJ-F','银车已退至镜头后。路牌移到行车带外。左图方向和站位不同，四街远端请另看联合道路。'),
'Ref_SD_01_axis':('SD_01_axis','白栏在弧形绿岛前收口，左侧冬树恢复。路牌后的乔木疏密与实景仍有差异。'),
'Main':('N01-SC-F','实创只在右上露出一角。沿银行一侧看树列、分隔岛和栏杆的相对位置。'),
'Offset':('N01-SC-F','眼位处于两列护栏之间，能核对绿岛前缘。单看这张很难确定街名。')},
'H03':{
'Ref_SD_02_facade':('SD_02_facade','看过街线收敛、停车出口上方的玻璃转角及后排深色塔楼。立面分格为估算。'),
'BJ11_H03_01':('H03-SJ-F','八街北行，白车已退回停止线前。左图来自十街，仅借看街道设施，无法据此核实八街实景。'),
'BJ13_H03_01':('H03-JJ-F','九街丁字口。中央只保留分道线，两侧为左右转。百度白色方向浮标不作为路面标线。'),
'BJ13_H03_02':('H03-JJ-R','侧向复查斑马线、中央白栏及园区铁栅。远端建筑仍少。'),
'BJ11_H03_02':('H03-SJ-R','八街向南。单段图只含有限补景，接头另看联合图。左图为十街借图。'),
'Ref_SD_02_axis':('SD_02_axis','过街线外的两枚多余直箭已去掉，左侧塔楼轮廓和右侧冬树可比。'),
'Ref_SD_detail_03':('SD_detail_03','与轴向同站变焦。核对首层檐口、亭窗、闸杆和横竖压条，旧有店招文字未经本轮核实。'),
'Main':('H03-SJ-F','十街向东。车棚、慢行带和入口相对位置可见。远处塔楼和身旁行人仍偏少。'),
'Offset':('H03-SJ-F','斜看商业裙房和竖向玻璃，树干与出口错开。东端天际线偏空。')}}
LABELS={'north':'信息路北行 · 实创前场','ten':'十街东行 · 辉煌国际','nine':'九街丁字口 · 南行','eight':'八街口 · 北行'}

def url(f):
    from urllib.parse import quote
    require(f.is_file(),str(f))
    return quote(os.path.relpath(f,p.QA).replace('\\','/'),safe='/.-_')

def template(name,out,key,data):
    doc=(p.ROOT/'tools'/('beijing_polish_'+name+'.html')).read_text('utf8')
    require(doc.count(key)==1,key)
    html=doc.replace(key,json.dumps(data,ensure_ascii=False).replace('<',r'\u003c'))
    p.local(p.QA/out).write_text(html,'utf8')

def check_image(f,cam,width):
    with Image.open(f) as im:
        require(im.format=='PNG' and im.size==(width,p.height(cam,width)),str(f))
        im.verify()
    meta=p.read(f.with_suffix('.json'))
    require(meta['camera']==cam,'pose '+str(f))
    return meta

def engine_runs():
    result=[]
    for log in sorted((p.SHOW/'QA').glob('*.log')):
        if not log.name.startswith(('UE-','proof-')):continue
        text=log.read_text('utf8',errors='replace')
        notes=log.with_suffix('.txt')
        trace=notes.read_text('utf8') if notes.exists() else ''
        slots=re.findall(r'slots verified \w+ (\d+)',trace)
        result.append(dict(log=url(log),run=log.stem,completed=trace.rstrip().endswith('DONE'),
            saved=trace.count(' SAVED '),verified_meshes=len(slots),material_slots=sum(map(int,slots)),
            errors=sum('Error: ' in line for line in text.splitlines()),
            tangent_notices=text.count('nearly zero tangents'),imports=trace.count('full geometry '),
            material_warnings=[line for line in text.splitlines() if
                re.search('warning:.*material|material.*(?:warning:|failed to compile)|failed to load.*material',line,re.I)][:10],
            vsm=[line for line in text.splitlines() if 'Warning:' in line and ('[VSM]' in line or 'Virtual Shadow' in line)]))
    return result

def gallery():
    p.lock('verify')
    audit=p.read(p.QA/'checks.json')
    require(not validates(audit),'Audit not clean')
    refs=p.refs()
    rows=[]; blind=[]; formal=[]; roads_data=dict(paths={},joint={})
    for c,job in p.JOBS.items():
        cameras={v['id']:v for v in p.cameras(c)}
        require(set(NOTES[c])==set(cameras),'Incomplete coverage '+c)
        pool=[k for k in refs if k.startswith(('SD_01','H01','N01') if c=='H01' else ('SD_02','SD_detail','H03'))]
        for key,(primary,note) in NOTES[c].items():
            cam=cameras[key]
            require(cam.get('reference',primary)==primary,primary)
            options=[]
            for k in sorted(pool,key=lambda k:k!=primary):
                item=refs[k]
                relation='同段参考'
                if (key.startswith('BJ11') or (c=='H03' and (key.startswith('BJ13')!=k.startswith('H03-JJ'))) or k.startswith('H01-SJ')):
                    relation='邻段借图'
                options.append(dict(id=k,src=url(item['src']),date=item['date'],heading=item['heading'],relation=relation))
            pairs={}
            for mode in (['preview','Cycles','UE'] if key in p.TARGET[c] else ['preview']):
                folder=p.SHOW/mode
                files=[folder/v/c/(key+'.png') for v in VERSIONS]
                meta=[check_image(f,cam,864 if mode=='preview' else 2400) for f in files]
                require(p.sha(files[0])!=p.sha(files[1]) or mode=='preview',key+' identical')
                for a in ('version','device','samples','exposure','lighting','origin','warmup'):
                    require(meta[0].get(a)==meta[1].get(a),'different '+a)
                pairs[mode]=[url(f) for f in files]
                if mode!='preview':
                    for f,m,version in zip(files,meta,VERSIONS):
                        if mode=='UE':check_image(p.SHOW/'ue-proof'/version/c/f.name,cam,960)
                        formal.append(dict(job=c,view=key,revision=version,engine=mode,path=url(f),sha256=p.sha(f),
                            image_wh=[2400,p.height(cam,2400)],meta=m))
            rows.append(dict(job=c,id=key,note=note,exact='reference' in cam,refs=options,pairs=pairs))
        v=p.holdout()[c]
        f=p.SHOW/'hold/after'/c/(v['id']+'.png')
        check_image(f,v,1920)
        blind.append(dict(id=v['id'],src=url(f),answer='信息路 · 实创大厦前场' if c=='H01' else '上地十街 · 辉煌国际广场'))
        for v in p.sequence(c):
            f=p.SHOW/'drive/after'/c/(v['id']+'.png')
            check_image(f,v,768)
            roads_data['paths'].setdefault(LABELS[v['id'].split('-')[0]],[]).append(url(f))
    fault=p.SHOW/'draft02/drive/H01/north-02.png'
    if fault.exists():roads_data['fault']=[url(fault),url(p.SHOW/'drive/after/H01/north-02.png')]
    for key in ['Ref_SD_01_facade','Route_01','BJ11_H03_02']+p.read(p.JOIN/'plan.json')['directions']:
        duo=[p.SHOW/'linked'/version/'joint'/(key+'.png') for version in VERSIONS]
        cams=[p.read(f.with_suffix('.json'))['camera'] for f in duo]
        require(cams[0]==cams[1],key)
        for f in duo:check_image(f,cams[0],1200)
        roads_data['joint'][key]=[url(f) for f in duo]
    require(len(formal)==20 and len(set(r['sha256'] for r in formal))==20,'expected 20 unique final images')
    runs=engine_runs()
    used=set(r['meta']['run'] for r in formal if r['engine']=='UE')
    require(used and used<={r['run'] for r in runs if r['completed'] and not r['errors']},'UE run not verified')
    p.save(p.QA/'renders.json',dict(final=formal,ue=runs))
    p.save(p.QA/'revision.json',{p.relative(f):p.sha(f) for f in [*p.SOURCE.rglob('*.py'),
        *(p.ROOT/'tools').glob('beijing_polish*'),*(p.CPU/'after').rglob('*.npz')] if f.is_file()})
    evidence=[dict(id=k,src=url(v['src']),date=v['date'],heading=v['heading']) for k,v in refs.items()]
    p.save(p.QA/'evidence.json',evidence)
    audit.update(render_count=len(formal),ue=runs,blind='待测',hashes=p.read(p.QA/'hash-check.json'))
    p.save(p.QA/'checks.json',audit)
    template('viewer','index.html','__POLISH_DATA__',dict(rows=rows,blind=blind))
    template('roads','roads.html','__ROADS__',roads_data)
    p.local(p.QA/'blind.html').write_text('<!doctype html><meta charset="utf-8"><title>街景留验</title>'
        '<meta http-equiv="refresh" content="0;url=index.html#blind"><a href="index.html#blind">进入留验</a>','utf8')
    print('Gallery',len(rows),'original cameras,',len(formal),'final images,',len(blind),'unscored holdouts')

