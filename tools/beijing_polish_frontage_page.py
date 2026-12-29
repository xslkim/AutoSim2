"""Standalone, file:// friendly. Street images are linked to private local paths."""
import json,os,csv
from pathlib import Path
from urllib.parse import quote
import beijing_polish_frontage as a
import beijing_polish as p
from beijing_polish_frontage_check import capture
notes=[
('View_Q01_H01_F','东侧入口','门头上方的圆筒与入口雨篷','入口前的候车亭和两棵高树挡住了门头。按东侧街景换成绿篱、冬树和两串灯笼，在白色檐口下补了弧墙和花池。','绿篱长度、首层玻璃亮度和树干位置仍有差距。模型里蓝牌占幅偏大，右侧圆筒显得偏亮。',.51,.44,2.0),
('View_Q01_H01_R','入口回看','从另一侧看门头、灯箱与石碑','用正反两张街景估算石碑位置，收短了遮住门厅的配楼端部，补了常绿树、灯箱、白色分流栏和两根石柱。门头现在出现在灯箱上方。','灯箱文字用通用导览替代。门头偏窄，树干压住石碑的一部分，院口后方的配楼不在本段内，背景明显偏空。',.36,.49,1.96),
('Ref_SD_01_facade','弧楼正面','窗带在转角处收进阳台','增加凹阳台压顶、分段竖框、横向开启扇和室内遮帘。柱列后面分出两层窗，入口一侧的玻璃幕墙转入白色门头。','灯笼和路牌在这一角度偏右，遮住部分招牌。天空和玻璃的亮度与街景仍不同。',.62,.4,2.1),
('View_N01_SC_R','过楼回看','柱列、门厅与院口前后分开','回看能核对弧楼外柱、内退玻璃与白门廊。檐底新增长条灯、分缝、吊杆和门扇。','路口以东的配楼不在本次范围，回看背景仍很空。弧角下的三根柱子还有树木遮挡。',.25,.49,1.8),
('View_N01_SJ_R','四街北侧','北翼双玻璃筒与砖墙小窗','这一面原来沿用了连续横向窗带。依据回看图补出两段独立玻璃筒、逐层分格和砖墙窗洞。','右侧玻璃筒显得偏窄，实景左侧高楼更接近路口。联合场景还会叠入冻结邻段的红楼。',.22,.37,1.8),
('View_N01_SC_F','南侧远望','从绿岛外看整栋弧楼','从更远的站位检查弧楼高点、玻璃连接位置、东翼遮挡。','塔楼附近常绿树的尺度和密度仍与实景不同。',.64,.45,2.4),
('Ref_SD_01_axis','道路轴向','沿路看弧楼西端与白柱','与正面来自同一全景站位，转头查看实墙、弧角和低层门厅的先后关系。','对街银行店面、道路尽头与街景差异仍然较大。',.82,.38,2.15),
('Portal','门廊近看','白色门头下的门厅和弧墙','可以查看玻璃门、金属门框、格栅、吊杆雨篷、嵌灯、弧墙和种植池。','自设检查机位。入口外形有街景依据，柜台、室内照明、材料与进深为估计。',.54,.52,1.65),
('Loggia','柱廊近看','贴近弧面看两层玻璃与内退','检查弧角窗带、白柱柱脚、门厅玻璃后的帘片和侧面的吊杆。','自设检查机位。配楼仍用简化的两层体量。',.57,.48,1.8),
('Ref_SD_detail_03','出口近照','商业裙房的幕墙和首层门洞','柱间分成玻璃板、金属框、深色层间带和内侧卷帘。车库入口增加侧墙、洞口、照明和卷闸。调整闸杆、岗亭与出口牌。','实景里的玻璃能更清楚地映出对街建筑。模型停车密度偏低，近处树干偏左。',.48,.52,1.55),
('Ref_SD_02_facade','广场正面','沿玻璃转角看商业裙房','对照裙房折角、首层内退和楼间空隙。近楼与东侧塔楼的窗洞增加窗楣、窗套与遮帘变化。','深色高层受光一面偏亮。广场石碑在这个方向的位置、入口前树列和车流还不够准确。',.44,.41,1.7),
('View_H03_SJ_F','由西向东','从西侧接近出口','近楼底部的转角铺面、遮檐、玻璃门与立柱构成第一层遮挡，后方能辨认玻璃楼和窄板楼。','沿街招牌的信息密度偏低，前场车辆和行人数量不同。',.27,.39,1.75),
('View_H03_SJ_R','由东向西','越过广场后回看西翼','反向检查内凹的停车前场、店招高度、石碑与后楼的相对位置。','这是误差较大的一个角度。实景里两栋高楼之间有更明确的开口，近楼转角和前场纵深仍需实测。',.73,.38,1.78),
('Ref_SD_02_axis','十街轴向','检查塔楼间距与东侧窄端','从正面站位转向十街，看首层连续檐口如何过渡到窄端墙。','街景里的建筑、冬树与停车区更密集。远端路口仍缺足够的环境建筑。',.2,.38,1.9),
('Arcade','檐下商铺','从前场走近沿街橱窗','新增双扇门、门把手、开启上亮、遮阳格栅、橱窗展架、灯带和室内柜台。','自设检查机位。店名没有可靠证据，招牌使用通用业态，室内陈设为推测。',.46,.55,1.65),
('WestShop','西侧门店','从车库旁看西侧门扇','检查独立店面、双层门框、玻璃防撞条、吊顶及自助服务设施。','自设检查机位。门店用途与设备样式为推测，不代表特定商户。',.55,.52,1.55)]
def link(path):
    if not path.exists():raise FileNotFoundError(path)
    return quote(os.path.relpath(path,a.BASE).replace(os.sep,'/'),safe='/.-_')
def main():
    views=p.read(a.BASE/'views.json')
    rays=p.read(a.BASE/'sightlines.json')
    refs=p.refs()
    source=Path('E:/AutoSim2-input/BJ03/polish/01')
    with (source/'manifest.csv').open(encoding='utf-8-sig',newline='') as stream:
        for row in csv.DictReader(stream):
            if row['shot'] in ('Q01-H01-F','Q01-H01-R') and row['status']=='ok':
                refs[row['shot']]=dict(src=source/row['file'],date=row['capture_date'])
    items=[]
    for key,short,title,change,limit,x,y,scale in notes:
        code,cam=next((k,v) for k,rows in views.items() for v in rows if v['id']==key)
        ref=cam['reference']
        hint={'inspect':'自设近景','estimated':'异站估算','calibrated':'同站校准'}[cam['kind']]
        if ref in ('Q01-H01-F','Q01-H01-R'):hint=refs[ref]['date']+' 补拍 · 估算机位'
        src=link(refs[ref]['src']) if ref else None
        stat=[]
        for v in ('before','after'):
            sample=rays[key][v].values()
            stat.append([sum(z['clear'] for z in sample),sum(z['in_frame'] for z in sample)])
        items.append(dict(key=key,short=short,title=title,change=change,limit=limit,code=code,
                   ref=ref,hint=hint,image=src,wh=cam['frame_wh'],fov=round(cam['hfov'],1),
                   focus=[x,y,scale],stat=stat,**{e:[link(capture(e,v,code,key)) for v in ('before','after')]
                                                for e in ('Cycles','UE')}))
    assert len(items)==sum(map(len,views.values()))
    def render(name,token,content):
        path=p.ROOT/('tools/beijing_polish_frontage_'+name+'.html')
        (a.BASE/(name+'.html')).write_text(path.read_text('utf8').replace(token,json.dumps(content,ensure_ascii=False)),'utf8')
    render('index','__DATA__',items)
    render('blind','__HOLD__',[link(a.SHOW/'after/hold/after'/k/(c['id']+'.png')) for k,c in p.read(a.BASE/'holdout.json').items()])
    drives={}
    for code in p.JOBS:
        for v in p.sequence(code):
            lane=v['id'].split('-')[0]
            drives.setdefault(lane,[]).append(dict(src=link(a.SHOW/'after/drive/after'/code/(v['id']+'.png')),eye=v['eye']))
    render('drive','__ROADS__',drives)
    print('Pages complete',len(items))
if __name__=='__main__':main()
