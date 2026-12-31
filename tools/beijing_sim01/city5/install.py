import unreal as u
import json,re
def install(out,root,log,version='S01'):
 f=out/'lab/city5'/version; root+='/City5'+version
 lib=u.EditorAssetLibrary
 sms=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
 report={k:v for k,v in json.loads((out/'lab/fleet4/V03/ue.json').read_bytes()).items() if k.startswith('Pro')}
 if version=='S02':report=json.loads((f.parent/'S01/ue.json').read_bytes())
 for path in f.glob('BJ5_*.png'):
  dest=root+'/Atlas'
  if not lib.does_asset_exist(dest+'/'+path.stem):
   t=u.AssetImportTask()
   t.filename=str(path);t.destination_path=dest;t.automated=True;t.save=True;t.replace_existing=False
   u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
  assert u.load_asset(dest+'/'+path.stem)
 for name,model in json.loads((f/'fleet.json').read_bytes()).items():
  if not (f/(name+'.glb')).exists() and name in report:continue
  dst=root+'/'+name
  log('import '+name)
  if not lib.does_directory_exist(dst):
   t=u.AssetImportTask()
   t.filename=str(f/(name+'.glb'));t.destination_path=dst
   t.automated=True;t.replace_existing=False;t.save=True
   u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
  files=lib.list_assets(dst,recursive=True)
  rows={}
  for p in files:
   mesh=u.load_asset(p)
   if not isinstance(mesh,u.StaticMesh):continue
   m=re.search('AS2(P[0-9][0-9]|W[FMR][LR])',mesh.get_name())
   if not m:continue
   ns=sms.get_nanite_settings(mesh)
   assert p.startswith(root+'/')
   if ns.enabled:
    ns.enabled=False
    sms.set_nanite_settings(mesh,ns,apply_changes=True)
    lib.save_asset(p,only_if_is_dirty=False)
   b=mesh.get_bounds()
   rows[m[1]]=dict(path=p,size=[round(2*t/100,5) for t in b.box_extent.to_tuple()],center=[round(t/100,5) for t in b.origin.to_tuple()],slots=[str(x.material_slot_name) for x in mesh.static_materials])
  log((name,len(files),list(rows),rows.get('P00')))
  report[name]=rows
  (f/'ue.json').write_text(json.dumps(report,indent=1),'utf8')
  assert set(rows)==set(model['wheels'])|{'P%02d'%i for i in range(model.get('poses',1))},(name,list(rows),files[:6])
  if model['wheels']:assert any('Stop' in r['slots'] for r in rows.values())
 log('DONE')
