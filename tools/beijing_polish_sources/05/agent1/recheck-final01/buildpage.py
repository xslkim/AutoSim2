from check import r,P,D,S,C
from pathlib import Path
import json,os
from urllib.parse import quote,unquote
from PIL import Image
def url(path):return quote(os.path.relpath(path,D).replace(os.sep,'/'),safe='/-.~_')
read=r.read
def build():
    import intake
    stamp=read(D/'receipt.json');candidate=stamp['data'];frozen=read(P/'verified.json')
    assert r.sha(P/'verified.json')==stamp['production']
    for n,h in frozen['sha256'].items():assert r.sha(P/n)==h,n
    v=read(D/'geometry-after.json')
    assert all(not x['after'] for x in read(D/'mobile-crossings.json').values())
    for c in r.JOBS:
        assert not any(v[c][x]['issues']for x in ('traffic','view','vehicles'))
        assert not v[c]['shops']['blocked'] and not v[c]['changed_centers']
        assert read(D/'flowcheck-after.json')[c]['runs']==read(P/'flowcheck-after.json')[c]['runs']
        for stage in ('runs','fixed'):
            def failures(base):
                return [(a['id'],a['bad'],a['hits']) for a in read(base/(c+'-after-drive.json'))[stage]if a['bad']or a['hits']]
            assert failures(D)==failures(P)
    for c in ['joint','C09north']:
        assert not any(row['bad'] or row['hits']for t in ('runs','fixed')for row in read(D/(c+'-after-drive.json'))[t])
    for c in r.JOBS:
        rr=read(D/'ray-after.json')[c]
        for k in r.names(c)+[x['id']for x in read(P/'holdout.json')[c]+read(P/'flows.json')[c]]:
            assert rr[k]['down'] and not rr[k]['up'] and not any(rr[k]['sides']) and v[c]['gaps'][k]>1.2,k
    gallery=json.loads((P/'index.html').read_text('utf8').split('<script>const D=')[1].split(',$=id=>')[0])
    default={'H06':'Test04_Q36_CY_R','C09':'Test03_Q25_KD_R','F01':'Test03_Q25_BR_R','H02':'Test04_Q36_LT_F','joint':'View_N01_SJ_R'}
    notes={
     'H06':'南引桥与站厅之间多了一层清楚的遮挡。对照 VM 补拍看近跨梁厚和桥墩。原 CY_R 在西侧车道，VM 不同机位，西站亭侧板仍需核实。',
     'C09':'转角大屏的框边和门柱更清楚，后塔竖肋更密。C 口白墙前树干、台地北端与停车列断口仍待核实，远位不宜用来推断楼高。',
     'F01':'红楼窄山墙、横向楼间隙和桥下暗部有改善。桥下仍有接触网与梯道侧墙、栏杆相交，暂缓正式合入。',
     'H02':'蓝玻璃转角后能看到白翼与院门，五街红墙和白栏更连贯。检查树冠遮挡与真实停车，创业路方向的辨识仍弱。',
     'joint':'四个核心和一栋实创。五街模型按原裁切剔除四街替身，保留导览牌和远处楼角。七处接头、四条联合行驶线均无新增阻挡。'}
    data={};hashes={};Y=S/D.name;tot=paired=0
    def attach(f):
        if f.suffix.lower()=='.png':
            with Image.open(f) as im:im.verify()
        hashes[url(f)]=r.sha(f)
        return url(f)
    for i,c in [*r.J.items(),(0,'joint')]:
        code='H01' if i==0 else c
        info=candidate[c] if i else {}
        cams=read(D/('cameras-'+c+'.json')) if i else [read(j)['camera'] for j in sorted((Y/'seam/after/H01').glob('*.json'))]
        job=r.JOBS[code]
        a=data[c]=dict(title=gallery['sites'][c][0] if i else '上地联合',sub=gallery['sites'][c][1] if i else '四街接头与实创北翼',notes=notes[c],rows=[],shots=[])
        if i:
            record=intake.inspect(i,c)
            assert record['draft']==info['draft']==read(C/D.name/'after'/job/'build.json')['sha256']
            assert record['cameras']==info['cameras']
            d=P.parent/f'agent{i}'/job
            a.update(report=url(d/'report.md'),all=url(d/'probes/final01/index.html'),n=record['cameras'],id=i)
            for f in (d/'handoff.json', d/'report.md',d/'probes/final01/checks.json',d/'probes/final01'/r.m.entry_file(job)):attach(f)
        ref={x['k']:x for x in gallery['rows'][code]}
        for v in cams:
            k=v['id'];pics=[];settings=[]
            for ver in ('before','after'):
                path=Y/('proof' if i else 'seam')/ver/code/(k+'.png')
                record=read(path.with_suffix('.json'))
                assert record['camera']==v
                settings.append((record['samples'],record['exposure'],record['version']))
                pics.append(attach(path));attach(path.with_suffix('.json'))
            assert settings[0]==settings[1]
            row=ref[k if i else 'Joint_'+k];p=row.get('photo')
            photo=attach((P/unquote(p)).resolve()) if p else None
            bad=k=='Test04_Q36_WS_R'
            title='历史车内位 · 不计分'if bad else row.get('title') or row.get('ref') or k
            a['rows'].append(dict(k=k,name=title,photo=photo,ref=row.get('ref'),pics=pics,exclude=bad,equal=hashes[pics[0]]==hashes[pics[1]]))
            tot+=1;paired+=int(bool(p))
        a['rows'].sort(key=lambda x:x['k']!=default[c])
        for author in (5,6):
            for fn,digest in sorted(candidate[str(author)]['images'].items()):
                area={'KA':'C09','CP':'C09','LN':'C09','RE':'F01','BT':'F01','VM':'H06','EE':'H03','TF':'H03','BN':'joint'}.get(fn.split('-')[1])
                if area!=c:continue
                img=Path(f'E:/AutoSim2-input/BJ03/polish/05-agent{author}')/fn
                assert r.sha(img)==digest
                a['shots'].append([img.stem,attach(img)])
    a=read(D/'wire-hits.json')
    assert a['after']['hits']>0 and a['before']['hits']>0
    for f in ['wire-hits.json','contact.json','receipt.json','geometry-after.json','flowcheck-after.json','mobile-crossings.json','site-audit.json','ray-after.json','anchors-check.json','seam-source.json','joint-after-drive.json','C09north-after-drive.json','check.py','wire.py','wireoverlap.py','buildpage.py','layout.html','report.md']:
        attach(D/f)
    template=(D/'layout.html').read_text('utf8')
    dest=D/'index.html'
    dest.write_text(template.replace('@@data@@',json.dumps(data,ensure_ascii=False)).replace('@@total@@',str(tot)).replace('@@ref@@',str(paired)),'utf8')
    attach(dest)
    r.save(D/'manifest.json',dict(derivedFrom=stamp['production'],pairs=tot,pairedWithStreetView=paired,sha256=hashes))
    print(tot,paired,len(hashes))
if __name__=='__main__':build()
