"""Build a content-addressed local UE mesh staging manifest for both image passes."""
from beijing_show import *
import beijing_show_obj as obj
from hashlib import sha256

def export_job(i,only):
    v=next(x for x in shots() if x['id']==i)
    job=v['job']
    cams=[x for x in shots() if x['job']==job]
    origin=[round(x) for x in v['eye'][:2]]+[0]
    folder=OUT/'export'/i
    records=[]
    for p in sections(job):
        name=p.name if p.parent.name==job else p.parent.name
        if only and name not in only:continue
        meta=read(p/'section.json')
        h=sha256((p/'section.json').read_bytes()+str(origin).encode())
        for item in meta['batches']:h.update((p/item['file']).read_bytes())
        prefix='B'+i+name[0].upper()+name[1]+h.hexdigest()[:10]
        index=folder/(prefix+'.json')
        if index.exists() and all(Path(m['obj_path']).exists() for m in read(index)):
            meshes=read(index)
        else:
            meshes=obj.export(p,folder,prefix,origin,cams)
            save(index,meshes)
        for mesh in meshes: mesh['part']=name
        records.extend(meshes)
    save(folder/'ue.json',dict(origin=origin,id=i,job=job,cams=cams,meshes=records))
    print(i,len(records),sum(Path(m['obj_path']).stat().st_size for m in records)//1000000,'MB',flush=True)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('ids',nargs='*')
    parser.add_argument('--only',nargs='+')
    args=parser.parse_args()
    for key in args.ids or [v['id'] for v in shots() if v['id'].startswith('D')]:
        export_job(key,args.only)
