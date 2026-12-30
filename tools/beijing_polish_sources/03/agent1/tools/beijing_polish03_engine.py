"""Content-addressed OBJ staging and offscreen UE captures. Isolated Polish03 Agent 1 outputs."""
import hashlib
import os
from pathlib import Path
import subprocess
import time
import beijing_polish03 as r
from beijing_polish03 import p
import beijing_show_obj as obj


def export(*versions):
    for version in versions or ('before','after'):
        if version not in ('before','after'):raise ValueError(version)
        for code,job in p.JOBS.items():
            views=[v for v in r.views(code) if v['id'] in p.read(r.A/'target.json')[code]]
            origin=[round(x) for x in views[0]['eye'][:2]]+[0]
            folder=p.local(p.SHOW/'export'/version/code)
            entries=[]
            for name in ('core','context'):
                source=r.paths(code,version)[int(name=='context')]
                meta=source/'section.json'
                h=hashlib.sha256(meta.read_bytes()+str((origin,views)).encode())
                for batch in p.read(meta)['batches']:h.update((source/batch['file']).read_bytes())
                prefix='V03'+code+name[:3]+h.hexdigest()[:14]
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
    width,warmup={'proof':(960,66),'UE':(1600,84)}[tag]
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
         f"-ExecutePythonScript={r.HERE/'beijing_polish03_ue.py'}",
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
    for act in sys.argv[1:]:
        if act=='export':export('after','before')
        elif act in ('proof','UE'):ue(act,'after','before')
