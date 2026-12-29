"""Verify the local comparisons and expose only links on the existing Agent 1 pages."""
from beijing_polish_review import A,SHOW,p,m,JOBS
from pathlib import Path
from urllib.parse import unquote
import json,re,subprocess
def promote_links():
    label='2–7 号街景对照 ↗'
    for f,spot,href in [
        (p.QA/'index.html','<a href="roads.html">','review/index.html'),
        (p.QA/'frontage/index.html','<a href="drive.html">','../review/index.html'),
        (p.QA/'junction/index.html','<h1>创业北路','../review/index.html#Q01-H03-F')]:
        raw=p.local(f).read_bytes()
        token=spot.encode('utf8')
        if href.encode('utf8') in raw:continue
        assert raw.count(token)==1
        link=f'<a style="font-weight:650;text-decoration:underline;text-underline-offset:4px;margin-right:10px" href="{href}">{label}</a>'
        f.write_bytes(raw.replace(token,link.encode('utf8')+token))
def verify():
    d=m.read(A/'manifest.json')
    assert len(d['views'])==30 and len(d['sha256'])==138
    for file,h in d['sha256'].items():assert m.sha(A/unquote(file))==h
    for row in d['views']:
        assert (A/unquote(row['detail'])).is_file()
        assert 'UE' in row['engines'] or row['code'] in ('SJ','JJ','HH')
    sources=m.read(p.QA/'frontage/checks.json')
    guards={'BJ13':m.read(p.QA/'sha256.json')['files'],'polish01':m.read(p.QA/'revision.json'),
        'study':m.read(p.QA/'frontage/prior.json'),'frontage':sources['source'],'frontage_renders':sources['renders']}
    for code in JOBS:guards[code]=m.read(A/(code+'.json'))['baseline']
    for group,files in guards.items():
        changed=[k for k,h in files.items() if m.sha(m.ROOT/k)!=h]
        assert not changed,changed
    loginfo={}
    runs={m.read((A/unquote(pair)).with_suffix('.json'))['run'] for v in d['views'] if v['code'] in JOBS for pair in v['engines']['UE']['files']}
    for run in runs:
        text=(SHOW/'QA'/(run+'.txt')).read_text('utf8')
        log=(SHOW/'QA'/(run+'.log')).read_text('utf8',errors='ignore')
        assert text.strip().endswith('DONE')
        slots=list(map(int,re.findall(r'slots verified \S+ (\d+)',text)))
        plan=m.read(SHOW/'QA'/(run+'.json'))
        rows=[m.read(Path(f)) for f in plan['files']]
        assert len(slots)==sum(len(r['meshes']) for r in rows)
        hits=[line for line in log.splitlines() if 'Warning:' in line and '[VSM]' in line]
        errors=[line for line in log.splitlines() if 'Error:' in line or ('Warning:' in line and 'material' in line.lower())]
        assert not errors,errors[:2]
        loginfo[run]=dict(frames=text.count('SAVED '),meshes=len(slots),slots=sum(slots),vsm=hits,material_errors=errors)
    assert sum(q['frames'] for q in loginfo.values())==44
    checks=m.read(A/'checks.json')
    for code in JOBS:
        rec=checks[code]
        assert rec['before']['routes']==rec['after']['routes']
        for rev in ['before','after']:
            assert not any(rec[rev][k]['issues'] for k in ['view','cars','traffic'])
            assert all(v['misses']==0 for v in rec[rev]['coverage'].values())
    files=list((m.ROOT/'tools').glob('beijing_polish_review*'))+[m.ROOT/'tools'/k for k in ['beijing_polish_intake.py','beijing_polish_parallel.py']]
    p.save(A/'verified.json',dict(unchanged={k:len(v) for k,v in guards.items()},ue=loginfo,tool_sha256={m.rel(f):m.sha(f) for f in files},
        images=len(d['sha256']),camera_groups=len(d['views']),new_captures=14))
    print('verified',len(d['views']),len(d['sha256']),list(loginfo))
if __name__=='__main__':
    verify()
    promote_links()
    subprocess.run(['node',A/'test-viewer.cjs'],check=True)

