"""Map the existing IR geometry to along-road s and rightward d. 5 cm grid."""
from sources import *
import math
from collections import Counter
import re
def axes(c):
 a=np.array([v['eye'][:2] for v in R(P/'flows.json')[c]])
 f=a[3]-a[0];f/=np.linalg.norm(f)
 return a[0],np.array([f,[f[1],-f[0]]])
def job(c):
 return A/spec(c)['cams'][0]['job']
def batches(folder):
 j=R(folder/'section.json')
 for item in j['batches']:
  with np.load(folder/item['file']) as arr:
   yield item['name'],[m['name'].split('_')[-1] for m in j['materials']],arr
def survey(c):
 origin,axes2=axes(c)
 tr=lambda a:(np.array(a)[...,:2]-origin)@axes2.T
 data=dict(origin=origin.tolist(),basis=axes2.tolist(),views={v['id']:tr(v['eye']).round(2).tolist() for v in spec(c)['cams']})
 print(c,data['views'],tr([v['eye'] for v in R(P/'flows.json')[c]])[[0,3,4,7]].round(2).tolist())
 scale=20
 w,h=8000,2000
 grid=np.zeros((h,w),np.uint8)
 blocks=grid.copy();legacy=grid.copy();platform=grid.copy();deck=grid.copy()
 labels=[];cars=[]
 for layer in ['core','context']:
  for batch,mats,z in batches(job(c)/layer):
   p=z['verts'].reshape((-1,3)).astype(float)
   p[:,:2]=tr(p)
   loop=z['loops'];s,n,mid=[z[k] for k in ['loop_starts','loop_totals','mat_indices']]
   lo,hi=[op.reduceat(p[loop],s,axis=0) for op in (np.minimum,np.maximum)]
   pts=np.rint((p[:,:2]+[150,50])*scale).astype(np.int32)[loop]
   roi=(hi[:,0]>-150)&(lo[:,0]<250)&(lo[:,1]<50)&(hi[:,1]>-50)
   old=batch.endswith('_traffic')
   if not old and c=='F01':
    top=roi&(lo[:,0]>87)&(hi[:,0]<96)&(hi[:,1]>-46)&(lo[:,1]<-13)
    for i in np.flatnonzero(top&(lo[:,2]>5.87)&(hi[:,2]<5.89)):
     if mats[mid[i]]=='BridgeFasciaCream':cv2.fillPoly(deck,[pts[s[i]:s[i]+n[i]]],1)
    r=roi&(hi[:,0]>20)&(lo[:,0]<67)&(hi[:,1]>-20)&(lo[:,1]<-14)
    for i in np.flatnonzero(r&(lo[:,2]<2.21)&(hi[:,2]>.39)):
     cv2.fillPoly(platform,[pts[s[i]:s[i]+n[i]]],1)
   if old:
    from scipy.ndimage import label,find_objects
    use=legacy
    mask=roi
   else:
    mask=roi&(lo[:,2]<2.35)&(hi[:,2]>.27)
    use=blocks
   for i in np.flatnonzero(mask):
    cv2.fillPoly(use,[pts[s[i]:s[i]+n[i]]],1)
   if not old and c=='F01':
    above=roi&(lo[:,0]<96)&(hi[:,0]>87)&(hi[:,1]>-46)&(lo[:,1]<-13)&(lo[:,2]<7.75)&(hi[:,2]>5.92)
    for i in np.flatnonzero(above):cv2.fillPoly(deck,[pts[s[i]:s[i]+n[i]]],2)
   if old:
    obj,count=label(cv2.dilate(legacy,np.ones((4,4),np.uint8)))
    for y,x in find_objects(obj):
     cars.append([round((x.start+x.stop)/40-150,2),round((y.start+y.stop)/40-50,2),round((x.stop-x.start-3)/20,2),round((y.stop-y.start-3)/20,2)])
   if batch.endswith(('_road','_street','_blocks','_landmark')):
    idx=np.flatnonzero(roi&(hi[:,2]<.27)&(lo[:,2]>-.03)&(hi[:,2]-lo[:,2]<.145))
    pl=[]
    for i in idx[np.argsort(hi[idx,2])]:
     mat=mats[mid[i]]
     if re.search('Asphalt(Main|Service|Info|Sec|Arterial|Branch|Aux)',mat):color=1
     elif 'AsphaltBRT' in mat:color=2
     elif re.search('Sidewalk|Permeable|Walk|SquareGranite|PlatformBrick|ApronStone|ForecourtGranite|BrtPlinth|BrtTile|Plaza',mat):color=3
     elif re.search('Bike',mat):color=4
     elif re.search('Line|White|NoPark|Yellow|Paint|Mark',mat):color=5
     elif re.search('Curb|Median|Soil|Verge|Hedge|Winter|Fence',mat):color=6
     elif re.search('Lot|Driveway|Courtyard|TerraceWarm',mat):color=7
     else:continue
     cv2.fillPoly(grid,[pts[s[i]:s[i]+n[i]]],color)
     if color in (1,2,3,4,7) and np.prod((hi[i]-lo[i])[:2])>30:pl.append((mat,*np.r_[lo[i,:2],hi[i]].round(2).tolist()))
     if color==5 and hi[i,0]-lo[i,0]>1:labels.append(round((lo[i,1]+hi[i,1])/2,1))
    if batch.endswith(('_road','_street')):
     data['planes']=pl
     data['lines']=Counter(labels).most_common(18)
     print('lines',data['lines'][:11])
 data['old']=sorted(cars)
 print('legacy',[(x,y) for x,y,l,b in data['old'] if 0<x<145 and l>3][:24])
 d=D/'survey';d.mkdir(exist_ok=True)
 (d/(c+'.json')).write_text(json.dumps(data,indent=1))
 np.savez_compressed(d/(c+'.npz'),ground=grid,blocks=blocks,legacy=legacy,platform=platform,deck=deck)
 rgb=np.array([[31,26,25],[106,91,81],[105,72,28],[158,122,140],[60,65,140],[245]*3,[50,100,62],[55,98,112]],np.uint8)[grid]
 rgb[blocks>0]=(15,30,205);rgb[legacy>0]=(232,206,0)
 for x in range(0,w,200):
  cv2.line(rgb,(x,0),(x,h),(95,115,125),1)
  for y in [420,960,1380]:cv2.putText(rgb,str(x//20-150),(x,y),0,.94,(255,255,255),2)
 for y in range(0,h,100):
  cv2.line(rgb,(0,y),(w,y),(95,115,125),1)
  for x in [2345,3745,5345]:cv2.putText(rgb,str(y//20-50),(x,y),0,.94,(255,255,255),2)
 cv2.imwrite(str(d/(c+'.png')),cv2.resize(rgb[280:1560,2300:6400],(1640,512),interpolation=cv2.INTER_AREA))
if __name__=='__main__':
 for c in VIEWS:survey(c)
