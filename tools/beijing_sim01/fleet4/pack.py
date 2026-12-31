"""Write split glTF primitives. Inputs use Blender axes +X forward, +Z up and Blender texture coordinates."""
from viz import *
import meshoptimizer as mo
from PIL import ImageDraw, ImageFont
from functools import lru_cache
def q4(n):return (n+3)&~3
def imagebytes(image,cap=4096):
 if isinstance(image,bytes):return image
 if isinstance(image,str):image=resolve(image)
 if max(image.size)>cap:image.thumbnail((cap,cap))
 s=io.BytesIO();image.save(s,'PNG',compress_level=2)
 return s.getvalue()
class Writer:
 def __init__(self,name):
  self.name=name;self.s=dict(asset={'version':'2.0','generator':'AutoSim2 fleet comparison'},scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],images=[],textures=[])
  self.bin=bytearray();self.tex={};self.mat={};self.geom={}
 def chunk(self,block):
  entries=self.s['bufferViews'];entries.append(dict(buffer=0,byteOffset=len(self.bin),byteLength=len(block)))
  self.bin.extend(block);self.bin.extend(b'\0'*(q4(len(block))-len(block)))
  return len(entries)-1
 def array(self,x,dtype):
  x=np.asarray(x,dtype=dtype)
  kind='SCALAR' if x.ndim==1 else 'VEC'+str(x.shape[-1])
  a=dict(bufferView=self.chunk(x.tobytes()),componentType=5125 if dtype=='I' else 5126,count=len(x),type=kind)
  if kind=='VEC3':a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
  self.s['accessors'].append(a)
  return len(self.s['accessors'])-1
 def texture(self,key,img):
  if key not in self.tex:
   blob=imagebytes(img)
   mime='image/png' if blob[0]==137 else 'image/jpeg'
   n=len(self.s['images'])
   self.s['images'].append(dict(name=key,mimeType=mime,bufferView=self.chunk(blob)))
   self.s['textures'].append(dict(source=n));self.tex[key]=n
  return dict(index=self.tex[key])
 def material(self,name,col='ffffff',rough=.32,metal=0.,base=None,orm=None,norm=None):
  p=dict(metallicFactor=metal,roughnessFactor=rough,baseColorFactor=[(int(col[i:i+2],16)/255.)**2.2 for i in (0,2,4)]+[1.])
  obj=dict(name=name,pbrMetallicRoughness=p,doubleSided=True)
  if base is not None:p['baseColorTexture']=self.texture(name+'_Base',base)
  if orm is not None:p['metallicRoughnessTexture']=self.texture(name+'_ORM',orm)
  if norm is not None:obj['normalTexture']=self.texture(name+'_Normal',norm)
  self.mat[name]=len(self.s['materials']);self.s['materials'].append(obj)
 def add(self,key,mat,xyz,norm=None,uv=None):
  xyz=np.asarray(xyz,'f').reshape(-1,3,3)
  if not len(xyz):return
  if norm is None:
   face=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);face/=np.maximum(1.e-9,np.linalg.norm(face,axis=1)[:,None])
   norm=np.repeat(face[:,None],3,axis=1)
  if uv is None:uv=np.tile([[0.,0.],[1.,0.],[1.,1.]],(len(xyz),1,1))
  self.geom.setdefault(key,{}).setdefault(mat,[]).append(np.concatenate((xyz,norm,uv),axis=2).astype('f').reshape(-1,8))
 def quad(self,mat,v,tex=None):
  f=[[0,1,2],[2,3,0]]
  uv=np.array(tex or [(0,0),(1,0),(1,1),(0,1)])
  self.add('P00',mat,np.array(v)[f],uv=uv[f])
 def card(self,mat,x,y,z,w,h,side=-1,slope=0):
  self.quad(mat,[(x+dz*h*.5*slope,y+side*dy*w*.5,z+dz*h*.5) for dy,dz in [(-1,-1),(1,-1),(1,1),(-1,1)]])
 def write(self,path):
  counts={}
  for key,group in self.geom.items():
   parts=[];counts[key]={}
   for name,ls in group.items():
    a=np.vstack(ls);a[:,[1,2,4,5]]=a[:,[2,1,5,4]];a[:,[2,5]]*=-1;a[:,7]=1-a[:,7]
    a=np.ascontiguousarray(a.round(6));a[a==0]=0.
    _,un,idx=np.unique(a.view('V32').reshape(-1),return_index=True,return_inverse=True)
    a=a[un];idx=idx.flatten().astype('I')
    if self.name=='ProHan' and len(idx)>20000:
     out=np.empty_like(idx)
     n=mo.simplify(out,idx,np.ascontiguousarray(a[:,:3]),target_index_count=int((.16 if key!='P00' or name=='Interior' else .33)*len(idx)),target_error=.0018)
     use,idx=np.unique(out[:n],return_inverse=True);idx=idx.astype('I');a=a[use]
    counts[key][name]=len(idx)//3
    att=dict(POSITION=self.array(a[:,:3],'f'),NORMAL=self.array(a[:,3:6],'f'),TEXCOORD_0=self.array(a[:,6:],'f'))
    parts.append(dict(attributes=att,indices=self.array(idx,'I'),material=self.mat[name]))
   nm='AS2'+key
   self.s['scenes'][0]['nodes'].append(len(self.s['nodes']))
   self.s['nodes'].append(dict(name=nm,mesh=len(self.s['meshes'])))
   self.s['meshes'].append(dict(name=nm,primitives=parts))
  self.s['buffers']=[dict(byteLength=len(self.bin))]
  js=json.dumps(self.s,separators=(',',':')).encode();js=js.ljust(q4(len(js)),b' ')
  with path.open('wb') as f:
   f.write(struct.pack('<4sIIII',b'glTF',2,len(js)+len(self.bin)+28,len(js),0x4e4f534a))
   f.write(js);f.write(struct.pack('<II',len(self.bin),0x004e4942));f.write(self.bin)
  return counts
def sign(text):
 im=Image.new('RGB',(896,150),'#0a1118')
 ctx=ImageDraw.Draw(im)
 font=ImageFont.truetype('C:/Windows/Fonts/simhei.ttf',116)
 ctx.text((448,72),text,font=font,anchor='mm',fill='#ffb62c',stroke_width=2)
 return im
def number(n,bus):
 im=Image.new('RGB',(520,140))
 ctx=ImageDraw.Draw(im)
 for y in range(140):
  color=(255,204,54) if bus and y<70 else (119,219,109) if bus else (int(240-y*.98),int(253-y*.22),int(249-y*1.1))
  ctx.line((0,y,520,y),fill=color)
 ctx.rounded_rectangle((5,5,514,134),10,outline='#193623',width=3)
 for j,ch in enumerate(n):
  if ch=='·':ctx.ellipse((126,64,139,76),'#161d20')
  else:ctx.text(([39,98,132,166,229,292,355,419,480][j],68),ch,anchor='mm',font=ImageFont.truetype('C:/Windows/Fonts/'+('simhei.ttf' if j==0 else 'arialbd.ttf'),85 if not j else 96),fill='#0b1d22')
 return im
