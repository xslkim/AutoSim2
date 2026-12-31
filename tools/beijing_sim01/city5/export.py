"""Run inside the separate Unpack project, never resave the original assets."""
import unreal as u,json
from pathlib import Path
R=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).parent
D=R/'export'
D.mkdir(exist_ok=True)
out={}
for p in sorted((R/'Unpack/Content/Art/Library/Vehicle').rglob('*.uasset')):
 if 'Skeleton' in p.stem or p.name.startswith(('Mat_','BYDHAN','BYDLight','HANBoLi_glass')):continue
 path='/Game/'+p.relative_to(R/'Unpack/Content').with_suffix('').as_posix()
 a=u.load_asset(path)
 if not a:continue
 is_mesh=isinstance(a,(u.SkeletalMesh,u.StaticMesh))
 if not is_mesh and not isinstance(a,u.Texture2D):continue
 f=D/(p.stem+('.fbx' if is_mesh else '.tga'))
 entry={'path':path}
 if is_mesh:
  entry['mats']=[(str(m.material_slot_name),m.material_interface.get_path_name() if m.material_interface else '-') for m in (a.materials if isinstance(a,u.SkeletalMesh) else a.static_materials)]
 out[p.stem]=entry
 if not f.exists():
  t=u.AssetExportTask()
  t.object=a;t.filename=str(f);t.automated=True;t.prompt=False;t.replace_identical=False
  if is_mesh:
   opt=u.FbxExportOption()
   for k,v in [('level_of_detail',False),('collision',False),('ascii',False),('export_morph_targets',False)]:
    try:opt.set_editor_property(k,v)
    except:pass
   t.options=opt
  ok=u.Exporter.run_asset_export_task(t)
  if not ok:u.log_warning('not exported '+str(f))
 (D/'manifest.json').write_text(json.dumps(out,indent=1),'utf-8')
u.log('FLEET4_EXPORT_DONE')
