"""Rebuild and compare local CPU projections for a pinned modeling handoff."""
import subprocess
import sys
import beijing_polish_round02 as r
from beijing_polish_parallel import read, sha, require, ROOT

ARCHIVE = ROOT / 'districts/polish_candidates'
PIN = ARCHIVE / 'index.json'
REV = {2:'detail03', 3:'detail03', 4:'detail03', 7:'polish03'}


def folder(i):
    job = r.m.ASSIGNMENTS[i]
    return r.OUT / f'agent{i}' / job


def source(i, version='02'):
    job = r.m.ASSIGNMENTS[i]
    return ARCHIVE / version / job / r.m.entry_file(job)


def pinned(i, version='02'):
    f = source(i, version)
    require(sha(f) == read(PIN)[str(i)][version]['sha256'], f'Drift in {f}')
    return f


def check(i):
    from PIL import Image
    job, old, new, base = r.context(i)
    root = folder(i)
    for name in ('ready.md','report.md','evidence.md','holdout.json','handoff.json'):
        require((root/name).stat().st_size > 0, name)
    h = read(root/'handoff.json')
    require(not (root/'blocked.md').exists() and h['job']==job, job)
    require(h.get('latest_revision',h.get('final_revision'))==REV[i], job)
    require(sha(new) in (root/'handoff.json').read_text('utf8'), 'Missing handoff hash')
    views, photos = r.cameras(job,r.CODES[i],root)
    zero = read(root/'probes/zero/checks.json')
    require(not zero['changed'] and zero['models']['before']['sha256']==sha(old), job)
    results = root/'probes'/REV[i]
    checks = read(results/'checks.json')
    require(views==checks['cameras'] and checks['baseline_unchanged'],job)
    require(checks['review_sha256']==r.MANIFEST and len(checks['images'])==len(views)*2,job)
    for ver, local, label in [('01',old,'before'),('02',new,'after')]:
        f = pinned(i,ver)
        expect = checks['models'][label]
        require(sha(f)==sha(local)==expect['sha256'], job)
        geom, stats = r.geometry(job,f)
        require(all(stats[k]==v for k,v in expect.items() if k!='source'), job)
        for cam in views:
            name = f"{label}-{cam['id']}.png"
            image = results/name
            require(sha(image)==checks['images'][name],name)
            with Image.open(image) as previous:
                rebuilt = Image.fromarray(r.m.projection(geom,cam))
                require(previous.size==rebuilt.size and previous.convert('RGB').tobytes()==rebuilt.convert('RGB').tobytes(),name)
        del geom
    actual = [v['id'] for v in views if checks['images']['before-'+v['id']+'.png']!=checks['images']['after-'+v['id']+'.png']]
    require(actual==checks['changed'] and actual,job)
    print(job, REV[i], 'replayed',len(views)*2,'changed',len(actual),'street',len(photos),flush=True)


if __name__=='__main__':
    if len(sys.argv)>1:
        check(int(sys.argv[1]))
    else:
        for agent in REV:
            subprocess.run([sys.executable,'-B','-X','utf8',__file__,str(agent)],check=True)
