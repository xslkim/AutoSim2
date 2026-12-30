from r5 import *
import shapely as sh, numpy as np,runpy
from shapely.affinity import translate,rotate
import beijing_polish_audit as au
from beijing_bj10_screen import sections
def verify_extra():
    record={}
    hub=runpy.run_path(str(A/'compiled/roads/shangdi-hub/model.py'))
    def west(d,v):return hub['_pose_on_polyline'](hub['SDE_WEST_SB'],d,lat_left_m=v)
    x,y,yaw=west(341.5,-9.62)
    wet=translate(rotate(sh.box(-6.06,-.765,6.06,1.125),yaw,origin=(0,0),use_radians=True),x,y)
    core=paths('H06','after')[0]
    ss=[(seg,mat)for mobile,seg,mat in sections(core,1.15)if not mobile]
    seg,mat=[np.concatenate(a)for a in zip(*ss)]
    tree=sh.union_all(seg[np.char.endswith(mat,'_Bark')])
    road=au.roads.surfaces(core)[0]
    near=seg[sh.intersects(seg,wet)]
    record['H06']=dict(west=[x,y,yaw],gate=west(420.8,-14.15),lamp=west(428,-7.85),clearance_to_bark=round(wet.distance(tree),3),clearance_to_road=round(road.distance(wet),3),slices=len(near))
    core=paths('H02','after')[0]
    road=au.roads.surfaces(core)[0]
    sd=runpy.run_path(str(ROOT/'districts/bj13/shangdi-five/street.py'))
    def margin(d,v):
        xy=[float(sd['P5_0'][k]+sd['T5'][k]*d+sd['N5'][k]*v) for k in (0,1)]
        return dict(local=[d,v],xy=xy,road_m=round(sh.Point(*xy).distance(road),3))
    record['H02']=dict(rejected=[margin(14.5,-6.5),margin(19.5,-5.8)],adopted=[margin(24.8,-6.50),margin(30.1,-6.50),margin(22.95,-6.24)])
    rays=read(A/'anchors-check.json')
    assert all([m[1]for m in row]==[.25,.35,.45,.55,.65]for row in rays['C09']['steps'].values())
    assert all(m[0].endswith('BrtColBlue')for m in rays['F01']['columns'].values())
    print(record)
    save(A/'site-audit.json',record)
    assert len(near)>0 and wet.distance(tree)>.05 and road.distance(wet)>.05
    assert all(r['road_m']>.4 for r in record['H02']['adopted'])
if __name__=='__main__':verify_extra()

