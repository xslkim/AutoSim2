"""Mesh additions for the second engine pass. All measurements in metres."""
from pack import *
def driver(w,bus,suv):
 b=(D.parents[1]/'vehicles/family-sedan.glb').read_bytes()
 k=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+k])
 def view(i):
  m=g['bufferViews'][i];off=k+28+m.get('byteOffset',0)
  return b[off:off+m['byteLength']]
 def arr(j):
  a=g['accessors'][j]
  return np.frombuffer(view(a['bufferView']),dtype={5126:'f',5125:'I',5123:'H'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 def coords(v):
  return np.stack((v[:,0],-v[:,2],v[:,1]),axis=1)
 i,mt=next((i,m) for i,m in enumerate(g['materials']) if 'walker' in m['name'])
 p=next(t for mesh in g['meshes'] for t in mesh['primitives'] if t.get('material')==i)
 f=arr(p['indices']).reshape(-1,3)
 pos=coords(arr(p['attributes']['POSITION']))
 pos+=np.array([4.64,.29,.88] if bus else [.065,.01,.142] if suv else [.098,.005,-.016])
 n=coords(arr(p['attributes']['NORMAL']))
 uv=arr(p['attributes']['TEXCOORD_0']).copy();uv[:,1]=1-uv[:,1]
 tex=g['textures'][mt['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
 w.material('CabinDriver',rough=.68,base=view(g['images'][tex]['bufferView']))
 w.add('P00','CabinDriver',pos[f],n[f],uv[f])
def section(tri,face):
 # Orthographic first-surface test. Local ribbons follow the scanned shape.
 t=tri[tri[:,:,0].mean(1)*face>1.68]
 x,y,z=t.transpose(2,0,1)
 a=y[:,1]-y[:,0];b=z[:,1]-z[:,0];c=y[:,2]-y[:,0];d=z[:,2]-z[:,0];det=a*d-b*c
 ok=abs(det)>1.e-12;det[~ok]=1.
 def cast(yy,zz):
  l=((yy-y[:,0])*d-(zz-z[:,0])*c)/det
  m=((zz-z[:,0])*a-(yy-y[:,0])*b)/det
  f=ok&(l>=-1.e-6)&(m>=-1.e-6)&(l+m<=1.000001)
  if not f.any():return None
  return face*np.max(face*(x[f,0]+l[f]*(x[f,1]-x[f,0])+m[f]*(x[f,2]-x[f,0])))
 return cast
def filaments(w,v,f,key):
 han=key.endswith('Han');ai=key.startswith('Ai')
 def ribbon(mat,sign,zfn,y0,y1,h,depth,count):
  p=None
  for q in np.linspace(y0,y1,count):
   y=q*sign;z=zfn(q);x=cast(y,z)
   if x is None:p=None;continue
   lo=(x+side*depth,y,z-h*.5);hi=(x+side*depth,y,z+h*.5)
   if p and abs(p[0][0]-lo[0])<.116:w.quad(mat,[p[0],lo,hi,p[1]])
   p=(lo,hi)
 for side in [-1,1]:
  if side==1 and (not han or ai):continue
  filt=v[f[:,0],0]*side>1.6
  cast=section(v[f[filt]],side)
  for s in (-1,1):
   if side<0:
    if han:
     fun=lambda y:(.993 if ai else .990)-.057*y*y
     ribbon('Ruby',s,fun,0.,.827,.022,.004,64)
     ribbon('Stop',s,fun,.525,.828,.016,.008,28)
     for i in range(6):
      start=.545+i*.043
      ribbon('Stop',s,lambda y:fun(y)-.032,start,start+.027,.012,.006,4)
    else:
     if ai:
      fun=lambda y:.995+.073*(y-.48)
      ribbon('Ruby',s,fun,.453,.868,.028,.006,36)
      ribbon('Stop',s,fun,.475,.854,.018,.009,36)
      ribbon('Stop',s,lambda y:fun(y)-.049,.585,.813,.012,.010,28)
     else:
      fun=lambda y:1.132+.015*(y-.59)
      ribbon('Ruby',s,fun,.539,.793,.031,.004,30)
      ribbon('Stop',s,fun,.556,.791,.016,.008,29)
      ribbon('Stop',s,lambda y:fun(y)-.086,.493,.752,.011,.008,29)
      ribbon('Stop',s,lambda y:1.044+(y-.738)*1.63,.738,.791,.017,.009,10)
   elif han:
    fun=lambda y:.744+.25*(y-.534)
    ribbon('Rubber',s,fun,.496,.851,.043,.009,44)
    ribbon('Day',s,lambda y:fun(y)+.011,.524,.837,.010,.016,38)
    for j in range(3):
     p=.564+.068*j
     ribbon('Metal',s,lambda y:fun(y)-.015,p,p+.045,.019,.018,7)
def extra(w,v,f,key):
 ai=key.startswith('Ai');suv=key.endswith('X');bus=key.endswith('Bus')
 w.material('Day','d7e4ed',.16,.35)
 if not ai or bus:driver(w,bus,suv)
 if not bus:
  filaments(w,v,f,key)
  # Dark undertray, wheel arch inner faces and axle housings for the simplified SUV.
  if key=='ProX':
   w.quad('Rubber',[(-2.1,-.815,.255),(-2.1,.815,.255),(1.91,.815,.255),(1.91,-.815,.255)])
   for x in (1.43,-1.37):
    for s in (-1,1):
     w.quad('Rubber',[(x-.425,s*.662,.235),(x+.425,s*.662,.235),(x+.425,s*.662,.82),(x-.425,s*.662,.82)])
     w.quad('Rubber',[(x-.425,s*.662,.82),(x+.425,s*.662,.82),(x+.425,s*.897,.82),(x-.425,s*.897,.82)])
  if key=='AiHan':
   for j in range(6):w.card('Rubber',-2.51,0,.466+j*.022,.502,.014)
   w.card('Metal',-2.512,0,.455,.52,.008)
  return
 if ai:
  # Glazing over the generated bus window apertures.
  for s in (-1,1):
   for x1,x2 in [(-5.31,-.87),(.6,3.99)]:
    w.quad('Pane',[(x1,1.315*s,1.432),(x2,1.315*s,1.432),(x2,1.272*s,2.565),(x1,1.272*s,2.565)])
  w.card('Rubber',-5.961,0,1.643,1.58,.431)
  for j in range(12):w.card('Grille',-5.972,0,1.459+j*.034,1.52,.014)
  for s in (-1,1):
   w.card('Ruby',-5.998,s*1.03,.785,.138,.481)
   w.card('Ruby',-5.946,s*1.03,2.58,.078,.19)
 else:
  # Visible cooling slats mounted on service door.
  w.card('Grille',-5.989,0,1.327,1.23,.321)
  for j in range(10):w.card('Rubber',-5.996,0,1.201+j*.028,1.205,.012)
  w.card('Grille',-5.998,0,1.327,.034,.32)
 for s in (-1,1):
  w.card('Ruby',-6.003,.76*s,.505,.25,.043)
  w.card('Day',-6.005,.76*s,.505,.08,.026)
