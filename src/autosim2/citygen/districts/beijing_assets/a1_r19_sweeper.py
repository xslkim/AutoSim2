"""Municipal cargo trike and worker in a fixed seated pose for the A1 frontage.

Metres in the R16 vehicle frame. Origin on the pavement halfway between the
axles, +X front, +Y left. The operator and equipment are part of one mesh.
"""
from __future__ import annotations

from math import cos, sin, tau
from pathlib import Path
from random import Random

import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from . import a1_r13_cycles as cy
from . import a1_r14_commuters as body
from . import a1_r16_rider as rider
from . import a1_r18_coats as clothes
from .a1_r08_walkers import _smooth
from .a1_r09_environment import share_smooth_vertices

MID="R19_Sweeper"
ORANGE,CUFF,TAPE="r19_orange","r19_cuff","r19_safety_tape"
BED,POST,STRIPE="r19_galvanised","r19_post","r19_band"
WIRE,OLIVE,BLUE="r19_wire","r19_frame","r19_bin"
RUBBER,SADDLE,STEEL=cy.TIRE,cy.VINYL,cy.ALLOY
TWIG=("r19_broom_grey","r19_broom_brown","r19_broom_tan")
AXLE=.835
HIP=(-.149,0.,.824)
TREAD=.317


def _bind(m):
    for key,rgb,metal,rough in (
        (BED,(.537,.515,.476),.57,.51),(POST,(.32,.329,.296),.53,.485),
        (STRIPE,(.72,.148,.124),.19,.382),(OLIVE,(.339,.369,.146),.3,.462),
        (WIRE,(.266,.253,.222),.54,.457),(BLUE,(.086,.204,.436),.038,.505),
        (TWIG[0],(.415,.381,.31),0.,.86),(TWIG[1],(.325,.265,.19),0.,.88),
        (TWIG[2],(.601,.508,.361),0.,.79)):
        m[key]=dict(m[cy.GRAPHITE],base_color=list(rgb),metallic=metal,roughness=rough)
    for key,tint in ((ORANGE,(1.51,.226,.035)),(CUFF,(.88,.115,.024)),
                     (TAPE,(1.35,1.336,.818))):
        m[key]=dict(m[body.cut.SNOW],texture_tint_linear=list(tint))
    m[TAPE].update(roughness=.374,specular=.51)


def _wheel(p,x,y,front):
    """Wire-laced wheels, drum hubs, steel rim lips and rolled fenders."""
    raw=MeshBuilder()
    q=rider._part(raw)
    h=.278 if front else .269
    rim=h-.051
    def hoop(mat,shape,n=48,arc=None):
        cy._hoop(q,0,h,shape,mat,n,arc)
    hoop(RUBBER,[(rim,-.029),(h-.024,-.035),(h-.007,-.024),(h,0.),
                 (h-.007,.024),(h-.024,.035),(rim,.029)])
    hoop(POST,[(rim+.004,-.028),(rim+.004,.028),(rim-.011,.023),(rim-.011,-.023)])
    for d in (-1,1):
        hoop(STEEL,[(rim-.002,.028*d),(rim-.006,.028*d),(rim-.007,.024*d)])
    q.link(POST,(0,-.052,h),(0,.052,h),.038,n=16)
    q.link(STEEL,(0,-.074,h),(0,.074,h),.013,n=10)
    if not front:
        q.link(cy.GRAPHITE,(0,-.032,h),(0,.032,h),.069,n=18)
    for i in range(32):
        t=i*tau/32
        d=(-1)**i
        a=t+.581*d
        cy._pipe(q,STEEL,[(.034*cos(a),.034*d,h+.034*sin(a)),
                          ((rim-.007)*cos(t),0.,h+(rim-.007)*sin(t))],.00158,4)
    r=h+.025
    hoop(OLIVE if front else POST,[(r-.015,-.051),(r,-.038),(r+.007,0),
         (r,.038),(r-.015,.051),(r-.023,.049),(r-.005,0),(r-.023,-.049)],
         31,(.38,2.89) if front else (-.026,3.19))
    body._append(p.mb,raw,(x,y,0.))


def _chassis(p):
    _wheel(p,AXLE,0.,True)
    for side in (-1,1):
        _wheel(p,-AXLE,.401*side,False)
    p.link(cy.GRAPHITE,(-AXLE,-.399,.269),(-AXLE,.399,.269),.034,n=12)
    p.link(POST,(-AXLE,-.123,.269),(-AXLE,.123,.269),.109,n=18)
    p.box(-.821,0.,.317,1.039,.56,.047,POST)
    for d in (-1,1):
        y=.239*d
        cy._pipe(p,POST,[(-1.302,y,.378),(-.504,y,.378),(-.308,y,.328),
                         (-.218,y,.278),(.377,y,.278),(.53,.074*d,.413)],.027,8)
        for k in range(3):
            cy._pipe(p,WIRE,[(-1.156+.048*k,y,.364),(-AXLE,y,.3-.012*k),
                             (-.514-.048*k,y,.364)],.012,6)
        p.link(POST,(-AXLE,.292*d,.269),(-.594,.264*d,.386),.033,.021,9)
        p.box(-.162,.247*d,.391,.285,.021,.225,BED)
        p.box(-.158,.259*d,.519,.268,.008,.026,POST)
        for i in range(3):
            p.box(-.242+i*.088,.255*d,.431,.028,.014,.042,WIRE)
        cy._pipe(p,OLIVE,[(AXLE,.066*d,.278),(.795,.065*d,.355),
                          (.727,.056*d,.567),(.649,.035*d,.769)],.021,10)
        p.link(STEEL,(AXLE,.064*d,.279),(.781,.064*d,.388),.024,n=10)
        p.link(WIRE,(AXLE,.061*d,.279),(.575,.045*d,.385),.006)
    p.box(-.157,0.,.37,.321,.478,.301,POST)
    p.box(.122,0.,.136,.227,.336,.147,BLUE)
    p.box(.122,0.,.168,.241,.355,.019,cy.GRAPHITE)
    p.box(.119,0.,TREAD-.029,.736,.455,.029,cy.GRAPHITE)
    for j in range(15):
        p.box(-.219+j*.046,0.,TREAD-.001,.018,.429,.001,RUBBER)
    p.shell(SADDLE,[(.633,-.156,0.,.119,.136),(.666,-.148,0.,.168,.204),
                    (.721,-.145,0.,.171,.201),(.749,-.152,0.,.158,.183)],24,.67)
    p.shell(cy.GRAPHITE,[(.697,-.147,0.,.173,.204),(.706,-.147,0.,.174,.206)],24,.68)
    cy._pipe(p,OLIVE,[(.322,0.,.267),(.498,0.,.31),(.546,0.,.42),(.61,0.,.72)],.046,10)
    p.link(OLIVE,(.675,0.,.616),(.603,0.,.915),.039,n=12)
    p.link(STEEL,(.605,0.,.879),(.538,0.,1.008),.019,n=10)
    for d in (-1,1):
        cy._pipe(p,STEEL,[(.538,0.,1.008),(.535,d*.11,1.013),
                          (.468,d*.17,1.023),(.378,d*.304,1.024)],.014,8)
        p.link(RUBBER,(.454,d*.187,1.023),(.373,d*.307,1.024),.022,n=10)
        cy._pipe(p,POST,[(.469,d*.168,1.02),(.508,d*.188,.99),(.46,d*.282,.986)],.008)
        cy._pipe(p,RUBBER,[(.49,d*.19,1.01),(.569,d*.163,.865),(.608,d*.047,.738),
                          (.683,d*.05,.563),(.81,d*.051,.289)],.004)
        cy._pipe(p,OLIVE,[(.613,.048*d,.792),(.724,.122*d,.627),(.95,.118*d,.622)],.013)
    # Rectangular front tub with a doubled rim, steel cradle and head lamp.
    p.shell(BLUE,[(.631,.838,0.,.126,.145),(.645,.837,0.,.134,.152),
                  (.832,.831,0.,.166,.184),(.843,.831,0.,.163,.182)],20,.42)
    p.shell("r13_ink",[(.843,.831,0.,.151,.173),(.844,.831,0.,.152,.172)],20,.42)
    p.shell(POST,[(.829,.831,0.,.168,.188),(.838,.831,0.,.169,.189)],20,.42)
    p.link(cy.GRAPHITE,(.967,0.,.733),(1.021,0.,.733),.056,n=16)
    p.link(cy.LENS,(1.022,0.,.733),(1.037,0.,.733),.049,.037,n=16)


def _cargo(p):
    # The wide shoulders of the bin clear the tops of both mudguards.
    p.box(-.846,0.,.378,1.017,.601,.222,BED)
    p.box(-.846,0.,.594,1.017,.889,.272,BED)
    p.box(-.846,0.,.803,1.023,.896,.066,STRIPE)
    p.box(-.846,0.,.869,1.033,.907,.023,POST)
    p.shell("r13_pearl",[(.889,-.846,0.,.52,.454),(.914,-.846,0.,.513,.451),
                        (.929,-.846,0.,.476,.434)],32,.25)
    for d in (-1,1):
        y=.445*d
        for x in (-.969,-.701):
            p.box(x,.396*d,.519,.031,.027,.079,POST)
        for z in (.598,.741,.799):
            p.box(-.846,y,z,1.02,.017,.018,POST)
        for x in (-1.33,-1.09,-.607,-.363):
            p.box(x,y,.614,.03,.023,.186,POST)
            for z in (.638,.766):
                p.link(STEEL,(x,y,z),(x,y+d*.016,z),.0065)
        for j in range(6):
            p.box(-1.254+j*.162,.45*d,.813,.071,.008,.043,"r13_pearl")
        for x in (-1.214,-.496):
            p.link(cy.HONEY,(x,y,.703),(x,y+d*.016,.703),.028,n=12)
        p.box(-1.371,.247*d,.45,.042,.103,.066,POST)
        p.box(-1.394,.247*d,.459,.014,.084,.047,cy.RED)
        cy._pipe(p,POST,[(-1.312,.389*d,.78),(-1.423,.399*d,.85),
                        (-1.696,.385*d,.957),(-1.752,.342*d,.89)],.011)
    # Rear collection sack. Gathered rim, puckered sides and two hanging loops.
    def ring(k,z,ox,a,b):
        row=[]
        for j in range(40):
            u=tau*j/40
            wr=.014*sin(9*u+.41*k)+.008*cos(14*u-1.23*k)
            def sign(v):
                return abs(v)**.55*(-1 if v<0 else 1)
            row.append((ox+(a+wr)*sign(cos(u)),(b+wr)*sign(sin(u)),
                        z+.011*cos(4*u+1.1*k)-.032*cos(u)))
        return row
    sack=[ring(i,*r) for i,r in enumerate(((.21,-1.505,.123,.278),(.25,-1.529,.156,.32),
          (.33,-1.53,.175,.346),(.51,-1.514,.17,.326),(.59,-1.516,.146,.335),
          (.71,-1.522,.171,.343),(.785,-1.523,.163,.352),(.806,-1.528,.182,.366)))]
    p.mb.add_loft(sack,"r13_ink",cap_start=True,cap_end=True)
    p.mb.add_loft([sack[6],sack[7],ring(8,.851,-1.523,.186,.367)],RUBBER)
    for d in (-1,1):
        cy._pipe(p,RUBBER,[(-1.679,.282*d,.789),(-1.701,.372*d,.969),
                       (-1.49,.381*d,.898),(-1.408,.322*d,.761)],.016)


def _tools(p):
    """Worn bamboo broom with a bound neck and a ragged spray of twigs."""
    rng=Random(190599)
    u=rng.uniform
    def pole(t):
        return -.393-1.346*t,.189-.317*t,.955+.057*t
    p.link(TWIG[2],pole(0.),pole(1.058),.018,.025,10)
    # Tie down the front end to the lid, as well as the rear rack.
    for k in (.114,.524):
        x,y,z=pole(k)
        p.box(x,y,.923,.087,.081,z-.938,POST)
        cy._pipe(p,RUBBER,[(x,y-.059,.924),(x,y-.03,z+.017),
                          (x,y,z+.023),(x,y+.03,z+.017),(x,y+.059,.924)],.0065,7)
    for j in range(8):
        a=.076+.126*j
        p.link(TWIG[1],pole(a),pole(a+.006),.022+j*.00052,n=9)
    for d in (-1,1):
        p.link(POST,(-1.386,-.092+.091*d,.847),(-1.401,-.083+.052*d,1.029),.009)
    p.link(WIRE,(-1.4,-.14,1.026),(-1.4,-.031,1.026),.012)
    p.link(TWIG[0],pole(.933),pole(1.06),.048,.103,16)
    for t,r in ((.94,.054),(.974,.073),(1.016,.089),(1.048,.105)):
        p.link(WIRE,pole(t),pole(t+.009),r,n=18)
    for j in range(153):
        a=j*2.39996
        scale=u(.63,1.06) if j%3 else u(.05,.66)
        dx=u(.372,.586)-.05*scale
        dy=.296*cos(a)*scale
        dz=.317*sin(a)*scale
        root=(-1.714,-.124+.048*cos(a)*scale,1.01+.054*sin(a)*scale)
        def tip(t):
            return (root[0]-dx*t,root[1]+dy*t-.072*t+.015*sin(a+t*6)*t,
                    root[2]+dz*t-.112*t*t+.014*cos(a*3.-t*9)*t)
        mat=rng.choice(TWIG)
        cy._pipe(p,mat,[root,tip(.33),tip(.69),tip(1.)],u(.004,.009),4)
        if j%2:
            for _ in range(2):
                x,y,z=tip(u(.84,1.04))
                p.link(mat,tip(.63),(x-u(.02,.074),y+u(-.061,.056),
                                      z+u(-.075,.054)),.004,.0018,3)
    # Dustpan and litter picker strapped across the cover.
    p.link(POST,(-1.407,.274,.982),(-.401,-.181,.954),.014,n=9)
    p.link(RUBBER,(-.566,-.107,.959),(-.401,-.181,.954),.021,n=9)
    p.box(-1.276,.251,.934,.309,.318,.011,POST)
    for d in (-1,1):
        p.box(-1.261,.251+d*.152,.941,.266,.009,.067,BED)
    p.box(-1.132,.251,.941,.014,.305,.067,BED)


def _cap(p):
    """Orange winter work cap with a soft peak, crown seams and adjuster."""
    def v(j,level):
        t=tau*j/48
        h,rx,ry,x=((.679,.089,.073,.015),(.678,.115,.095,.014),
                   (.695,.116,.097,.014),(.719,.118,.098,.014),
                   (.754,.115,.095,.011),(.789,.099,.088,.007),
                   (.808,.074,.066,.003),(.818,.044,.041,-.006),
                   (.821,.007,.007,-.009))[level]
        return x+cos(t)*rx,sin(t)*ry,h+(.049*cos(t)+.004*sin(t))*(1.-level/8.)**2
    for level in range(8):
        for j in range(48):
            p.mb.add_quad(v(j,level),v(j+1,level),v(j+1,level+1),v(j,level+1),
                          CUFF if level<=1 else ORANGE)
    p.oval(CUFF,-.009,0.,.821,.014,.014,.008,12)
    for j in range(0,48,8):
        cy._pipe(p,CUFF,[v(j,k) for k in range(2,9)],.0017,5)
    brim=[]
    for j in range(-12,13):
        t=j/12.
        x,y,z=v(j*.87,2)
        l=.067*(1.-t*t)+.008
        brim.append([(x-.005,y,z-.011),(x+l,y,z-.024-.01*t*t),
                     (x+l,y,z-.015-.01*t*t),(x-.003,y,z-.002)])
    p.mb.add_loft(brim,CUFF,cap_start=True,cap_end=True)
    cy._pipe(p,ORANGE,[r[2] for r in brim],.003,6)


def _bands(mb,key,bands):
    """Pick complete parallel fabric courses to give continuous sewn-in strips."""
    for face in mb._faces_by_mat.pop(key):
        h=min(mb._verts[v-1][2] for v,_,_ in face)
        mat=TAPE if any(lo<h<hi for lo,hi in bands) else ORANGE
        mb._faces_by_mat.setdefault(mat,[]).append(face)


def _worker(out,gear):
    parts=body._parts(2,neck_fit=True)
    # Rebuild the work jacket without commuter luggage or hoodie cords.
    trunk=MeshBuilder()
    p=rider._part(trunk)
    shell=body.cut._jacket(p,2,ORANGE,1.025)
    _bands(trunk,ORANGE,((.103,.141),(.355,.378)))
    for d in (-1,1):
        def stitch(j,z,offset):
            y=(.055+j*.012)*d
            return body.cut._front(shell,y,z)+offset,y,z
        for j in range(6):
            for lo,hi,mat,off in ((.256,.285,CUFF,.002),(.285,.307,CUFF,.002),
                                  (.303,.32,ORANGE,.006)):
                quad=(stitch(j,lo,off),stitch(j+1,lo,off),
                      stitch(j+1,hi,off),stitch(j,hi,off))
                trunk.add_quad(*(quad if d>0 else quad[::-1]),mat)
    # Set the outer yoke down on the sleeves and tuck the jacket hem forward
    # so the back clears the raised lip of the metal bin when seated.
    def tailor(points):
        x,y,z=points.T
        w=np.clip((z-.275)/.19,0.,1.)
        hem=np.clip((.116-z)/.13,0.,1.)
        z=z-.304*w*np.maximum(0.,abs(y)-.076)+.012*hem
        return np.stack((x+.022*hem,y*(1.-.073*w),z),axis=1)
    for key in list(trunk._faces_by_mat):
        clothes.tailor._surface(trunk,key,tailor)
    body._head(p,2,neck_fit=True)
    _cap(p)
    clothes._mask(p,clothes.MASK)
    _smooth(trunk)
    share_smooth_vertices(trunk)
    body._append(out,trunk,HIP,-5.)
    for suffix,d in (("_l",1),("_r",-1)):
        hip=(HIP[0],.094*d,HIP[2])
        knee=(.262+.017*d,.141*d,.769)
        ankle=(.136+.042*d,.131*d,TREAD+.078)
        thigh,shin=parts["thigh"+suffix],parts["shin"+suffix]
        _bands(thigh,body.cut.JEANS,())
        _bands(shin,body.cut.JEANS,((-.327,-.294),(-.265,-.222)))
        rider._pose_limb(out,thigh,hip,knee,.435)
        rider._pose_limb(out,shin,knee,ankle,.43)
        body._append(out,parts["shoe"+suffix],ankle)
        shoulder=(HIP[0]+.039,d*.204,HIP[2]+.451)
        elbow=(.111,.238,1.071) if d>0 else (-.109,-.252,.982)
        wrist=(.341,.217,1.026) if d>0 else (.006,-.245,.756)
        ua,fa=parts["upper"+suffix],parts["lower"+suffix]
        _bands(ua,body.cut.SNOW,((-.151,-.102),))
        _bands(fa,body.cut.SNOW,((-.102,-.071),))
        rider._pose_limb(out,ua,shoulder,elbow,.305)
        if d>0:
            for mat in ("r14_skin_2","r14_nail_2"):
                fa._faces_by_mat.pop(mat,None)
            rider._glove(gear,d,.418)
        else:
            glove=fa._faces_by_mat.setdefault(rider.GLOVE,[])
            for mat in ("r14_skin_2","r14_nail_2"):
                glove.extend(fa._faces_by_mat.pop(mat,[]))
        rider._pose_limb(out,fa,elbow,wrist,.257)


def _build():
    out=MeshBuilder(MID)
    equipment=MeshBuilder()
    p=rider._part(equipment)
    _chassis(p)
    _cargo(p)
    _tools(p)
    _worker(out,p)
    _smooth(equipment)
    share_smooth_vertices(equipment)
    body._append(out,equipment,(0.,0.,0.))
    share_smooth_vertices(out)
    return out


def finish_sweeper(scene,folder):
    """Register a single mesh. Actor placement belongs to the frontage pass."""
    if any(m["id"]==MID for m in scene["custom_meshes"]):
        return
    mats=scene["materials"]
    _bind(mats)
    mesh=_build()
    missing=set(mesh.materials_used)-mats.keys()
    if missing:
        raise ValueError(f"R19 sweeper requires the R18 clothing pass: {missing}")
    path=f"meshes/{MID}.obj"
    mesh.export_obj(Path(folder)/path)
    scene["custom_meshes"].append(dict(id=MID,obj_path=path,category="prop",
                                      materials=mesh.materials_used,source="generated"))
    for key in ("r19_meshes","r09_import_normals"):
        ids=scene.setdefault(key,[])
        if MID not in ids:
            ids.append(MID)
