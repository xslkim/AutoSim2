"""Publish only round-five planning artifacts from the existing local comparison page."""
from pathlib import Path
from urllib.parse import quote,unquote
import hashlib,html,json,csv,os,re
D=Path(__file__).resolve().parents[1]
A=D.parents[1]/'04/agent1'
def read(p):return p.read_text('utf-8-sig')
def put(name,data):(D/name).write_text(data.rstrip()+'\n','utf8')
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def js(p):return json.loads(read(p))
info=js(D/'plan.json')
seeds=js(D/'seeds.json')
assert digest(A/'verified.json')==seeds['manifest']
public=js(A/'verified.json')['sha256']
for meta,h in js(A/'receipt.json').items():
    p=(A.parents[3]/meta).resolve()
    public[os.path.relpath(p,A).replace(os.sep,'/')]=h
for record in js(A.parents[1]/'03/agent1/evidence.json').values():
    if record.get('pic') and record.get('sha256'):
        public[os.path.relpath(record['pic'],A).replace(os.sep,'/')]=record['sha256']
def validated(path):
    key=os.path.relpath(path,A).replace(os.sep,'/')
    assert path.is_file() and digest(path)==public[key],key
    return quote(os.path.relpath(path,D).replace(os.sep,'/'),safe='/._-')
def link(url):return validated((A/unquote(url)).resolve())
payload=json.loads(read(A/'index.html').split('<script>const D=')[1].split(',$=id=>')[0])
rows=payload['rows']
counts={}
oldpics=set()
for c,block in rows.items():
    n=0;seq=0
    for v in block:
        if v['photo']:
            oldpics.add(link(v['photo']))
            link(v['cy'][1]);n+=1
        if v['clip']:link(v['cy'][1]);seq+=1
    counts[c]=[n,seq]
assert [sum(t)for t in zip(*counts.values())]==[127,48]
for i in ('5','6'):
    with (D/f'agent{i}-shots.csv').open('w',encoding='utf-8-sig',newline='') as file:
        w=csv.writer(file)
        w.writerow(['shot','priority','site','topic','find','anchor1','anchor2','reuse','question','for'])
        for name,p,c,t,f,r,a,b,ref,q,to in info['pairs'][i]:
            for suffix,desc in zip('FR',[f,r]):w.writerow([f'Q5{i}-{name}-{suffix}',p,c,t,desc,a,b,ref,q,to])
q=[]
for f in D.glob('qa/*/probes/zero1/checks.json'):
    x=js(f);c=f.parents[2].name
    assert len(x['cameras'])==2 and not x['changed']
    assert x['models']['before']['sha256']==x['models']['after']['sha256']==seeds[c]['sha256']
    for k,h in x['images'].items():assert digest(f.parent/k)==h
    q.append(c)
assert len(q)==4
page='../../04/agent1/index.html'
findings=f"""# 第四轮逐图复看 · 第五轮优先处理的问题

[切换实景和模型](start.html#H01) · [完整对照]({page}) · [启动说明](README.md)

复看了 127 组带实景的配对，涉及 {len(oldpics)} 个不同本机图片路径，另查六段各 8 张行进截图。重复用图不能算独立实拍站位。没有用盲测图调模，没有真人命中率。本次以第四轮合并后的 Cycles 画面为主，关键位可在旧页切换 UE。

最先核实四街北翼、双塔缝和清河引桥的朝向与遮挡。再核凯德门廊与 C 口、和义沿街红楼、六街院门与分隔岛。行进视角中，近景树冠、院墙、真实停车、摊开或收窄的前场经常决定能否认路。驶离地标后露出地块边缘，先查已建物是否漏载；确为边界则保留缺口，不扩区。

|地段|带图配对|行进截图|主要负责人|
|---|---:|---:|---|
"""
views={}
for c,t,lead,who,keep,drive,ret,items in info['focus']:
    findings+=f"|[{t}](start.html#{c})|{counts[c][0]}|{counts[c][1]}|{who} 号|\n"
for c,t,lead,who,keep,drive,ret,items in info['focus']:
    lookup={v['k']:v for v in rows[c]}
    findings+=f"\n## {c}　{t} · {lead}\n\n{keep}　[经过]({page}#{c}/{drive}) · [回望]({page}#{c}/{ret})\n\n"
    views[c]=dict(name=t,lead=lead,keep=keep,who=who,cases=[],seq=[])
    for k,h,detail in items:
        v=lookup[k];assert v['photo'] and v['kind']!='废片留档'
        url=f'{page}#{c}/{k}'
        findings+=f"- [{h} · {k}]({url})　{detail}\n"
        views[c]['cases'].append(dict(k=k,label=h,note=detail,ref=v['ref'],url=url,photo=link(v['photo']),current=link(v['cy'][1]),ue=link(v['ue'][1]) if v['ue'] else None))
    for k in [drive,ret]:
        v=lookup[k]
        views[c]['seq'].append(dict(k=k,src=link(v['cy'][1]),url=f'{page}#{c}/{k}'))
findings+="""
## 明确不应照着改的画面

- H06 的 Test04_Q36_WS_R 在公交车里，C09 的 Test04_Q35_NW_R 在绿篱上，分别换用 Road04_Q36_WS_R、Road04_Q35_NW_R 检查。历史原图和原相机只读。其余三处废位看第四轮报告。
- C09 的 Eval_CE_F、Eval_EL 等与对应原图存在明显站位偏差。H02-CX 从四街拍摄。仰视、同站变焦与街景界面箭头都不能充当独立几何依据。
- 上地四街单段和联合图都要检查。联合版为四个核心区和一座实创，某些远景只在单段可见。先核清单再查遮挡，禁止用复制楼群抹掉边界。
- F01 旧电车扫掠线、H02 旧 gate 以及 7 条固定车流站间遮挡均留作回归反例，静态有车并不代表建筑挡路。
"""
put('review.md',findings)
docs={};starters=[]
for i in map(str,range(1,8)):
    doc=read(D/f'agent{i}.md')
    assert info['prompts'][i] in doc
    assert len(re.findall(r'^### \d+$',doc,re.M))==8
    for rel in re.findall(r'\]\(([^)]+)\)',doc):
        path,_,frag=rel.partition('#')
        if path not in ['start.html','README.md']:assert (D/path).is_file(),rel
        if frag:
            c,key=frag.split('/')
            assert any(x['k']==key for x in rows[c]),rel
    lines=doc.split('## 八组连续任务\n',1)[1].split('## 交付')[0]
    tasks=[s.replace('**','').replace('\n\n','\n').strip()for s in re.split(r'^### \d+$',lines,flags=re.M)[1:]]
    docs[i]=dict(title=info['roles'][i][0],brief=info['roles'][i][1],prompt=info['prompts'][i],tasks=tasks)
    starters.append('Agent '+i+' · '+docs[i]['title']+'\n\n'+docs[i]['prompt'])
put('prompts.txt','\n\n' + ('\n\n'+'─'*45+'\n\n').join(starters))
readme="""# 第五轮 · 原六段辨识度精修

[七个启动词与问题图](start.html) · [纯文字](prompts.txt) · [第四轮复看](review.md) · [第四轮对照](../../04/agent1/index.html) · [基准](seeds.json)

使用 E:/AutoSim2 的 main。在现有七个对应窗口各粘贴一次，不另起同名角色。建议先启动 5、6，随后 1 和 2、3、4、7，均可并行。由用户启动。本目录是计划与可运行的投影工具，不代表第五轮模型已经生产。

目标是熟悉此处的人能在无提示道路截图中认出准确的路口、站口、建筑或地段。先处理能从多个角度认出的轮廓、遮挡、门前退距、结构节奏，再处理材质和光照。范围固定，禁止扩地块、延路、新增楼群、借用邻区补空或靠地名、提示牌、滤镜和裁剪制造辨识度。

|角色|工作范围|首项|
|---|---|---|
"""
for i,rec in docs.items():readme+=f"|[Agent {i}](agent{i}.md)|{rec['title']}|{rec['brief']}|\n"
readme+="""
## 执行和交接

1. 只读 git 状态、[原范围](../../../../docs/parallel/BJ13-handoff.md)、[逐栋方法](../../../../docs/parallel/BJ13-polish/building-method.md)及本组旧证据。只准写各自工单列出的目录。任何人不得启动其它 Agent、做 Git 写操作、重新领历史批次、覆盖旧文件或改前版签名。新任务只从已验第四轮起步。先查本组 progress.md 和已有成果，按组记录文件、实景号、已排除假设、结果、下一项与耗时。
2. 5、6 号按[太阳宫与和义](agent5-shots.csv)、[上地四段](agent6-shots.csv)独立核实。组名为本轮新编号，实际旧图仍用旧号。优先提交 P0 小组，建模岗无需等齐。每个新观察说明两处固定物怎么移动、主体前后关系有无反转。只将许可的本机截图保存到专用输入目录，不把实景作为纹理或背景。
3. 2、3、4、7 号用 [独立工具](tools/beijing_polish05.py) 只改本模块。入口只读 04 的验收源码，继承原街段坐标系。04 四处候选各有 2 个零改动自检位，存于 dispatch/qa，不属于 05 任一正式交接。全量工具包含 04 登记和诊断机位，含保留的历史坏位，未开放盲测。每次试验按新版本号保存，改模型不改评价镜头。前后截图不能有一个来自旧展示页。每两组查一次新证据，交付前复查，不等其他会话。
4. 1 号独占组装、道路、交通、绿化、Blender、UE、页面和联检。依次核旧版、建筑、公共层、有车与去车。保留真实遮挡，校准机位另存。未齐的先标 04 沿用，给可重复补验入口。每个终稿先验 SHA、独立证据、边界、主反向退化与道路净空再用。晚到证据不直接推翻全段，只重核受影响范围。
5. 先用车道线、路缘、柱脚、檐角等分布在画面多处的固定点核相机，留出未拟合点检查。每项至少记录两个站位、固定物横纵占幅或遮挡次序，注明误差和反例。同一全景转头、变焦不算两站。沿路看一遍再决定取舍，正向变好但反向露出错误就回退或再试。单个临时车、人或布幅不能成为永久构件。
6. 1 号封存新的双向留验，若拿来调模须更换。建议真人首看每张三秒，每人每段仅看一次。地点、方向、版本和引擎分别计数。记录具体地点、只认区域或类型、误认、认不出、不熟悉、中断与是否只靠文字。沿用上轮建议，每个方向至少 5 位熟悉当地的独立参与者中 4 位说出具体地点作为试验性目标，小样本只作筛查。无人实测必须写待测。

## 可直接复制

"""
for i,rec in docs.items():readme+=f"### [Agent {i} · {rec['title']}](agent{i}.md)\n\n{rec['prompt']}\n\n"
put('README.md',readme)
stuff=dict(roles=docs,views=views)
put('start.html',read(D/'tools/start.template').replace('__DATA__',json.dumps(stuff,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')))
print('validated',counts,len(oldpics),len(docs),sum(len(x['cases'])for x in views.values()),sorted(q))

