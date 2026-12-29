"""Offline comparison of the two isolated building revisions. Photos stay in the local archive."""
import json,os,html,re
from pathlib import Path
from urllib.parse import quote
from PIL import Image
import beijing_polish_parallel as m
from beijing_polish_duo import p,BASE,SHOW,CODES,cameras
from beijing_polish_duo_check import path
TEMPLATE=Path(__file__).with_name('beijing_polish_review_index.html')
ORDER={
'H03':('辉煌国际','上地十街','塔楼间距与沿街商铺',[
 ('View_H03_SJ_R','反向看双塔','对比高处的天空缝和楼下的停车前场。两座塔楼现在能分开，缝仍偏右，树列也比实景稀。'),
 ('Ref_SD_02_facade','街角全景','看横道对面的转角、玻璃竖梃和后排塔冠。首层退进后，沿街店铺与前排车辆有了层次。实景中近处还有更多非机动车。'),
 ('Ref_SD_detail_03','幕墙与店招','放大红色店招上方。玻璃反射、竖梃和腰线已分层，现实中的室内暗面、店招变化和杂物更丰富。'),
 ('Forecourt','停车场出口','对照左侧蓝色出口牌、道闸、停车位和后退的门面。该角度重新估算了站位，右侧树列仍较疏。'),
 ('EastEnd','东翼店面','高层下原来的办公窗换成六间店面，补了门廊和上方窄窗。实景中围栏海报、停放的两轮车与反光更显眼。'),
 ('Ref_SD_02_axis','十街轴线','看左侧独立塔楼露出的宽度与方向。屋顶和左缘轮廓保留，远处街谷仍太空。'),
 ('View_H03_SJ_F','沿街顺行','用远塔与路左首层的相对高度判断连续性。模型中横道更靠近画面中心，此站位沿路仍有误差。'),
 ('Review_Q06_HH_F','原估位一','保留上轮估位供检查。取景偏西，近处多了斑马线，不能据此认定实际的店面退距。请与“停车场出口”交叉看。'),
 ('Review_Q06_HH_R','原估位二','同一实景的旧估位，模型仍在前场中段，看不到实景右侧近端店面。请对照“东翼店面”。'),
 ('Arcade','店廊近看','模型构造检查。看入口门框、室内灯带和店招分段。店名和室内陈列是示意，未做逐店核实。'),
 ('WestShop','转角近看','模型构造检查。看转角门扇、把手和上方挑檐。这里只检验构造，在远景里它的占幅很小。')]),
'H01':('实创大厦','上地信息路','弧面窗带与园区入口',[
 ('View_Q01_H01_R','回看入口','看广告栏后的白色门头和画面中央浅框玻璃楼。补上背景楼后，街道有了落点，右边远处的建筑仍缺。'),
 ('View_Q01_H01_F','灯笼与门头','看灯笼后面的弧窗、白色门头和树间空隙。门头能看清。左侧路牌在这个角度露得偏少，树冠、行人也偏少。'),
 ('Ref_SD_01_facade','弧面全景','看弧顶下方连续窗带、右侧玻璃竖筒和首层柱列。蓝牌中心已接近实景。实景曝光偏亮，单看窗带色差不能判断材料。'),
 ('View_N01_SC_R','南向回看','通过左侧弧面和画面右边的浅色楼定位园区入口。背景楼只作体量参照，远处路侧仍然偏空。'),
 ('View_N01_SJ_R','四街回望','这个方向仍难辨认。右侧对街楼群、树影和交叉口细节不足，单看背面的红墙不能稳定认出地点。'),
 ('Ref_SD_01_axis','信息路轴线','看实创右缘占幅和中央绿岛。近处护栏与车道沿用原位置，左侧连续店面与远景仍较简单。'),
 ('View_N01_SC_F','远看弧楼','远处主要靠弧楼与玻璃竖筒定位。右侧绿量不足，建筑边界比实景更完整。'),
 ('Portal','正门近看','模型构造检查。看挑檐底部、玻璃双门、五金与门头板缝。标识细节是依据远景估画的。'),
 ('Loggia','基座近看','模型构造检查。弧形横带、内退窗框和首层浅柱已分层。灌木形态仍偏规整。')])}
# Approximate horizontal image readings. These never feed the scene or the cameras.
GUIDES={
    'View_H03_SJ_R':('双塔天空缝中心',54,None,66),
    'View_Q01_H01_R':('远处浅框楼右缘',70,None,69),
    'Ref_SD_01_facade':('蓝色路牌中心',49,65,48),
    'Ref_SD_01_axis':('蓝色路牌中心',83,99,83),
    'View_Q01_H01_F':('蓝色路牌右缘',20,29,10),
    'Ref_SD_02_facade':('中间玻璃楼左缘',38,38,38)}
def url(f):
    assert f.is_file(),f
    return quote(os.path.relpath(f,BASE).replace(os.sep,'/'),safe='/.-_')
def size(f):
    with Image.open(f) as im:return list(im.size)
def entries():
    refs={r['shot']:(folder/r['file'],r['capture_date'][:7],'补拍' if r['shot'].startswith('Q') else '街景档案')
        for folder,r in list(m.archive())+[(m.EXTRA,r) for r in m.rows(m.EXTRA/'manifest.csv')[1]] if r['status']=='ok'}
    for j in CODES.values():
        for r in m.read(m.VERSION/j/'assignment.json')['reference_views']:
            refs[r['id']]=(m.ROOT/r['file'],r['capture_datetime'][:7],'原图库')
    data=[]
    for code,(name,street,role,views) in ORDER.items():
        cams={v['id']:v for v in cameras(code)}
        assert set(cams)=={i for i,t,n in views}
        for ident,title,note in views:
            v=cams[ident]
            f,date,source=refs[v['reference']] if v.get('reference') else (None,'无同位实景','构造检查')
            wh=size(f) if f else v['frame_wh']
            assert abs(wh[0]/wh[1]-v['frame_wh'][0]/v['frame_wh'][1])<.002
            engines={}
            for eng in ('Cycles','UE'):
                pair=[path(eng,ver,code,v) for ver in ('before','after')]
                engines[eng]=dict(files=list(map(url,pair)),size=size(pair[1]))
            data.append(dict(code=code,name=name,street=street,role=role,old='第一轮',new='第二轮',
                id=ident,title=title,note=note,guide=GUIDES.get(ident),photo=url(f) if f else None,photo_sha256=p.sha(f) if f else None,
                date=date,source=source,wh=wh,registered=v.get('kind')=='calibrated',engines=engines,cam=v,detail='geometry.json'))
    assert len(data)==20 and len({v['photo'] for v in data if v['photo']})==14
    return data
def main_page(data):
    base=TEMPLATE.read_text('utf8')
    base=re.sub(r'<header>.*?</header>',"""<header><h1>上地建筑精修<b>第二轮　/　14 张街景　/　20 个机位</b></h1>
<div class="links"><a href="#captures" id="openBank">实景索引</a><a href="drive.html">行驶与回归</a><a href="blind.html">隐藏地点留验</a><a href="../../01/agent1/review/index.html">上轮总览</a><a href="report.md">精修记录</a></div></header>""",base,flags=re.S)
    base=re.sub(r'<p class="small">仅供本机.*?</p>',"""<p class="small">本机内部复核 · 同引擎前后固定相机、日照与曝光。登记视角沿用站位并校准视场，补拍站位为估算。停车场与东翼各保留两个估位，共用同一组正反向实景。街景保留百度地图标识，不用作贴图。真人辨识待测。</p>""",base)
    for a,b in [
        ('repeat(8,minmax','repeat(2,minmax'),('repeat(4,1fr)','repeat(2,1fr)'),
        ('5、6 号全部 14 张补拍','14 张街景对应的 16 个模型机位'),
        ('查看交付记录','几何与道路检查'),('北京街景复核 · 建筑与街道','上地建筑精修 · 第二轮'),
        ("mode='pair',engine=","preferred='trio',engine="),
        (" const d=data[pos];document.title"," const d=data[pos],mode=d.photo?preferred:'models';document.title"),
        ("(d.registered?'登记机位':'估算机位')","(!d.photo?'模型近景':d.registered?'登记站位':'估算站位')"),
        ("d.date+' · '+d.source","d.date+(d.photo?' · '+d.source:'')"),
        ("for(const b of $('modes').children)selected(b,mode===b.dataset.value);","for(const b of $('modes').children){b.disabled=!d.photo;selected(b,mode===b.dataset.value)}"),
        ("d.id+'　/　'+d.cam.id","(d.cam.reference||'无对应照片')+'　/　'+d.cam.id"),
        ("mode=b.dataset.value","preferred=b.dataset.value"),
        ("e.preventDefault();mode='pair';before=!before;show()","e.preventDefault();if(data[pos].photo){preferred='pair';before=!before;show()}"),
        ("if(!v.source.includes('号'))continue;","if(!v.photo)continue;"),
        ("v.source+' · '+v.name","v.cam.reference+' · '+v.name"),
        ("(d.code==='SJ'||d.code==='JJ'?'路口复核':'看这里')","(d.photo?'对照要点':'检查要点')"),
        ('</style>',""".guides{position:absolute;inset:0;pointer-events:none;transform-origin:0 0}.guides i{position:absolute;border-left:2px dashed #fbdb74;top:0;bottom:0;filter:drop-shadow(0 0 1px #201800)}.guides i.actual{border-left:2px solid #6bf2e8;top:9%;bottom:9%}
        #guide[aria-pressed=true]{background:#104f47;color:white}#guide{border:1px solid #bdcec9;background:white}#guideInfo{color:#13483f;font-size:13px;font-weight:500;margin-top:5px}
        </style>"""),
        ('<div class="zoom">','<button id="guide" hidden>定位线</button><div class="zoom">'),
        ('<div class="small" id="detail">','<div id="guideInfo" hidden></div><div class="small" id="detail">'),
        ('let pos=Math.max','let guideOn=false;let pos=Math.max'),
        ("querySelectorAll('img'))img.style","querySelectorAll('img,.guides'))img.style"),
        ('function panel(title,url,dims){','function panel(title,url,dims,idx=1){'),
        (" $('board').appendChild(fig);",""" const g=data[pos].guide;
 if(g&&guideOn){
   const el=document.createElement('div');el.className='guides';
   el.innerHTML='<i style="left:'+g[1]+'%"></i>';
   if(idx!==1&&g[idx]!=null)el.innerHTML+='<i class="actual" style="left:'+g[idx]+'%"></i>';
   area.append(el);
 }
 $('board').appendChild(fig);"""),
        ('r.files[0],r.size);','r.files[0],r.size,2);'),
        ('r.files[1],r.size);','r.files[1],r.size,3);'),
        (" $('source').href=d.detail;",""" $('source').href=d.detail;
 $('guide').hidden=!d.guide;selected($('guide'),guideOn);$('guideInfo').hidden=!(guideOn&&d.guide);
 if(d.guide){
   const [name,a,b,c]=d.guide;
   $('guideInfo').textContent=name+'　实景约 '+a+'%　/　第一轮'+(b==null?'未出现':'约 '+b+'%')+'　/　第二轮约 '+c+'%　·　黄虚线为实景位置，青实线为模型位置。按画宽目测。';
 }"""),
        ("$('minus').onclick","$('guide').onclick=()=>{guideOn=!guideOn;show()};\n$('minus').onclick"),
        ('__DATA__',json.dumps(data,ensure_ascii=False))]:
        assert a in base,a
        base=base.replace(a,b)
    (BASE/'index.html').write_text(base,'utf8')

def aux(title,markup,links=''):
    css=TEMPLATE.read_text('utf8').split('<style>')[1].split('</style>')[0]
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>{css}
main{{max-width:1680px}}.gallery{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));gap:12px;margin:10px auto 24px}}
.gallery img{{width:100%;display:block}}.gallery a{{display:block}}h2{{margin-top:1.4em;font-size:19px}}
figcaption{{padding:8px 10px;overflow-wrap:anywhere}}summary{{padding:.6em}}details{{background:white}}
h1 b{{font-weight:500}}.links a{{font-size:14px}}.tag{{display:inline-block;margin:0 .5em}}.g{{background:#104f47;color:white}}small{{color:#536864}}.intro{{font-size:15px;line-height:1.9}}.intro a{{display:inline-block;margin-right:1em}}.blind img{{max-height:65vh;object-fit:contain;background:#e5eae8}}
</style></head><body><main><header><h1>{title}</h1><div class="links">{links}<a href="index.html">回到对照</a></div></header>
{markup}</main></body></html>"""
def tile(f,label):
    ref=url(f)
    return f'<figure><a href="{ref}" target="_blank" rel="noopener"><img src="{ref}" alt="{html.escape(label)}"><figcaption>{html.escape(label)}<span>↗</span></figcaption></a></figure>'
def gallery():
    root=SHOW/'after'
    audit=p.read(BASE/'geometry.json')
    g=audit['geometry']
    assert all(r['bad']==r['hits']==0 for c in g for k in ('fixed','runs') for r in (g[c] if c=='joint' else g[c]['routes'])[k])
    drive=root/'drive/after'
    contents=['''<div class="intro"><p>顺着每行的帧号查看行车视角。点击图片查看原尺寸。以下为第二轮预览，含带车序列和联合场景。去车检查单独记录在几何清单。</p>
<p><a href="#eastjoin">东翼接缝</a><a href="#ten">上地十街</a><a href="#north">信息路</a><a href="#nine">九街</a><a href="#eight">八街</a><a href="#preview">14 个原机位</a><a href="#linked">联合场景</a></p></div>''']
    n=0
    for key,title in [('eastjoin','东翼接缝'),('ten','上地十街'),('north','信息路'),('nine','九街'),('eight','八街')]:
        files=sorted(drive.glob('*/'+key+'-*.png'))
        c=files[0].parent.name
        run=next(x for x in g[c]['routes']['runs'] if x['id']==key)
        n+=len(files)
        contents.append(f'<h2 id="{key}">{title}<span class="tag">{round(run["length"])} 米</span><small>每种状态采样 {run["ground"]} 点</small></h2>')
        if key=='eastjoin':
            contents.append('<p>首轮铺装有一道高约 14.5 厘米的边缘伸入车道，复测两种状态的地面异常均从 3 个降至 0 个。下方第一排可直接比较。</p><div class="gallery">'+
                ''.join(tile(SHOW/v/'Cycles/after/H03/EastEnd.png',label) for v,label in [('before','第一轮 · 看车尾后方斜线'),('after','第二轮 · 接缝已修复')])+'</div>')
        contents.append('<div class="gallery">'+''.join(tile(f,title+' · '+str(i+1).zfill(2)) for i,f in enumerate(files))+'</div>')
    assert n==36
    for key,title,total in [('preview','原单段机位',14),('linked','上地联合道路',10)]:
        files=sorted((root/key/'after').glob('*/*.png'))
        assert len(files)==total
        contents.append(f'<h2 id="{key}">{title}</h2><div class="gallery">'+''.join(tile(f,f.parent.name+' · '+f.stem) for f in files)+'</div>')
    (BASE/'drive.html').write_text(aux('行驶与机位回归',''.join(contents),'<a href="geometry.json">几何检查</a>'),'utf8')
    tests=p.read(BASE/'holdout.json')
    blind=['<p class="intro">先独立记录地点、最有把握的线索和把握程度，再展开答案。画面保留场景中的标识，不提供地图或备选地名。两张均为预留视角，真人辨识待测。</p><div class="gallery blind">']
    for c in ('H03','H01'):
        v=tests[c]
        label=v['id'][-1]
        f=root/'hold/after'/c/(v['id']+'.png')
        assert v['id'] not in [x['id'] for x in cameras(c)]
        assert p.read(f.with_suffix('.json'))['camera']==v
        blind.append(f'<figure><img src="{url(f)}" alt="画面 {label}"><details><summary>查看 {label} 的地点</summary><figcaption>{ORDER[c][1]} · {ORDER[c][0]}</figcaption></details></figure>')
    blind.append('</div>')
    (BASE/'blind.html').write_text(aux('独立视角留验',''.join(blind)),'utf8')
def generate():
    data=entries()
    manifest=dict(views=data,images=p.read(BASE/'verified.json')['images'],
                  proof={p.relative(f):p.sha(f) for part in ['drive','preview','linked','hold'] for f in (SHOW/'after'/part/'after').rglob('*.png')})
    p.save(BASE/'manifest.json',manifest)
    main_page(data)
    gallery()
    print('views',len(data),'paired images',len(manifest['images']),'road, regression and blind images',len(manifest['proof']))
if __name__=='__main__':generate()

