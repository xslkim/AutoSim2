"""Generate the local viewer. Link street imagery in place."""
import os
import json
from pathlib import Path
from urllib.parse import quote
import beijing_polish as p
import beijing_polish_study as s

NOTES=[
('H01','SD_01_facade','实创正面','弧楼有了实墙端部，门廊回到玻璃连接处',
'原镜头把楼拍小了。校准后左端依然偏右，弧面连续穿过本该开小窗的砖墙。试模重排窗带、凹阳台和入口，调整遮挡门头的树位。连接处仍偏平，白色基座的真实进深尚未量到。',''),
('H03','SD_02_facade','辉煌国际正面','左楼和玻璃楼之间重新露出了天空',
'单改镜头无法打开楼间空隙。试模收回左侧体量，重排玻璃楼、深色塔楼和退台，压低商业裙房。右塔窗格仍太亮，左侧近楼和树干的相对位置也有偏差。',''),
('H01','SD_01_axis','信息路轴向','沿路看左端实墙和第一列窗带',
'同一模型转回道路方向。检查砖墙从哪里进入画面，屋顶与路牌相隔多远。沿路远处和对街银行仍显得空。','这张与实创正面来自同一站位，只能复核方向。单段里的西侧配楼是估算，联合场景会换成相邻地块的红楼。'),
('H03','SD_02_axis','十街轴向','远端板楼露出窄面，与右塔之间有间隔',
'原来的阶梯楼改为窄端墙和长排开窗。对照远端轮廓与露天位置，检查高层在这个方向有没有重叠。','楼下车流、树的枝量和道路尽头差异仍大。远端板楼在实景里更暗，沿路看仍缺足够的背景建筑。'),
('H03','SD_detail_03','出口近照','近照原登记裁得太紧',
'同站变焦反推约 46.4°。新旧模型都以这个视场角重拍。可对照细窗格、檐口与闸杆的相对位置。','首层还原最弱。实景可见连续店面和退入的车库，模型入口偏封闭，停车位置、灯箱和树干遮挡也不同。近照无法给出可靠的门厅进深。')]
def link(path):
    if not path.is_file():raise FileNotFoundError(path)
    return quote(os.path.relpath(path,s.BASE).replace(os.sep,'/'),safe='/.-_')
def main():
    template=Path(__file__).with_name('beijing_polish_study.html').read_text('utf8')
    refs=p.refs()
    data=[]
    extra={}
    for code,key,name,head,body,limit in NOTES:
        cam=next(c for c in p.cameras(code) if c.get('reference')==key)
        paths=[s.SHOW/m/'Cycles/after'/code/(cam['id']+'.png') for m in ('registered','lens','model')]
        data.append(dict(code=code,key=key,title=name,head=head,body=body,limit=limit,old=cam['hfov'],
                         hfov=p.read(paths[1].with_suffix('.json'))['camera']['hfov'],wh=cam['frame_wh'],
                         facade=key.endswith('facade'),paths=[link(refs[key]['src']),*map(link,paths)]))
    for code in p.JOBS:
        for cam in p.cameras(code):
            name=cam['id']
            extra[code+' · '+name]=link(s.SHOW/'check/preview/after'/code/(name+'.png'))
    for name in ['Ref_SD_01_facade','Route_01','BJ11_H03_02']:
        extra['联合 · '+name]=link(s.SHOW/'linked/linked/after/joint'/(name+'.png'))
    for token,value in [('__SHOTS__',data),('__ANCHORS__',p.read(s.BASE/'anchors.json')),('__CHECKS__',extra)]:
        template=template.replace(token,json.dumps(value,ensure_ascii=False))
    p.local(s.BASE/'index.html').write_text(template,'utf8')
    print(len(data),len(extra))
if __name__=='__main__':main()

