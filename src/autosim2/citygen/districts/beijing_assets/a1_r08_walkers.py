"""Modular walking figures in metres. Local X forward, Y left, Z up.

All joints are in the neutral vertical pose. The driver offsets and rotates
each part about its own origin. No animation or world transforms are baked.
"""
from __future__ import annotations

from math import cos, sin, sqrt, tau

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r06_life import _Part, BLACK, INK, IVORY, NAVY, SKIN, STEEL

HAIR = "foyer_booth_burgundy"
TAN = "office_facade_warm"
LEATHER = "dark_wood"
WINE = "r05_moped_wine"


def _smooth(mb):
    """Shared OBJ normals over rounded surfaces, retaining hard folds."""
    source = mb._normals
    normals = []
    for faces in mb._faces_by_mat.values():
        at = {}
        for face in faces:
            for v, _, n in face:
                at.setdefault(mb._verts[v-1], []).append(source[n-1])
        memo = {}
        for i, face in enumerate(faces):
            new = []
            for v, t, n in face:
                x,y,z = source[n-1]
                p = mb._verts[v-1]
                ns = tuple((a,b,c) for a,b,c in at[p] if x*a+y*b+z*c > .59)
                if ns not in memo:
                    a,b,c = map(sum, zip(*ns))
                    d = sqrt(a*a+b*b+c*c)
                    normals.append((a/d,b/d,c/d))
                    memo[ns] = len(normals)
                new.append((v,t,memo[ns]))
            faces[i] = tuple(new)
    mb._normals = normals


def _head(p, style, detailed=False):
    # Tapered jaw, cheeks, temples and forehead. The nose projects from
    # the same skin surface as the face. The skull inclines slightly forward.
    hair = (BLACK,HAIR,BLACK)[style]
    if detailed:
        from .a1_r11_faces import add_head
        add_head(p,style)
    else:
        p.shell(SKIN,[(.477,0,0,.066,.061),(.549,.017,0,.053,.048),
                      (.632,.03,0,.055,.052)],16)
        rings = []
        for z,x,rx,ry,nose in (
            (.583,.087,.018,.019,0),(.589,.067,.044,.036,0),
            (.604,.046,.068,.055,.001),(.618,.038,.077,.063,.003),
            (.629,.037,.078,.067,.002),(.635,.033,.080,.070,.019),
            (.642,.029,.084,.072,.022),(.66,.025,.088,.074,.013),
            (.674,.024,.087,.074,.010),(.684,.024,.091,.074,.005),
            (.699,.023,.093,.075,.001),(.735,.019,.092,.076,0),
            (.767,.015,.083,.069,0),(.795,.014,.049,.051,0)):
            row=[]
            for i in range(32):
                t=tau*i/32
                c,s=cos(t),sin(t)
                cheek = .006 if .642<=z<=.66 else -.002 if z==.674 else 0
                x1=x+rx*c+nose*max(0,c)**80+cheek*max(0,c)**5*abs(s)*3
                row.append((x1,ry*s*(.96 if style==1 else 1),z))
            rings.append(row)
        p.mb.add_loft(rings,SKIN,cap_start=True,cap_end=True)
        for d in (-1,1):
            p.oval(SKIN,.013,.073*d,.651,.016,.011,.028,10)
            p.oval("warm_wood",.015,.082*d,.653,.007,.002,.014)
            p.link(hair,(.114,d*.014,.689),(.106,d*.036,.692),.0033,.004)
            p.link(hair,(.106,d*.036,.692),(.092,d*.052,.687),.004,.0014)
            p.link(LEATHER,(.111,d*.018,.669),(.099,d*.044,.672),.0028,.002)
            p.oval(HAIR,.106,d*.031,.668,.0036,.0044,.0047)
            p.link("brick_red_trim",(.118,0,.615),(.112,d*.019,.616),.0026,.0009)
    for d in (-1,1):
        if style==0:
            # Lightweight acetate spectacles, clear lens openings.
            rim=[(.118-.010*cos(t),d*(.032+.027*cos(t)),.667+.017*sin(t))
                 for t in (i*tau/12 for i in range(12))]
            for a,b in zip(rim,rim[1:]+rim[:1]):
                p.link(BLACK,a,b,.0018,n=5)
            p.link(BLACK,rim[0],(.006,d*.079,.677),.0024)
            p.link(BLACK,rim[6],(.129,0,.672),.0018)

    # Hairline runs down behind the ears. Swept part and nape vary by look.
    rows = [[] for _ in range(6)]
    for i in range(32):
        t=tau*i/32
        c,s=cos(t),sin(t)
        fringe=.717+.039*c + .009*sin(3*t+style)
        base = fringe if c>.48 else .645+.021*c
        if style==1 and c<.48:
            base=.536+.026*sin(5*t)
        for row,(z,x,rx,ry) in zip(rows,(
            (base,.016,.093,.077),
            (.726+.031*c,.014,.105,.085),
            (.768+.014*c,.013,.096,.081),
            (.795,.016,.077,.066),(.812,.009,.046,.044),
            (.818,.006,.016,.017))):
            if row is rows[0] and style!=1 and c<.48:
                x,rx,ry=.025,.094,.075
            if style==2 and row is not rows[0]:
                rx,ry,z=rx*.94,ry*.94,z-.007
            row.append((x+rx*c,ry*s,z))
    # Close the hairline against the skull without a flat cap across the face.
    rows.insert(0,[(x*.84,y*.81,z+.008) for x,y,z in rows[0]])
    p.mb.add_loft(rows,hair,cap_end=True)
    if style==1:
        p.oval(hair,-.064,.008,.59,.049,.073,.087,14)
    if style==2:
        p.shell(INK,[(.729,.014,0,.113,.091),(.75,.012,0,.111,.089),
                     (.782,.01,0,.091,.08),(.813,.006,0,.046,.047),
                     (.818,.006,0,.018,.018)],20)
        p.oval(INK,.108,0,.728,.069,.084,.007,16)


def _jacket(p, style, coat, width, detailed=False):
    trim=(INK,LEATHER,BLACK)[style]
    bottom=(-.047,-.071,-.022)[style]
    rows=[(bottom,-.002,.153,.197),(bottom+.018,-.002,.152,.197),
          (.062,-.004,.142,.192),(.162,.002,.117,.154),
          (.197,.003,.119,.154),(.293,.011,.127,.174),
          (.364,.010,.133,.184),(.431,.004,.122,.196),
          (.475,-.002,.096,.187),(.502,0,.084,.124),
          (.514,0,.074,.083)]
    p.shell(coat,[(z,x,0,r*width,w*width) for z,x,r,w in rows],20,.78)
    for a,b in zip(rows,rows[1:]):
        ends=[(x+r*width,0,z) for z,x,r,_ in (a,b)]
        p.link(trim,*ends,.004)
    p.shell(trim,[(.493,0,0,.109,.112),(.511,0,0,.094,.104),
                  (.532,.007,0,.083,.084)],16)
    for d in (-1,1):
        p.link(trim,(.098*width,d*.083,.134),(.067*width,d*.146,.06),.007)
        p.link(trim,(.056,d*.089,.496),(.138*width,0,.351),.021,.006)
    if style==0:
        # Backpack with a gathered lower pocket, zipper and shoulder straps.
        p.shell(BLACK,[(.034,-.176,0,.052,.105),(.056,-.185,0,.072,.145),
                       (.294,-.17,0,.079,.15),(.397,-.153,0,.071,.133),
                       (.443,-.143,0,.044,.094)],14,.58)
        p.shell(INK,[(.063,-.238,0,.031,.111),(.09,-.248,0,.04,.127),
                     (.211,-.241,0,.03,.124),(.225,-.232,0,.019,.104)],12,.53)
        p.box(-.278,0,.194,.007,.184,.008,BLACK)
        p.box(-.289,.076,.173,.006,.011,.028,STEEL)
        for d in (-1,1):
            strap=[(-.167,.104,.377),(-.05,.124,.494),(.025,.125,.508),
                   (.09,.122,.475),(.126,.109,.417),(.133,.096,.325),
                   (.113,.102,.255),(.086,.139,.186),(.057,.166,.131),
                   (-.032,.178,.136),(-.178,.129,.089)]
            for a,b in zip(strap,strap[1:]):
                p.link(BLACK,*[(x,d*y,z) for x,y,z in (a,b)],.021,n=8)
    elif style==1:
        p.shell(WINE,[(.457,.018,0,.107,.121),(.489,.014,0,.124,.127),
                      (.537,.01,0,.095,.105),(.556,.015,0,.079,.084)],18)
        p.shell(LEATHER,[(.137,.003,0,.116,.149),(.165,.003,0,.115,.146)],18)
        p.box(.116,0,.138,.008,.054,.026,"r05_road_fence")
        for k in range(4):
            p.oval(LEATHER,.114+k*.006,.032,.212+k*.052,.01,.009,.009)
    else:
        p.oval(coat,-.091,0,.425,.085,.147,.107,14)
        for d in (-1,1):
            p.link(IVORY,(.11,d*.052,.475),(.156,d*.057,.33),.0038)
            p.link(BLACK,(.156,d*.057,.33),(.156,d*.057,.31),.005)
    if style:
        # Sling sits over the back, inside the envelope of swinging sleeves.
        p.shell(trim,[(.037,-.137,-.05,.032,.095),(.051,-.149,-.05,.047,.116),
                      (.177,-.142,-.05,.047,.115),(.193,-.133,-.05,.03,.109)],12,.54)
        strap=[(-.154,.031,.17),(-.12,.09,.353),(-.054,.12,.473),(.012,.111,.51),
               (.088,.095,.474),(.132,.081,.409),(.145,.026,.345),
               (.134,-.035,.278),(.119,-.084,.217),(.079,-.139,.147),
               (.012,-.177,.129),(-.084,-.159,.117),(-.15,-.128,.11)]
        for a,b in zip(strap,strap[1:]):
            p.link(trim,*[(x*width,y*width,z) for x,y,z in (a,b)],.013,n=8)
        p.box(-.196,-.05,.142,.006,.192,.008,"r05_road_fence")
    _head(p,style,detailed)


def _arm(upper, lower, d, coat, width):
    # Both sleeve ends envelop the elbow so it stays covered in flexion.
    upper.shell(coat,[(z,x,d*y,rx*width,ry*width) for z,x,y,rx,ry in (
        (-.351,.004,.007,.024,.027),(-.321,0,.009,.057,.053),
        (-.297,-.003,.011,.062,.057),(-.277,.001,.011,.06,.054),
        (-.255,.003,.013,.065,.059),(-.186,0,.014,.066,.062),
        (-.091,.001,.013,.079,.069),(-.026,0,0,.079,.073),
        (.019,-.003,-.011,.067,.067),(.04,-.004,-.024,.043,.045),
        (.047,-.005,-.031,.018,.024))],14)
    lower.shell(coat,[(z,x,d*y,rx*width,ry*width) for z,x,y,rx,ry in (
        (-.245,.003,.022,.042,.04),(-.225,0,.024,.053,.046),
        (-.21,.004,.024,.05,.045),(-.19,.002,.021,.055,.05),
        (-.109,.005,.019,.063,.056),(-.039,0,.014,.065,.056),
        (-.012,-.003,.011,.061,.054),(.026,0,.008,.051,.048),
        (.045,0,.007,.027,.029))],14)
    lower.shell(INK,[(-.261,.002,d*.021,.039,.036),
                     (-.236,.002,d*.022,.046,.044)],12)
    lower.shell(SKIN,[(-.351,.006,d*.027,.031,.018),
                      (-.332,.003,d*.027,.042,.021),
                      (-.294,.005,d*.023,.041,.025),
                      (-.272,.003,d*.021,.033,.023),
                      (-.251,0,d*.021,.032,.026)],12)
    for i,tip in enumerate((-.394,-.411,-.414,-.406)):
        x=-.027+i*.021
        lower.shell(SKIN,[(tip,x+.005,d*.004,.006,.006),
                          (tip+.007,x+.004,d*.008,.008,.008),
                          (-.372,x,d*.023,.010,.01),
                          (-.335,x,d*.027,.012,.013)],8)
    lower.link(SKIN,(.032,d*.017,-.299),(.051,d*.001,-.333),.016,.013,8)
    lower.link(SKIN,(.051,d*.001,-.333),(.049,-d*.009,-.361),.013,.009,8)


def _leg(thigh, shin, shoe, d, pants, width, style):
    thigh.shell(pants,[(z,x,d*y,rx*width,ry*width) for z,x,y,rx,ry in (
        (-.49,.006,0,.028,.035),(-.465,.004,0,.053,.056),
        (-.44,.005,0,.066,.066),(-.406,.006,0,.071,.066),
        (-.389,.003,0,.072,.069),(-.373,.004,0,.067,.067),
        (-.328,.002,0,.08,.075),(-.224,-.003,0,.092,.084),
        (-.116,.001,-.006,.105,.086),(-.035,0,-.016,.105,.085),
        (.025,0,-.021,.102,.085),(.074,0,-.023,.083,.073))],16)
    shin.shell(pants,[(z,x,0,rx*width,ry*width) for z,x,rx,ry in (
        (-.416,.004,.057,.057),(-.39,.002,.059,.059),
        (-.376,-.006,.054,.054),(-.358,.002,.06,.059),
        (-.333,-.003,.056,.052),(-.266,-.005,.058,.054),
        (-.158,-.015,.073,.066),(-.102,-.012,.073,.067),
        (-.046,.001,.071,.065),(-.011,.004,.068,.067),
        (.023,.003,.059,.057),(.049,.005,.036,.032))],14)
    uppers=(IVORY,LEATHER,BLACK)[style]
    sole=BLACK if style==1 else IVORY
    shoe.shell(sole,[(-.078,.049,0,.115,.05),(-.069,.061,d*.002,.129,.056),
                     (-.055,.061,d*.002,.129,.057),(-.05,.058,0,.126,.055)],16,.65)
    shoe.shell(uppers,[(-.052,.06,0,.125,.055),(-.031,.059,0,.121,.054),
                        (-.021,.045,0,.113,.051),(-.013,.027,0,.092,.048),
                        (.024,.005,0,.066,.048),(.037,-.002,0,.054,.045)],16,.74)
    shoe.shell(INK,[(.026,0,0,.044,.039),(.084,0,0,.041,.038)],12)
    for i in range(4):
        x=.055+i*.013
        z=.031-i*.011
        shoe.link(INK if style==0 else IVORY,(x,.026,z-.006),(x,0,z),.0027)
        shoe.link(INK if style==0 else IVORY,(x,0,z),(x,-.026,z-.006),.0027)


def build_parts(style: int, detailed=False) -> dict[str, MeshBuilder]:
    """Return eleven unposed meshes for each of three commuter outfits."""
    if style not in (0,1,2):
        raise ValueError("Walker style must be 0, 1, or 2")
    coat,pants,width=((NAVY,BLACK,1.),(TAN,INK,.93),(IVORY,INK,1.055))[style]
    meshes={}

    def part(name):
        mb=MeshBuilder(f"a1_walker_{style}_{name}")
        meshes[name]=mb
        return _Part(mb,(0.,0.),0.,90.)

    _jacket(part("torso"),style,coat,width,detailed)
    for side,d in (("l",1),("r",-1)):
        _arm(part("upper_"+side),part("lower_"+side),d,coat,width)
        _leg(part("thigh_"+side),part("shin_"+side),part("shoe_"+side),
             d,pants,width,style)
    for mb in meshes.values():
        if detailed and SKIN in mb._faces_by_mat:
            mb._faces_by_mat["r11_skin"]=mb._faces_by_mat.pop(SKIN)
        _smooth(mb)
    return meshes
