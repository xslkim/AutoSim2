"""Apply once to the saved first-pass layer. Late packet 6/07, static elements only."""
from r4 import *
d=src/'shangdi-info'
q=A/'drafts/corner-v1'
if not q.exists():
    shutil.copytree(d,q)
    shutil.copyfile(U/'layer/after/shangdi-info/street.py',q/'street.py')
    shutil.copyfile(A/'verified.json',q/'manifest.json')
    for md in ['UE','ue-proof','Cycles','review','hold','flow','structure','proof','empty','evidence']:
        old=SHOW/md/('structure' if md=='structure' else 'after')/'H01'
        if old.exists():shutil.copytree(old,SHOW/'drafts'/'corner-v1'/md/'H01')
s=(q/'street.py').read_text('utf8')
# Local setback under the pavement only. Keep the taper behind the standing car.
s=s.replace('    sec_roads = unary_union([','''    verge=Polygon([(x_east_center(y)+dx_e_out+offset,y) for y,offset in
                          [(13970.,-.01),(13980.8,-.01),(13980.8,2.88),(13979.9,3.28),(13970.,3.28)]])
    east_pocket=east_pocket.difference(verge)
    sec_roads = unary_union([''')
(d/'street.py').write_text(s,'utf8')
s=(q/'env_traffic.py').read_text('utf8')
s=s[:s.index('    # Roadside drop-off extends')]+'    # SC-F/R curbside post with two arms. Board position unchanged.\n'+s[s.index('    approach=root.child((-13015.23'):]
s=s.replace('mast=6.90','mast=.61')
i=s.index('    for k in range(7):',s.index('mast=.61'));j=s.index('    approach.box((-3.59',i)
s=s[:i]+'''    approach.cylinder((mast,0.,5.27),(-1.91,0.,6.18),.082,galv,12)
'''+s[j:]
s=s.replace('approach.box((.06,-.008,zz),(13.85,.15,.17),galv)','approach.cylinder((mast,0.,zz),(-6.77,0.,zz),.099,galv,16)')
(d/'env_traffic.py').write_text(s,'utf8')
s=(q/'context.py').read_text('utf8')
i=s.index('    # (a) West-of-Shichuang');j=s.index('    # (b) Recessed',i)
s=s[:i]+'''    # Four-view agreement SC / SI / SJ: wall, lawn, low planting, open parking apron.
    lawn=Polygon([(-13037.,14043.),(-13029.,14028.),(-13023.,14028.),(-13022.,14043.)]).difference(ctx_roads.buffer(3.9))
    _emit_ctx(root,lawn,.02,.17,park_lawn,north_band)
    edge=root.child((-13034.35-ox,14041.7-oy,.15),math.atan2(-14,6.15))
    for j in range(7):
        edge.box((j*2.,0.,.315),(1.996,.30,.63),pav_light)
        edge.box((j*2.,0.,.651),(1.982,.327,.055),rear_trim)
        edge.box((j*2.,1.07,.39),(1.98,1.12,.78),hedge)
    for j,(x,y) in enumerate([(-13030.1,14040.2),(-13028.5,14037.1),(-13026.7,14033.1)]):
        if ctx_roads.distance(Point(x,y))>4:
            evergreen_cypress(root.child((x-ox,y-oy,.17)),Random(9367+j),bark,pine_mats,height=(3.9,5.2,3.65)[j],radius=1.31)
    row=root.child((-13022.42-ox,14030.15-oy,.16),math.radians(24.0))
    for j in range(5):
        row.box((j*2.68,0.,0.),(.09,5.21,.014),inno_white)
        if j<4:row.box((j*2.68+1.34,-1.96,.046),(1.53,.174,.114),curb)
''' +s[j:]
i=s.index('    # Lobby bays of the low pavilion');j=s.index('    # Reverse view Q01',i)
s=s[:i]+s[j:]
(d/'context.py').write_text(s,'utf8')
s=(q/'joint.py').read_text('utf8')
i=s.index('    # Vertical corner frame')
s=s[:i]+'''    # Dark curved entrance vestibule. Leave two clear passages between the side leaves.
    revolving=sign.child((-.18,-.14,.455))
    revolving.cylinder((0,0,2.972),(0,0,3.19),1.67,slate,36)
    revolving.cylinder((0,0,3.19),(0,0,3.25),1.713,pearl,36)
    revolving.cylinder((0,0,.018),(0,0,2.995),.071,p['mullion_silver'],12)
    for i in range(32):
        if i in (6,7,8,9,22,23,24,25):continue
        panel=revolving.child((0,0,0),math.tau*(i+.5)/32)
        panel.box((1.52,0.,1.495),(.048,.302,2.94),p['podium_glass'])
        panel.box((1.546,-.151,1.497),(.033,.031,2.98),slate)
        for h in (.08,1.186,2.91):panel.box((1.547,0.,h),(.042,.305,.042),pearl)
    for i in range(3):
        leaf=revolving.child((0,0,0),math.tau*i/3+.335)
        leaf.box((.77,0,1.42),(1.385,.037,2.78),p['podium_glass'])
        leaf.box((.78,0.,1.152),(1.436,.094,.047),pearl)
    sign.box((-9.36,.29,2.45),(.51,4.77,4.19),p['honed'])
''' +s[i:]
(d/'joint.py').write_text(s,'utf8')

