"""Executed in the same UE namespace as capture.py. Independent rear-view calibration stills at a stop."""
def vehicle_stills(s,sun,sky,slots,layers,added):
 from fleet4.layout import scenario,targets
 from fleet4.actors4 import sampler
 assert s['id']=='F01'
 cmd('r.Lumen.HardwareRayTracing '+str(int(cfg['hw'])))
 for l in layers:l.set_visibility(False)
 for i in [3,4,5,7]:tune(slots,added,sun,i)
 make=scenario(cfg['series'])
 for family in ('stock','tad','meshy'):
  sim=make('F01','busy',cfg['seed'])
  ens=sampler(dict(cfg,fleet=family))(actor,sim,s['origin'],OUT,LIB)
  for id,veh in targets['F01'].items():
   for gap in [30,15,5]:
    sim.reset()
    sim.byid['l-7.18_35']['s']=50.
    a=sim.byid[id]
    a['lane']=sim.ego['lane']
    a['s']=sim.ego['s']+.7+gap+dict(X=4.678,Han=4.995,Bus=12.)[veh]/2
    for item in sim.items:item['v']=0.
    fr=sim.frame()
    ens.move(fr)
    for _ in range(6):yield
    cc,cap,rt,_=yield from prepare(s,fr['cam'],sun,sky)
    settings(cc)
    name=f'{family}-{veh}-{gap}'
    yield from capture(cc,rt,DEST/name,cfg['warm'])
    dump(DEST/(name+'.json'),dict(meta(cc),frame=fr,id=id,gap=gap,family=family,template=veh))
    if gap==15:yield from aux(cc,cap,rt,DEST,name,ens,True)
    actor.destroy_actor(cap)
    yield
  ens.destroy()
  sy.collect_garbage()
