"""Unattended GLB import probe. No level changes and no packages saved."""
import unreal as u,json,traceback
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
dest='/Game/CityGen/BJ13Polish05/Agent1/TrafficProbe'
assert not u.EditorAssetLibrary.does_directory_exist(dest)
report={}
for id in ['jing-taxi','suv','hatchback','city-bus','courier','commuter','casual-walker']:
 try:
  task=u.AssetImportTask()
  task.filename=str(D/'ue-ready'/id/'lod1.glb')
  task.destination_path=dest+'/'+id.replace('-','_')
  task.automated=True;task.replace_existing=False;task.save=False
  u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
  data=task.get_objects()
  report[id]={'counts':dict(Counter(o.get_class().get_name() for o in data)),'objects':[(o.get_class().get_name(),o.get_name())for o in data]}
 except Exception:
  report[id]={'error':traceback.format_exc()}
 (D/'ue-import.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
 u.log('TRAFFIC '+id+' '+str(report[id].get('counts')))
u.log('TRAFFIC FINISHED')
