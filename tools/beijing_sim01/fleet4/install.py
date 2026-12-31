import unreal as u
import json,re
def install(out,root,log,version):
 f=out/'lab/fleet4'/version; root+='/Fleet4'+version
 lib=u.EditorAssetLibrary
 sms=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
 report={}
 if version=='V03':report=json.loads((f.parent/'V02/ue.json').read_bytes())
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
   m=re.search('AS2(P00|W[FR][LR])',mesh.get_name())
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
  assert set(rows)==set(model['wheels'])|{'P00'},(name,list(rows),files[:6])
  assert 'Stop' in rows['P00']['slots']
 log('DONE')
