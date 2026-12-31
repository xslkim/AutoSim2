"""Physical checks independent of the renderer, on every fixed step."""
import sys,json,hashlib
import numpy as np
from traffic import *
def sample(c,d='busy',event='drive',seed=5901,reverse=False):
 w=World(c,d,seed,event,reverse)
 first=w.frame()
 w.paused=True;w.step();assert first==w.frame()
 w.reset();assert first==w.frame()
 data=[]
 for _ in range(w.limit):
  data.append(w.frame());w.step()
 return data
def check(c,data):
 rows=data[0]['actors']
 N=len(data)
 idx=[a['id'] for a in rows]
 p=np.array([[x['sd'] for x in f['actors']] for f in data])
 y=np.array([[x['yaw'] for x in f['actors']] for f in data])
 v=np.array([[x['v'] for x in f['actors']] for f in data])
 acc=np.array([[x['acc'] for x in f['actors']] for f in data])
 site=read(OUT/'survey'/(c+'.json'))
 y=math.atan2(site['basis'][0][1],site['basis'][0][0])-y
 f=np.stack((np.cos(y),np.sin(y)),axis=2);r=np.stack((-np.sin(y),np.cos(y)),axis=2)
 dims=np.array([a['box'][:2] for a in rows])
 halfX=f*dims[None,:,:1]/2;halfY=r*dims[None,:,1:2]/2
 corners=np.stack([p+halfX+halfY,p-halfX+halfY,p-halfX-halfY,p+halfX-halfY],axis=2)
 lo=corners.min(axis=2);hi=corners.max(axis=2)
 collisions=[];delta=1e6
 for i in range(len(rows)):
  j=np.where(np.any(((hi[:,i,None]>=lo[:,i+1:])&(lo[:,i,None]<=hi[:,i+1:])).all(axis=-1),axis=0))[0]+i+1
  for k in j:
   if min(rows[i]['enu'][2]+rows[i]['box'][2],rows[k]['enu'][2]+rows[k]['box'][2])<max(rows[i]['enu'][2],rows[k]['enu'][2]):continue
   dist=np.maximum.reduce([np.abs(((p[:,i]-p[:,k])*axis).sum(-1))-sum(np.abs((axis*ax[:,u]).sum(-1)) for ax in (halfX,halfY) for u in (i,k)) for axis in (f[:,i],r[:,i],f[:,k],r[:,k])])
   if dist.min()<=0:collisions.append((idx[i],idx[k],int(dist.argmin()),round(float(dist.min()),2)))
 z=np.load(OUT/'survey'/(c+'.npz'))
 grid,blk=z['ground'],z['blocks']
 errors=[];empty=[];line=[];road=[]
 for i,row in enumerate(rows):
  # Rasterized low obstructions include the F01 platform itself. Test it separately.
  island=row['enu'][2]>.3
  samples=[]
  for dx in np.linspace(-.98,.98,7):
   for dy in np.linspace(-.96,.96,5):samples.append(p[:,i]+dx*halfX[:,i]+dy*halfY[:,i])
  raw=np.stack(samples,axis=1)
  xy=np.rint((raw+[150,50])*20).astype(int)
  x=xy[:,:,0];j=xy[:,:,1]
  assert x.min()>=0 and x.max()<grid.shape[1] and j.min()>=0 and j.max()<grid.shape[0]
  def fail(cond,errors):
   if np.any(cond):
    k,b=np.argwhere(cond)[0]
    errors.append([idx[i],int(k),*raw[k,b].round(2).tolist()])
  if row['role']=='bridge':
   fail(z['deck'][j,x]!=1,errors)
   continue
  if island:
   fail(z['platform'][j,x]>0,errors)
   continue
  fail(blk[j,x]>0,errors)
  g=grid[j,x]
  fail(g==0,empty)
  if row['role']=='flow' and row['cls'] not in ['cyclist','courier']:
   fail(~np.isin(g,[1,2,5]),road)
   fail((g[:,[0,4,30,34]]==5).all(axis=1)[:,None],line)
 ie=idx.index('ego');ib=idx.index('follower')
 speed=v[:,ie]
 summary=dict(frames=N,count=len(idx),digest=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest(),collision=collisions,low=errors,unmapped=empty,offroad=road,lineReview=line,
   minAcc=round(float(acc.min()),3),brakeID=idx[acc.min(axis=0).argmin()],egoMeters=round(data[-1]['actors'][ie]['travel'],2),
   egoMean=round(float(speed.mean()*3.6),2),egoMin=round(float(speed.min()*3.6),2),rearV=round(float(v[-1,ib]),2),
   rearDist=round(data[-1]['actors'][ib]['travel'],2),minRearGap=round(float((p[:,ie,0]-p[:,ib,0]).min()-(dims[ie,0]+dims[ib,0])/2),2),
   maxJump=round(float(np.linalg.norm(np.diff(p,axis=0),axis=2).max()),4),
   dwell={row['id']:round(int((v[:,i]<.1).sum())/FPS,2) for i,row in enumerate(rows) if row['role']=='flow'})
 return summary
def main():
 save={}
 for c in CODES:
  save[c]={}
  for d,event in [('busy','drive'),('normal','drive'),('busy','stop')]:
   data=sample(c,d,event)
   summary=check(c,data)
   if d=='busy' and event=='drive':
    summary['repeat']=data==sample(c,d,event)
   save[c][d+'-'+event]=summary
   print(c,d,event,*[summary[k] for k in 'count egoMeters egoMean rearV minAcc brakeID'.split()],flush=True)
   for k in ['collision','low','unmapped','offroad','lineReview']:
    if summary[k] and (event=='drive' and d=='busy' or k=='collision'):print(k,summary[k][:16])
 (OUT/'regression.json').write_text(json.dumps(save,indent=1),'utf8')
if __name__=='__main__':main()
