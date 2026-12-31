"""Paired capture diagnostics, no modification of source frames."""
from sources import *
import hashlib
def pairs():
 result={}
 diff=D/'diff';diff.mkdir(exist_ok=True)
 def measure(dest,label,left,right):
  x=cv2.imread(str(D/(left+'.png')))
  y=cv2.imread(str(D/(right+'.png')))
  assert x is not None and y is not None and x.shape==y.shape,(left,right)
  delta=cv2.absdiff(x,y)
  name=f'{dest["key"]}-{label}'
  cv2.imwrite(str(diff/(name+'.png')),cv2.convertScaleAbs(delta,alpha=6))
  dest[label]=dict(mae=round(float(delta.mean()),3),p95=int(np.percentile(delta,95)),above4=round(float((delta.max(axis=2)>4).mean()),4),a=left+'.png',b=right+'.png',diff='diff/'+name+'.png')
 for c in VIEWS:
  result[c]={}
  pair=c in ('H03','F01')
  for k,*_ in views(c):
   key=c+'-'+k
   row=result[c][k]=dict(key=key)
   p='ab/'+key+'-'
   for label,a,b in [('gi','off','on'),('explicit','base','on')]+([('reflection','noRef','base'),('vsm','noVSM','base'),('repeat','repeat','base')] if pair else []):
    measure(row,label,p+a,p+b)
    one,two=[R(D/(p+t+'.json')) for t in (a,b)]
    for field in ['v','origin','light','sky','realtime','capture','warm']:assert one[field]==two[field]
    assert one['pp']['auto_exposure_min_brightness']==one['pp']['auto_exposure_max_brightness']==1
    if label=='vsm':assert one['cvars']['r.Shadow.Virtual.Enable']==0 and two['cvars']['r.Shadow.Virtual.Enable']==1
    if label=='gi':assert 'NONE' in one['pp']['dynamic_global_illumination_method'] and 'LUMEN' in two['pp']['dynamic_global_illumination_method']
   if pair:
    p='hardware/'+key+'-'
    measure(row,'hw',p+'sw',p+'hw')
    measure(row,'swRepeat',p+'sw',p+'sw2')
    sw,hw=[R(D/(p+m+'.json')) for m in ('sw','hw')]
    assert hw['cvars']['r.Lumen.HardwareRayTracing']==1 and sw['cvars']['r.Lumen.HardwareRayTracing']==0
    assert sw['capture']==hw['capture'] and hw['capture']['use_ray_tracing_if_enabled']
   print(key,{k:v['mae'] for k,v in row.items() if k!='key'})
  if pair:
   row=result[c]['front']=dict(key=c+'-front')
   for mode in ['sensor','viewport','lock']:
    p=('check/'+c+'-'+mode+'-' if mode!='lock' else 'mainview/'+c+'-viewport-')
    if not (D/(p+'repeat.png')).exists():continue
    for m in (['off','repeat','refOff'] if mode=='sensor' else ['off','repeat']):
     measure(row,mode+'_'+m,p+m,p+'on')
   for i in range(1,9):
    measure(row,'step'+str(i),'check/'+c+'-step'+str(i-1),'check/'+c+'-step'+str(i))
   print(c,{k:v['mae'] for k,v in row.items() if k!='key'})
 (D/'lighting.json').write_text(json.dumps(result,indent=1),'utf8')
def confirm():
 items=R(P/'verified.json')['sha256']
 bad=[];missing=[]
 for file,digest in items.items():
  path=P/file
  if not path.exists():missing.append(file)
  elif hashlib.sha256(path.read_bytes()).hexdigest()!=digest:bad.append(file)
 print('prior hashes',len(items),len(bad),len(missing),bad[:3])
 (D/'originals.json').write_text(json.dumps(dict(count=len(items),changed=bad,missing=missing),indent=1),'utf8')
if __name__=='__main__':
 pairs()
 confirm()
