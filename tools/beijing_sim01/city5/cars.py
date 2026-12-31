from shape import *
V=G/'S02'
V.mkdir(exist_ok=True)
def crest():
 im=Image.new('RGB',(2048,512),'#edb331')
 d=ImageDraw.Draw(im)
 ft='C:/Windows/Fonts/simhei.ttf'
 d.ellipse((865,74,1183,392),'#f3f1de','#21587c',8)
 d.ellipse((881,90,1167,376),outline='#2c6782',width=4)
 d.text((1024,171),'出租汽车',anchor='mm',fill='#184061',font=ImageFont.truetype(ft,54))
 d.text((1024,264),'TAXI',anchor='mm',fill='#1c5980',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',79))
 return im
# TAD mesh, diffuse, packed mask, closed lamps, rear/front number plate centres
models={
 'U8':('YangWangU8H','YangWangWaiKe',None,'YangWangNeiiKe',.54,.556),
 'JingB':('Taxi_LOD2','CarCompleteMap','T_Taxi_LOD2_Mat_CarCompleteMap_OcclusionRoughnessMetallic','T_carlight_taxi_A_0',.805,.44),
 'VW':('Taxi_LOD2','CarCompleteMap','T_Taxi_LOD2_Mat_CarCompleteMap_OcclusionRoughnessMetallic','T_carlight_taxi_A_0',.805,.44),
 'HQ7':('HQH7_LOD1','HQH7_Comp','HQH7_ORM','T_carlight_HQH7closed',.72,.442),
 'HS5':('Hongqi_HS5','t_HongQiHS5_BC','t_HongQiHS5_ORM','T_carlight_closed',1.014,.498),
 'Haval':('HAVAL_H7','H7_ComplateSolidTex_BC','H7_ComplateSolidTex_ORM','T_carlight_closed',.938,.461),
 'Wuling':('V_WLHG_A','T_V_WLHG_d','T_V_WLHG_ORM','T_V_WLHG_light_d',.913,.53)}
def tex(name,limit=2048,alpha=False):
 im=Image.open(G/('raw/export/'+name+'.tga')).convert('RGBA' if alpha else 'RGB')
 im.thumbnail((limit,limit))
 return im
def car(key):
 src,body,orm,lamp,zr,zf=models[key]
 d=np.load(G/('analysis/'+('' if key=='U8' else 'SK_')+src+'.npz'));v=d['v'];f=d['tri'];n=d['norm'];uv=d['uv'];mi=d['mi']
 part=partition(v,f,0,0,'Pro',d['groups'],d['bi'])
 v-=np.r_[((v.min(0)+v.max(0))*.5)[:2],v[:,2].min()]
 a=v[f];x,y,z=a.mean(1).T
 w=Writer('ProHan' if key=='U8' else key)
 bc=tex(body,4096,True);alpha=albedo(bc,uv.mean(1))[:,3]
 rgb=bc.convert('RGB');rgb.thumbnail((2048,2048))
 w.material('Trim',rough=.8,metal=.64,base=rgb,orm=tex(orm) if orm else None)
 w.material('Lamps',rough=.17,metal=.23,base=tex(lamp,2048 if key=='U8' else 1024))
 w.material('Stop','b11324',.16,.29);w.material('Pane','213448',.098,.27)
 w.material('Paint','b8bdc1',.227,.42)
 w.material('Plate',base=number('京B·D65029',False))
 w.material('Frame','181d21',.29,.31)
 w.material('Day','cdd6dc',.16,.53)
 taxi=key in ('JingB','VW')
 w.material('Belt','f3b635',.258,.26)
 w.material('DoorInk',rough=.26,metal=.27,base=crest())
 mid=np.full(len(f),'Trim',dtype='<U12')
 glass=2 if taxi or key in ('HQ7','HS5') else 1
 lights=3 if taxi else (1 if glass==2 else 2)
 mid[(mi==0)&(alpha<110)&(part==0)]='Paint'
 mid[mi==lights]='Lamps';mid[mi==glass]='Pane'
 mid[(mi==glass)&(z<(.92 if key!='Wuling' else 1.02))&(abs(x)>1.76)]='Day'
 if key=='U8':
  i,j=(uv.mean(1)%1*4).astype(int).T
  mid[:]='Trim';mid[mi==1]='Interior';mid[mi==2]='Pane';mid[mi==3]='Day'
  mid[(mi==0)&(i==2)&(j==3)]='Paint';mid[(mi==0)&(i==1)&(j==2)]='Stop'
  w.material('Interior',rough=.57,metal=.05,base=tex(lamp))
 if taxi:
  w.material('Tyre',rough=.44,metal=.18,base=tex('T_WHEEL',1024))
  mid[mi==1]='Tyre'
  # Original alpha is a TWO-paint taxi mask. The second field crosses triangles.
  # Unite both regions before clipping, without touching chrome, lenses, or tyres.
  shade=albedo(bc,uv.mean(1))[:,0]
  exterior=(mi==0)&(part==0)&(z<1.012)&(z>.18)
  flanks=exterior&(abs(y)>.737)&(z<.92)
  bumpers=exterior&(abs(x)>1.73)&(z<.696)&(shade>114)
  mid[flanks|bumpers]='Paint'
  roof=(z>1.457)&(abs(y)<.51)
  if key=='VW':mid[roof]=''
  else:
   mid[roof&(mi==0)]='Trim'
   # Beijing cab's yellow band follows the fender and rear quarter, with real clipped borders.
   belt=(mid=='Paint')&(z<1.19)&(z>.24)
   raw=np.concatenate([a[belt],n[belt],uv[belt]],axis=2)
   for mat,group in [('Paint',cut(raw,2,.425,-1)),('Paint',cut(raw,2,.918,1)),('Belt',cut(cut(raw,2,.425,1),2,.918,-1))]:
    if mat=='Belt':
     # Limit the yellow band to the flanks as on the Beijing taxi.
     for side in [-1,1]:
      a1=cut(group,1,.684*side,side)
      for sign1,limit in [(-1,-.543),(1,1.17)]:submit(w,'P00','Belt',cut(a1,0,limit,sign1))
      a1=cut(cut(a1,0,-.543,1),0,1.17,-1)
      a1[:,:,6]=.5-side*(a1[:,:,0]-.321)/2
      a1[:,:,7]=(a1[:,:,2]-.421)/.5
      submit(w,'P00','DoorInk',a1)
     submit(w,'P00','Paint',cut(cut(group,1,-.684,1),1,.684,-1))
    else:submit(w,'P00',mat,group)
   mid[belt]=''
   # Existing illuminated taxi roof box and two-sided roof graphics use the original closed lens atlas.
 if key=='Haval':mid[mi==3]='Frame'
 if key in ('HS5','Haval'):
  mid[(mi==lights)&(x>0)]='Day'
  mid[(mi==lights)&(x<0)]='Stop'
 # glass in front of taillights should reveal the filament
 mid[(mi==glass)&(x<-1.78)&(abs(y)>.37)&(z<1.18)]='Pane'
 wheels={}
 for j,label in enumerate(['P00','WFL','WFR','WRL','WRR']):
  idx=(part==j)&(mid!='')
  r=a
  if j:
   t=a[idx].reshape(-1,3);c=(t.min(0)+t.max(0))*.5
   radius=np.ptp(t[:,2])*.5
   assert .25<radius<.46,(key,label,radius)
   wheels[label]=[float(c[0]),-float(c[1]),float(radius)]
   r=a-c
  for mat in np.unique(mid[idx]):
   use=idx&(mid==mat)
   w.add(label,str(mat),r[use],n[use],uv[use])
 for side,z0 in [(-1,zr),(1,zf)]:
  cast=section(a[part==0],side)
  edge=[cast(y0,z1) for y0 in (-.225,0,.225) for z1 in [z0-.059,z0,z0+.059]]
  xx=side*max(side*t for t in edge if t is not None)
  w.card('Frame',xx+side*.005,0,z0,.478,.153,side)
  w.card('Plate',xx+side*.008,0,z0,.445,.127,side)
  if side==1:continue
  h={'JingB':.805,'VW':.805,'Haval':1.092,'HS5':1.081,'HQ7':.928,'U8':.963,'Wuling':1.112}[key]
  for s in [1,-1]:
   last=None
   for yy in np.linspace(*dict(VW=(.565,.68),JingB=(.565,.68),Wuling=(.67,.727),HS5=(.454,.748),HQ7=(.50,.683),Haval=(.616,.789),U8=(.727,.822))[key],17)*s:
    xx=cast(yy,h)
    if xx is None:continue
    pair=[(xx-.008,yy,h+dz) for dz in ((-.043,.043) if key=='Wuling' else (-.010,.010))]
    if last and abs(last[0][0]-xx)<.075:w.quad('Stop',[*last,*pair[::-1]])
    last=pair
 driver(w,False,not taxi and key!='HQ7')
 dim=np.ptp(v,axis=0);dim[0]+=.018
 if key=='VW':dim[2]=1.46
 counts=w.write(V/(key+'.glb'))
 print(key,counts['P00'],flush=True)
 return dict(src=('' if key=='U8' else 'SK_')+src,dim=dim.round(4).tolist(),wheels=wheels,triangles=counts)
if __name__=='__main__':
 r=load(G/'S01/fleet.json')
 for key in sys.argv[1:] or models:r[key]=car(key);(V/'fleet.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),'utf8')
