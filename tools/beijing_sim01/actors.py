"""UE-only adapters. No project settings or changes to legacy packages."""
import unreal as u
import json,math,re
def import_fleet(out,root,log):
 f=out/'vehicles'
 store=f/'ue.json'
 report=json.loads(store.read_bytes()) if store.exists() else {}
 for name,model in json.loads((f/'fleet.json').read_bytes()).items():
  dst=root+'/Vehicles/'+name.replace('-','_')
  assets=u.EditorAssetLibrary
  if not assets.does_directory_exist(dst):
   t=u.AssetImportTask()
   t.filename=str(f/(name+'.glb'));t.destination_path=dst
   t.automated=True;t.replace_existing=False;t.save=True
   u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
   paths=[o.get_path_name() for o in t.get_objects() if isinstance(o,u.StaticMesh)]
  else:paths=[p for p in assets.list_assets(dst,recursive=True) if isinstance(u.load_asset(p),u.StaticMesh)]
  log((name,paths))
  rows={}
  for p in paths:
   mesh=u.load_asset(p)
   m=re.search('AS2(P[0-9]+|W[FR][LR]?)',mesh.get_name())
   if not m:continue
   sms=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
   ns=sms.get_nanite_settings(mesh)
   assert p.startswith(root+'/Vehicles/')
   if ns.enabled:
    ns.enabled=False
    sms.set_nanite_settings(mesh,ns,apply_changes=True)
    assets.save_asset(p,only_if_is_dirty=False)
   assert not sms.get_nanite_settings(mesh).enabled
   b=mesh.get_bounds()
   rows[m[1]]=dict(path=p,size=[2*t/100 for t in b.box_extent.to_tuple()],center=[t/100 for t in b.origin.to_tuple()],slots=[str(x.material_slot_name) for x in mesh.static_materials])
  report[name]=rows
  store.write_text(json.dumps(report,indent=1),'utf8')
  assert set(rows)==set(model['wheels'])|{'P%02d'%j for j in range(model['poses'])},name
 log('DONE')

def rgb(h):
 def lin(t):
  v=int(t,16)/255
  return v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4
 return u.LinearColor(*[lin(h[i:i+2]) for i in (0,2,4)],1.)
class Ensemble:
 def __init__(self,actor,sim,origin,out,lib):
  catalog=json.loads((out/'vehicles/ue.json').read_bytes())
  fleet=json.loads((out/'vehicles/fleet.json').read_bytes())
  self.origin=origin;self.actor=actor;self.parts={};self.objs=[];self.mats=[]
  self.solid=u.load_asset(lib+'/MasterMaterials/M_CityGen_Solid_2S')
  self.glass=u.load_asset(lib+'/MasterMaterials/M_CityGen_ArchGlass')
  self.cache={}
  def spawn(label,mesh):
   a=actor.spawn_actor_from_class(u.StaticMeshActor,u.Vector())
   a.set_actor_label(label)
   c=a.static_mesh_component
   c.set_mobility(u.ComponentMobility.MOVABLE)
   c.set_static_mesh(mesh)
   a.set_actor_enable_collision(False)
   self.objs.append(a)
   return a
  for i,a in enumerate(sim.items,1):
   name=a['model'];id=a['id']
   if id=='ego':continue
   if name not in self.cache:self.cache[name]={k:u.load_asset(v['path']) for k,v in catalog[name].items()}
   meshes=self.cache[name]
   body=spawn(id,meshes['P00'])
   c=body.static_mesh_component
   wheels=[]
   for key,pos in fleet[name]['wheels'].items():
    wh=spawn(id+'_'+key,meshes[key])
    wh.attach_to_actor(body,'None',u.AttachmentRule.KEEP_RELATIVE,u.AttachmentRule.KEEP_RELATIVE,u.AttachmentRule.KEEP_RELATIVE,False)
    wh.set_actor_relative_location(u.Vector(*[x*100 for x in pos]),False,False)
    wheels.append((wh,pos[2],key.startswith('WF')))
   for j,slot in enumerate(catalog[name]['P00']['slots']):
    if slot in ('paint','paint_body','roof_paint','roof_paint_body'):
     mat=c.create_dynamic_material_instance(j,self.solid)
     color='297ab3' if name=='city-bus' and 'roof' not in slot else ('e2e2df' if name in ('city-bus','delivery-van') else a['paint'])
     mat.set_vector_parameter_value('BaseColor',rgb(color))
     mat.set_scalar_parameter_value('Metallic',.29)
     mat.set_scalar_parameter_value('Roughness',.26)
    if slot=='glass':
     mat=c.create_dynamic_material_instance(j,self.glass)
     mat.set_vector_parameter_value('BaseColor',rgb('35474e'))
     for k,v in [('Roughness',.108),('BaseOpacity',.38),('EdgeOpacity',.84),('Metallic',.07)]:mat.set_scalar_parameter_value(k,v)
   lamps=[]
   for j,slot in enumerate(catalog[name]['P00']['slots']):
    if slot in ('lamp_red_body','lamp_red_inner_body','light_rear','light_rear_body'):
     m=c.create_dynamic_material_instance(j,self.solid)
     m.set_vector_parameter_value('BaseColor',rgb('761016'))
     m.set_vector_parameter_value('EmissiveColor',rgb('ff1911'))
     m.set_scalar_parameter_value('Roughness',.17)
     lamps.append(m)
   self.parts[id]=[body,wheels,meshes,fleet[name]['poses'],a['phase'],None,i,lamps]
 def move(self,frame):
  for a in frame['actors']:
   id=a['id']
   if id=='ego':continue
   entry=self.parts[id]
   body,wheels,meshes,n,phase,last,i,lamps=entry
   if a['role'] in ['park','wait'] and last is not None:continue
   if n>1:
    stride=.351*4*math.pi if a['cls']=='cyclist' else 1.26
    k=int((phase+a['travel']/stride)*n)%n
    if a['role']=='wait':k=4
    if last!=k:body.static_mesh_component.set_static_mesh(meshes['P%02d'%k])
   else:k=0
   entry[5]=k
   for lamp in lamps:lamp.set_scalar_parameter_value('EmissiveStrength',3.2 if a['acc']<-.9 or (a['v']<.2 and a['role']=='flow') else .015)
   x,y,z=[(m-o)*100 for m,o in zip(a['enu'],self.origin)]
   yaw=-math.degrees(a['yaw'])
   pitch=-1.5 if a['role']=='exit' and 1<a['travel']<5 else 0
   body.set_actor_location_and_rotation(u.Vector(x,-y,z),u.Rotator(yaw=yaw,pitch=pitch),False,False)
   steer=21 if a['role']=='exit' and 2.85<a['travel']<12.75 else 0
   for wh,r,is_front in wheels:
    wh.set_actor_relative_rotation(u.Rotator(pitch=-math.degrees(a['travel']/r)%360,yaw=steer if is_front else 0.),False,False)
 def destroy(self):
  for a in reversed(self.objs):self.actor.destroy_actor(a)
 def mask(self,static):
  # Flat base-colour pass. Masks include the opaque outline of glazing.
  self.mats=[]
  def replace(c,rgb):
   old=[c.get_material(j) for j in range(c.get_num_materials())]
   self.mats.append((c,old))
   m=c.create_dynamic_material_instance(0,self.solid)
   m.set_vector_parameter_value('BaseColor',u.LinearColor(*rgb,1))
   m.set_scalar_parameter_value('Metallic',0.)
   for j in range(1,len(old)):c.set_material(j,m)
  for c in static:replace(c,[0,0,0])
  colors={}
  for id,(body,wheels,_,_,_,_,i,lamps) in self.parts.items():
   color=[(x+1)/6 for x in (i%5,(i//5)%5,i//25)]
   colors[id]=color
   for a in [body]+[wh for wh,_,_ in wheels]:replace(a.static_mesh_component,color)
  return colors
 def restore(self):
  for c,old in self.mats:
   for j,m in enumerate(old):c.set_material(j,m)
  self.mats=[]
