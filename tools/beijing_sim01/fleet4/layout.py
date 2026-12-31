"""Controlled inserts for model evaluation only. The public six-segment routes remain unchanged."""
from traffic import World,read,OUT
targets={
 'H03':{'l5.25_4':'X','l-1.8_39':'Han','l-5.25_103':'Bus'},
 'F01':{'l-3.62_5':'Han','l-0.05_17':'X','brtN':'Bus'}}
stock={'X':'suv','Han':'family-sedan','Bus':'city-bus'}
def scenario(rev):
 spec=read(OUT/'lab/fleet4'/rev/'fleet.json')
 class ModelWorld(World):
  def reset(self):
   super().reset()
   for id,key in targets[self.code].items():
    if id not in self.byid:continue
    a=self.byid[id]
    a['model']=stock[key]
    a['kind']='bus' if key=='Bus' else 'car'
    # Equal, conservative exterior envelopes across all three alternatives, including the previous 12.4 m bus.
    a['box']={'Han':[5.03,2.20,1.50],'Bus':[12.40,2.96,3.34],'X':[4.72,2.21,1.71]}[key]
    assert all(dim<=limit for family in ('Pro','Ai') for dim,limit in zip(spec[family+key]['dim'],a['box']))
    a['paint']={'Han':'dadfe4','X':'184f8a','Bus':'287bc2'}[key]
  def frame(self):
   f=super().frame()
   for a in f['actors']:
    if a['id'] in targets[self.code]:a['specimen']=targets[self.code][a['id']]
   return f
 return ModelWorld
