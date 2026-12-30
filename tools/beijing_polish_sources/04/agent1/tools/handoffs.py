from r4 import *
import re
def check(i,c):
    job=JOBS[c];d=A.parent/f'agent{i}'/job
    meta=read(B/(c+'.json'))
    src=B.parent/f'agent{i}'/job/'overlay'/m.entry_file(job)
    dst=d/'overlay'/src.name;hand=d/'handoff.json';owned=A/'accepted'/job/dst.name
    out=dict(agent=i,job=job,path=key(d),base=sha(src),probes=sorted(p.parent.name for p in d.glob('probes/*/checks.json')),accepted=sha(owned) if owned.exists() else None,
        proofs=[f for f in ['report.md','evidence.md','requests.md','progress.md','ready.md']if (d/f).is_file()],status='未交接')
    assert out['base']==meta['result']['sha256']==read(A.parent/'dispatch/seeds.json')[c]['sha256']
    if not hand.is_file():return out
    try:
        h=read(hand);rev=h['revision']
        assert re.fullmatch('[a-zA-Z0-9_-]+',rev)
        f=d/'probes'/rev;ch=read(f/'checks.json')
        assert h['job']==job==ch['job'] and h['agent']==i==ch['agent'] and rev==ch['revision'] and h['changed']==ch['changed']
        assert h['baseline']==sha(src)==ch['models']['before']['sha256']
        assert h['candidate']==sha(f/src.name)==sha(dst)==ch['models']['after']['sha256']
        assert ch['full'] and h['cameras']==len(ch['cameras']) and len(ch['images'])>0
        assert all((f/k).resolve().is_relative_to(f.resolve()) and sha(f/k)==v for k,v in ch['images'].items())
        pool={v['ref']:Path(v['pic']) for v in meta['photos'].values()}
        pool.update({k:Path(v['pic']) for k,v in read(B/'evidence.json').items() if v['job']==job and v['status']=='ok'})
        assert all(sha(pool[k])==v for k,v in ch['photos'].items())
        assert all((d/n).stat().st_size for n in ['report.md','evidence.md','requests.md','progress.md'])
        out.update(status='已接入' if out['accepted']==h['candidate'] else '文件齐，待逐图核验',revision=rev,sha256=h['candidate'],images=len(ch['images']),photos=len(ch['photos']))
    except Exception as e:out.update(status='交接校验失败',reason=repr(e))
    return out
def scan():
    rows={c:check(i,c)for i,c in J.items()}
    save(A/'handoffs.json',rows)
    lines=['# 第四轮合并清单','',time.strftime('%Y-%m-%d %H:%M:%S')+' 本机检查。只读其他组，草稿不进入组装。','','|段|组|已落盘投影批次|状态|','|---|---|---|---|']
    for c,q in rows.items():
        lines.append(f"|{c}|{q['agent']}|{len(q['probes'])}|{q['status']}|")
        print(c,q['status'],q.get('sha256',''),len(q['probes']))
    lines+=['','5、6 号只交证据。完整清单见 [handoffs.json](handoffs.json) 和 [证据目录](notes.json)。','',
       '四个建筑终稿均从 final01 读取。详见 [逐项验收](report.md) 与 [实景对比](index.html)。全量回放用 replay.ps1 -Run All，单独校验用 -Run Check。','','|街段|版本|投影图|参考图|源码 SHA-256|','|---|---|---|---|---|']
    for c,q in rows.items():
        lines.append('|'+c+'|'+q.get('revision','—')+'|'+str(q.get('images',0))+'|'+str(q.get('photos',0))+'|'+str(q.get('accepted')or '待审')+'|')
    lines+=['','合并前的源码、相机及图像分区存放于 agent1 对应的 premerge 子目录。合并页的“对比合入前”只展示经同机位核对的存档。']
    (A/'queue.md').write_text(chr(10).join(lines),'utf8')
    save(A/'notes.json',{str(i):{key(f):sha(f)for f in (A.parent/f'agent{i}'/'notes').glob('*.md')} for i in (5,6)})
    return rows
if __name__=='__main__':
    rows=scan()
    if len(sys.argv)>1:
        _,act,n,h=sys.argv;i=int(n);r=rows[J[i]]
        assert act=='--accept' and r['status']=='文件齐，待逐图核验' and r['sha256']==h
        x=ROOT/r['path']/'overlay'/m.entry_file(r['job'])
        dest=A/'accepted'/r['job'];dest.mkdir(parents=True,exist_ok=False)
        data=x.read_bytes()
        assert hashlib.sha256(data).hexdigest()==h
        (dest/x.name).write_bytes(data)
        save(dest/'review.json',r)
        scan()

