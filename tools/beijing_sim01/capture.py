"""Loaded inside scene.py by the UE editor; one simulation frame per completed capture."""
from actors import Ensemble
if cfg.get('coachwork'):
 from car_lab.ue_setup import Study as Ensemble
from traffic import World,FPS
if cfg.get('fleet'):
 from fleet4.layout import scenario
 from fleet4.actors4 import sampler
 World=scenario(cfg['series'])
 Ensemble=sampler(cfg)
if cfg.get('city5'):
 from city5.world import World
 from city5.actors5 import Ensemble
static=[]
def flag(name,enabled):
 f=u.EngineShowFlagsSetting()
 f.set_editor_property('show_flag_name',name)
 f.set_editor_property('enabled',enabled)
 return f
def settings(cc,stage=5):
 if cfg['hw']:cc.set_editor_property('use_ray_tracing_if_enabled',True)
 if stage>=1:
  cc.set_editor_property('show_flag_settings',[flag(k,True) for k in ('AntiAliasing','TemporalAA','ContactShadows','DynamicShadows','GlobalIllumination','LumenGlobalIllumination','LumenReflections','SkyLighting','PostProcessing')]+[flag('MotionBlur',False)])
 if stage>=2:
  pp=get(cc,'post_process_settings')
  for k,v in [('lumen_surface_cache_resolution',1.),('lumen_front_layer_translucency_reflections',True)]:
   pp.set_editor_property('override_'+k,True)
   pp.set_editor_property(k,v)
  cc.set_editor_property('post_process_settings',pp)
def tune(slots,added,sun,stage):
 if stage==3:
  for m,src,c,i in slots:
   if src['kind']=='facade_glass':
    m.set_scalar_parameter_value('Roughness',max(.145,min(.24,src['rough']*1.85)))
    m.set_scalar_parameter_value('Metallic',.33)
    m.set_scalar_parameter_value('Specular',.63)
   if src['kind']=='glass':
    m.set_scalar_parameter_value('Roughness',.115)
    m.set_scalar_parameter_value('BaseOpacity',.32 if 'clear' in src['name'].lower() else .44)
 if stage==4:
  for name,o in added.items():
   if 'SkyFillLight' in name or 'GroundBounceLight' in name:o.light_component.set_intensity(.09)
  sun.light_component.set_editor_property('contact_shadow_length',.012)
 if stage==5:
  for m,src,c,i in slots:
   if src['kind']=='asphalt' and any(k in src['name'].lower() for k in ('asphalt','bitumen')):
    m.set_vector_parameter_value('BaseColor',u.LinearColor(.51,.54,.57,1))
    m.set_scalar_parameter_value('UVScaleU',.61)
    m.set_scalar_parameter_value('UVScaleV',.67)
 if stage==6:
  cmd('r.RayTracing.Shadows '+str(int(cfg['hw'])))
 if stage==7:
  for m,src,c,i in slots:
   name=src['name'].split('_')[-1]
   parent=None
   if name in ['Bark','Branch','Twig']:parent='r09_bark'
   if name=='BridgeConc':parent='stone_bridge'
   if name.startswith('Sidewalk'):parent='r61_walk_stone'
   if name in ('WhiteLine','PaintWhite','PaintWhiteFaded'):parent='r11_worn_paint'
   if parent:
    mi=c.create_dynamic_material_instance(i,u.load_asset(LIB+'/Materials/final/MI_final_'+parent))
    if parent=='r11_worn_paint':mi.set_vector_parameter_value('BaseColor',u.LinearColor(.72,.71,.67,1))
    if parent=='r09_bark':
     mi.set_scalar_parameter_value('UVScaleU',2.3)
     mi.set_scalar_parameter_value('UVScaleV',1.1)
 if stage==8:
  cmd('r.RayTracing.Shadows 0')
def aux(cc,cap,rt,folder,name,ens,depth=True):
 w=rt.size_x;h=rt.size_y
 aux=actor.spawn_actor_from_class(u.SceneCapture2D,cap.get_actor_location(),cap.get_actor_rotation())
 x=aux.capture_component2d
 x.set_editor_property('capture_every_frame',False)
 x.set_editor_property('capture_on_movement',False)
 x.fov_angle=cc.fov_angle
 if depth:
  drt=u.RenderingLibrary.create_render_target2d(world,w,h,u.TextureRenderTargetFormat.RTF_RGBA32F)
  x.texture_target=drt
  x.capture_source=u.SceneCaptureSource.SCS_SCENE_DEPTH
  x.capture_scene()
  yield
  u.RenderingLibrary.export_render_target(world,drt,str(folder),name+'-depth.exr')
 if ens:
  colors=ens.mask(static)
  dump(folder/(name+'-colors.json'),colors)
  x.capture_source=u.SceneCaptureSource.SCS_BASE_COLOR
  mrt=u.RenderingLibrary.create_render_target2d(world,w,h,u.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
  x.texture_target=mrt
  for _ in range(3):
   x.capture_scene()
   yield
  u.RenderingLibrary.export_render_target(world,mrt,str(folder),name+'-id.png')
  ens.restore()
 actor.destroy_actor(aux)
 yield
def align(cap,cam,origin):
 q=camera(cam,origin)
 cap.set_actor_location_and_rotation(enu_to_ue_vec(q['position_en_m']),u.Rotator(pitch=q['pitch_deg'],yaw=q['bearing_deg']-90.),False,False)
def test(s,sun,sky,slots,layers,added):
 c=s['id']
 if cfg['hw'] and cfg['mode']=='check' and not cfg.get('city5'):yield from legacy(s,layers,sun,sky)
 for x in layers:x.set_visibility(False)
 if cfg.get('city5'):
  for i in [3,4,5,7]:tune(slots,added,sun,i)
 elif c in ['H03','F01'] and cfg['mode']=='check':
  v=s['cams'][VIEWS[c][0 if c=='H03' else 1]]
  sim=World(c,'busy',cfg['seed'])
  ens=Ensemble(actor,sim,s['origin'],OUT,LIB)
  ens.move(sim.frame())
  for _ in range(20):yield
  for stage in range(9):
   log('stage '+str(stage))
   tune(slots,added,sun,stage)
   cc,cap,rt,w=yield from prepare(s,v,sun,sky)
   settings(cc,stage)
   name=c+'-step'+str(stage)
   yield from capture(cc,rt,DEST/name,cfg['warm'])
   dump(DEST/(name+'.json'),meta(cc))
   actor.destroy_actor(cap)
  yield from viewport(s,frame=sim.frame())
  yield from sensor_ab(s,sim.frame()['cam'],sun,sky)
  ens.destroy()
 else:
  for i in range(3,9):tune(slots,added,sun,i)
 for d in (['survey'] if cfg.get('city5') and cfg.get('density')=='survey' else ['normal'] if cfg['mode']=='calibrate' else ['normal','busy']):
  sim=World(c,d,cfg['seed'])
  ens=Ensemble(actor,sim,s['origin'],OUT,LIB)
  frame=sim.frame();ens.move(frame)
  for i in range(8):yield
  views=[s['cams'][i] for i in VIEWS[c]]+[frame['cam']]
  for v in views:
   cc,cap,rt,w=yield from prepare(s,v,sun,sky)
   settings(cc)
   name=c+'-'+v['id']+'-'+d
   yield from capture(cc,rt,DEST/name,cfg['warm'])
   dump(DEST/(name+'.json'),dict(meta(cc),frame=frame,v=v,origin=s['origin']))
   yield from aux(cc,cap,rt,DEST,name,ens,d=='busy')
   actor.destroy_actor(cap)
  if cfg.get('city5'):
   if c in ('H03','F01') and d=='busy':yield from sensor_ab(s,frame['cam'],sun,sky)
  elif d=='busy' or (c=='F01' and cfg['mode']=='calibrate'):
   look=s['cams'][2] if d=='normal' else frame['cam']
   cc,cap,rt,w=yield from prepare(s,look,sun,sky)
   settings(cc)
   for n in range(sim.limit):
    frame=sim.frame();ens.move(frame);align(cap,look if d=='normal' else frame['cam'],s['origin'])
    cc.capture_scene()
    yield
    if n in [30,90,140,200,300,sim.limit-1]:
     name=c+('-t' if d=='busy' else '-bridge-t')+str(n)
     yield from capture(cc,rt,DEST/name,0)
     dump(DEST/(name+'.json'),frame)
    sim.step()
   actor.destroy_actor(cap)
  ens.destroy()
def drive(s,sun,sky,slots,layers,added):
 cmd('r.Lumen.HardwareRayTracing '+str(int(cfg['hw'])))
 if cfg['mode']=='mainview':
  for c in layers:c.set_visibility(False)
  for i in (3,4,5,7):tune(slots,added,sun,i)
  sim=World(s['id'],'busy',cfg['seed'])
  ens=Ensemble(actor,sim,s['origin'],OUT,LIB)
  ens.move(sim.frame())
  vol=actor.spawn_actor_from_class(u.PostProcessVolume,u.Vector())
  vol.set_editor_property('unbound',True)
  vol.set_editor_property('priority',200.)
  pp=vol.get_editor_property('settings')
  for k,v in [('auto_exposure_method',u.AutoExposureMethod.AEM_BASIC),('auto_exposure_min_brightness',1.),('auto_exposure_max_brightness',1.),('auto_exposure_bias',.4),('dynamic_global_illumination_method',u.DynamicGlobalIlluminationMethod.LUMEN),('reflection_method',u.ReflectionMethod.LUMEN)]:
   pp.set_editor_property('override_'+k,True)
   pp.set_editor_property(k,v)
  vol.set_editor_property('settings',pp)
  for _ in range(45):yield
  yield from viewport(s,sim.frame(),True)
  ens.destroy()
 elif cfg['mode'] in ('check','calibrate'):yield from test(s,sun,sky,slots,layers,added)
 else:yield from record(s,sun,sky,slots,layers,added)

def viewport(s,frame,lock=False):
 report={'lock':lock,'v':frame['cam']}
 try:
  v=frame['cam'];q=camera(v,s['origin'])
  editor.set_level_viewport_camera_info(enu_to_ue_vec(q['position_en_m']),u.Rotator(pitch=q['pitch_deg'],yaw=q['bearing_deg']-90.))
  report['viewport']=editor.get_level_viewport_camera_info()
  for mode in ['on','off','repeat']:
   cmd('r.Lumen.DiffuseIndirect.Allow '+('0' if mode=='off' else '1'))
   for _ in range(96 if lock else 45):yield
   report[mode+'_vars']={k:sy.get_console_variable_float_value(k) for k in CVAR}
   path=DEST/(s['id']+'-viewport-'+mode+'.png')
   task=u.AutomationLibrary.take_high_res_screenshot(1280,720,str(path),delay=0.)
   for i in range(100):
    yield
    if path.exists() and i>15:break
   report[mode]=[path.exists(),str(task)]
 except Exception:report['failure']=traceback.format_exc()
 cmd('r.Lumen.DiffuseIndirect.Allow 1')
 dump(DEST/(s['id']+'-viewport.json'),report)


def sensor_ab(s,v,sun,sky):
 for mode in ['on','off','repeat','refOff']:
  cc,cap,rt,_=yield from prepare(s,v,sun,sky)
  settings(cc)
  pp=get(cc,'post_process_settings')
  if mode=='off':pp.set_editor_property('dynamic_global_illumination_method',u.DynamicGlobalIlluminationMethod.NONE)
  if mode=='refOff':pp.set_editor_property('reflection_method',u.ReflectionMethod.NONE)
  cc.set_editor_property('post_process_settings',pp)
  name=s['id']+'-sensor-'+mode
  yield from capture(cc,rt,DEST/name,cfg['warm'])
  dump(DEST/(name+'.json'),dict(meta(cc),v=v))
  actor.destroy_actor(cap)
  yield


def record(s,sun,sky,slots,layers,added):
 code=s['id'];folder=DEST/code
 folder.mkdir(exist_ok=True,parents=True)
 mode=cfg['mode'];live=mode=='live';bench=mode=='bench';playback=mode=='replay'
 for c in layers:c.set_visibility(False)
 for i in [3,4,5,7]:tune(slots,added,sun,i)
 sim=World(code,cfg['density'],cfg['seed'],cfg['event'],cfg['reverse'])
 ens=Ensemble(actor,sim,s['origin'],OUT,LIB)
 simtime=sim.limit if not cfg['frames'] else min(cfg['frames'],sim.limit)
 replay=None
 if playback:
  source=OUT/'film'/code
  if cfg.get('fleet'):
   family=cfg['fleet']
   source=OUT/'lab/fleet4'/('final' if family in ('select','tad') else 'take')/family/code
   assert read(source/'camera.json')['cfg']['fleet']==family
  if cfg.get('city5'):source=OUT/'lab/city5/drives'/code
  replay=[json.loads(line) for line in (source/'frames.jsonl').read_bytes().splitlines()]
  simtime=min(simtime,len(replay))
 first=replay[0] if replay else sim.frame()
 ens.move(first)
 for _ in range(18):yield
 cc,cap,rt,_=yield from prepare(s,first['cam'],sun,sky)
 settings(cc)
 W,H=rt.size_x,rt.size_y
 f=W*.5/math.tan(math.radians(cc.fov_angle)*.5)
 start=time.time()
 for _ in range(cfg['warm']):
  cc.capture_scene()
  yield
 u.RenderingLibrary.export_render_target(world,rt,str(folder),'warm.png')
 dump(folder/'camera.json',dict(meta(cc),cfg=cfg,origin=s['origin'],warm_s=time.time()-start,
   K=[[f,0,W/2],[0,f,H/2],[0,0,1]],image=[W,H],distortion=[0]*5,rig_m=[.7,0,1.47],pitch_deg=-1.3,dt=1/FPS,light=light(first['cam']),skylight=get(sky.light_component,'intensity')))
 log('ready '+code)
 control=folder/'control.json';last=None
 stream=mode=='stream';pipelined=mode=='pipe'
 if pipelined:
  import shutil
  pending=[];skipped=[];latency=[];published=[]
  def submit(i,fr,ts):
   path=folder/f'pending{i:05d}.bmp'
   opt=u.ImageWriteOptions()
   opt.set_editor_property('format',u.DesiredImageFormat.BMP)
   opt.set_editor_property('async_',True)
   opt.set_editor_property('overwrite_file',True)
   entry=[i,fr,path,None,opt,ts]
   def done(success):
    entry[3]=bool(success)
   opt.on_complete.bind_callable(done)
   pending.append(entry)
   u.ImageWriteBlueprintLibrary.export_to_disk(rt,str(path),opt)
  def publish():
   while pending and pending[0][3] is not None:
    i,fr,path,ok,opt,ts=pending.pop(0)
    assert ok and path.stat().st_size>=W*H*3
    slot='rgb'+str(i%4)+'.bmp'
    try:
     path.replace(folder/slot)
     temp=folder/'status.tmp'
     temp.write_text(json.dumps({'n':i,'rgb':slot,'frame':fr,'ready':True}),'utf8')
     temp.replace(folder/'status.json')
     latency.append((time.perf_counter()-ts)*1000)
     published.append(i)
     if cfg.get('record') or (cfg.get('save_study_frames') and ((code in ('F01','H03') and i<150) or i in (30,100,140,199,235))) or i in (0,80,simtime-1):
      proof=folder/f'proof{i:05d}.bmp'
      if (cfg.get('record') or cfg.get('save_study_frames')) and not proof.exists():
       try:proof.hardlink_to(folder/slot)
       except OSError:shutil.copyfile(folder/slot,proof)
      else:shutil.copyfile(folder/slot,proof)
    except OSError:skipped.append(i)
  def drain(limit):
   start_wait=time.perf_counter()
   while len(pending)>=limit:
    publish()
    if len(pending)<limit:break
    if time.perf_counter()-start_wait>8:raise TimeoutError('Image write completion')
    yield
 if stream or live:
  options=u.ImageWriteOptions()
  options.set_editor_property('format',u.DesiredImageFormat.BMP)
  log('ImageWriteOptions '+str([x for x in dir(options) if 'sync' in x]))
  for key in ['async_','bAsync','async','_async']:
   try:
    options.set_editor_property(key,False)
    assert not options.get_editor_property(key)
    break
   except Exception:pass
  else:raise RuntimeError('ImageWriteOptions '+str(dir(options)))
  options.set_editor_property('overwrite_file',True)
  skipped=[]
 if live:
  dump(control,{'action':'run'})
  dump(folder/'status.json',{'ready':True,'n':0})
 stamps=[];states=[];index=0;started=time.time();clock=time.perf_counter();deadline=clock
 while index<simtime:
  t0=time.perf_counter()
  if live:
   try:
    order=read(control)
    if order!=last:
     last=order;act=order.get('action')
     if act=='quit':break
     if act=='pause':
      sim.paused=True
      yield
      continue
     if act=='reset':sim.reset();index=0;deadline=t0
     if act=='brake':sim.brake=True;sim.paused=False
     if act=='run':sim.brake=False;sim.paused=False
     if act=='step':sim.paused=False
    elif sim.paused or t0<deadline:
     yield
     continue
   except (ValueError,OSError):
    yield
    continue
   deadline=max(deadline+1/FPS,t0)
  frame=replay[index] if replay else sim.frame()
  ens.move(frame);align(cap,frame['cam'],s['origin'])
  cc.capture_scene()
  yield
  if pipelined:
   submit(index,frame,t0)
   publish()
   yield from drain(3)
  elif live or stream:
   # Publish only completed frames, retaining the previous image while a reader holds it.
   path=folder/'temp.bmp'
   u.ImageWriteBlueprintLibrary.export_to_disk(rt,str(path),options)
   assert path.exists(),str(path)
   try:
    slot='rgb'+str(index%3)+'.bmp'
    path.replace(folder/slot)
    state=folder/'status.tmp'
    state.write_text(json.dumps({'n':index,'frame':frame,'ready':True,'rgb':slot}),'utf8')
    state.replace(folder/'status.json')
   except OSError:skipped.append(index)
  elif playback:
   if index in (0,30,80,140,199,235,simtime-1) or (cfg.get('city5') and index in (46,126,244,252,280)) or (cfg.get('fleet') and index in (58,210,250,306)):
    name=f'{index:05d}'
    u.RenderingLibrary.export_render_target(world,rt,str(folder),name+'.png')
    yield from aux(cc,cap,rt,folder,name,ens)
  elif not bench:
   u.RenderingLibrary.export_render_target(world,rt,str(folder),f'{index:05d}.png')
  states.append(frame)
  if not replay:sim.step()
  if live and last and last['action'] in ('step','reset'):sim.paused=True
  stamps.append((time.perf_counter()-t0)*1000)
  index+=1
 if pipelined:
  yield from drain(1)
  dump(folder/'delivery.json',dict(skipped=skipped,latency=latency,published=published))
 # Fence any outstanding GPU work once, outside the per-tick timings.
 u.RenderingLibrary.export_render_target(world,rt,str(folder),'end.png')
 elapsed=time.perf_counter()-clock
 if live or stream:dump(folder/'delivery.json',dict(skipped=skipped))
 dump(folder/'timing.json',dict(tag=cfg['tag'],start=started,end=time.time(),mode=mode,seconds=elapsed,ms=stamps,count=len(stamps),fps=len(stamps)/elapsed))
 with (folder/'frames.jsonl').open('w',encoding='utf8') as fp:
  for fr in states:fp.write(json.dumps(fr,separators=(',',':'))+'\n')
 log('complete '+code+' '+str(len(stamps))+' frames '+str(elapsed))
 actor.destroy_actor(cap);ens.destroy()


def legacy(s,layers,sun,sky):
 # Old batches lack IDs. A depth-unprojected mask locates each visible
 # connected footprint on the untouched fifth-round ENU mesh.
 class Original:
  def mask(self,components):
   self.undo=[]
   for c in list(components)+list(layers):
    self.undo.append((c,[c.get_material(i) for i in range(c.get_num_materials())]))
    m=c.create_dynamic_material_instance(0,u.load_asset(LIB+'/MasterMaterials/M_CityGen_Solid_2S'))
    t=1. if c in layers else 0.
    m.set_vector_parameter_value('BaseColor',u.LinearColor(t,t,t,1.))
    for i in range(1,c.get_num_materials()):c.set_material(i,m)
   return {}
  def restore(self):
   for c,mats in self.undo:
    for i,m in enumerate(mats):c.set_material(i,m)
 for v in [s['cams'][i] for i in VIEWS[s['id']]]+[World(s['id']).frame()['cam']]:
  cc,cap,rt,_=yield from prepare(s,v,sun,sky)
  name=s['id']+'-'+v['id']+'-legacy'
  yield from capture(cc,rt,DEST/name,cfg['warm'])
  yield from aux(cc,cap,rt,DEST,name,Original())
  dump(DEST/(name+'.json'),dict(meta(cc),v=v,origin=s['origin']))
  actor.destroy_actor(cap)
