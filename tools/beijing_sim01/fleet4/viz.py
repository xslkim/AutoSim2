"""Orthographic mesh & UV inspection utility. Final images come from UE only."""
import sys, numpy as np,json,io,struct
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parents[3]/'outputs/beijing_sim/01/lab/fleet4'
A=D/'analysis'
sys.path.insert(0,str(D/'vendor'))
def src_tex(name):
 b=(D/'meshy'/(name+'.glb')).read_bytes();k=struct.unpack_from('<I',b,12)[0]
 meta=json.loads(b[20:20+k])
 ims={}
 for i,im in enumerate(meta['images']):
  bv=meta['bufferViews'][im['bufferView']]; s=28+k+bv.get('byteOffset',0)
  ims[i]=b[s:s+bv['byteLength']]
 return ims
def textures(name,mats):
 if name.startswith('SK_T'):return ['TEG6105BEV10_ComplateSolidTex_BC','TEG6105BEV10_glass_Base_Color','TEG6105BEV10_carlight_closed']
 if name.startswith('SK_B'):return ['T_Bus_A',None,None]
 if name.startswith('BYD'):return ['HanNei' if 'nei' in s.lower() else 'HANBoLi' if 'glass' in s.lower() else 'HanWai' for s in mats]
 if name.startswith('SK_M'):return ['carbody_BC' if 'body' in s else 'carwheel_BC' if 'wheel' in s else 'T_carlight_marvel_0' if 'Light' in s else None for s in mats]
 return [src_tex(name)[1]]
def resolve(img):
 return Image.open(io.BytesIO(img) if isinstance(img,bytes) else D/'raw/export'/(img+'.tga')).convert('RGB') if img else Image.new('RGB',(2,2),'#3c454e')
def inspect(name):
 import moderngl as gl
 ctx=gl.create_standalone_context()
 pr=ctx.program(vertex_shader="""#version 330
 in vec3 pos,n;in vec2 uv;uniform mat3 basis;out vec2 t;out vec3 norm;
 void main(){ gl_Position=vec4(basis*pos,1.);t=vec2(uv.x,1-uv.y);norm=n;}""",
 fragment_shader="""#version 330
 uniform sampler2D pic;in vec2 t;in vec3 norm;out vec4 col;
 void main(){vec3 c=texture(pic,t).rgb;col=vec4(c*(.88+.33*dot(norm,vec3(-.35,-.42,.8))),1);}""")
 ctx.enable(gl.DEPTH_TEST)
 d=dict(np.load(A/(name+'.npz')));v=d['v'];tri=d['tri']
 print(name,len(tri),list(map(str,d['mats'])),(v.max(0)-v.min(0)).round(3))
 v-=.5*(v.min(0)+v.max(0))
 batches=[]
 for j,tx in enumerate(textures(name,d['mats'])):
  f=d['mi']==j
  if not f.any():continue
  im=resolve(tx)
  im.thumbnail((4096,4096))
  tex=ctx.texture(im.size,3,im.tobytes());tex.build_mipmaps()
  buf=ctx.buffer(np.concatenate([v[tri[f]],d['norm'][f],d['uv'][f]],axis=-1).astype('f').tobytes())
  batches.append((ctx.vertex_array(pr,[(buf,'3f 3f 2f','pos','n','uv')]),tex))
 out=Image.new('RGB',(1024,700),'#333333')
 for idx,(bw,bh,b) in enumerate([(1024,340,[[1,0,0],[0,0,1],[0,1,0]]),(512,360,[[0,-1,0],[0,0,1],[1,0,0]]),(512,360,[[0,1,0],[0,0,1],[-1,0,0]])]):
  f=ctx.simple_framebuffer((bw,bh));f.use();f.clear(.22,.22,.22,depth=1)
  bb=np.max(abs(v@np.array(b).T),axis=0)
  sc=max(bb[0]/bw,bb[1]/bh)*1.05
  pr['basis'].write(np.array((np.diag([1/(sc*bw),1/(sc*bh),.85/bb[2]])@b).T,'f').tobytes())
  for vao,tex in batches:tex.use(0);vao.render()
  out.paste(Image.frombytes('RGB',f.size,f.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM),(512 if idx==2 else 0,340 if idx else 0))
 out.save(A/(name+'.jpg'),quality=95)
 ctx.release()
if __name__=='__main__':
 for p in A.glob('*.npz'):
  if p.stem in ['bus','SK_Bus_A_002'] or p.with_suffix('.jpg').exists():continue
  inspect(p.stem)
