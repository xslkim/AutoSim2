from shape import *
def bus():
 w=Writer('Jing18')
 b=GLB(F/'V03/ProBus.glb')
 for mat in b.g['materials']:
  nm=mat['name'];p=mat['pbrMetallicRoughness']
  col=''.join('%02x'%round(255*t**(1/2.2)) for t in p['baseColorFactor'][:3])
  base=sign('快速公交1线') if nm=='Board' else b.tex(p)
  w.material(nm,col,p['roughnessFactor'],p['metallicFactor'],base,b.tex(p,'metallicRoughnessTexture'))
 pivot=-1.55
 info=load(F/'V03/fleet.json')['ProBus']
 wheels={}
 for part,mat,x,n,uv in b.parts():
  if part[0]=='W':
   k=part.replace('WR','WM')
   w.add(k,mat,x,n,uv)
   xx,yy,zz=info['wheels'][part]
   wheels[k]=[xx+3,yy,zz]
   if k!=part:
    w.add(part,mat,x,n,uv)
    wheels[part]=[xx-3,yy,zz]
   continue
  # Centre platform uses left doors. Preserve the driver and face text.
  if mat not in ('CabinDriver','Board','Plate'):
   x[:,:,1]*=-1;n[:,:,1]*=-1
   x=x[:,::-1];n=n[:,::-1];uv=uv[:,::-1]
  if mat=='SideInk':mat='Livery'
  if mat=='CabinDriver':x[:,:,1]-=.10
  raw=np.concatenate([x,n,uv],axis=2)
  for key,limit,dir,move in [('P00',pivot+.62-3,1,3),('P01',pivot-.62+3,-1,-3-pivot)]:
   a=cut(raw,0,limit,dir)
   a[:,:,0]+=move
   submit(w,key,mat,a)
 # Rounded gangway, with 20 pairs of distinct folds and two compression collars.
 w.material('Joint','404446',.76,.06);w.material('Edge','24272b',.68,.12)
 w.material('Collar','818990',.32,.49)
 def ring(x,r):
  return np.array([(x,y*r,z+(.04 if r>1.2 else 0)) for y,z in [(1,.34),(1,2.93),(.975,3.02),(.915,3.095),(-.915,3.095),(-.975,3.02),(-1,2.93),(-1,.34),(-.937,.26),(.937,.26)]])
 for i in range(44):
  def rib(j):return ring(-.704+j*.032,1.22 if j%2 else 1.155)
  a=rib(i);b1=rib(i+1)
  for j in range(len(a)):
   w.add('P02','Collar' if i in (0,1,42,43) else 'Joint' if i%2 else 'Edge',[[a[j-1],a[j],b1[j]],[b1[j],b1[j-1],a[j-1]]])
 for part,limit in [('P00',pivot+.62),('P01',-.62)]:
  a=ring(limit,1.238)
  for j in range(len(a)):w.add(part,'Edge',[[a[j-1],a[j],(limit,0,1.54)]])
 # Side fleet identity on the road-facing waist.
 im=Image.new('RGB',(1024,100),'#eeeedd')
 ImageDraw.Draw(im).text((512,47),'北京公交   快速公交 1 线',font=ImageFont.truetype('C:/Windows/Fonts/simhei.ttf',68),fill='#155076',anchor='mm')
 w.material('Operator',base=im)
 w.quad('Operator',[(x,-1.267,z) for x,z in [(1.19,.803),(3.55,.803),(3.55,1.03),(1.19,1.03)]])
 counts=w.write(V/'Jing18.glb')
 return dict(src=info['src'],dim=[18.022,2.93,3.31],pivot=pivot,axle=4.08,wheels=wheels,triangles=counts,poses=3)
if __name__=='__main__':
 r=load(V/'fleet.json');r['Jing18']=bus();store(r)
