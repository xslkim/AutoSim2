from r4 import *
from urllib.parse import quote
import csv
sites={
'H01':['实创大厦','信息路与上地四街 · 实创大厦','正面看弧窗、门廊和蓝牌，反面看北翼竖筒与对街楼角。四街树列仍太整齐，入口右侧偏空。'],
'H03':['辉煌国际','上地十街 · 辉煌国际','东翼第一跨是百叶设备墙，第二跨起才有门。西塔前沿已分段，回看双塔的天空缝偏宽，路边车辆和树枝仍少。'],
'H02':['上地五街','上地五街与六街 · 创业路','看楼角的朝向、树冠与门前退距。创业路远端仍缺地点线索，路中原车保留。'],
'H06':['清河站西广场','清河站西广场 · 站前道路','看护栏连续性、车口与灯杆前后次序。站亭和高架的前后关系仍难从远处区分。'],
'C09':['太阳宫凯德','太阳宫南街 · 凯德正门与地铁 C 口','先看斜向主路、车棚与侧门。估位仅核相对位置。远端缺少真实街墙层次，509 公交保持原位。'],
'F01':['和义南站','南苑路 · 和义南站与过街天桥','看西侧圆拱栏、南鼻绿岛与桥梯下方。站台从侧面看仍像普通雨棚，远处轮廓稀疏。']}
titles={'H01':['正面弧窗','四街北侧','回看入口','门廊近看'],'H03':['双塔回望','十街来向','东翼折角','前场'],'H02':['五街正向','五街反向','街角立面','六街树列'],'C09':['凯德正向','凯德反向','509 遮挡','C 口远距'],'F01':['桥前','过桥回望','站台侧面','南向来路'],'H06':['西广场','站口反向','站亭']}
short={'HE':'东翼近看','HT':'塔楼仰视','SC':'车口','SI':'四街','EL':'东端','CE':'C 口','SG':'站台'}
bad={'Test03_SeqMain_02':'旧位在小客车车顶上方，不参与评价。','Test02_Corner_Oblique_Aux':'旧位在绿篱上，不能当作行车样本。','Test02_Arcade_ShopDepth':'低机位检查橱窗深度。','Portal':'前场特写，无同位实拍。','Eval_CY_Road':'创业路合法车道复查。','Test03_Chuangye_Gate':'只作历史诊断，行车另见创业路和连续来向。','Eval_CE_F':'此位置偏远约 26 米，只核对左右关系，另见 C 口补测。','Review_Q01_C09_R':'公交遮挡保留。可切换去车检查。'}
titles['H02'][-1]='五街西口'
titles['H02']+=['六街蓝玻璃','反看六街']
titles['C09']+=['北侧门','南翼首层']
titles['F01']+=['雨棚与桥梯','南侧来向']
titles['H06']+=['站碑与出口','北枢纽']
new={'H02':'Test04_Q36_LT_F','H06':'Eval_WS_F','C09':'Test04_Q35_NW_F','F01':'Test04_Q35_ST_R'}
sites={k:sites[k] for k in ['H02','H06','C09','F01','H01','H03']}
sites['H02'][2]='六街东南角已改为同一栋蓝玻璃楼，白框、弧形百叶、沿街入口和右侧门岗需连起来看。五街保留原车。'
sites['F01'][2]='看四根中柱、三跨雨棚与桥梯的前后关系。西侧白栏保留公交进出口，车体遮挡处不补猜细节。'
sites['C09'][2]='看石阶开口、玻璃风斗、双配电箱和斜向路缘。509 公交保持原位。'
sites['H06'][2]='西亭调整到发展园车口北侧，东亭和两座站碑各自定位。远处高架与站厅的层次仍弱。'
bad.update({'Test03_N02_WJ_R':'旧估位在绿化带土面上，只核楼角，不能当作驾驶位。','Test04_Q36_WS_R':'原投影眼位在公交车内。请选「西亭车道」复查。','Test04_Q35_NW_R':'原投影位在绿篱上。请选「配电箱」复查。','Road04_Q36_WS_R':'同朝向移至相邻沥青车道，避开车内废位，原车流未变。','Road04_Q35_NW_R':'同朝向移至东辅路，检查两处箱体、台阶及其间的短挡墙。','Test04_Q36_LT_R':'反向退远后还应能看清白框蓝玻璃楼与路口的关系。','Test04_Q35_SH_R':'南侧石门套前台阶由建筑和道路两层对齐。','Test04_Q35_RP_F':'逆向看天桥南侧引坡、平房、院墙和车行道连续性。'})
def link(f):
    f=Path(f).resolve()
    assert f.is_file(),str(f)
    return quote(os.path.relpath(f,A).replace(os.sep,'/'),safe='/.-_')
def make():
    rows={};bank=[];holds=[]
    pix={code:photos(code) for code in JOBS};evidence=read(B/'evidence.json');plus=read(A/'evidence-extra.json')
    q=read(A/'handoffs.json')
    for c,s in sites.items():
        def pic(tag,ver,k):return link(SHOW/tag/ver/c/(k+'.png'))
        def pair(tag,k):return [pic(tag,r,k)for r in ('before','after')]
        for k,x in evidence.items():
            if x['job']!=JOBS[c]:continue
            photo=x.get('pic') or next((f for ref,f in pix[c].values() if ref==x.get('source')),None)
            if photo:bank.append(dict(c=c,k=k,source=x.get('source'),url=link(photo),date=x.get('date','复用')))
        rows[c]=a=[]
        old=views(c);target=names(c)
        todo=[next(v for v in old if v['id']==k)for k in target]+plus.get(c,[])+read(A/'flows.json')[c]+[v for v in old if v['id']not in target]
        origin='上地双楼独立精修。' if c in DUO else f"已合入 {q[c]['agent']} 号的建筑终稿。"
        if c in new:todo.sort(key=lambda v:v['id']!=new[c])
        for v in todo:
            k=v['id'];ref,pf=pix[c].get(k,(None,None));tag='review';title='';clip=None
            if k in target:
                tag='Cycles';title=titles[c][target.index(k)]
            if k.startswith('Check_'):
                tag='evidence';ref=v['reference'];pf=evidence[ref]['pic']
                title=short[ref.split('-')[1]]+('正' if k.endswith('F') else '反')
            if k.startswith('Run04_'):
                tag='flow';title={'F1':'正行 ①','R1':'反行 ①'}.get(k[-2:],'');clip=k[-2]
            if k=='Eval_CY_Road':title='创业路'
            title={'Road04_Q36_WS_R':'西亭车道','Road04_Q35_NW_R':'配电箱','Eval_Main02':'主路复查','Ref_SD_detail_02':'门岗','Test04_Q35_TL_F':'铁路道口','Test04_Q35_SG_R':'站台反向','Test04_Q36_CY_F':'创业路来向','Test04_Q35_NE_R':'对街塔楼'}.get(k,title)
            kind=('废片留档' if k in ('Test03_SeqMain_02','Test02_Corner_Oblique_Aux','Test03_N02_WJ_R','Test04_Q36_WS_R','Test04_Q35_NW_R')else '连续来向 '+k[-2:]if clip else '补测估位' if tag=='evidence' else '实景参考' if pf else '模型巡检')
            desc=('固定车流的分站截图。个别站间有车，画面保留原遮挡。' if clip else bad.get(k,s[2]))+'　'+origin
            row=dict(k=k,title=title,ref=ref,photo=link(pf) if pf else None,kind=kind,desc=desc,cy=pair(tag,k),ue=None,clip=clip)
            if k in target:
                row.update(ue=pair('UE',k),empty=pair('empty',k),layer=[pic('structure','structure',k),pic('proof','after',k)])
            if c in new:
                row['prior']={}
                for m0,u in [('cy',tag),('ue','UE')]:
                    prior=SHOW/'premerge'/u/'after'/c/(k+'.png')
                    if prior.is_file() and row.get(m0) and read(prior.with_suffix('.json'))['camera']==v:row['prior'][m0]=link(prior)
            a.append(row)
        if c=='H01':
            for r0 in list(a):
                k=r0['k']
                if k in ['View_N01_SJ_R','View_Q01_H01_R','Check_Q36_SI_F','Check_Q36_SI_R']:
                    a.append(dict(r0,k='Joint_'+k,kind='上地四核心联检',cy=pair('seam',k),ue=None,empty=None,layer=None,title='四街接头' if k=='View_N01_SJ_R' else '',desc='左侧旧联合仍有四街替身楼。新版仅挂实创一次，保留街角矮篱与石牌，不加载单段远景。'))
        assert len(set(v['k']for v in a))==len(a)
        for v in read(A/'holdout.json')[c]:
            holds.append(dict(c=c,k=v['id'],answer=s[1],rev='04-integrated',fingerprint=sha(SHOW/'hold/after'/c/(v['id']+'.png'))[:12],url=pic('hold','after',v['id'])))
    refs=read(A/'anchors.json')
    anchors=[]
    for i in (5,6):
        with (A.parent/f'agent{i}'/'anchors.csv').open(encoding='utf-8-sig') as csvfile:
            for d in csv.DictReader(csvfile):
                url=link(refs[d['shot']])
                c=d['site']
                record=next((s for s in bank if s['c']==c and s['url']==url),None)
                if not record:
                    record=dict(c=c,k=d['shot'],date=d['date'],source='',url=url)
                    bank.append(record)
                record['marked']=True
                anchors.append(dict(c=c,url=url,k=d['shot'],date=d['date'],a=d['anchorA'],b=d['anchorB'],near=d['occlusion']))
    assert len(anchors)==77
    print('marked',len(anchors),'paired',sum(bool(row['photo'])for group in rows.values()for row in group),'premerge',sum(bool(row.get('prior'))for group in rows.values()for row in group))
    def emit(name,x):
        txt=(T/name).read_text('utf8')
        assert txt.count('@PAYLOAD@')==1
        (A/name).write_text(txt.replace('@PAYLOAD@',json.dumps(x,ensure_ascii=False,separators=(',',':'))),'utf8')
    emit('index.html',dict(sites=sites,rows=rows,bank=bank,anchors=anchors));emit('blind.html',holds)
    print('page',sum(map(len,rows.values())),len(bank),len(holds))
if __name__=='__main__':make()

