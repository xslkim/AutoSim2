from r4 import *
def replace(text,a,b):
    assert text.count(a)==1,(a,text.count(a))
    return text.replace(a,b)
def put(job,fn,s):
    folder=src/job;folder.mkdir(parents=True,exist_ok=True)
    f=folder/(fn+'.py')
    compile(s,str(f),'exec')
    f.write_text(s,'utf8')
def original(job,f):return (U/'layer/after'/job/(f+'.py')).read_text('utf8')
def ten():
    job=JOBS['H03']
    s=original(job,'landmark')
    s=replace(s,"    p['tube']=ir.mat('HH_Detail_Tube'", """    p['clinker']=ir.mat('HH04_FiredBrick','#c16c43',kind='stone',rough=.69)
    p['rust']=ir.mat('HH04_DarkJoints','#80462e',kind='stone',rough=.74)
    p['oak']=ir.mat('HH04_Oak','#986039',rough=.55)
    p['porcelain']=ir.mat('HH04_GlazedFrame','#deded7',kind='metal',rough=.36,metal=.21)
    p['tube']=ir.mat('HH_Detail_Tube'""")
    start=s.index("            _retail(bay,w-.40,p,7+j")
    end=s.index("        # West-facing return",start)
    s=s[:start]+"""            # Q36-HE-F, Q26-HH-R. One blind bay and five shopfronts.
            if j==0:
                bay.box((0.,.20,2.32),(w,.55,4.36),p['clinker'])
                for n in range(20):
                    bay.box((0.,-.086,.28+n*.212),(w,.018,.012),p['rust'])
                for n in range(1,10):
                    bay.box((-w/2+n*w/10.,-.085,2.33),(.011,.016,4.27),p['rust'])
                for xx in (-1.09,1.09):
                    bay.box((xx,-.135,2.77),(1.95,.12,2.25),p['alcove'])
                    for dx in (-.97,0.,.97):
                        bay.box((xx+dx,-.22,2.77),(.075,.13,2.29),p['cream_trim'])
                    for m in range(17):
                        bay.box((xx,-.237,1.716+.131*m),(1.90,.132,.085),p['cream_trim'])
                bay.box((0.,-.51,.242),(w-.23,.95,.18),p['stone_light'])
                for n in range(4):
                    xx=(n-1.5)*1.245
                    bay.box((xx,-.52,.842),(1.17,.58,.98),p['porcelain'])
                    bay.cylinder((xx-.11,-.82,.83),(xx-.11,-.851,.83),.407,p['web'],24)
                    for dx in range(-6,7):
                        dy=math.sqrt(.39**2-(dx*.06)**2)
                        bay.box((xx-.11+dx*.06,-.875,.83),(.022,.029,dy*2),p['chalk'])
                    for dy in (-.28,-.14,.0,.14,.28):
                        bay.box((xx-.11,-.88,.83+dy),(2*math.sqrt(.39**2-dy**2),.021,.019),p['silk'])
                    bay.box((xx+.396,-.85,1.103),(.19,.055,.101),p['stone_mid'])
            else:
                setback=2.64 if j==4 else .08
                if j==4:
                    bay.box((0.,1.35,.173),(w,2.85,.056),p['limestone'])
                    bay.box((0.,1.25,3.605),(w,3.11,.14),p['graphite'])
                    for xx in (-w/2+.09,w/2-.09):
                        bay.box((xx,1.32,1.97),(.18,2.70,3.55),p['stone_mid'])
                        for y in (.43,1.23,2.03):
                            bay.box((xx,y,1.96),(.204,.033,3.53),p['silk'])
                    for x in (-1.48,0.,1.48):
                        bay.box((x,.96,3.51),(1.0,.099,.042),p['tube'])
                _retail(bay.child((0.,setback,0.)),w-.4,p,7+j,inner=1.69 if j==4 else 3.67)
                bay.box((0.,-.36,3.63),(w-.16,1.16,.145),p['silk'])
                bay.box((0.,-.66,4.078),(w-.15,.28,.79),p[['','red_fascia','dark_fascia','chalk','oak','graphite'][j]])
                # Muted bands and projecting dividers, no invented business names.
                for k in range(1,5):
                    bay.box((w*(-.5+.2*k),-.817,4.078),(.027,.034,.79),p['web'])
                for x in (-1.7,1.7):bay.box((x,-.69,3.535),(1.24,.09,.034),p['tube'])
            if j<2:
                _fin_grid(bay.child((-w/2.,0.,0.)),w,6,4.57,7.73,3,p)
                bay.box((0.,.75,6.145),(w,.28,3.16),p['inner'])
            elif j<4:
                bay.box((0.,.53,6.07),(w,.31,3.25),p['stone_mid'])
                for level in (4.98,7.26):
                    bay.box((0.,.07,level),(w,.54,.885),p['graphite'])
                for k in range(5):
                    x=(k-2)*w/5
                    bay.box((x,.14,6.12),(w/5-.078,.1,1.36),p['tint'])
                    bay.box((x-w/10,.016,6.12),(.076,.28,1.47),p['web'])
            else:
                bay.box((0.,.88,6.12),(w,.15,3.18),p['alcove'])
                for n in range(8):
                    bay.box((0.,-.347,4.56+.129*n),(w,.29,.119),p['oak' if n%3 else 'walnut'])
                for k in (-1,0,1):
                    bay.box((w*k/3,.11,6.49),(w/3-.08,.086,1.9),p['tint'])
                    bay.box((w*k/3-w/6,-.02,6.49),(.068,.16,1.98),p['silk'])
            for x in (-w/2,w/2):
                bay.box((x,-.052,2.34),(.175,.58,4.4),p['stone_mid'])
        mall.box((28.31,-.49,7.58),(11.63,.56,.33),p['porcelain'])
        mall.box((33.84,-.49,3.88),(.34,.56,7.51),p['porcelain'])
        mall.box((22.65,-.49,6.0),(.16,.56,3.12),p['porcelain'])
        mall.box((28.59,-.286,7.28),(10.23,.19,.072),p['web'])
"""+s[end:]
    s=replace(s,"    # The podium turns away", """    # The high east return has vertical steps visible from the gate (HT-R).
    for segment,(w,y0,length) in enumerate(((.42,.2,5.8),(.22,6.,4.8),(.075,10.8,5.1))):
        slab.box((34.+w/2,y0+length/2,23.5),(w,length,47.),p['masonry'])
        for level in range(13):
            z=1.76+level*3.62
            slab.box((34.01+w,y0+length/2,z+1.76),(.04,length,.047),p['stone_seam'])
            if segment==1:
                slab.box((34.02+w,y0+1.36,z),(.069,.86,2.36),p['window_dim'])
                slab.box((34.067+w,y0+1.36,z+.58),(.044,.88,.045),p['silk'])
    # The podium turns away""")
    put(job,'landmark',s)
    env=original(job,'env_traffic')
    env=replace(env,'scale=1.18+.07*(idx%4)','scale=1.38+.085*(idx%4)')
    env=replace(env,'    # 3. Opposite-Side (South) Commuter',"""    # HE-F/R: compact groups, deliberately broken opposite the pedestrian entries.
    for i,x in enumerate((154.8,155.75,156.7,159.55,160.49,161.43,162.37,166.72,167.67,168.62,174.15,175.12,176.09,187.1,188.11)):
        cycle(s10.child((x,13.87+(i%3)*.13,.15),1.22+.092*(i%4)),tm,tm[('ink','charcoal_car','pearl','blue')[i%4]],electric=(i%4!=0),rider=None)
    # 3. Opposite-Side (South) Commuter""")
    put(job,'env_traffic',env)
if __name__=='__main__':ten()

def info():
    job=JOBS['H01']
    s=original(job,'joint')
    s=replace(s,'    return p\n',"""    # Portal reveals at the junction of the glazed gallery and the white fascia.
    for n in range(20):
        x=.705+n*1.41
        west.box((x,-.032,4.796),(1.403,.61,.082),p['podium_seam'])
        west.box((x,-.237,4.703),(1.39,.065,.056),p['shadow'])
        if n%2==0:west.box((x,.09,4.69),(.69,.21,.023),p['light'])
        if n%5==0:
            west.box((x-.705,.17,4.515),(.69,.54,.276),p['pilotis_col'])
            for h in [1.05,2.18,3.31]:
                west.box((x-.705,.112,h),(.408,.406,.025),p['podium_seam'])
    # Mullions, gaskets and corner flashings stop before the entrance doors.
    for j in range(13):
        x=-8.58+j*1.43
        sign.box((x,-3.368,7.46),(.026,.045,4.79),p['podium_seam'])
        sign.box((x,-2.31,4.401),(.027,4.01,.065),p['podium_seam'])
    for j in range(5):
        sign.box((-7.66+j*1.93,-3.781,4.832),(1.81,.094,.066),p['bronze'])
    for n in range(10):
        x=-8.47+n*1.891
        sign.box((x,-2.7,.182),(1.885,3.88,.039),p['honed'])
        sign.box((x,-4.626,.196),(1.878,.041,.023),p['podium_seam'])
    # Vertical corner frame on the north glass drum, seen looking south from 4th St.
    for cx,cy,rad in [(-13006.04,14036.08,2.31),(-12970.3,14062.5,4.11)]:
        drum=target_scope.child((cx-ox,cy-oy,0.))
        for j in range(16):
            angle=math.tau*j/16.
            edge=drum.child((0,0,0),angle)
            edge.box((rad-.6,0.,4.22),(.096,.074,8.03),p['mullion_dark'])
            for k in range(n_floors):
                edge.box((rad+.008,0.,z0+(k+.5)*fh),(.074,.068,fh-.10),p['mullion_dark'])
        for k in range(n_floors):
            z=z0+k*fh
            drum.cylinder((0.,0.,z+.36),(0.,0.,z+.398),rad+.012,p['mullion_silver'],32)
        drum.cylinder((0,0,top+1.53),(0,0,top+1.76),rad-.17,p['cap'],32)
    return p
""".replace('n_floors','10'))
    # Different values on the shaded rear facade. No change to the front arc.
    s=replace(s,'    # Portal reveals',"""    # Portal reveals""")
    a=s.index('    for a,b,count in [(');b=s.index('    for cx,cy,r in [',a)
    s=s[:a]+"""    p['north_tile']=ir.mat('SC04_NorthClinker','#92564a',rough=.73)
"""+s[a:b].replace("p['terra_main']","p['north_tile']").replace("p['ribbon_glass']","p['northpane']")+s[b:]
    put(job,'joint',s)
    env=original(job,'env_traffic')
    env=replace(env,'    rail=root.child((-13023.38',"""    # SC-R: three stainless standards, behind the freestanding sign, no graphic.
    for j,px in enumerate((-1.61,0.,1.61)):
        h=14.85 if j==1 else 13.93
        gate.cylinder((px,.72,.01),(px,.72,.29),.203,garden_stone,12)
        gate.cylinder((px,.72,.29),(px,.72,h),.076,galv,12,r2=.041)
        gate.cylinder((px,.72,h),(px,.72,h+.112),.092,galv,12,r2=.044)
        gate.cylinder((px+.103,.719,1.18),(px+.07,.72,h-.26),.008,stone,5)
    for i in range(14):
        gate.box((-2.5+i*.39,-1.941,.105),(.36,.21,.17),garden_stone)
    rail=root.child((-13023.38""")
    put(job,'env_traffic',env)
    ctx=original(job,'context')
    ctx+="""
    # SI / N01-SJ reverse. Existing 4th Street context only, never loaded in the joint.
    # Crosswalk across the north arm, perpendicular to the direction of travel.
    def westpoint(y,v):return (x_west_center(y)+v, y+v*.450433)
    for v in (-8.05,-7.,-5.95,-4.9,-3.85,-2.8,-1.75,-.7,.35,1.4,2.45,3.5,4.55):
        a,b=westpoint(14054.0,v),westpoint(14057.72,v)
        strip=LineString([a,b]).buffer(.255,cap_style=2).intersection(ctx_roads)
        _emit_ctx_paint(root,strip,.004,paint_w,north_band)
    for yy in [14059.75,14060.29]:
        stripe=LineString([westpoint(yy,-8.9),westpoint(yy,5.1)]).buffer(.116,cap_style=2).intersection(ctx_roads)
        _emit_ctx_paint(root,stripe,.004,paint_w,north_band)
    for v in (-6.04,-2.77,.46,4.96):
        for y in range(14000,14032,8):
            b=min(14032.,y+(8. if v in (-6.04,4.96) else 4.5))
            line=LineString([(x_west_center(t)+v/W_COS,t) for t in (y,b)])
            _emit_ctx_paint(root,line.buffer(.063,cap_style=2),.0039,paint_w,north_band)
    # Existing median end and the outside of both carriageways, no new road.
    for i in range(37):
        y=14000.5+.882*i
        x=(x_east_center(y)+x_west_center(y))/2.
        span=abs(x_east_center(y)-x_west_center(y))-11.6
        cell=root.child((x-ox,y-oy,.862),math.radians(24))
        for j in range(7):
            cell.cylinder(((j-3)*span/7.,0.,-.23),((j-3)*span/7.,0.,.066+.035*((i+j)%4)),.69,hedge,7,r2=.42)
    for i,y in enumerate((14003.,14012.,14022.,14030.)):
        x=x_west_center(y)-10.41/W_COS
        if ctx_roads.distance(Point(x,y))>1.:
            winter_street_tree(root.child((x-ox,y-oy,.14)),Random(14031+i),bark,twig,scale=1.53+.12*(i%2),fine_branches=True,lime=inno_white)
    for j,(x,y) in enumerate([(-13037.75,14031.1),(-13034.8,14038.8),(-13029.5,14043.1),(-13019.8,14048.4),(-13011.5,14051.6)]):
        if ctx_roads.distance(Point(x,y))>1.1:
            winter_street_tree(root.child((x-ox,y-oy,.14)),Random(95710+j),bark,twig,scale=1.4+.083*(j%3),fine_branches=True,trunk_sides=12,lime=inno_white)
    for idx,(x,y,h) in enumerate([(-13032.,14044.4,6.8),(-13021.3,14047.45,5.5),(-13014.3,14050.2,6.8)]):
        if ctx_roads.distance(Point(x,y))>1.45:
            evergreen_cypress(root.child((x-ox,y-oy,.12)),Random(6980+idx),bark,pine_mats,height=h,radius=1.81)
"""
    put(job,'context',ctx)
if __name__=='__main__':info()

def refinements():
    job=JOBS['H03']
    f=src/job/'landmark.py';s=f.read_text('utf8')
    # Trim the courtyard corner in local space. Keep the tower's street-most corner over the podium.
    s=replace(s,'    poly = Polygon(osm_pts)\n    _emit_poly',"""    poly = Polygon(osm_pts)
    west_return=z_base==18. and osm_pts[0][1]<15660
    if west_return:
        def w(x,y):
            return (P10_0[0]+x*math.cos(YAW10)-y*math.sin(YAW10),
                    P10_0[1]+x*math.sin(YAW10)+y*math.cos(YAW10))
        # Correct the projected inner edge by stepping the deep return, not by translating the tower.
        poly=Polygon([w(15.59,50.09),w(13.54,32.2),w(42.3,31.28),w(42.3,23.6),
                      w(58.55,23.6),w(58.55,27.1),w(49.0,36.4),w(37.8,44.1),w(21.52,56.55)])
    _emit_poly""")
    s=replace(s,'        crown=poly.buffer(-1.3)',"""        crown=poly.buffer(-1.3)
        if west_return:
            step=crown.intersection(Polygon([w(5.,39.8),w(60.,39.8),w(60.,68.),w(5.,68.)]))
            _emit_poly(root,step,z_step,z_top-7.8,p['masonry'])
            for a,b in zip(step.exterior.coords,list(step.exterior.coords)[1:]):
                if not step.exterior.is_ccw:a,b=b,a
                length=math.dist(a,b)
                if length>1.:
                    surf=root.child((a[0]-ORIGIN[0],a[1]-ORIGIN[1],z_step),math.atan2(b[1]-a[1],b[0]-a[0]))
                    _window_wall(surf,length,3,3.86,max(2,round(length/1.82)),p)
            crown=crown.intersection(Polygon([w(5.,10.),w(60.,10.),w(60.,39.8),w(5.,39.8)]))""")
    s=replace(s,'    # The western storefront has glazed double doors facing the avenue.',"""    s10.box((18.42,20.94,2.52),(.34,.44,4.82),p['redtile'])
    s10.box((21.94,20.94,4.78),(7.34,.44,.37),p['redtile'])
    # The western storefront has glazed double doors facing the avenue.""")
    put(job,'landmark',s)
    job=JOBS['H01']
    s=(src/job/'context.py').read_text('utf8')
    s=replace(s,'    for yy in [14059.75,14060.29]:','    for yy in [14059.15]:')
    s=s.replace('westpoint(14054.0,v),westpoint(14057.72,v)','westpoint(14052.4,v),westpoint(14056.12,v)')
    s+="""
    # North median behind the crossing. Keep shrubs away from the carriageways.
    for i in range(28):
        y=14057.1+i*.656
        x=(x_east_center(y)+x_west_center(y))/2.
        m=root.child((x-ox,y-oy,.855),math.radians(24.0))
        for j in range(12):
            w=(j-5.5)*.658
            m.cylinder((w,0.,-.25),(w,0.,.13+.048*((i+2*j)%4)),.45,hedge,7,r2=.33)
    for j in range(6):
        t=-13096.+j*5.3
        y=14036.+.35*(t+13096.)
        if ctx_roads.distance(Point(t,y))>2.5:
            winter_street_tree(root.child((t-ox,y-oy,.13)),Random(48210+j),bark,twig,scale=1.46,fine_branches=True,lime=inno_white)
"""
    put(job,'context',s)
if __name__=='__main__':refinements()

