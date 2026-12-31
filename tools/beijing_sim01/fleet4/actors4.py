import unreal as u,json
from actors import rgb
from car_lab.ue_setup import Study
from fleet4.layout import targets
def sampler(cfg):
 class Fleet(Study):
  def __init__(self,actor,sim,origin,out,lib):
   super().__init__(actor,sim,origin,out,lib)
   if cfg['fleet']=='stock':return
   root=out/'lab/fleet4'/cfg['series']
   assets=json.loads((root/'ue.json').read_bytes())
   types=json.loads((root/'fleet.json').read_bytes())
   paint=u.load_asset('/Game/CityGen/BJ13Sim01/CoachStudy03/M_BJ_CoachLacquer')
   white=u.load_asset('/Engine/EngineResources/WhiteSquareTexture')
   self.fleet_refs={}
   for id,veh in targets[sim.code].items():
    if id not in self.parts:continue
    pro=cfg['fleet']=='tad' or (cfg['fleet']=='select' and veh in ('Han','X'))
    key=('Pro' if pro else 'Ai')+veh
    entry=self.parts[id]
    meshes=assets[key];config=types[key];body=entry[0];component=body.static_mesh_component
    self.fleet_refs[id]=models={n:u.load_asset(m['path']) for n,m in meshes.items()}
    component.set_editor_property('override_materials',[])
    component.set_static_mesh(models['P00'])
    rims=[]
    for wh,_,_ in entry[1]:
     part=wh.get_actor_label().split('_')[-1]
     wh.static_mesh_component.set_editor_property('override_materials',[])
     wh.static_mesh_component.set_static_mesh(models[part])
     pivot=config['wheels'][part]
     wh.set_actor_relative_location(u.Vector(*(x*100 for x in pivot)),False,False)
     rims.append((wh,pivot[2],part.startswith('WF')))
    assert len(rims)==4
    entry[1]=rims;entry[-1]=[]
    for j,slot in enumerate(meshes['P00']['slots']):
     def new(master,color,**values):
      m=component.create_dynamic_material_instance(j,master)
      m.set_vector_parameter_value('BaseColor',rgb(color))
      for k,val in values.items():m.set_scalar_parameter_value(k,val)
      return m
     if slot=='Pane':
      m=new(self.glass,'1a2a36',Roughness=.083,BaseOpacity=.54 if veh!='Bus' else .48,EdgeOpacity=.9,Metallic=.085)
     if slot=='Paint':
      if paint and white:
       m=new(paint,sim.byid[id]['paint'],Roughness=.265,Metal=.42 if veh=='Han' else .52,Film=.094)
       m.set_texture_parameter_value('Cavity',white)
      else:new(self.solid,sim.byid[id]['paint'],Roughness=.215,Metallic=.38)
     if slot=='Stop':
      m=new(self.solid,'97051b',Roughness=.159,Metallic=.21)
      m.set_vector_parameter_value('EmissiveColor',rgb('ed0a06'))
      entry[-1].append(m)
    assert entry[-1]
 return Fleet
