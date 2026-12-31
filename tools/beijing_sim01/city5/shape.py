from pathlib import Path
import sys,struct,io,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fleet4'))
from pack import Writer,number,sign,Image,ImageDraw,ImageFont,np
from detail4 import driver,section
from build import albedo,partition
G=Path(__file__).resolve().parents[3]/'outputs/beijing_sim/01/lab/city5'
F=G.parent/'fleet4'
V=G/'S01'
V.mkdir(exist_ok=True)
def load(p):return json.loads(p.read_bytes())
class GLB:
 def __init__(self,path):
  self.b=path.read_bytes();self.k=struct.unpack_from('<I',self.b,12)[0];self.g=json.loads(self.b[20:20+self.k])
 def view(self,i):
  m=self.g['bufferViews'][i];off=self.k+28+m.get('byteOffset',0)
  return self.b[off:off+m['byteLength']]
 def arr(self,j):
  a=self.g['accessors'][j]
  return np.frombuffer(self.view(a['bufferView']),dtype={5126:'f',5125:'I',5123:'H'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 def tex(self,m,key='baseColorTexture'):
  if key not in m:return
  return self.view(self.g['images'][self.g['textures'][m[key]['index']]['source']]['bufferView'])
 def parts(self):
  for m in self.g['meshes']:
   for p in m['primitives']:
    idx=self.arr(p['indices']).reshape(-1,3);a=p['attributes']
    def val(k):return self.arr(a[k])[idx]
    x,n=[val(k)[:,:,[0,2,1]]*[1.,-1.,1.] for k in ('POSITION','NORMAL')]
    uv=val('TEXCOORD_0');uv[:,:,1]=1-uv[:,:,1]
    yield m['name'][3:],self.g['materials'][p['material']]['name'],x,n,uv
def atlas():
 # Synthetic registrations, unique for all vehicles in the same shot.
 for cls in ('blue','green','bus','cab'):
  dst=Image.new('RGB',(4096,1024))
  for j in range(64):
   nn=str(10000+(8251*j+3871)%89999)
   reg=('京B' if cls=='cab' else '京A' if cls!='blue' else '京'+'PQNLKHM'[j%7])+'·'+('D' if cls=='green' else '')+nn+('D' if cls=='bus' else '')
   im=number(reg,cls=='bus')
   if cls in ('blue','cab'):
    im=Image.new('RGB',(520,140),'#0a4198');ctx=ImageDraw.Draw(im)
    ctx.rounded_rectangle((6,6,513,133),10,outline='#edece3',width=3)
    for k,ch in enumerate(reg):
     if ch=='·':ctx.ellipse((145,64,157,76),'white')
     else:ctx.text(([39,109,147,194,264,334,405,474][k],68),ch,anchor='mm',font=ImageFont.truetype('C:/Windows/Fonts/'+('simhei.ttf' if not k else 'arialbd.ttf'),87 if not k else 101),fill='white')
   dst.paste(im.resize((512,128)),(512*(j%8),128*(j//8)))
  dst.save(V/('BJ5_'+cls+'.png'))
def walk(name,height):
 b=GLB(next((G/'people').glob(name+'*walking_glb_url.glb')))
 w=Writer(name)
 w.material('Fabric',rough=.71,base=b.tex(b.g['materials'][0]['pbrMetallicRoughness']))
 d=np.load(G/('analysis/'+name+'.npz'));v=d['v'][:-1].copy();normal=d['norm'][:-1];tri=d['tri']
 # Blender -Y is forward. Preserve the movement of the hips and plant the lower shoe.
 def transform(a):return a[:,:,[1,0,2]]*[-1.,1.,1.]
 v=transform(v);normal=transform(normal);v[:,:,2]-=v[:,:,2].min(1)[:,None]
 v*=height/v[:,:,2].max()
 v[:,:,:2]-=transform(d['j'])[:,0,:2].mean(0)*height/d['v'][:,:,2].max()
 for k in range(24):w.add('P%02d'%k,'Fabric',v[k,tri],normal[k,tri],d['uv'])
 # Rest between steps by averaging opposite swing poses with both feet under the hips.
 v0=(v[0]+v[12])*.5;n0=normal[0]+normal[12];n0/=np.maximum(np.linalg.norm(n0,axis=1)[:,None],1.e-7)
 v0[:,2]-=v0[:,2].min()
 w.add('P24','Fabric',v0[tri],n0[tri],d['uv'])
 return dict(dim=[1.15,.74,height],poses=25,stride=round(height*.943,3),wheels={},triangles=w.write(V/(name+'.glb')),src='Meshy walking rig')
def cut(a,axis,t,sgn):
 # Clip each crossing triangle with interpolated UVs and normals.
 x=(a[:,:,axis]-t)*sgn
 inner=a[x.min(1)>=0]
 edge=a[(x.min(1)<0)&(x.max(1)>=0)]
 extra=[]
 for tri in edge:
  q=[]
  for i,b in enumerate(tri):
   c=tri[i-1];u=(c[axis]-t)*sgn;v=(b[axis]-t)*sgn
   if (u>=0)!=(v>=0):q.append(c+(b-c)*(u/(u-v)))
   if v>=0:q.append(b)
  for j in range(2,len(q)):extra.append([q[0],q[j-1],q[j]])
 return np.concatenate([inner,np.array(extra)]) if extra else inner
def submit(w,part,mat,a):
 if len(a):w.add(part,mat,a[:,:,:3],a[:,:,3:6],a[:,:,6:])
def store(fleet):
 (V/'fleet.json').write_text(json.dumps(fleet,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':
 atlas()
 r={k:v for k,v in load(F/'V03/fleet.json').items() if k.startswith('Pro')}
 for name,h in [('Lin',1.65),('Chen',1.76)]:r[name]=walk(name,h);print(name,flush=True)
 store(r)
