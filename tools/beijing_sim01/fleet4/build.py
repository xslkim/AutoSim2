"""Produce matched-length, independently steerable UE vehicles. Textures originate in the unmodified source files."""
from pack import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from detail4 import extra
from collections import Counter
import argparse
# nominal bumper length, overall width including mirrors, height, wheelbase, front center, source axle coordinates
SPECS={
'ProHan':('BYD_HAN_EV',4.995,2.060,1.495,2.92,1.53,1.593,-1.456),
'AiHan':('han',4.995,2.19,1.495,2.92,1.53,.581,-.537),
'ProX':('SK_Marvel_X',4.678,2.119,1.618,2.80,1.43,1.512,-1.451),
'AiX':('marvel',4.678,2.198,1.618,2.8,1.43,.565,-.546),
'ProBus':('SK_TEG6105BEV10',12.,2.93,3.31,5.8,3.17,3.205,-2.76),
'AiBus':('urban',12.,2.75,3.31,5.8,3.17,.535,-.486)}
def paint_bus():
 im=Image.new('RGB',(1536,512),'#eeeedd')
 ctx=ImageDraw.Draw(im)
 for a,b,c in [(0,.53,'#1579ae'),(.53,.63,'#2799c7'),(.63,.7,'#52bfde'),(.7,.765,'#196090'),(1.04,1.12,'#1375a8'),(1.12,1.16,'#45bfdf'),(2.94,3.5,'#f3f4ec')]:
  ctx.rectangle((0,511-int(b*140),1535,511-int(a*140)),c)
 # Directly project the fleet mark into a side-only livery texture.
 return im
def albedo(im,uv):
 x=np.asarray(im)
 return x[((1-uv[:,1])%1*x.shape[0]).astype(int)%x.shape[0],(uv[:,0]%1*x.shape[1]).astype(int)%x.shape[1]].astype(float)
def partition(v,f,x0,x1,name,groups,bi):
 part=np.zeros(len(f),dtype='i')
 if name.startswith('Pro'):
  for i,bone in enumerate(('L_F_Wheel','R_F_Wheel','L_B_Wheel','R_B_Wheel'),1):
   part[np.sum(bi[f]==list(groups).index(bone),axis=1)>=2]=i
 else:
  _,ids=np.unique(v.round(5),axis=0,return_inverse=True);a,b,c=ids[f].T
  mat=coo_matrix((np.ones(2*len(a)),(np.r_[a,b],np.r_[b,c])),shape=(max(ids)+1,)*2)
  n,cl=connected_components(mat,directed=False)
  cc=cl[ids[f[:,0]]];largest=np.bincount(cc).argmax()
  x,y,z=v[f].mean(1).T
  for i,cx in enumerate([x0,x0,x1,x1],1):
   side=1 if i%2 else -1
   if name=='AiBus':
    # Meshy's tire shares vertices with the chassis. Separate at the inner wheel well.
    ok=(np.hypot((x-cx)*5.92,z*5.15-.512)<.545)&(side*y>(.145 if i<3 else .112))
   else:
    r=.145 if name=='AiHan' else .134
    ok=(np.hypot(x-cx,z-r)<r+.002)&(side*y>(.268 if name=='AiHan' else .243))
    main=np.bincount(cc[ok]).argmax()
    if main!=largest:ok=cc==main
   part[ok]=i
 return part
def build(key,out):
 src,L,W,H,wb,front,xf,xr=SPECS[key]
 ai=key.startswith('Ai');bus=key.endswith('Bus');han=key.endswith('Han')
 d=dict(np.load(A/(src+'.npz')));v=d['v'];f=d['tri'];norm=d['norm'];uv=d['uv'];mi=d['mi']
 if ai:
  v[:,0]*=-1;norm[:,:,0]*=-1
  f=f[:,::-1].copy();norm=norm[:,::-1].copy();uv=uv[:,::-1].copy()
 if src=='urban':
  # Right hand doors. Reflection along length alone preserves the curb side.
  pass
 v[:,2]-=v[:,2].min()
 part=partition(v,f,xf,xr,key,d['groups'],d['bi'])
 fy=front-wb
 scaleX=L/np.ptp(v[:,0]);sy=W/np.ptp(v[:,1]);sz=H/v[:,2].max()
 # Translate entire arches, compensate in the relatively flat door and bumper sections.
 pad=(.59 if bus else .415)/scaleX
 xx=[v[:,0].min(),xr-pad,xr+pad,xf-pad,xf+pad,v[:,0].max()]
 yy=[-L/2,fy-pad*scaleX,fy+pad*scaleX,front-pad*scaleX,front+pad*scaleX,L/2]
 v[:,0]=np.interp(v[:,0],xx,yy)
 v[:,1]=(v[:,1]-.5*(v[:,1].min()+v[:,1].max()))*sy;v[:,2]*=sz
 norm/=np.array([scaleX,sy,sz],dtype='f')
 norm/=np.maximum(1e-9,np.linalg.norm(norm,axis=-1,keepdims=True))
 writer=Writer(key);add=writer.material
 mids=np.full(len(f),'Base',dtype='<U18')
 center=v[f].mean(1)
 x,y,z=center.T
 add('Stop','8a0413',.16,.27);add('Ruby','84051a',.135,.25);add('Head','c4cfdb',.13,.52)
 add('Rubber','0f1822',.51,.08);add('Metal','b7c0c5',.19,.78)
 add('Pane','273640',.12,.27);add('Paint','b9c7dc',.25,.42)
 add('Plate',rough=.35,base=number('京A·D73652' if han else '京A·D36208' if not bus else '京A·07526D',bus))
 if ai:
  tex=src_tex(src)
  add('Base',rough=.84,metal=.64,base=tex[1],norm=tex[0],orm=tex[2])
  im=resolve(tex[1])
  red,green,blue=albedo(im,uv.mean(1)).T
  if not bus:
   lamp=(red>90)&(red>green*1.9)&(red>blue*1.7)&(x< -1.8)&(z>.73)&(z<1.15)
   # The LED strips are separate curved geometry in V02.
  else:
   # Cover the generative pseudo-copy at the waist with fleet markings.
   mids[(abs(y)>1.18)&(z>.97)&(z<1.46)&(x<-1.25)&(x>-4.68)&(blue>90)&(blue>red*1.3)]='BusWhite'
 elif han:
  add('Base',rough=.34,metal=.22,base='HanWai')
  add('Interior',rough=.48,metal=.11,base='HanNei')
  cells=(uv.mean(1)%1*4).astype('i')
  mids[(mi==0)&(cells[:,0]==2)&(cells[:,1]==3)]='Paint'
  mids[mi==2]='Interior'
  mids[mi==3]='Pane'
  mids[(mi==3)&(x< -1.9)&(z<1.01)]='Ruby'
  mids[(mi==3)&(x>1.85)&(z<.86)]='Grille'
  mids[mi==1]='Grille'
  mids[(mi==1)&(x<0)]='Ruby'
  mids[(mi==1)&(x< -1.85)&(z>.88)]='Ruby'
 elif not bus:
  add('Base',rough=.38,metal=.24,base='carbody_BC')
  add('Hub',rough=.82,metal=.69,base='carwheel_BC',orm='carwheel_ORM',norm='carwheel_Normal')
  add('Lamps',rough=.18,metal=.26,base='T_carlight_marvel_0')
  mids[mi==0]='Lamps';mids[mi==1]='Paint';mids[mi==2]='Hub';mids[mi==3]='Pane'
  mask=mi==4;idx=np.where(mask)[0]
  alpha=albedo(Image.open(D/'raw/export/carbody_BC.tga'),uv[mask].mean(1))[:,3]
  mids[idx[alpha<110]]='Paint'
  # Retain lens texture and emit only through the independent strips.
 else:
  bc='TEG6105BEV10_ComplateSolidTex_BC'
  add('Base',rough=.72,metal=.54,base=bc,orm='TEG6105BEV10_ComplateSolidTex_ORM')
  add('Livery',rough=.31,metal=.14,base=paint_bus())
  add('Lamps',rough=.17,metal=.21,base='TEG6105BEV10_carlight_closed')
  mask=mi==0;idx=np.where(mask)[0]
  alpha=albedo(Image.open(D/('raw/export/'+bc+'.tga')),uv[mask].mean(1))[:,3]
  sel=idx[alpha<115]
  mids[sel]='Livery'
  uv[sel,:,0]=.5+v[f[sel],0]/15+v[f[sel],1]/100
  uv[sel,:,1]=.001+v[f[sel],2]*140/512
  bodytex=paint_bus().resize((6144,2048))
  draw=ImageDraw.Draw(bodytex)
  draw.text((2006,1324),'北京公交    纯电动',font=ImageFont.truetype('C:/Windows/Fonts/simhei.ttf',98),anchor='mm',fill='#125483')
  add('SideInk',rough=.31,metal=.14,base=bodytex)
  side=sel[(abs(y[sel])>1.125)&(x[sel]<0)]
  mids[side]='SideInk'
  uv[side,:,0]=.5+v[f[side],0]/15
  mids[mi==1]='Pane';mids[mi==2]='Lamps'
  mids[(mi==2)&(x< -5.5)&(abs(y)>.98)]='Stop'
 add('BusWhite','ecede9',.38,.12)
 add('Grille','455462',.24,.64)
 wheels={};extent=[];total=0
 for k,label in enumerate(['P00','WFL','WFR','WRL','WRR']):
  subset=np.where(part==k)[0]
  assert len(subset)>80,(key,label,len(subset))
  off=np.zeros(3);orig=v
  if k:
   tx=front if k<3 else fy
   sub=v[f[subset].reshape(-1)]
   # Enforce circular tire sidewalls and level rolling radius without moving the car.
   rad=.498 if bus else .358 if han else .346
   cy=np.median(sub[:,1]) if bus else (sub[:,1].min()+sub[:,1].max())/2
   cz=(sub[:,2].max()+sub[:,2].min())*.5
   oside=1 if k%2 else -1
   off=np.array([tx,cy,rad]);orig=v.copy()
   ox=(sub[:,0].min()+sub[:,0].max())*.5
   orig[:,0]=(orig[:,0]-ox)*rad/(np.ptp(sub[:,0])*.5)+tx
   orig[:,2]=(orig[:,2]-cz)*rad/(np.ptp(sub[:,2])*.5)+rad
   dist=np.hypot(orig[:,0]-tx,orig[:,2]-rad)
   a=np.minimum(1.,rad/np.maximum(1.e-7,dist))
   for axis in (0,2):orig[:,axis]=off[axis]+(orig[:,axis]-off[axis])*a
   wheels[label]=[tx,-float(cy),rad]
  for n in np.unique(mids[subset]):
   r=subset[mids[subset]==n]
   writer.add(label,n,orig[f[r]]-off,norm[r],uv[r])
 # Flush plate recesses and replace the decorative logos in the front/rear number-plate areas.
 if bus:
  add('Board',rough=.26,base=sign('北京公交'))
  add('FleetText',rough=.41,base=fleetmark())
  for side in (-1,1):
   by=-5.99 if ai else -5.971
   if side==-1:
    writer.card('Rubber',by,0,2.10 if ai else 2.47,1.32,.317)
    writer.card('Board',by-.005,0,2.10 if ai else 2.47,1.23,.238)
   else:
    writer.card('Rubber',5.765 if ai else 5.59,0,2.61 if ai else 2.67,1.46,.373,1)
    writer.card('Board',5.77 if ai else 5.598,0,2.61 if ai else 2.67,1.39,.297,1)
   if ai:
    writer.card('Rubber',-5.995,side*1.03,.78,.157,.51)
    for j in range(4): writer.card('Stop' if j!=2 else 'Head',-6.001,side*1.03,.62+j*.105,.116,.076)
   syy=side*(1.327 if ai else 1.264)
   if ai:writer.quad('FleetText',[(cx,syy,cz) for cx,cz in [(-4.61,1.055),(-.995,1.055),(-.995,1.43),(-4.61,1.43)]][::1] if side<0 else [(-.995,syy,1.055),(-4.61,syy,1.055),(-4.61,syy,1.43),(-.995,syy,1.43)])
  if ai:
   writer.quad('Pane',[(5.892,-1.08,1.17),(5.892,1.08,1.17),(5.681,1.08,2.46),(5.681,-1.08,2.46)])
   writer.card('Pane',-5.925,0,2.34,1.37,.458)
  writer.card('Stop',-5.962,0,2.78 if ai else 2.71,.775,.048)
  plate=[(-6.008,.685 if ai else .383),(5.885 if ai else 5.745,.465 if ai else .381)]
 elif han:
  plate=[(-2.452,.768) if ai else (-2.506,.493),(2.498,.458)]
  if ai:
   writer.card('Rubber',-2.509,0,.536,.525,.143)
   writer.card('Rubber',-2.229,0,1.144,.344,.021)
  else:
   writer.card('Ruby',-2.484,0,.957,.99,.014)
 else:
  plate=[(-2.353,.56) if ai else (-2.329,.604),(2.353,.55)]
  if not ai:writer.card('Stop',-2.09,0,1.49,.331,.018)
 for xp,zp in plate:
  signx=1 if xp>0 else -1
  writer.card('Rubber',xp,0,zp,.565 if bus else .533,.181 if bus else .162,signx)
  writer.card('Plate',xp+.003*signx,0,zp,.505,.137,signx)
 extra(writer,v,f,key)
 counts=writer.write(out/(key+'.glb'))
 body=np.vstack([piece for group in writer.geom['P00'].values() for piece in group])[:,:3]
 bounds=np.maximum(abs(body.min(0)),abs(body.max(0)))
 dim=[max(L,round(float(2*bounds[0]),4)),max(W,round(float(2*bounds[1]),4)),round(float(bounds[2]),4)]
 print(key,dim,counts['P00'],flush=True)
 return dict(dim=dim,wheels=wheels,triangles=counts,src=src,wheelbase=wb)
def fleetmark():
 im=Image.new('RGB',(1152,150),'#ebefea')
 ctx=ImageDraw.Draw(im);ft=ImageFont.truetype('C:/Windows/Fonts/simhei.ttf',92)
 ctx.text((576,70),'北京公交   纯电动',font=ft,anchor='mm',fill='#17619b')
 return im
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('version');ap.add_argument('keys',nargs='*')
 args=ap.parse_args()
 out=D/args.version;out.mkdir(exist_ok=True)
 p=out/'fleet.json';lib=json.loads(p.read_bytes()) if p.exists() else {}
 if args.version=='V03' and not lib:lib=json.loads((D/'V02/fleet.json').read_bytes())
 for k in args.keys or (['ProX','ProBus'] if args.version=='V03' else SPECS):
  lib[k]=build(k,out)
  p.write_text(json.dumps(lib,indent=1))
