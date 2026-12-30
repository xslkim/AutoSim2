from beijing_polish03 import *
from urllib.parse import quote
import json
def link(f):
    f=Path(f)
    if not f.is_file():raise FileNotFoundError(f)
    return quote(os.path.relpath(f,A).replace(os.sep,'/'),safe='/-._')
def page(name,data):
    src=(HERE/(name+'.html')).read_text('utf8')
    (A/(name+'.html')).write_text(src.replace('@PAYLOAD@',json.dumps(data,ensure_ascii=False,separators=(',',':'))),'utf8')
sites={
'H06':['清河站西广场','站房正面有特征，西侧来向仍像普通园区。','看斜柱、薄檐与站亭的前后顺序。西侧站亭要和园区车口同框核对，北侧还缺层次。'],
'C09':['太阳宫凯德','转角能认出商场，侧门和路口还难定位。','对照大屏下双柱、侧门雨棚、后塔错位。路面重拍仍露出过宽的空前场。'],
'F01':['南苑路和义农场','能看出快速公交，站名还难猜。','优先看雨棚有几跨、两端挑出多少，以及站台、天桥与坡道怎样相接。'],
'H02':['上地五街及六街口','黄楼和门岗能对上，反向缺少连续街景。','六街口的角楼需先核对地块。五街红墙前的树列、门厅挑出和围墙开口还显单薄。'],
'H01':['上地实创大厦','弧窗和基座有特点，回望缺少参照。','用新图复核弧面收尾、竖筒、入口、蓝牌杆与树干的遮挡次序。'],
'H03':['上地辉煌国际','双塔能看见，东翼底商仍过于整齐。','端部疑有实体设备墙与百叶，不能默认整排开店。西塔退台与天空缝要再用两站核对。']}
hot={
'H06':{'Test03_Q26_MT_F':'站房与站亭','Test03_Q26_MT_R':'站房反向','Eval_WS_F':'西侧站亭','Eval_QZ_F':'广场入口','Eval_NB_R':'北枢纽','Holdout03_H06_SD4_WestApproach':'西侧来向'},
'C09':{'Test03_Q25_KD_R':'转角双柱','Review_Q01_C09_R':'路口遮挡','Eval_EL_R':'侧门退距','Eval_CE_F':'地铁口侧','Test03_Q35_CE_F':'旧估位','Holdout03_C09_NorthCorridor_MidAvenue':'沿路远望'},
'F01':{'Eval_SG_F':'雨棚柱跨','Eval_SG_R':'沿站回望','Test03_Q25_BR_F':'天桥','Test03_Q25_BK_R':'站台侧面','Review_Q01_F01_F':'进站','Holdout03_F01_WM_NorthBK':'北侧来向'},
'H02':{'Eval_LT_R':'角楼斜看','Eval_LT_F':'角楼正面','Ref_SD_03_facade':'高立二千','Test03_Q36_RC_F':'红墙对街','Eval_CY_Road':'创业路重拍','Holdout03_Chuangye_Mid_SWLook':'无效原片'}}
notes={
'Test03_Q26_MT_F':'先数站房斜柱，再看东侧站亭、灯笼杆和栏杆开口。正面轮廓已成立，前场偏空。',
'Eval_WS_F':'实景对侧有连续站亭，模型从这个来向看不到足够清楚的亭列。先查园区门口及站亭沿路位置。',
'Eval_QZ_F':'比较双竖碑、下沉入口与站房基座。前场过空，台阶层次和树列不够明显。',
'Eval_NB_R':'找公交出入口、玻璃竖井和后方坡道。当前三者高度差及路口遮挡还不够明确。',
'Test03_Q25_KD_R':'蓝色转角、大屏和浅色柱是有效线索。看柱后门厅的退深与橱窗首跨。',
'Review_Q01_C09_R':'公交车挡住部分首层。保留有车画面，还需同位去车复核，不据此移动建筑。',
'Eval_EL_R':'相机下方已是沥青。侧门前缺少树带与停车层次，先核对路缘和前场宽度，再定体量。',
'Eval_CE_F':'换回车道后仍有大片空铺地。地铁出口、雨棚和商城角柱的遮挡关系需要重核。',
'Test03_SeqMain_02':'相机平面投影与车身重叠，不能据此判断首层。另见 Eval_Main02。',
'Review_Q01_F01_R':'注意来向和车道。与 Test02_Q01_F01_R_WestMain 一起检查，保留这张旧站位作反例。',
'Eval_SG_F':'实景侧面可见 4 个柱位，当前模型设为 3 排、2 跨。需用反向和票亭定位，排除前后排错视，再定柱距。',
'Eval_SG_R':'用天桥与票亭定位站台端头，检查雨棚、黄梁和蓝色栏板。白栏与车道也影响辨识。',
'Eval_LT_R':'实景有白框与深蓝弧角玻璃，模型为黄框直角。先用门岗、路口与邻楼确认同一栋，再决定是否换形。',
'Eval_LT_F':'此处对照是待验证的地块假设。侧向窗带、白色边框和入口围墙均有疑点。',
'Test03_Q36_RC_F':'红色楼体可见，但前景树干、门头挑檐和院墙开口不够，街道显得太宽。',
'Eval_CY_Road':'已移到现有沥青车道。只排查创业路的视野，不替代原留验，也不计作改模收益。',
'Holdout03_Chuangye_Mid_SWLook':'无效相机。向上 0.80 米碰到玻璃，向下 1.10 米碰到楼体色带。原图留档，已从盲测剔除。'}
bad='Holdout03_Chuangye_Mid_SWLook'
prior=SHOW.parents[1]/'polish02/agent1'
added=p.read(A/'added.json');target=p.read(A/'target.json');e=p.read(A/'evidence.json')
ids={**{name:c for c,name in JOBS.items()},'shangdi-ten':'H03','shangdi-info':'H01'}
pool={d['ref']:d['pic'] for c in JOBS for d in p.read(A/(c+'.json'))['photos'].values()}
pool.update({k:v['pic'] for k,v in e.items() if 'pic' in v})
rows={};quiz=[]
for c in JOBS:
    a=p.read(A/(c+'.json'));lst=[]
    for v in a['views']+added[c]:
        k=v['id'];new=v in added[c];high=k in target[c];ref=v.get('reference');hold=v.get('held')
        src='diagnostic' if new else 'detail' if high else 'street'
        def get(t,ver):return link(SHOW/t/ver/c/(k+'.png'))
        after=get(src,'after')
        if hold and k!=bad:quiz.append(dict(c=c,k=k,url=after,answer=sites[c][0],rev='03'))
        msg=notes.get(k,sites[c][2])
        kind='补充估位' if new else '无效留验' if k==bad else '留验' if hold else '登记参照' if k.startswith('Ref_') else '估位对照' if ref else '巡检'
        if c=='C09' and (k.startswith('Test03_Q35') or k=='Test03_Q25_YJ_R'):
            msg='原估位落在广场铺面或停车前场。请同时看 Eval_'+k.split('_',2)[2]+' 的车道视角。'
            kind='疑似错位'
        imgs=[get(src,'before') if ref or new or k in ('Main','Offset') else None,after]
        row=dict(k=k,title=hot[c].get(k,''),ref=ref,photo=link(pool[ref]) if ref else None,kind=kind,desc=msg,cy=imgs,ue=[get('UE',q) for q in ('before','after')] if high else None)
        lst.append(row)
    def rank(v):
        k=v['k']
        return list(hot[c]).index(k) if k in hot[c] else 8 if v['ue'] else 9 if v['ref'] else 10
    rows[c]=sorted(lst,key=rank)
for c,items in {'H01':[('Q36-SC-F','Ref_SD_01_facade','弧窗入口'),('Q36-SC-R','Portal','入口回看'),('Q36-SI-F','Ref_SD_01_axis','路轴远望'),('Q36-SI-R','View_Q01_H01_F','路口来向')],'H03':[('Q36-HE-F','EastEnd','东翼端墙'),('Q36-HE-R','Forecourt','停车前场'),('Q36-HT-F','View_H03_SJ_R','双塔前后'),('Q36-HT-R','WestShop','西塔退台')]}.items():
    rows[c]=[]
    for ref,k,title in items:
        rows[c].append(dict(k=k,title=title,ref=ref,kind='跨角度查证',desc=sites[c][2],photo=link(pool[ref]),cy=[link(prior/q/'Cycles/after'/c/(k+'.png')) for q in ('before','after')],ue=[link(prior/'UE'/q/c/(k+'.png')) for q in ('before','after')]))
    k='Blind_B' if c=='H01' else 'Blind_A'
    quiz.append(dict(c=c,k=k,answer=sites[c][0],rev='02',url=link(prior/'after/hold/after'/c/(k+'.png'))))
bank=[dict(c=ids[v['job']],k=k,source=v.get('source'),url=link(pool[v.get('source') or k]),date=v.get('date','复用')) for k,v in e.items()]
page('index',dict(sites=sites,rows=rows,bank=bank))
page('blind',quiz)
p.save(A/'blind-pool.json',quiz)
print('review',sum(map(len,rows.values())),len(quiz),len(bank))

