import subprocess,os
from pathlib import Path
d=Path(__file__).resolve().parent;r=d.parents[4]
exe=Path(os.getenv('UE_EDITOR_CMD',r'C:\Program Files\Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'))
assert not (r/'ue/AutoSim2City/Content/CityGen/BJ13Polish05/Agent1/TrafficProbe').exists()
cmd=[exe,r/'ue/AutoSim2City/AutoSim2City.uproject','/Engine/Maps/Entry','-ExecutePythonScript='+str(d/'ue_probe.py'),'-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False','-DDC=InstalledNoZenLocalFallback','-RenderOffscreen','-unattended','-NoSound','-nop4','-nosplash','-stdout','-FullStdOutLogOutput']
with (d/'ue.log').open('wb')as f:
 t=subprocess.run(cmd,cwd=r,stdout=f,stderr=subprocess.STDOUT,timeout=500,creationflags=subprocess.CREATE_NO_WINDOW)
print(t.returncode)
assert t.returncode==0 and b'TRAFFIC FINISHED'in(d/'ue.log').read_bytes()
