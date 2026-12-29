"""Content-addressed OBJ staging and offscreen UE captures. Only Polish01 output paths."""
import hashlib
import os
from pathlib import Path
import subprocess
import time
import beijing_polish as p
import beijing_show_obj as obj

def export(*versions):
    for version in versions or ('before','after'):
        if version not in ('before','after'):raise ValueError(version)
        for code,job in p.JOBS.items():
            views=[v for v in p.cameras(code) if v['id'] in p.TARGET[code]]
            origin=[round(x) for x in views[0]['eye'][:2]]+[0]
            folder=p.local(p.SHOW/'export'/version/code)
            entries=[]
            for name in ('core','context'):
                source=p.CPU/'after'/job/name
                meta=source/'section.json'
                h=hashlib.sha256(meta.read_bytes()+str((origin,views)).encode())
                for batch in p.read(meta)['batches']:h.update((source/batch['file']).read_bytes())
                prefix='F'+code+name[:3]+h.hexdigest()[:14]
                index=folder/(prefix+'.json')
                if index.is_file() and all(Path(x['obj_path']).is_file() for x in p.read(index)):
                    meshes=p.read(index)
                else:
                    meshes=obj.export(source,folder,prefix,origin,views)
                    p.save(index,meshes)
                entries.extend(dict(mesh,part=name) for mesh in meshes)
            p.save(folder/'ue.json',dict(id=code,origin=origin,revision=version,cams=views,meshes=entries))
            print(version,code,len(entries),flush=True)

def ue(tag,*versions):
    width,warmup={'proof':(960,66),'UE':(2400,134)}[tag]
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
         f"-ExecutePythonScript={p.ROOT/'tools/beijing_polish_frontage_ue.py'}",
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

def execute(action,*versions):
    import beijing_polish_frontage as a
    p.SHOW=a.SHOW
    if action=='export':
        for revision in versions or ('before','after'):
            a.versions(revision)
            p.SHOW=a.SHOW
            # Two-stage composition plus the independent angles and inspections.
            export(revision)
    else:
        ue('proof' if action=='ueproof' else 'UE',*versions)

