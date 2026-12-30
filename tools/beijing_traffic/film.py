"""Render 4 passes along the recorded H03 tracks in an independent review scene."""
import bpy,json,sys,math,time
from mathutils import Vector as V
from pathlib import Path
D=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(D/'tracks/H03.blend'))
sc=bpy.context.scene
sc.render.engine='CYCLES'
prefs=bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='OPTIX';prefs.get_devices()
for dev in prefs.devices:dev.use=dev.type=='OPTIX'
if any(x.use for x in prefs.devices):sc.cycles.device='GPU'
sc.cycles.use_denoising=True;sc.cycles.denoiser='OPTIX';sc.cycles.samples=8;sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.render.resolution_x=1280;sc.render.resolution_y=720
camera=sc.camera;camera.data.lens=47
rows=json.loads((D/'tracks/H03.json').read_bytes())['tracks']
ang=rows[0]['yaw_rad'];f=V((math.cos(ang),math.sin(ang),0));right=V((math.sin(ang),-math.cos(ang),0))
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
review='--'not in sys.argv or sys.argv[-1]!='full'
shots=[(0,5.66,-6.55,3.0,.77, .82),(6,2.52,5.76,2.08,.93,.69),(5,3.9,-4.59,2.34,.94,.74),(10,1.88,5.18,1.81,1.,.59)]
for sn,(idx,front,lateral,eye,h,follow)in enumerate(shots):
 if not review and len(sys.argv)>sys.argv.index('--')+2 and str(sn) not in sys.argv[sys.argv.index('--')+1:-1]:continue
 row=rows[idx];actor=bpy.data.objects[row['id']];sc.frame_set(19);center=actor.location.copy()
 for ii in ([19] if review else range(1,37)):
  sc.frame_set(ii);mid=center.lerp(actor.location,follow)
  camera.location=mid+f*front+right*lateral+V((0,0,eye))
  camera.rotation_euler=(mid+V((0,0,h))-camera.location).to_track_quat('-Z','Y').to_euler()
  dst=D/('qa' if review else 'frames')/(('shot%d.png'%sn)if review else '%04d.png'%(sn*36+ii))
  dst.parent.mkdir(exist_ok=True)
  sc.render.filepath=str(dst)
  bpy.ops.render.render(write_still=True)
