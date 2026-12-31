"""Attach articulated vehicles and gait poses to the common UE simulation."""
from actors import Ensemble as Base,rgb
from city5.world import CAT,read,G
import unreal as u
class Ensemble(Base):
 def __init__(self,actor,sim,origin,out,lib):
  super().__init__(actor,sim,origin,out,lib)
  assets=read(G/'S02/ue.json')
  path='/Game/CityGen/BJ13Sim01/'
  lacquer=u.load_asset(path+'CoachStudy03/M_BJ_CoachLacquer')
  number=u.load_asset(path+'CoachStudy03/M_BJ_Numbers')
  white=u.load_asset('/Engine/EngineResources/WhiteSquareTexture')
  plates={k:u.load_asset(path+'City5S01/Atlas/BJ5_'+k) for k in ('bus','green','blue','cab')}
  self.joints={};self.walkers={}
  rule=u.AttachmentRule.KEEP_RELATIVE
  for a in sim.items:
   key=a.get('asset')
   if not key:continue
   id=a['id'];ent=self.parts[id];body=ent[0]
   if key not in self.cache:self.cache[key]={k:u.load_asset(row['path']) for k,row in assets[key].items()}
   models=self.cache[key]
   def place(obj,part):
    c=obj.static_mesh_component
    c.set_editor_property('override_materials',[])
    c.set_static_mesh(models[part])
   def attach(parent,part,xyz):
    o=actor.spawn_actor_from_class(u.StaticMeshActor,u.Vector())
    o.set_actor_label(id+'_'+part);o.set_actor_enable_collision(False)
    o.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
    place(o,part)
    o.attach_to_actor(parent,'None',rule,rule,rule,False)
    o.set_actor_relative_location(u.Vector(*[x*100 for x in xyz]),False,False)
    self.objs.append(o)
    return o
   place(body,'P00')
   ent[2]=models;ent[3]=1;ent[-1]=[]
   if key in ('Chen','Lin'):
    self.walkers[id]=(key,None)
    continue
   components={'P00':body.static_mesh_component}
   config=CAT[key]
   if key=='Jing18':
    pivot=config['pivot']
    rear,joint=[attach(body,p,(pivot,0,0)) for p in ('P01','P02')]
    self.joints[id]=(rear,joint)
    components['P01']=rear.static_mesh_component
    components['P02']=joint.static_mesh_component
   old={o.get_actor_label().split('_')[-1]:o for o,_,_ in ent[1]}
   rims=[]
   for part,xyz in config['wheels'].items():
    parent=body;pos=xyz[:]
    if key=='Jing18' and part.startswith('WR'):
     parent=rear;pos[0]-=pivot
    if part in old:
     o=old.pop(part)
     place(o,part)
     if parent!=body:o.attach_to_actor(parent,'None',rule,rule,rule,False)
     o.set_actor_relative_location(u.Vector(*[x*100 for x in pos]),False,False)
    else:o=attach(parent,part,pos)
    rims.append((o,pos[2],part.startswith('WF')))
   assert not old,(id,old.keys())
   ent[1]=rims
   for part,c in components.items():
    for j,slot in enumerate(assets[key][part]['slots']):
     def dyn(master,col,**params):
      m=c.create_dynamic_material_instance(j,master)
      m.set_vector_parameter_value('BaseColor',rgb(col))
      for k,v in params.items():m.set_scalar_parameter_value(k,float(v))
      return m
     if slot=='Pane':dyn(self.glass,'20313f',Roughness=.09,BaseOpacity=.47 if a['kind']=='bus' else .64 if key in ('VW','JingB') else .54,EdgeOpacity=.9,Metallic=.092)
     if slot=='CabinDriver' and a['role']=='park':dyn(self.glass,'17191d',BaseOpacity=0,EdgeOpacity=0,Metallic=0)
     if slot=='Belt':dyn(self.solid,'edb331',Roughness=.26,Metallic=.27)
     if slot=='Paint':
      m=dyn(lacquer,a['paint'] if slot=='Paint' else 'edb331',Roughness=.24,Metal=.36,Film=.106)
      m.set_texture_parameter_value('Cavity',white)
     if slot=='Plate':
      m=c.create_dynamic_material_instance(j,number);i=a['plate']
      m.set_texture_parameter_value('Atlas',plates[a['registration']])
      m.set_scalar_parameter_value('CellU',(i%8)/8);m.set_scalar_parameter_value('CellV',(i//8)/8)
     if slot=='Stop':
      m=dyn(self.solid,'871322',Roughness=.166,Metallic=.32)
      m.set_vector_parameter_value('EmissiveColor',rgb('e41507'))
      ent[-1].append(m)
   assert ent[-1],id
 def move(self,frame):
  super().move(frame)
  for a in frame['actors']:
   id=a['id']
   if id in self.walkers:
    key,prev=self.walkers[id]
    entry=self.parts[id]
    k=24 if a['role']=='wait' else int(24*(entry[4]+a['travel']/CAT[key]['stride']))%24
    if prev!=k:
     entry[0].static_mesh_component.set_static_mesh(entry[2]['P%02d'%k]);self.walkers[id]=(key,k)
   if id in self.joints:
    for o,t in zip(self.joints[id],(1.,.5)):
     o.set_actor_relative_rotation(u.Rotator(yaw=t*a['hinge']),False,False)
 def mask(self,static):
  extra={}
  for id,bodies in self.joints.items():
   entry=self.parts[id];extra[id]=entry[1]
   entry[1]=entry[1]+[(o,0,False) for o in bodies]
  try:return super().mask(static)
  finally:
   for id,w in extra.items():self.parts[id][1]=w
