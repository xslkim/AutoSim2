"""UE 5.9 offscreen renderer. Load a blank transient level. Do not save or change the A1 maps."""
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import unreal as u
import math,os,json,time,sys,traceback
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/'src/autosim2/citygen/ue_scripts'))
from assemble_and_render import enu_to_ue_vec,spawn_lighting_and_backdrop,render_views,srgb_to_linear
base=ROOT/'outputs/beijing_show/polish04/agent1'
req=json.loads(Path(os.environ["AS2_POLISH_PLAN"]).read_bytes())
assert Path(os.environ['AS2_POLISH_PLAN']).resolve().parent==base/'QA'
assert req['out'] in ('UE','ue-proof') and base.resolve()==base
actor=u.get_editor_subsystem(u.EditorActorSubsystem)
editor=u.get_editor_subsystem(u.UnrealEditorSubsystem)
world=editor.get_editor_world()
root='/Game/CityGen/BJ13Polish04/Agent1'
lib='/Game/CityGen/A1'
def log(x):
    u.log('POLISH04 '+str(x))
    with (base/'QA'/(req['tag']+'.txt')).open('a',encoding='utf8') as f:f.write(time.strftime('%H:%M:%S')+' '+str(x)+'\n')

def load_rows(rows):
    pending=[]
    for row in rows:
        path=root+'/Meshes/SM_'+row['id']
        if u.EditorAssetLibrary.does_asset_exist(path):continue
        t=u.AssetImportTask()
        t.filename=row['obj_path']
        t.destination_name='SM_'+row['id']
        t.destination_path=root+'/Meshes'
        t.replace_existing=False
        t.automated=True
        t.save=True
        pending.append(t)
    log('import '+str(len(pending)))
    if pending:u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(pending)
    for row in rows:
        mesh=u.load_asset(root+'/Meshes/SM_'+row['id'])
        if not mesh:raise ValueError('import failed '+row['id'])
        yield row,mesh

def translucent(m):
    name=m['name'].lower()
    return m['kind']=='glass' and not any(s in name for s in ['traffic','auto','bus','windowcar'])

def material(c,idx,m):
    kind=m['kind']
    name=m['name'].lower()
    road=kind=='asphalt' and ('asphalt' in name or 'bitumen' in name)
    glass=translucent(m)
    if road:
        mi=c.create_dynamic_material_instance(idx,u.load_asset(lib+'/Materials/final/MI_final_asphalt_road'))
        mi.set_vector_parameter_value('BaseColor',u.LinearColor(.62,.68,.76,1.))
        mi.set_scalar_parameter_value('UVScaleU',1.)
        mi.set_scalar_parameter_value('UVScaleV',1.)
        return
    parent='ArchGlass' if glass else 'Solid_2S'
    mat=u.load_asset(lib+'/MasterMaterials/M_CityGen_'+parent)
    mi=c.create_dynamic_material_instance(idx,mat)
    col=u.LinearColor(*[srgb_to_linear(min(1.,max(0.,v))) for v in m['color'][:3]],1.)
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

def spawn(records):
    hoods=[]
    sms=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    for row,mesh in load_rows(records):
        # Mixed translucent / opaque batches must not use the automatic coarse
        # Nanite fallback. It can discard every storefront in a long facade.
        if (row['part']=='context' or
                any(translucent(m) or m['kind']=='facade_glass' for m in row['materials'].values())):
            ns=sms.get_nanite_settings(mesh)
            if ns.enabled:
                ns.enabled=False
                sms.set_nanite_settings(mesh,ns,apply_changes=True)
                u.EditorAssetLibrary.save_asset(root+'/Meshes/SM_'+row['id'])
                log('full geometry '+row['id'])
            if sms.get_nanite_settings(mesh).enabled:raise ValueError(row['id'])
        a=actor.spawn_actor_from_class(u.StaticMeshActor,u.Vector())
        a.set_actor_label(row['id'])
        c=a.static_mesh_component
        if row['part']=='ego':hoods.append(c)
        c.set_static_mesh(mesh)
        slots={str(x.material_slot_name).lower():i for i,x in enumerate(mesh.static_materials)}
        if not slots or set(slots)!=set(row['materials']):
            raise RuntimeError((row['id'],list(slots)[:8],list(row['materials'])[:8]))
        for key,i in slots.items():
            material(c,i,row['materials'][key])
            if not c.get_material(i):raise ValueError('Empty material '+key)
        log('slots verified '+row['id']+' '+str(len(slots)))
    log('meshes ready: '+str(len(records)))
    return hoods

def camera(v,origin):
    x,y,z=[b-a for a,b in zip(v['eye'],v['target'])]
    return dict(id=v['id'],position_en_m=[a-b for a,b in zip(v['eye'],origin)],height_above_surface_m=0,
            bearing_deg=math.degrees(math.atan2(x,y)),pitch_deg=math.degrees(math.atan2(z,math.hypot(x,y))),hfov_deg=v['hfov'])

def light(v):
    return dict(sun_azimuth_deg=v['sun'],sun_elevation_deg=v['alt'],sun_intensity=15.9,sky_intensity=2.45,
            sun_color_rgb=[1.,.924,.831],fill_intensity=.63,bounce_intensity=.34,exposure_bias=.4+v['ev'],
            saturation=1.01,fog_density=.018 if v['id']!='P01' else .013,fog_start_cm=5300.)

def run():
    log('START '+world.get_path_name()+' '+u.SystemLibrary.get_engine_version())
    if '/Engine/Maps/Entry' not in world.get_path_name():raise ValueError('Use blank Entry map only')
    for option in ['r.Shadow.Virtual.NonNanite.Batch 0','r.Shadow.Virtual.NonNanite.IncludeInCoarsePages 0','r.Shadow.Virtual.MaxPhysicalPages 8192','r.MotionBlurQuality 0','r.ScreenPercentage 100','r.Lumen.ScreenProbeGather.Temporal.MaxFramesAccumulated 16','r.SSR.Quality 4','r.Nanite.MaxPixelsPerEdge 0.4']:
        u.SystemLibrary.execute_console_command(world,option)
    existing=set(actor.get_all_level_actors())
    for file_index,file in enumerate(req['files']):
        spec=json.loads(Path(file).read_bytes())
        log('LOAD '+spec['id'])
        assert spec['id'] in ('H01','H03','H02','H06','F01','C09') and spec['revision'] in ('before','after')
        dest=base/req['out']/spec['revision']/spec['id']
        if dest.resolve()!=dest:raise ValueError(dest)
        dest.mkdir(parents=True,exist_ok=True)
        cams=spec['cams']
        log('revision '+spec['revision'])
        if not cams:continue
        hoods=spawn(spec['meshes'])
        ground=u.load_asset(lib+'/Materials/final/MI_final_ground_urban')
        scene=dict(lighting=light(cams[0]),cameras=[camera(v,spec['origin']) for v in cams])
        spawn_lighting_and_backdrop(actor,scene,'final',dict(ground_urban=ground))
        added=set(actor.get_all_level_actors())-existing
        for a in added:
            if a.get_actor_label()=='CityGen_SunLight':
                a.light_component.set_editor_property('light_source_angle',1.32)
                sun=a
            if a.get_actor_label()=='CityGen_SkyLight':sky=a
        start=time.monotonic()
        for i in range(30):yield
        while time.monotonic()-start<(10. if file_index==0 else 2.):yield
        for v in cams:
            key=v['id']
            for c in hoods:c.set_visibility(key.startswith('D'))
            scene['lighting']=light(v)
            sun.set_actor_rotation(u.Rotator(pitch=-v['alt'],yaw=v['sun']+90.,roll=0.),False)
            for i in range(6):yield
            sky.light_component.recapture_sky()
            x,y=v.get('frame_wh',[16,9])
            height=round(req['width']*y/x)
            cc,cap,rt,w=render_views(actor,scene,[key],'final',str(dest),req['width'],height,defer_single=True)
            log('warmup '+key)
            for i in range(req['warmup']):
                cc.capture_scene()
                yield
            u.RenderingLibrary.export_render_target(w,rt,str(dest),key+'.png')
            (dest/(key+'.json')).write_text(json.dumps(dict(camera=v,run=req['tag'],version=u.SystemLibrary.get_engine_version(),origin=spec['origin'],lighting=scene['lighting'],warmup=req['warmup'],parts=sorted(set(m['part'] for m in spec['meshes']))),ensure_ascii=False,indent=1),'utf8')
            actor.destroy_actor(cap)
            log('SAVED '+key)
            yield
        for a in added:
            actor.destroy_actor(a)
        del added
        u.SystemLibrary.collect_garbage()
        for i in range(5):yield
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

it=run()
u.EditorPythonScripting.set_keep_python_script_alive(True)
cb=u.register_ticker_callback(tick)
