from r5 import *
from urllib.parse import quote
from collections import Counter
weak=dict(H01='View_N01_SJ_R',H03='View_H03_SJ_R',H06='Eval_WS_F',H02='Test04_Q36_LT_F',C09='Eval_CE_F',F01='Test03_Q25_BR_R')
notes={
'H01':'四街回望可见两道玻璃竖筒，点窗墙在中间，近侧筒后是砖端墙。对照门廊和石牌，检查前场空隙。',
'H03':'看树坑绿布、后排黑栏、车口和白框回边。回望塔缝从 13.2% 收窄至 4.2%，远站上部仍偏宽，临停车与枝叶偏少。',
'H02':'本轮调整六街绿岛和院前树冠。对照蓝玻璃转角、北侧院门和红墙前的停车。',
'H06':'本轮微调发展园一侧既有乔木。看站厅、引桥和西站亭的叠合，站前仍偏空。',
'C09':'看辅路低篱与外围落叶树。C 口近景车辆和屏下台地遮挡不够，509 保持原位。',
'F01':'复看桥前后红楼及道口白刷树冠、白栏开口和分隔带。桥底仍偏亮，远景空隙明显。'}
def link(f):return quote(os.path.relpath(f,A).replace(os.sep,'/'),safe='/-._')
def make():
    legacy=(PRE/'index.html').read_text('utf8')
    d=json.loads(legacy.split('<script>const D=')[1].split(',$=id=>')[0])
    d['weak']=weak
    bank=d['bank'];holds=[];files={}
    def check(q):
        f=(A/unquote(q)).resolve()
        assert f.is_file(),f
        files[q]=sha(f)
    for v in read(A/'late-marks.json').values():
        q=link(Path(v['path']))
        assert sha(Path(v['path']))==v['sha256']
        d['anchors'].append({**v,'url':q})
        if v['k'].startswith('Q55-CP-'):bank.append(dict(c=v['c'],k=v['k'],date=v['date'],source='05 参考',url=q))
    for b in bank:check(b['url'])
    for c,rows in d['rows'].items():
        d['sites'][c][2]=notes[c]
        for row in rows:
            row.pop('prior',None)
            for key in ['cy','ue','empty','layer']:
                if row.get(key):
                    row[key]=[q.replace('/polish04/agent1/','/polish05/agent1/') for q in row[key]]
            k=row['k']
            row['desc']=notes[c]
            if k.startswith('Joint_'):row['desc']='四个核心共用一栋实创。对照四街前场、横道、北侧绿岛和远处蓝窗楼。两版都已去掉旧替身。'
            if k in ('Test04_Q36_WS_R','Test03_SeqMain_02'):
                row['kind']='废片留档';row['desc']='历史眼位落在汽车内或车顶，原图留档，排除辨识度评价。'
            if k.startswith('Road04_'):row['desc']='单独登记的车道补位，保留了原来的车列。'
            if k.startswith('Run04_'):row['desc']='第 0 秒固定交通，沿路观察遮挡与建筑连续性。照片对应情况请见同段实景参考。'
            if k.startswith('Test04_') and '留验' in row['kind']:row['kind']='已公开旧角度'
        for v in read(A/'late.json').get(c,[]):
            k=v['id'];ref=v['reference'];who=5 if ref.startswith('Q55') else 6
            path=Path(f'E:/AutoSim2-input/BJ03/polish/05-agent{who}')/(ref+'.png')
            assert sha(path)==read(A/'intake.json')[str(who)]['images'][path.name]
            url=link(path)
            bank.append(dict(c=c,k=ref,date='2022-12' if who==5 else '2023-01',source='05',url=url))
            title={'BN':'北翼近看','TF':'塔缝双站','KA':'转角主门'}[ref.split('-')[1]]+' '+ref[-1]
            rows.append(dict(k=k,title=title,ref=ref,photo=url,kind='第五轮补拍 · 估位',desc='独立补拍与估位，未纳入盲测。'+notes[c],cy=[link(SHOW/'late'/ver/c/(k+'.png'))for ver in ('before','after')],ue=None,clip=None))
        assert len({r['k']for r in rows})==len(rows)
        assert sum(bool(r.get('ue')) for r in rows)==len(names(c))
        for row in rows:
            for key in ['cy','ue','empty','layer']:
                for q in row.get(key) or []:
                    assert '/polish05/agent1/' in q
                    check(q)
            if row.get('photo'):check(row['photo'])
        for v in read(A/'holdout.json')[c]:
            for ver,rev in [('before','04'),('after','05')]:
                f=SHOW/'hold'/ver/c/(v['id']+'.png')
                check(link(f))
                holds.append(dict(c=c,k=v['id'],engine='Cycles',direction=v['id'][-1],answer=d['sites'][c][1],rev=rev,fingerprint=sha(f)[:16],url=link(f)))
    assert len(holds)==24
    for name,x in [('index',d),('blind',holds)]:
        s=(T/(name+'.html')).read_text('utf8')
        assert s.count('@PAYLOAD@')==1
        (A/(name+'.html')).write_text(s.replace('@PAYLOAD@',json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')),'utf8')
    rr=[x for a in d['rows'].values() for x in a]
    summary=dict(views=len(rr),real=sum(bool(x['photo']) for x in rr),dual=sum(bool(x.get('ue')) for x in rr),photos=len(bank),sourceHashes=files)
    save(A/'links.json',summary)
    print({k:v for k,v in summary.items() if k!='sourceHashes'},len(files))
if __name__=='__main__':make()
