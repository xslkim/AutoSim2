"""UE 5.9 Editor. All placement is transient on Entry. Only new fleet packages are saved."""
import os,sys,json,time,math,traceback
from pathlib import Path
import unreal as u
sys.dont_write_bytecode=True
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[1]
OUT=ROOT/'outputs/beijing_sim/01'
PLAN=Path(os.environ['BJ_SIM_PLAN'])
assert PLAN.parent==OUT/'logs'
read=lambda f:json.loads(f.read_bytes())
cfg=read(PLAN)
DEST=OUT/cfg['out']
OLD=ROOT/'outputs/beijing_show/polish05/agent1'
LIB='/Game/CityGen/A1'
FLEET='/Game/CityGen/BJ13Sim01'
sys.path[:0]=[str(BASE),str(ROOT/'src/autosim2/citygen/ue_scripts')]
from assemble_and_render import spawn_lighting_and_backdrop,render_views,srgb_to_linear,enu_to_ue_vec
actor=u.get_editor_subsystem(u.EditorActorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
world=editor.get_editor_world()
sy=u.SystemLibrary
def log(x):
 u.log('SIM01 '+str(x))
 with PLAN.with_suffix('.txt').open('a',encoding='utf8') as f:print(time.strftime('%H:%M:%S'),x,file=f,flush=True)
def dump(f,data):
 f.write_text(json.dumps(data,ensure_ascii=False,indent=1,default=str),'utf8')
def cmd(s):sy.execute_console_command(world,s)
def get(o,k):
 try:return o.get_editor_property(k)
 except Exception as e:return str(e)
def camera(v,origin):
 x,y,z=[b-a for a,b in zip(v['eye'],v['target'])]
 return dict(id=v['id'],position_en_m=[a-b for a,b in zip(v['eye'],origin)],height_above_surface_m=0,
         bearing_deg=math.degrees(math.atan2(x,y)),pitch_deg=math.degrees(math.atan2(z,math.hypot(x,y))),hfov_deg=v['hfov'])
def light(v):
 return dict(sun_azimuth_deg=v['sun'],sun_elevation_deg=v['alt'],sun_intensity=15.9,sky_intensity=2.45,
         sun_color_rgb=[1.,.924,.831],fill_intensity=.63,bounce_intensity=.34,exposure_bias=.4+v['ev'],
         saturation=1.01,fog_density=.018,fog_start_cm=5300.)
def material(c,i,m):
 kind=m['kind']
 name=m['name'].lower()
 road=kind=='asphalt' and ('asphalt' in name or 'bitumen' in name)
 glass=kind=='glass' and not any(s in name for s in ['traffic','auto','bus','windowcar'])
 parent='ArchGlass' if glass else 'Solid_2S'
 mat=LIB+('/Materials/final/MI_final_asphalt_road' if road else '/MasterMaterials/M_CityGen_'+parent)
 mi=c.create_dynamic_material_instance(i,u.load_asset(mat))
 col=u.LinearColor(*[srgb_to_linear(min(1.,max(0.,v))) for v in m['color'][:3]],1.)
 if road:
  mi.set_vector_parameter_value('BaseColor',u.LinearColor(.62,.68,.76,1.))
  for k in 'UV':mi.set_scalar_parameter_value('UVScale'+k,1.)
 else:
  mi.set_vector_parameter_value('BaseColor',col)
  mi.set_scalar_parameter_value('Roughness',m['rough'])
  mi.set_scalar_parameter_value('Metallic',m['metal'])
  mi.set_scalar_parameter_value('Specular',.43)
  if glass:
   shop=name.endswith(('detail_clear','detailclear'))
   mi.set_scalar_parameter_value('BaseOpacity',.31 if shop else (.48 if 'windshield' in name else .58))
   mi.set_scalar_parameter_value('EdgeOpacity',.68 if shop else .88)
  if m['emit']:
   mi.set_vector_parameter_value('EmissiveColor',col)
   mi.set_scalar_parameter_value('EmissiveStrength',min(float(m['emit']),2.))
 return mi
def build(s):
 layers=[];slots=[];stats=[]
 for row in s['meshes']:
  mesh=u.load_asset('/Game/CityGen/BJ13Polish05/Agent1/Meshes/SM_'+row['id'])
  assert mesh
  a=actor.spawn_actor_from_class(u.StaticMeshActor,u.Vector())
  a.set_actor_label(row['id'])
  c=a.static_mesh_component
  c.set_static_mesh(mesh)
  keys={str(x.material_slot_name).lower():i for i,x in enumerate(mesh.static_materials)}
  assert set(keys)==set(row['materials'])
  traffic=all('_T_' in m['name'] for m in row['materials'].values())
  if traffic:layers.append(c)
  for k,i in keys.items():
   m=row['materials'][k]
   slots.append((material(c,i,m),m,c,i))
  stats.append(dict(id=row['id'],part=row['part'],traffic=traffic,slots=len(keys),bounds=str(a.get_actor_bounds(False)),DF=get(c,'affect_distance_field_lighting'),nanite=u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_nanite_settings(mesh).enabled))
 assert layers
 dump(DEST/(s['id']+'-meshes.json'),stats)
 return layers,slots
CVAR='r.DynamicGlobalIlluminationMethod r.ReflectionMethod r.Lumen.DiffuseIndirect.Allow r.Lumen.Reflections.Allow r.Shadow.Virtual.Enable r.GenerateMeshDistanceFields r.RayTracing r.Lumen.HardwareRayTracing r.Lumen.ScreenProbeGather.ScreenTraces r.Lumen.Reflections.ScreenTraces r.SkinCache.CompileShaders r.AntiAliasingMethod r.Shadow.Virtual.MaxPhysicalPages r.RayTracing.Shadows r.ScreenPercentage r.ForwardShading r.MotionBlurQuality sg.GlobalIlluminationQuality sg.ReflectionQuality sg.ShadowQuality sg.PostProcessQuality sg.EffectsQuality sg.AntiAliasingQuality'.split()
def meta(cc):
 p=get(cc,'post_process_settings')
 return dict(engine=sy.get_engine_version(),tag=cfg['tag'],time=time.time(),warm=cfg['warm'],cvars={k:sy.get_console_variable_float_value(k) for k in CVAR},
 capture={k:get(cc,k) for k in 'capture_source always_persist_rendering_state capture_every_frame capture_on_movement post_process_blend_weight show_flag_settings use_ray_tracing_if_enabled fov_angle'.split()},
 pp={k:get(p,k) for k in 'override_dynamic_global_illumination_method dynamic_global_illumination_method override_reflection_method reflection_method auto_exposure_min_brightness auto_exposure_max_brightness auto_exposure_bias auto_exposure_method lumen_front_layer_translucency_reflections lumen_scene_view_distance lumen_reflection_quality lumen_surface_cache_resolution lumen_scene_lighting_quality'.split()})
VIEWS=dict(H03=[0,2,1],F01=[0,2,3],H01=[0,2],H02=[1,2],H06=[1,0],C09=[4,1])
def prepare(s,v,sun,sky,front=False):
 scene=dict(lighting=light(v),cameras=[camera(v,s['origin'])],r09_front_glass=front)
 sun.set_actor_rotation(u.Rotator(pitch=-v['alt'],yaw=v['sun']+90.,roll=0.),False)
 for i in range(6):yield
 sky.light_component.recapture_sky()
 x,y=v.get('frame_wh',[16,9])
 width=cfg['width']
 return render_views(actor,scene,[v['id']],'final',str(DEST),width,round(width*y/x),defer_single=True)
def capture(cc,rt,path,n):
 for _ in range(n):
  cc.capture_scene()
  yield
 u.RenderingLibrary.export_render_target(world,rt,str(path.parent),path.name+'.png')
 log('saved '+path.name)
def ab(s,sun,sky,slots):
 for ix in VIEWS[s['id']]:
  v=s['cams'][ix]
  prefix=s['id']+'-'+v['id']+'-'
  variants=['base','off','on','noRef','noVSM','repeat'] if s['id'] in ['H03','F01'] else ['base','off','on']
  if cfg['hw']:variants=['sw','hw','sw2']
  for mode in variants:
   for k,val in [('r.Shadow.Virtual.Enable',mode!='noVSM'),('r.Lumen.HardwareRayTracing',mode=='hw')]:
    cmd(k+' '+str(int(val)))
   cc,cap,rt,w=yield from prepare(s,v,sun,sky)
   pp=get(cc,'post_process_settings')
   if mode=='off':pp.set_editor_property('dynamic_global_illumination_method',u.DynamicGlobalIlluminationMethod.NONE)
   if mode=='noRef':pp.set_editor_property('reflection_method',u.ReflectionMethod.NONE)
   if mode=='on':pp.set_editor_property('dynamic_global_illumination_method',u.DynamicGlobalIlluminationMethod.LUMEN)
   cc.set_editor_property('post_process_settings',pp)
   if cfg['hw']:cc.set_editor_property('use_ray_tracing_if_enabled',True)
   dest=DEST/(prefix+mode)
   yield from capture(cc,rt,dest,cfg['warm'])
   dump(dest.with_suffix('.json'),dict(meta(cc),v=v,origin=s['origin'],light=light(v),sky=get(sky.light_component,'intensity'),realtime=get(sky.light_component,'real_time_capture')))
   actor.destroy_actor(cap)
   yield
def run():
 log('START '+world.get_path_name()+' '+sy.get_engine_version())
 assert '/Engine/Maps/Entry' in world.get_path_name()
 for x in ['r.Shadow.Virtual.NonNanite.Batch 0','r.Shadow.Virtual.NonNanite.IncludeInCoarsePages 0','r.Shadow.Virtual.MaxPhysicalPages 8192','r.MotionBlurQuality 0','r.ScreenPercentage 100','r.Lumen.ScreenProbeGather.Temporal.MaxFramesAccumulated 16','r.SSR.Quality 4','r.Nanite.MaxPixelsPerEdge 0.4','t.MaxFPS 0','r.VSync 0']:
  cmd(x)
 if cfg['mode']=='city-import':
  from city5.install import install
  install(OUT,FLEET,log)
  install(OUT,FLEET,log,'S02')
  return
 if cfg['mode']=='fleet-import':
  from fleet4.install import install
  install(OUT,FLEET,log,cfg['series'])
  return
 if cfg['mode']=='car-import':
  from car_lab.ue_setup import install
  install(OUT,FLEET,log)
  log('DONE')
  return
 if cfg['mode']=='import':
  from actors import import_fleet
  import_fleet(OUT,FLEET,log)
  return
 existing=set(actor.get_all_level_actors())
 for code in cfg['codes']:
  s=read(OLD/'export/after'/code/'ue.json')
  assert s['revision']=='after' and s['id']==code
  log('LOAD '+code)
  layers,slots=build(s)
  static[:]=[a.static_mesh_component for a in set(actor.get_all_level_actors())-existing if isinstance(a,u.StaticMeshActor) and a.static_mesh_component not in layers]
  v=s['cams'][0]
  spawn_lighting_and_backdrop(actor,dict(lighting=light(v),cameras=[camera(v,s['origin'])]),'final',dict(ground_urban=u.load_asset(LIB+'/Materials/final/MI_final_ground_urban')))
  added={a.get_actor_label():a for a in set(actor.get_all_level_actors())-existing}
  sun,sky=added['CityGen_SunLight'],added['CityGen_SkyLight']
  sun.light_component.set_editor_property('light_source_angle',1.32)
  start=time.monotonic()
  for _ in range(40):yield
  while time.monotonic()-start<(9 if code==cfg['codes'][0] else 2):yield
  if cfg['mode']=='city-review':
   exec(compile((BASE/'city5/review.py').read_text('utf8'),str(BASE/'city5/review.py'),'exec'),globals())
   yield from review(s,sun,sky,slots,layers,added)
  elif cfg['mode']=='fleet-stills':
   exec(compile((BASE/'fleet4/stills.py').read_text('utf8'),str(BASE/'fleet4/stills.py'),'exec'),globals())
   yield from vehicle_stills(s,sun,sky,slots,layers,added)
  elif cfg['mode']=='ab':yield from ab(s,sun,sky,slots)
  else:yield from drive(s,sun,sky,slots,layers,added)
  for a in set(actor.get_all_level_actors())-existing:actor.destroy_actor(a)
  sy.collect_garbage()
  for _ in range(5):yield
 log('DONE')
def tick(dt):
 try:
  next(it)
  return True
 except StopIteration:pass
 except Exception:
  log(traceback.format_exc())
  u.log_error(traceback.format_exc())
 u.EditorPythonScripting.set_keep_python_script_alive(False)
 return False
if cfg['mode'] not in ('car-import','import','ab'):exec(compile((BASE/'capture.py').read_text('utf8'),str(BASE/'capture.py'),'exec'))
else:static=[]
it=run()
u.EditorPythonScripting.set_keep_python_script_alive(True)
cb=u.register_ticker_callback(tick)
