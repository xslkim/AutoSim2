"""Build a local-only viewer. References remain in the private street-view archive."""
import json,os,re,sys,math
from pathlib import Path
from urllib.parse import quote
from beijing_polish_review import m,p,A,SHOW,JOBS,loc,views,REV
from beijing_polish_review_checks import photos,frame

SITES={
 'H02':('高立二千','上地五街','7 号','BJ13 原版','7 号候选'),
 'C09':('太阳宫凯德','太阳宫中路','3 号','BJ13 原版','3 号候选'),
 'H06':('清河站','西广场','2 号','BJ13 原版','2 号候选'),
 'F01':('和义农场','南苑路 BRT','4 号','BJ13 原版','4 号候选'),
 'HH':('辉煌国际','上地十街','6 号补拍','首轮建筑版','现有商铺版'),
 'H01':('实创大厦','上地信息路','5 号补拍','首轮建筑版','现有幕墙版'),
 'SJ':('上地四街','东口 · 接头','6 号补拍','联合原场景','联合候选场景'),
 'JJ':('上地九街','丁字口 · 道路','5 号补拍','路口原版','路口试改版')}
# Each entry is tied to a photo, never to the nearest available marketing image.
NOTES={
'SD_03_facade':('主立面','对照玻璃转角、屋顶构架和首层柱廊。实景的侧墙更宽，入口地面有多种铺装。'),
'SD_detail_02':('门岗近看','门岗窗、挑檐和纸箱都能找到。伸缩门的密度、路面砖缝和墙脚还比较简化。'),
'Q06-GL-F':('西侧驶入','先看灰楼和黄楼之间的距离。模型里灰楼离镜头偏近，树干遮住了一部分入口。'),
'Q06-GL-R':('东侧回望','沿右侧窗带看柱距和首层退进。实景枝条更密，左侧悬臂标牌仍缺。'),
'N02-GL-F':('门前斜看','黑色门墙与转角可以对读。实景前方有悬空标志背板，模型中没有。'),
'N02-GL-R':('反向路边','右边近处是主楼，远处是相邻灰楼。树冠和路边黄线密度仍有差异。'),
'SD_03_axis':('五街轴线','门廊只在左缘。画面中段的树列、停放车辆和远处楼群仍影响地点辨识。'),
'TYG_02_facade':('商场正面','看蓝玻璃分格、入口雨篷和红色立柱。广告只表达块面，树影和玻璃反射仍偏规整。'),
'C09-KD-R':('转角大屏','原来的实墙改为折面玻璃和挑空首层。屏幕保留暗面，实景中的骑行人群、招牌和交通杆件更密。'),
'Q01-C09-R':('跨路口回望','从远处看商场转角与后方高塔。前景公交与路口位置有偏差，屏幕下方的店面被部分遮挡。'),
'C09-KD-F':('西南斜看','看商场折面和连续首层。实景远处住宅更密，人行道上方的广告分布也不同。'),
'Q01-C09-F':('驶离商场','商场只在右缘。比较玻璃转角如何收尾，远处住宅轮廓和隔离带仍不够接近。'),
'TYG_02_axis':('中路轴线','右侧是商场，左侧是道路背景。实景更加开阔，楼群和绿篱的连续性仍有差距。'),
'H06-GJ-F':('隔栏正看','雨篷折线、白色斜撑和横向窗带比较清楚。近处的公交站亭在画面中的位置偏左。'),
'H06-GJ-R':('北侧回望','比较悬挑屋面、立柱和入口暗带。实景近侧有栏杆和车流，模型里广场前沿仍偏空。'),
'H06-QH-F':('广场斜看','看雨篷两端与站厅的比例。实景前方有多层护栏、路灯和车辆，候选广场的层次还不足。'),
'H06-QH-R':('沿路驶过','站房退到左侧。路中护栏、站亭与站房端部的顺序仍有差异。'),
'S16_axis':('站台旁北行','左侧站棚、蓝色挡板和过街天桥是主参照。实景线网更细，右侧商铺和沿街树还比较少。'),
'Q01-F01-R':('天桥北侧','比较桥下净空和斜梯落点。实景横跨车道的信号灯、指示牌与路边车辆仍缺。'),
'Q01-F01-F':('驶近站台','对照左侧栏杆、站棚和远处天桥的重叠关系。模型站棚在近处所占的面积偏大。'),
'F01-BR-F':('外侧车道','实景的站台离镜头更远。路旁商铺、绿化和骑行车辆不足，路面显得更空。'),
'F01-BR-R':('梯道回看','看右侧梯道实墙、白栏和站棚端头。光线、来车和导流区域仍与原图有差异。'),
'Q06-HH-F':('东侧前场','补拍检验已有商铺版。实景有大面积停车前场，两座塔楼之间能看到天空，模型裙房仍显连续。'),
'Q06-HH-R':('西向商铺','对照一层招牌、玻璃竖梃和绿色分隔带。实景门店更密，树干遮挡和广告尺度仍不同。'),
'Q01-H01-F':('弧面与入口','复用已核验的实创对照。观察红色弧面、白色基座与入口的比例，实景树枝和灯笼更密。'),
'Q01-H01-R':('沿路回望','实创只占画面左上角。更适合看退界、路缘和邻楼，不能据此判断主入口细节。'),
'Q06-SJ-F':('朝东过路口','这张补拍检验四街接头。红楼侧墙和圆筒玻璃很醒目，路口信号灯、墙脚及绿化仍缺。五街候选没有改这栋楼。'),
'Q06-SJ-R':('沿红楼回望','核对墙面基座和道路转角。实景能看到斜向围墙和更密的树列，这里仍有较大差异。'),
'Q01-H03-F':('北进口','对照停止线上游的慢行道边线和铺装。实景有车遮住路面，无法从这张图确认转向箭头。'),
'Q01-H03-R':('东侧向西','北进口试改只影响侧向路口。看斑马线和街角楼，模型首层、树冠与路中设施仍偏简化。')}
def link(path):
    return quote(os.path.relpath(path,A).replace(chr(92),'/'),safe='/.-_')
def pictures(code,v,engine):
    files=[]
    for rev in ('before','after'):
        if code=='H01':
            root=p.SHOW/'frontage'
            root=root/engine/rev if engine=='UE' else root/rev/engine/'after'
        else:root=SHOW/engine/rev
        files.append(root/code/(v['id']+'.png'))
    return files
def audit_pair(files,cam):
    meta=[m.read(f.with_suffix('.json')) for f in files]
    for x in meta:assert x['camera']==cam, (files,x['camera'],cam)
    for k in ['version','lighting','origin','warmup','samples','exposure','device']:
        assert meta[0].get(k)==meta[1].get(k),(files,k)
    sizes=[frame(f) for f in files]
    assert sizes[0]==sizes[1] and sizes[0][1]==p.height(cam,sizes[0][0]),files
    return sizes[0]

def collect(final):
    real=photos()
    files={}
    rows={}
    for c,(name,street,role,old,new) in SITES.items():
        cams=views(c) if c!='H01' else [v for v in m.read(p.QA/'frontage/views.json')[c] if v['id'].startswith('View_Q01_H01')]
        for v in cams:
            if 'reference' not in v:continue
            ref=v['reference']
            assert ref in NOTES and ref not in rows
            pic,date=real[ref]
            size=frame(pic)
            assert size[0]*v['frame_wh'][1]==size[1]*v['frame_wh'][0],(ref,size,v['frame_wh'])
            source='5 号补拍' if ref.startswith('Q01-') else '6 号补拍' if ref.startswith('Q06-') else '原图库' if v['id'].startswith('Ref_') else '历史补拍'
            rec=rows[ref]=dict(code=c,name=name,street=street,role=role,old=old,new=new,id=ref,title=NOTES[ref][0],note=NOTES[ref][1],
                photo=link(pic),date=date,source=source,wh=size,registered=v['id'].startswith('Ref_'),engines={},cam=v)
            files[link(pic)]=m.sha(pic)
            for eng in (['Cycles','UE'] if c in JOBS or c=='H01' else ['Cycles']):
                pair=pictures(c,v,eng)
                if not final and eng=='UE' and c!='H01':continue
                dims=audit_pair(pair,v)
                h=[m.sha(f) for f in pair]
                same=h[0]==h[1]
                for f,k in zip(pair,h):files[link(f)]=k
                rec['engines'][eng]=dict(files=[link(f) for f in pair],size=dims,same=same)
            if c in JOBS:rec['detail']=link(loc(c)[2]/'report.md')
            else:rec['detail']='../'+('junction' if c=='JJ' else 'frontage')+'/index.html'
    assert set(rows)==set(NOTES)
    assert len([x for x in rows if x.startswith(('Q06-','Q01-'))])==14
    return [rows[k] for k in NOTES],files

def publish(final):
    rows,files=collect(final)
    out=A if final else A/'draft'
    if not final:
        for r in rows:
            r['photo']='../'+r['photo']
            r['detail']='../'+r['detail']
            for en in r['engines'].values():en['files']=['../'+x for x in en['files']]
    p.save(out/'manifest.json',dict(views=rows,sha256=files))
    template=Path(__file__).with_name('beijing_polish_review_index.html').read_text('utf8')
    (out/'index.html').write_text(template.replace('__DATA__',json.dumps(rows,ensure_ascii=False).replace('</','<\\/')),'utf8')
    print(out,len(rows),len(files),[v['id'] for v in rows if v['engines']['Cycles']['same']])
if __name__=='__main__':publish('--draft' not in sys.argv)

