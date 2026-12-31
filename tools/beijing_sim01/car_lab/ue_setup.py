"""Opt-in body prototypes in /Game/CityGen/BJ13Sim01. No edits to the original UE meshes."""
import unreal as u
import json
from actors import Ensemble,rgb
VER='CoachStudy03'
def make_material(root,tex,kind,log):
 mel=u.MaterialEditingLibrary
 prop=u.MaterialProperty
 asset=u.EditorAssetLibrary
 label='M_BJ_'+kind
 if asset.does_asset_exist(root+'/'+label):return u.load_asset(root+'/'+label)
 m=u.AssetToolsHelpers.get_asset_tools().create_asset(label,root,u.Material,u.MaterialFactoryNew())
 def node(typ,x,y,**kwargs):
  t=mel.create_material_expression(m,getattr(u,'MaterialExpression'+typ),x,y)
  for k,v in kwargs.items():t.set_editor_property(k,v)
  return t
 def link(a,b,c,d):assert mel.connect_material_expressions(a,b,c,d),(a,b,c,d)
 def output(a,p,port=''):assert mel.connect_material_property(a,port,getattr(prop,p)),p
 def scalar(key,x,y,val):return node('ScalarParameter',x,y,parameter_name=key,default_value=val)
 def sample(name):
  t=tex
  color=t.get_editor_property('srgb')
  comp=str(t.get_editor_property('compression_settings'))
  settings='MASKS' if 'MASKS' in comp else ('GRAYSCALE' if 'GRAYSCALE' in comp and color else 'LINEAR_GRAYSCALE' if 'GRAYSCALE' in comp else 'COLOR' if color else 'LINEAR_COLOR')
  log(('texture',t.get_path_name(),comp,color,settings))
  return node('TextureSampleParameter2D',-630,130,parameter_name=name,texture=t,sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+settings))
 if kind=='Numbers':
  coords=node('TextureCoordinate',-1520,0,u_tiling=.125,v_tiling=.125)
  delta=node('AppendVector',-1280,260)
  for i,p in enumerate('UV'):link(scalar('Cell'+p,-1570,240+i*170,0.),'',delta,'AB'[i])
  uv=node('Add',-1010,140)
  link(coords,'',uv,'A');link(delta,'',uv,'B')
  t=sample('Atlas');link(uv,'',t,'UVs')
  output(t,'MP_BASE_COLOR','RGB');output(scalar('Roughness',-360,350,.33),'MP_ROUGHNESS')
 else:
  m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_CLEAR_COAT)
  color=node('VectorParameter',-990,-250,parameter_name='BaseColor',default_value=rgb('bcbeca'))
  ao=sample('Cavity')
  output(ao,'MP_AMBIENT_OCCLUSION','R')
  # Use the original body map for small joint and trim recesses.
  contrast=node('Multiply',-565,-140,const_b=.45)
  lift=node('Add',-369,-140,const_b=.55)
  albedo=node('Multiply',-180,-300)
  link(ao,'R',contrast,'A');link(contrast,'',lift,'A')
  link(color,'RGB',albedo,'A');link(lift,'',albedo,'B');output(albedo,'MP_BASE_COLOR')
  for i,(key,propname,param) in enumerate([('Metal','MP_METALLIC',.55),('Roughness','MP_ROUGHNESS',.345),('Layer','MP_CUSTOM_DATA0',.94),('Film','MP_CUSTOM_DATA1',.11)]):
   if not hasattr(prop,propname):propname=propname[:-1]+'_'+propname[-1]
   output(scalar(key,-250,110+145*i,param),propname)
 mel.recompile_material(m)
 assert asset.save_loaded_asset(m,False)
 return m
def install(out,root,log):
 src=out/'lab/car-review/assets'
 root+='/'+VER
 lib=u.EditorAssetLibrary
 def do_import(path,dst,typ):
  paths=lib.list_assets(dst,recursive=True) if lib.does_directory_exist(dst) else []
  if not paths:
   task=u.AssetImportTask()
   task.filename=str(path)
   task.destination_path=dst
   task.automated=True;task.save=True;task.replace_existing=False
   u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
   paths=lib.list_assets(dst,recursive=True)
  candidates=[x for p in paths if isinstance((x:=u.load_asset(p)),typ)]
  assert len(candidates)==1,(path,len(candidates))
  return candidates[0]
 def ao(n):
  path='/Game/CityGen/BJ13Sim01/Vehicles/'+n.replace('-','_')+'/'+n+'/Textures/body_ao'
  return u.load_asset(path)
 inventory={}
 for n,meta in json.loads((src/'bodies.json').read_bytes()).items():
  log(n)
  mesh=do_import(src/(n+'.glb'),root+'/Geo/'+n.replace('-','_'),u.StaticMesh)
  sms=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
  ns=sms.get_nanite_settings(mesh)
  if ns.enabled:
   ns.enabled=False
   sms.set_nanite_settings(mesh,ns,apply_changes=True)
   lib.save_loaded_asset(mesh,False)
  bounds=mesh.get_bounds()
  assert mesh.get_path_name().startswith(root+'/')
  size=[x*.02 for x in bounds.box_extent.to_tuple()]
  assert all(abs(s-(b-a))<.01 for s,b,a in zip(size,meta['extent'][1],meta['extent'][0]))
  inventory[n]=dict(path=mesh.get_path_name(),slots=[str(x.material_slot_name) for x in mesh.static_materials],dims=size,ao=ao(n).get_path_name())
  log(inventory[n])
 numbers=do_import(src/'Registrations.png',root+'/Atlas',u.Texture2D)
 output=dict(inventory=inventory)
 for label,tex in [('Numbers',numbers),('CoachLacquer',ao('estate-car'))]:
  output[label]=make_material(root,tex,label,log).get_path_name()
 log('materials '+str(output['Numbers'])+' '+str(output['CoachLacquer']))
 (src/(VER+'.json')).write_text(json.dumps(output,indent=1),'utf8')

class Study(Ensemble):
 pass
 def __init__(self,actor,sim,origin,out,lib):
  super().__init__(actor,sim,origin,out,lib)
  src=out/'lab/car-review/assets'
  data=json.loads((src/(VER+'.json')).read_bytes())
  paint=u.load_asset(data['CoachLacquer'])
  numbers=u.load_asset(data['Numbers'])
  self.loaded={}
  next_no=0;bus_no=0
  for a in sim.items:
   model=a['model'];id=a['id']
   if id=='ego' or model not in data['inventory']:continue
   d=data['inventory'][model]
   if model not in self.loaded:self.loaded[model]=(u.load_asset(d['path']),u.load_asset(d['ao']))
   mesh,ao=self.loaded[model]
   info=self.parts[id];component=info[0].static_mesh_component
   component.set_editor_property('override_materials',[])
   component.set_static_mesh(mesh)
   bus=model=='city-bus'
   if bus:i=56+bus_no;bus_no+=1
   else:i=next_no;next_no+=1
   assert next_no<=56 and bus_no<=8
   if not bus:i=(i+{'H03':0,'F01':19,'C09':28,'H01':41,'H02':9,'H06':51}[sim.code])%56
   info[-1]=[]
   def solid(j,color,rough,metal=0,emissive=0):
    mat=component.create_dynamic_material_instance(j,self.solid)
    mat.set_vector_parameter_value('BaseColor',rgb(color))
    mat.set_scalar_parameter_value('Roughness',rough)
    mat.set_scalar_parameter_value('Metallic',metal)
    if emissive:
     mat.set_vector_parameter_value('EmissiveColor',rgb(color))
     mat.set_scalar_parameter_value('EmissiveStrength',emissive)
    return mat
   for j,slot in enumerate(d['slots']):
    if slot=='Registration':
     m=component.create_dynamic_material_instance(j,numbers)
     m.set_scalar_parameter_value('CellU',(i%8)/8)
     m.set_scalar_parameter_value('CellV',(i//8)/8)
    elif slot=='paint_body':
     mat=component.create_dynamic_material_instance(j,paint)
     color='1c6098' if bus else a['paint']
     mat.set_vector_parameter_value('BaseColor',rgb(color))
     mat.set_scalar_parameter_value('Metal',.11 if bus else (.27 if color in ('edeae5','e4e4e0','d2d3d1') else .61))
     mat.set_scalar_parameter_value('Film',.15 if bus else .091)
     mat.set_texture_parameter_value('Cavity',ao)
    elif slot=='paint':solid(j,'1c6098' if bus else a['paint'],.205,.34)
    elif slot in ('roof_paint_body','roof_paint'):solid(j,'d9dfdd',.33,.11)
    elif slot=='glass':
     mat=component.create_dynamic_material_instance(j,self.glass)
     mat.set_vector_parameter_value('BaseColor',rgb('172837'))
     for k,v in [('Roughness',.064),('BaseOpacity',.59 if not bus else .42),('EdgeOpacity',.91),('Metallic',.045)]:mat.set_scalar_parameter_value(k,v)
    elif slot in ('lamp_red_body','lamp_red_inner_body','lens_red','light_rear','light_rear_body'):
     solid(j,'66091a',.135,.34)
    elif slot=='StopLED':
     m=solid(j,'ab0014',.147,.25)
     m.set_vector_parameter_value('EmissiveColor',rgb('ff1808'))
     info[-1].append(m)
    elif slot=='DayLED':solid(j,'d5e7fa',.154,.34,.41)
    elif slot=='MatrixLED':solid(j,'ffa61d',.29,.1,2.2)
    elif slot=='trim_gloss_body':solid(j,'0c1014',.19,.15)
    elif slot=='trim_matte_body':solid(j,'22262b',.47,.05)
    elif slot=='rim_paint_body':solid(j,'878a93',.25,.78)
    elif slot.startswith('light_front'):solid(j,'c7ccd3',.14,.53,.07)
   assert info[-1],(model,d['slots'])
