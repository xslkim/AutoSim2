"""Generate a local, read-only view of the six handoffs. No imports of candidate sources."""
from pathlib import Path
from collections import Counter
from datetime import datetime
import html,json,os
import beijing_polish_parallel as m
from urllib.parse import quote

DEST=m.TASK/'agent1/intake'
NAMES={2:'清河站西广场',3:'太阳宫凯德',4:'南苑路岛站',7:'高立二千大厦',5:'街段采集',6:'建筑补拍'}

def link(f,label):
    if not f.is_file():return ''
    path=quote(os.path.relpath(f,DEST).replace(chr(92),'/'),safe='/.-_')
    return f'<a href="{path}">{html.escape(label)}</a>'

def accept(folder,job,agent):
    control=m.read(m.TASK/'agent1'/job/'probes/reference01/checks.json')
    state='待首份文件'
    if folder.exists():state='准备中'
    source=folder/'overlay'/m.entry_file(job)
    if source.exists():state='已建副本'
    risks=[]
    revision=None
    solved=[]
    revs=sorted((folder/'probes').glob('*/checks.json'),key=lambda f:f.stat().st_mtime_ns)
    valid=False
    for f in revs:
        if not (f.parent/'index.html').is_file():continue
        data=m.read(f)
        ids=control['views']
        candidate='after' in data['models']
        ok=(data['job']==job and data['baseline']==control['baseline'] and data['baseline_unchanged']
            and data['views']==ids and data['cameras'][:len(ids)]==control['cameras']
            and data['models']['before']['sha256']==control['models']['before']['sha256']
            and all(data['images'].get(k)==v for k,v in control['images'].items()))
        if candidate:
            ok=ok and all('after-'+k+'.png' in data['images'] for k in ids)
        ok=ok and all(Path(n).name==n and (f.parent/n).is_file() and m.sha(f.parent/n)==h for n,h in data['images'].items())
        if not ok:
            risks.append(f.parent.name+' 需复核原包、相机或投影哈希')
            continue
        if not candidate and revision is not None:continue
        revision=f.parent.name
        state=f'{len(ids)} 个原机位一致'
        if candidate:
            solved=[k for k in ids if data['images']['before-'+k+'.png']!=data['images']['after-'+k+'.png']]
            valid=source.is_file() and m.sha(source)==data['models']['after']['sha256']
            state=f'已有前后图 · {len(solved)}/{len(ids)} 个原机位有变化' if valid else '候选源码有更新，等复拍'
        elif source.exists():state+=' · 已建副本'
    if revs:
        if any(not (m.ROOT/n).is_file() or m.sha(m.ROOT/n)!=h for n,h in control['baseline'].items()):
            risks.append('原包内容变化')
    if (folder/'blocked.md').exists():state='有阻碍'
    elif (folder/'ready.md').exists():
        state='交接材料待核对'
        must=['evidence.md','holdout.json','report.md','handoff.json']
        missing=[x for x in must if not (folder/x).is_file() or not (folder/x).stat().st_size]
        if missing:risks.append('缺少 '+', '.join(missing))
        elif valid:
            hand=m.read(folder/'handoff.json')
            manifest=json.dumps(hand)
            if not (job in manifest and m.sha(source) in manifest and control['models']['before']['sha256'] in manifest):
                risks.append('待人工核对交接来源与候选哈希')
            if not risks:state='可人工复核'
        else:risks.append('缺当前副本的对照图')
    if risks and not (folder/'blocked.md').exists():state='需复核'
    links=[(m.TASK/'agent1'/job/'probes/reference01/index.html','协调端原图')]
    if revision:links.append((folder/'probes'/revision/'index.html',revision))
    links.extend((folder/f,label) for f,label in [('evidence.md','证据'),('report.md','报告'),('requests.md','缺图'),('blocked.md','阻碍')])
    return state,risks,links

def capture(agent):
    folder=m.EXTRA if agent==6 else m.INPUT/'polish/01'
    if not (folder/'manifest.csv').is_file():return '待清单',[],[]
    data=m.rows(folder/'manifest.csv')[1]
    counts=Counter(r['status'] for r in data)
    issues=[]
    for r in data:
        if r['status']=='ok':
            file=folder/r['file']
            if not file.is_file() or not file.resolve().is_relative_to(folder.resolve()):
                issues.append(r['shot']+' 图像暂缺')
    if agent==6:issues.extend(m.capture_check(folder,m.DOC/'agent6.csv')['issues'])
    status=f"登记 {counts['ok']} 张 · 复用 {counts['reuse']} · 待查 {counts['todo']} / {len(data)}"
    if (folder/'blocked.md').is_file():status='有阻碍 · '+status
    return status,issues,[]

def main():
    DEST.mkdir(parents=True,exist_ok=True)
    now=datetime.now().isoformat(sep=' ',timespec='seconds')
    rows={}
    page=['''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>北京街区 · 交接进度</title><style>body{max-width:1040px;background:#f5f6f2;margin:4vh auto;padding:0 16px;color:#182c2b;font:15px/1.65 system-ui}h1{font-size:26px;margin:0}h2{font-size:18px}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,370px),1fr));gap:14px}article{background:white;border:1px solid #d5deda;border-radius:11px;padding:16px}b{font-size:17px}strong{color:#11635c;display:block;margin:7px 0}a{color:#115851;margin-right:14px}p{color:#536564}em{display:block;color:#934927}small{font-size:13px}footer{margin-top:22px}</style><h1>北京街区 · 交接进度</h1>''',
        link(DEST.parent/'review/index.html','查看 2–7 号实景与模型对照'),
        f'<p>本机快照　{now}　·　只统计新任务目录。未见文件时，无法判断会话是否在运行。</p>']
    for title,agents in [('逐栋建模',[2,3,4,7]),('私有街景清单',[5,6])]:
        page.append(f'<h2>{title}</h2><section>')
        for i in agents:
            try:
                if i in m.ASSIGNMENTS:
                    job=m.ASSIGNMENTS[i]
                    state,issues,links=accept(m.TASK/f'agent{i}'/job,job,i)
                else:state,issues,links=capture(i)
            except (OSError,KeyError,ValueError,TypeError) as e:
                state,issues,links='文件待复查',[type(e).__name__],[]
            rows[str(i)]=dict(subject=NAMES[i],state=state,issues=issues)
            print(i,state,issues)
            page.append(f'<article><b>{i} 号　{NAMES[i]}</b><strong>{html.escape(state)}</strong>')
            page.extend('<em>'+html.escape(r)+'</em>' for r in issues)
            page.extend(link(f,l) for f,l in links)
            anchor={2:'H06-GJ-F',3:'TYG_02_facade',4:'S16_axis',5:'Q01-C09-R',6:'Q06-HH-F',7:'SD_03_facade'}[i]
            if (DEST.parent/'review/index.html').is_file():
                page.append(f'<a href="../review/index.html#{anchor}">查看街景对照 →</a>')
            page.append('</article>')
        page.append('</section>')
    page+=['<footer>',link(DEST.parent/'junction/index.html','九街标线复拍'),link(DEST.parent/'frontage/index.html','实创与辉煌'),link(DEST/'snapshot.json','状态数据'),
        '<p>建筑投影仅用于几何复核，图像变化不代表质量提升。全场景对照与检查结果见复核页，候选尚未合入正式地块。</p></footer></html>']
    for key,value in [('snapshot.json',json.dumps(dict(time=now,roles=rows),ensure_ascii=False,indent=2)),('index.html',''.join(page))]:
        tmp=DEST/(key+'.tmp')
        tmp.write_text(value,'utf8')
        tmp.replace(DEST/key)

if __name__=='__main__':main()

