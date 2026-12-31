"""Reproject OBBs onto the original 1080p PNGs, compare against UE replay depth and opaque instance silhouettes."""
from visibility import *
from audit import load
names=['background','car','taxi','van','bus','bicycle','scooter','cyclist','courier','person']
colors=[[0,0,0],[51,131,204],[252,169,23],[92,203,227],[109,74,219],[40,142,110],[171,168,92],[23,227,164],[249,94,36],[239,79,134]]
def label(c):
 folder=D/'replay'/c
 frames=load('film',c)
 assert frames==load('replay',c)
 rows={}
 for path in sorted(folder.glob('*-id.png')):
  idx=path.name[:5];fr=frames[int(idx)]
  img=cv2.imread(str(D/'film'/c/(idx+'.png')))
  a=cv2.imread(str(folder/(idx+'.png')))
  mae=float(cv2.absdiff(img,a).mean())
  mask=cv2.imread(str(path))
  table=R(folder/(idx+'-colors.json'))
  projected=boxes(fr['cam'],fr,img,folder/(idx+'-boxes.png'),mask,table)
  ids=mask_ids(mask)
  m=np.zeros(126,np.uint8)
  z=depth(folder/(idx+'-depth.exr'))
  metric=z.copy()
  metric[(metric<=0)|(metric>=1e5)|~np.isfinite(metric)]=np.nan
  np.save(folder/(idx+'-depth-m.npy'),metric,allow_pickle=False)
  actors={a['id']:a for a in fr['actors']}
  pos,f,rot=projection(fr['cam'],img.shape[1],img.shape[0])
  confidence=np.zeros_like(ids,dtype=np.uint8)
  stat=[];pixels=np.bincount(ids.ravel(),minlength=126)
  for id,rgb in table.items():
   i=int(round(np.dot(np.array(rgb)*6-1,[1,5,25])))
   a=actors[id]
   m[i]=names.index(a['cls'])
   if not pixels[i]:continue
   y,x=np.where(ids==i)
   yy=z[y,x];valid=yy[np.isfinite(yy)&(yy>0)&(yy<250)]
   center=np.array(a['enu'])+[0,0,a['box'][2]/2]
   d=float((center-pos)@rot[2])
   radius=float(np.linalg.norm(a['box'])/2)
   error=None if not len(valid) else float((np.abs(valid-d)>radius+.2).mean())
   # Only mark a pixel as compatible if its measured opaque hit is inside
   # the same oriented box, with 20 cm of tolerance for animation/edges.
   rays=np.stack(((x+.5-img.shape[1]/2)/f,(y+.5-img.shape[0]/2)/f,np.ones(len(x))),axis=1)@rot
   with np.errstate(over='ignore',invalid='ignore'):
    world=pos+yy[:,None]*rays-center
    cs,sn=cos(a['yaw']),sin(a['yaw'])
    local=world@np.array([[cs,sn,0],[sn,-cs,0],[0,0,1]]).T
    ok=np.all(abs(local)<=np.array(a['box'])/2+.2,axis=1)&(yy>0)&(yy<250)&np.isfinite(yy)
   confidence[y[ok],x[ok]]=255
   stat.append(dict(id=id,instance=i,cls=a['cls'],pixels=len(y),depthConsistent=int(ok.sum()),visibleBox=[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)],centerDepth=round(d,3),medianDepth=round(float(np.median(valid)),3) if len(valid) else None,outOfDepth=error))
  sem=m[ids]
  for suffix,im in [('valid',confidence),('instance',ids.astype(np.uint8)),('category',sem),('semantic',np.array(colors,np.uint8)[sem][:,:,::-1])]:
   cv2.imwrite(str(folder/(idx+'-'+suffix+'.png')),im)
  # Only the false-colour preview is clipped. EXR remains in original units.
  vis=cv2.applyColorMap((255*np.sqrt(1-np.minimum(np.maximum(np.nan_to_num(z),0),100)/100)).astype('uint8'),cv2.COLORMAP_TURBO)
  vis[~np.isfinite(z)|(z<=0)|(z>100)]=0
  cv2.imwrite(str(folder/(idx+'-depth.png')),vis)
  rows[idx]=dict(t=fr['t'],mae=round(mae,3),projected=projected,instances=stat)
 print(c,len(rows),'tested',sum(len(e['projected']) for e in rows.values()),'inside',min(x['inside'] for e in rows.values() for x in e['projected']),'mae',[r['mae'] for r in rows.values()],flush=True)
 return rows
if __name__=='__main__':
 data={'classes':names,'rgb':colors,'samples':{c:label(c) for c in VIEWS if (D/'replay'/c/'frames.jsonl').exists()}}
 (D/'samples.json').write_text(json.dumps(data,indent=1),'utf8')
