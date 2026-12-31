"""Roadside technical views of sampled live states. Never splice these into the recording."""
def review(s,sun,sky,slots,layers,added):
 cmd('r.Lumen.HardwareRayTracing '+str(int(cfg['hw'])))
 for l in layers:l.set_visibility(False)
 for i in [3,4,5,7]:tune(slots,added,sun,i)
 sim=World(s['id'],'busy',cfg['seed'])
 ens=Ensemble(actor,sim,s['origin'],OUT,LIB)
 views={'F01':[
 (0,'brtN',-16,-10,1.72,71,'bus'),(0,'l-3.62_55',6.,-4.3,1.45,46,'cab'),(0,'l-3.62_55',-6.,-3.6,1.45,48,'cabRear'),
 (0,'l-3.62_27',-5.9,-4,1.56,48,'sedan'),(0,'l-0.05_17',-6,-4,1.45,48,'HS5'),
 (0,'l-0.05_85',-6,-4,1.47,48,'Wuling'),(0,'l-0.05_125',-7,-4,1.45,48,'U8'),
 (0,'l-7.18_35',-6.2,-4.2,1.45,48,'Han'),(72,'brtN',-3.4,-6.,1.45,68,'joint'),
 (214,'brtN',15,-9.2,1.58,67,'front')],
 'H03':[(0,'l5.25_32',-6.,3.5,1.48,48,'Marvel'),(0,'l1.8_43',-6.,-4,1.6,48,'H7'),(0,'l5.25_86',-6,-4,1.56,48,'Haval'),(0,'l-1.8_52',6,-4,1.45,48,'VW'),(42,'zebra',4.8,2.1,1.48,48,'Lin')]}
 for tick,id,x,y,h,fov,label in views[s['id']]:
  while sim.t<tick:sim.step()
  fr=sim.frame();ens.move(fr)
  a=next(a for a in fr['actors'] if a['id']==id)
  px,py,z=a['enu'];th=a['yaw'];c=math.cos(th);sn=math.sin(th)
  cam=dict(fr['cam'],eye=[px+c*x-sn*y,py+sn*x+c*y,z+h],target=[px,py,z+a['box'][2]*.49],hfov=fov)
  for _ in range(4):yield
  cc,cap,rt,_=yield from prepare(s,cam,sun,sky)
  settings(cc)
  yield from capture(cc,rt,DEST/label,cfg['warm'])
  dump(DEST/(label+'.json'),dict(meta(cc),frame=fr,id=id,view=cam))
  actor.destroy_actor(cap)
  yield
 ens.destroy()
 sy.collect_garbage()
