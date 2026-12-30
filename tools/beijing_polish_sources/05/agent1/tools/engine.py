"""Content-addressed OBJ staging and offscreen UE captures. Isolated Polish05 Agent 1 outputs."""
import hashlib
import os
from pathlib import Path
import subprocess
import time
import r5 as r
from r5 import p
import beijing_show_obj as obj


def geometry_identity(mesh):
    path=Path(mesh['obj_path'])
    digest=hashlib.sha256()
    with path.open('rb') as source:
        assert source.readline().decode().strip()=='o '+mesh['id']
        for block in iter(lambda:source.read(1048576),b''):digest.update(block)
    return digest.hexdigest()

def share_identical(folder,entries,origin):
    spec=folder/'ue.json'
    if folder.parent.name=='after':spec=folder.parents[1]/'before'/folder.name/'ue.json'
    if not spec.exists():return entries
    old=p.read(spec)
    if old['origin']!=origin:return entries
    known={m['id'] for m in old['meshes']}
    for i,mesh in enumerate(entries):
        if mesh['id'] in known:continue
        for m in old['meshes']:
            if mesh['part']!=m['part'] or mesh['materials']!=m['materials']:continue
            previous=Path(m['obj_path'])
            if not previous.is_file() or previous.resolve().parent!=spec.parent.resolve():continue
            if previous.stat().st_size!=Path(mesh['obj_path']).stat().st_size:continue
            if geometry_identity(m)==geometry_identity(mesh):
                entries[i]=m
                break
    assert len({e['id']for e in entries})==len(entries)
    return entries

def export(*versions):
    for version in versions or ('before','after'):
        if version not in ('before','after'):raise ValueError(version)
        for code,job in p.JOBS.items():
            views=[v for v in r.views(code) if v['id'] in r.names(code)]
            origin=[round(x) for x in views[0]['eye'][:2]]+[0]
            folder=p.local(p.SHOW/'export'/version/code)
            entries=[]
            for name in ('core','context'):
                source=r.paths(code,version)[int(name=='context')]
                meta=source/'section.json'
                h=hashlib.sha256(meta.read_bytes()+str((origin,views)).encode())
                for batch in p.read(meta)['batches']:h.update((source/batch['file']).read_bytes())
                prefix='V05'+code+name[:3]+h.hexdigest()[:14]
                index=folder/(prefix+'.json')
                if index.is_file() and all(Path(x['obj_path']).is_file() for x in p.read(index)):
                    meshes=p.read(index)
                else:
                    meshes=obj.export(source,folder,prefix,origin,views)
                    p.save(index,meshes)
                entries.extend(dict(mesh,part=name) for mesh in meshes)
            entries=share_identical(folder,entries,origin)
            p.save(folder/'ue.json',dict(id=code,origin=origin,revision=version,cams=views,meshes=entries))
            print(version,code,len(entries),flush=True)

def ue(tag,*versions):
    width,warmup={'proof':(960,66),'UE':(1920,90)}[tag]
    exe=Path(os.getenv('UE_EDITOR_CMD',r'C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'))
    files=[p.local(p.SHOW/'export'/rev/code/'ue.json') for code in p.JOBS for rev in versions or ('before','after')]
    for f in files:
        spec=p.read(f)
        assert spec['revision'] in ('before','after') and spec['id'] in p.JOBS
    run=tag+'-'+time.strftime('%Y%m%d-%H%M%S')
    plan=p.SHOW/'QA'/(run+'.json')
    p.save(plan,dict(tag=run,files=list(map(str,files)),width=width,warmup=warmup,out='UE' if tag=='UE' else 'ue-proof'))
    env=dict(os.environ,AS2_POLISH_PLAN=str(plan),AS2_VSM_PROBE='no_skirt_shadow')
    cmd=[exe,p.ROOT/'ue/AutoSim2City/AutoSim2City.uproject','/Engine/Maps/Entry',
         f"-ExecutePythonScript={r.T/'ue.py'}",
         '-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False',
         '-DDC=InstalledNoZenLocalFallback','-RenderOffscreen','-unattended','-NoSound','-nop4','-nosplash','-stdout','-FullStdOutLogOutput']
    log=plan.with_suffix('.log')
    with log.open('wb') as stream:
        result=subprocess.run(cmd,cwd=p.ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT,
                              timeout=2400,creationflags=subprocess.CREATE_NO_WINDOW)
    done=plan.with_suffix('.txt')
    if result.returncode or not done.exists() or not done.read_text('utf8').rstrip().endswith('DONE'):
        raise RuntimeError(log)
    print('completed',run)


if __name__=='__main__':
    import sys
    op,*versions=sys.argv[1:]
    if op=='export':export(*versions)
    else:ue(op,*versions)
