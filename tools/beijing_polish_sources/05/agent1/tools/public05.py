from r5 import *
import random,numpy as np,runpy,importlib
from random import Random
from beijing_assets.foliage import winter_street_tree,evergreen_cypress
from beijing_assets.traffic import palette,car
# Edit only a local, recorded copy of the effective batch recipe.
def compile_layer(job,file,replacements,tag):
    locks=read(A/'recipes.json')
    if key(file) in locks:assert sha(file)==locks[key(file)],file
    elif file.name=='model.py':
        assert sha(file) in [read(DIS/'seeds.json')['H06']['sha256'],read(A/'accepted'/job/'review.json')['sha256']]
    else:raise ValueError(file)
    data=file.read_text('utf8')
    for a,b in replacements:
        if data.count(a)!=1:raise ValueError((job,a,data.count(a)))
        data=data.replace(a,b)
    f=A/'compiled'/tag/job/file.name
    f.parent.mkdir(parents=True,exist_ok=True);f.write_text(data,'utf8')
    return runpy.run_path(str(f))
def tree_mats(ir):
    return ir.mat('P04_Bark','#50473c',rough=.84),ir.mat('P04_Branch','#685c50',rough=.81)
def pine_mats(ir):
    return tuple(ir.mat('P04_Pine'+str(k),col,kind='leaf',rough=.78) for k,col in enumerate(('#233527','#2d4533','#41573c')))
def apply(ir,job,s,model,version,only_shelter=False):
    from green import changes as corrections
    live=version not in ('calib','structure')
    def recipe(k,file,reps,tag):
        return compile_layer(k,file,reps+(corrections(k,file.name) if live and file.name!='street.py' else []),tag if live else tag+'-'+version)
    random.seed(2026);np.random.seed(2026)
    layer=ROOT/'districts/bj13'/job
    def batch(label,o,a=0.):return ir.batch(job+'_'+label).child(o,a)
    if job=='shangdi-five':
        # Q36-RC both directions: the street trees are taller and interlock above the red wall.
        env=recipe(job,layer/'env_traffic.py',[
            ('enumerate((35.0, 47.0, 58.5, 70.5, 82.5, 94.5, 107.0, 120.0, 133.0))','enumerate((35.0, 47.0, 58.5, 70.5, 82.5, 94.5, 107.0, 120.0, 133.0, 24.8, 30.1))'),
            ('    fg_sign = s5.child', '''    # RC-F/R: poles, bollards and whitewashed trees, keeping the gate and driveway open.
    # The proposed s=14.5 and 19.5 are inside the corner flare. Preserve the road.
    pole_x=P5_0[0]+22.95*math.cos(YAW5)+6.24*math.sin(YAW5)
    pole_y=P5_0[1]+22.95*math.sin(YAW5)-6.24*math.cos(YAW5)
    _signal_cantilever_6th(root,dark_pole,sign_red,sign_orange,sign_grn,pole_x,pole_y,math.degrees(YAW5)+90.,reach=5.74)
    for side,where in ((-5.86,(28.,37.,46.,55.,64.,73.,94.,103.,112.,121.)),(5.45,(17.,26.,35.,61.,70.,79.,88.,97.,106.,115.,124.))):
        for x04 in where:
            s5.cylinder((x04,side,.14),(x04,side,.68),.095,sign_white,10)
            s5.cylinder((x04,side,.54),(x04,side,.612),.098,sign_red,10)
    fg_sign = s5.child'''),
            ('scale=1.10 if near else 0.98, fine_branches=near','scale=1.53 if near else 1.36, fine_branches=True'),
            ('scale=1.06 if near else 0.96, fine_branches=near','scale=1.24 if near else 1.12, fine_branches=True')],'roads')
        env['build_env'](ir,batch('env',s.ORIGIN))
    if job=='taiyanggong':
        o=(s._OX,s._OY,0.);rot=math.radians(s._ROT_DEG)
        _original=(layer/'street.py').read_text('utf8')
        _oldsteps=_original[_original.index('    for si in range(4):',_original.index('    for wy0, wy1 in ((-86.0')):_original.index('    box_xy(21.30, 28.50, -88.0, 62.0, 0.0')]
        assert '13.4, 26.6' in _oldsteps and len(_oldsteps)<1100
        st=recipe(job,layer/'street.py',[
         ('sg.box(-131.5, 102.0, 171.5, 138.0),','sg.box(-131.5, 102.0, 171.5, 138.0),\n        sg.Polygon([(17.36,79.63),(171.50,65.44),(171.5,105.),(17.36,105.)]),'),
         ('sg.box(17.40, -102.0, 171.5, -90.0),','sg.box(17.40, -102.0, 171.5, -90.0),\n        sg.Polygon([(57.,68.84),(171.50,58.30),(171.5,66.55),(57.,77.10)]),'),
         ('((-86.0, 13.4), (26.6, 54.0))','((-81.5,-31.4),(-25.2,32.8),(38.4,43.45),(45.85,47.55),(51.15,54.0))'),
         (_oldsteps,'    # Stairs on the registered 04 north and south storefronts are supplied by the building layer.\n')],'roads')
        st['build_street'](ir,batch('street',o,rot))
        env=recipe(job,layer/'env_traffic.py',[
         ('21.2, float(cy_cb), 0.16','19.98 if cy_cb<=62 else 21.2, float(cy_cb), 0.16'),
         ('23.5, 62.0, 0.16','23.5, 63.2, 0.16'),
         ('    _hedge_run_local(root, Random(70920), twig, hedge_mats, 20.75, -84.0, 13.2, 0.95, 0.78, 0.62, fine=True)','''    for j04,(a04,b04) in enumerate([(-57.15,-31.58),(-25.03,32.62),(38.58,43.27),(46.02,47.38),(51.31,53.54)]):
        _hedge_run_local(root, Random(70920+j04),twig,hedge_mats,20.75,a04,b04,.95,.78,.62,fine=True)'''),
         ('    _hedge_run_local(root, Random(70921), twig, hedge_mats, 20.75, 26.8, 53.5, 0.95, 0.78, 0.62, fine=False)',''),
         ('(-18.5, -7.2, 8.8, 28.2, 46.5, 64.0, 82.0)','(-18.5, -7.2, 5.2, 28.2, 46.5)')],'roads')
        root=batch('env',o,rot)
        env['build_env'](ir,root)
        # 5/02: correct the existing South Street cross-section inside the existing apron.
        # Median and curb follow the podium's 5.26 degree direction, same original ends.
        slope=-math.tan(math.radians(5.26))
        def edge(x):return 78.01+slope*(x-35.)
        from shapely.geometry import Polygon,LineString
        def ribbon(lo,hi,y0,y1):
            return Polygon([(x,edge(x)+y) for x,y in [(lo,y0),(hi,y0),(hi,y1),(lo,y1)]])
        kerb=ir.mat('P04_GreyKerb','#958f85',rough=.8)
        soil=ir.mat('P04_Earth','#594936',rough=.85)
        mark=ir.mat('P04_Bay','#d4cec2',rough=.82)
        bark,twig=tree_mats(ir);leaves=pine_mats(ir)
        for i,(x1,x2) in enumerate([(28.,43.),(51.,72.),(79.,98.),(106.,135.),(143.,166.)]):
            poly=ribbon(x1,x2,-1.38,0.)
            root.extrude_shapely(poly,-.02,.18,kerb)
            root.extrude_shapely(poly.buffer(-.095),.18,.199,soil)
            node=root.child((x1,edge(x1)-.69,0.),math.atan(slope)-math.pi/2)
            env['_hedge_run_local'](node,Random(811+i),twig,leaves,0,.15,x2-x1-.15,1.06,.20,.66,False)
            for j,t in enumerate((1.8,x2-x1-2.3)):
                winter_street_tree(node.child((0,t,.19)),Random(9120+i*2+j),bark,twig,scale=1.22+.11*((i+j)%3),fine_branches=True)
        for i,(a,b) in enumerate(((29.,74.),(83.,165.))):
            island=LineString([(x,edge(x)+15.30)for x in (a,b)]).buffer(2.68,quad_segs=10)
            root.extrude_shapely(island,-.015,.16,kerb)
            root.extrude_shapely(island.buffer(-.17),.16,.185,soil)
            for j in range(int((b-a)/5.3)+1):
                x=a+.3+j*5.28
                curb_tree=root.child((x,edge(x)+15.45,.183))
                rng=Random(1260+j+i*30)
                if live and x<100. and j%4!=3:
                    winter_street_tree(curb_tree,rng,bark,twig,scale=1.33+.075*(j%4),fine_branches=True)
                else:
                    evergreen_cypress(curb_tree,rng,bark,leaves,height=4.9+.6*(j%3) if not live or x>=100 else 3.65,radius=1.74 if not live or x>=100 else 1.34)
        for off in (3.36,6.72,10.13):
            for x in range(31,164,8):root.extrude_shapely(ribbon(x,x+3.7,off,off+.122),.002,.006,mark)
        traffic=batch('traffic',o,rot)
        env['build_traffic'](ir,traffic)
        tm=palette(ir,prefix='TYG_T_')
        for ix,x0 in enumerate((62.,68.,82.,88.,111.,117.,123.,129.,146.,152.,158.)):
            y=edge(x0)-2.79
            car(traffic.child((x0,y,0.),math.atan(slope)),tm,tm[('charcoal_car','pearl','silver_warm','slate','bone')[ix%5]],tall=ix%3==1)
            root.extrude_shapely(ribbon(x0-2.7,x0+2.7,-4.03,-3.95),.002,.006,mark)
            root.extrude_shapely(ribbon(x0+2.65,x0+2.73,-4.,-1.68),.002,.006,mark)
        for j,x in enumerate((63.,74.,85.,95.,110.,122.,134.,153.)):
            z=.16 if x<96 else .145
            y=edge(x)-8.37
            root.box((x,y,z+.07),(1.4,1.4,.14),kerb)
            root.box((x,y,z+.15),(1.22,1.22,.03),soil)
            winter_street_tree(root.child((x,y,z+.155)),Random(5732+j),bark,twig,scale=1.48+.08*(j%2),fine_branches=True)
    if job=='nanyuan-brt':
        o=(s.OX,s.OY,0.)
        st=recipe(job,layer/'street.py',[
         ('west_rail_fn, -10997.0, -10665.0','west_rail_fn, -10997.0, -10612.0'),
         ('west_rail_fn, -10524.0, -10001.0','west_rail_fn, -10476.0, -10001.0'),
         ('    # 4 Red-and-white warning end posts','''    _build_arch_guardrail(root, west_rail_fn, -10598.5, -10493.5, crosswalk_ys, rail_white, rail_base, paint_gore, rail_gap_half=5.45, fine_zone=True)
    _build_rail_end_post(root,west_rail_fn(-10493.5),-10493.5,rail_white,warn_red,rail_base,sign_blue=None)
    for index in range(5):
        y=-10610.95+index*2.60
        x0,y0=w2l(west_rail_fn(y),y)
        root.box((x0,y0,.032),(.345,.345,.064),barrel_black)
        for z,zh,r1,r2,m in ((.064,.282,.144,.097,warn_red),(.282,.374,.097,.077,rail_white),(.374,.585,.077,.031,warn_red)):
            root.cylinder((x0,y0,z),(x0,y0,zh),r1,m,12,r2=r2)
    # 4 Red-and-white warning end posts'''),
         ('crosswalk_ys = (-10624.5, -10530.5, -10205.0)','crosswalk_ys = (-10205.0,)'),
         ('((-10530.5, True), (-10624.5, False), (-10205.0, True))','((-10205.0, True),)'),
         ('[-10903.5, -10633.0],\n            [-10611.0, -10534.5],\n            [-10526.5, -10497.0]','[-10903.5, -10633.0, -10611.0, -10534.5, -10526.5, -10497.0]'),
         ('[-10565.5, -10534.5],\n                [-10526.5, -10493.5','[-10565.5, -10534.5, -10526.5, -10493.5'),
         ('(-5173.95, -10617.2, 0.38)','(-5174.59, -10600.83, 0.38)')],'roads')
        road=batch('road',o);st['build_street'](ir,road)
        # RP and ST: one median up to the protected nose. Keep the barrier clear.
        from shapely.geometry import LineString
        curb=ir.mat('P04_MedianKerb','#aaa398',rough=.8)
        soil=ir.mat('P04_Bed','#5c4a39',rough=.9)
        env=importlib.import_module('env_traffic')
        crowd=recipe(job,layer/'env_traffic.py',[('interp_cx(CX_WEST_SERVICE, -10362.4) - 5.4, -10362.4, 0.032','interp_cx(CX_WEST_SERVICE, -10364.25) - 5.4, -10364.25, 0.15')],'roads')
        crowd['build_traffic'](ir,batch('traffic',o))
        green=batch('greenery',o);crowd['build_env'](ir,green)
        bark,twig=tree_mats(ir);needles=pine_mats(ir)
        def mid(y):return -5173.95-.039*(y+10617.2)
        for k,(u,v) in enumerate([(-10664.0,-10602.5)]):
            line=LineString([s.w2l(mid(y),y) for y in (u,v)])
            road.extrude_shapely(line.buffer(1.04,quad_segs=8),-.035,.155,curb)
            road.extrude_shapely(line.buffer(.84,quad_segs=8),.155,.18,soil)
            for j in range(int((v-u)/3.1)+1):
                y=u+.2+j*3.06
                evergreen_cypress(green.child((*s.w2l(mid(y),y),.18)),Random(701+k*11+j),bark,needles,height=(3.7,2.45,2.95,4.2)[j%4],radius=.89)
    if job=='shangdi-hub':
        changes=[
          ('(360.0, False), (428.0, False), (481.5, True)','(360.0, False), (428.0, True), (481.5, True)'),
          ('for idx_sq, k_sq in enumerate(range(10)):', 'for idx_sq, k_sq in enumerate(range(26)):'),
          ('tf = k_sq / 9.0', 'tf = k_sq / 25.0'),
          ('and not central_axis_keepout.contains(pt_sq):','and not central_axis_keepout.contains(pt_sq) and not (14285 < py_sq < 14304):'),
          ('and not junc_4cy_tree_keepout.contains(pt)','and not junc_4cy_tree_keepout.contains(pt) and not (seed0==66400 and (330. < d < 353. or 412. < d < 429.))'),
          ('enumerate((sde_mid_n, sde_mid_s))','enumerate((sde_mid_n+sde_mid_s,))'),
          ('unary_union([junc_mask, sb_stop_mask, sb_cross_mid])','unary_union([junc_mask, sb_stop_mask])'),
          ('zebra_across(_sde_median_x(14281.5), 14281.5, 149.2, 12.2, 11)','# Q26-MT and Q26-QH show unbroken arches through this position.'),
          ('SDE_WEST_SB, 8.70, 18.0, 66400, scale=0.96','SDE_WEST_SB, 8.70, 13.5, 66400, scale=1.16'),
          ('scale=0.66, fine_branches=True, trunk_sides=10','scale=0.95, fine_branches=True, trunk_sides=10'),
          ('(555.0, 1.55, "silver_warm", True, None)','(560.0, 1.55, "silver_warm", True, None)')]
        hub=recipe(job,Path(model.__file__),changes,'roads')
        for label in (['greenery'] if only_shelter else ['road','greenery','traffic']):
            hub['build_'+label](ir,batch(label,(0.,0.,0.)))


def shelters(ir,job,mod):apply(ir,job,None,mod,'structure',True)
