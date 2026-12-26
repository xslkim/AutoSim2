"""Han's Plaza in local street coordinates. Scenic dimensions, no image inputs."""
from math import cos, pi, sin


def add_a1_r07_mall(mb, xy, bearing, r09=False,r10=False):
    """Replace only the primary R05 podium. Retain R06 display cases."""
    silver = "metal_silver_clad"
    dark = "portal_metal_dark"
    gray = "office_facade_light"
    glass = "bj_podium_mall_teal"
    warm = "foyer_ceiling_warm"

    def box(s, r, z, l, w, h, mat, bottom=False, uv=4.):
        mb.add_box(*xy(s,r),z,l,w,h,mat,bearing_deg=bearing,
                   bottom=bottom,uv_scale_m=uv)

    if r09:
        from .a1_r09_storefront import add_storefront
        add_storefront(mb,xy,bearing,r10=r10)
    else:
        # Opaque core terminates at the R06 display case rear walls.
        box(60.35,59.65,0,61.5,33.5,4.66,"window_dark_glass")
        for i in range(8):
            box(30.92+60.16*i/7,41.55,.01,.85,.85,4.65,dark)
    box(61,59,4.65,65,37,.42,silver,True)
    if r09:
        from .a1_r09_curtain import add_upper
        add_upper(mb,xy,bearing)
    else:
        box(61,59,5.07,64,36,15.53,glass)
        box(61,59,20.6,64.1,36.1,.13,silver)
        # The front has a continuous flush grid and a projecting, taller atrium.
        box(44.4,40.38,4.92,30.8,1.72,15.88,glass,True)
        box(44.4,40.38,20.8,30.9,1.85,.14,silver)
        for lo,hi,r in ((29,59.8,39.52),(59.8,93.,41.)):
            count=round((hi-lo)/1.5)
            for i in range(count+1):
                box(lo+i*(hi-lo)/count,r-.035,5,.052,.09,15.61,silver)
            for i in range(1,10):
                box((lo+hi)/2,r-.041,5+1.56*i,hi-lo,.095,.049,silver)

        # Station-facing return, alternating pale solid cladding and long
        # smoked ribbon windows. Leave a glazed corner at the street.
        for i in range(12):
            y=48.25+i*2.5
            for z,h in ((5.08,1.25),(10.4,1.2),(15.65,4.94)):
                box(93.085,y,z,.23,2.48,h,gray)
            for z,h in ((6.33,4.07),(11.60,4.05)):
                if i in (4,5,9,10):
                    box(93.071,y,z,.225,2.477,h,gray)
                else:
                    box(93.06,y,z,.17,2.476,h,"curtain_wall_blue")
        for i in range(1,12):
            box(93.20,62,5+i*1.3,.044,30,.03,silver)
        for i in range(5):
            box(93.04,41+i*1.5,5,.10,.06,15.63,silver)
        for i in range(1,10):
            box(93.04,44,5+1.56*i,.10,6,.05,silver)
    # A vertical, deep six-sided badge, with its axis normal to the glass.
    def ring(r):
        return [(*xy(90.1+1.68*sin(i*pi/3),r),17.7+1.68*cos(i*pi/3))
                for i in range(6)]
    front,back=ring(40.47),ring(41.02)
    for i in range(6):
        mb.add_triangle((*xy(90.1,40.47),17.7),front[i],front[(i+1)%6],dark)
        mb.add_quad(front[i],back[i],back[(i+1)%6],front[(i+1)%6],dark)

    # Original abstract ribbon composition on a raised panoramic LED panel.
    box(44.4,39.15,14.74,27.4,.83,4.92,dark,True)
    box(44.4,38.71,14.92,27,.07,4.56,"car_paint_blue")
    for k,mat in enumerate(("yizhuang_pink_accent","cycle_amber",
                             "sign_channel_blue","cycle_teal")):
        def pt(i,delta):
            a=i/64
            z=17.2+1.01*sin(a*12+k*.72)+.55*cos(a*31+k)+delta
            return (*xy(30.98+a*26.84,38.65-k*.022),z)
        for i in range(64):
            width=.52-k*.116
            mb.add_quad(pt(i,0),pt(i+1,0),pt(i+1,width),pt(i,width),mat,flip=True)
    for i in range(1,6):
        box(30.9+4.5*i,38.56,14.92,.028,.04,4.56,dark)

    if not r09:
        # Main entry below the screen and a separate red portal to its east.
        for s,span,r,red in ((46.,14.,39.95,False),(71.,17.6,40.43,True)):
            rim="lantern_red" if red else silver
            box(s,r,3.62,span,2.47,.87 if red else .31,rim,True)
            box(s,r-1.14,3.56,span-.76,.075,.064,warm,True)
            for sign in (-1,1):
                box(s+sign*(span*.5-.43),r+.15,.14,.86,1.92,3.48,rim)
            if red:
                # The old arched pavilion left this stretch without R06 bays.
                box(72.52,42.25,.14,13.62,1.39,4.5,"window_dark_glass")
            for i in range(9):
                x=s-5.6+1.4*i
                box(x,r+.69,.14,.078,.105,3.48,silver)
                if i:
                    vertices=[(*xy(t,r+.691),h) for t,h in
                              ((x-1.4,.14),(x,.14),(x,3.56),(x-1.4,3.56))]
                    mb.add_quad(*vertices,"arch_glass_clear",flip=True)
                if i%2:
                    for d in (-.105,.105):
                        box(x+d,r+.6,.86,.045,.065,1.12,silver)
            box(s,r+.68,2.72,11.25,.14,.105,dark)
    # Forecourt and the lower glazed connector across the gap at tower T2.
    box(61,38.49,.015,63.8,7.4,.141,"plaza_granite_light",uv=2.)
    for x in (35.,56.,60.,84.):
        box(x,35.18,.156,.25,.25,.89,silver)
    if not r09:
        box(20.3,48.6,.025,17.4,9.6,4.3,"window_dark_glass")
    box(20.3,48.6,4.325,17.4,9.6,7.47,glass)
    for i in range(12):
        box(11.63+i*1.57,43.76,.18,.10,.18,11.62,silver)
    for z in (4.1,7.96,11.8):
        box(20.3,48.6,z,17.48,9.97,.175,silver,True)
