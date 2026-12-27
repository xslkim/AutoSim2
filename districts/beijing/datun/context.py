"""Preview-only continuation beyond the Datun crossing."""
from random import Random
from beijing_assets.foliage import summer_sophora


def build_context(ir,root):
    rng=Random(307)
    stone=ir.mat("DT_X_stone","#b2aba3",rough=.61)
    web=ir.mat("DT_X_web","#a8a6a0",kind="concrete",rough=.79)
    dark=ir.mat("DT_X_shadow","#686c6e",rough=.79)
    glass=ir.mat("DT_X_glass","#475a69",kind="facade_glass",rough=.18,metal=.26)
    road=ir.mat("DT_X_road","#45484e",kind="asphalt",rough=.79)
    bark=ir.mat("DT_X_bark","#584638",rough=.83)
    leaf=[ir.mat("DT_X_leaf"+str(i),tone,kind="leaf",rough=.82)
          for i,tone in enumerate(("#52672d","#718636","#829846"))]
    for x1,x2 in ((-157.,-78.),(265.,646.)):
        root.box(((x1+x2)/2,36.,-.15),(x2-x1,257.,.30),road)
    for x,y,w,d,l in ((286,45,31,35,12),(313,-42,48,36,14),
                       (349,40,32,31,17),(388,-46,47,34,13),
                       (429,37,38,24,19),(479,-43,30,28,12),
                       (523,39,51,34,7),(588,3,38,54,10),(-104,43,36,40,14),
                       (-123,-39,35,33,21),(-117,5,36,21,6)):
        h=l*3.31
        root.box((x,y,h*.5),(w,d,h),stone)
        root.box((x,y,h+.5),(w+.3,d+.4,1.),web)
        sign=1 if x>0 else -1
        for level in range(l):
            z=level*3.31+1.76
            root.box((x-sign*w/2,y,z),(.143,d-.88,1.68),glass)
            root.box((x,y-(1 if y>0 else -1)*d/2,z),(w-.87,.15,1.61),glass)
        for j in range(-2,3):
            root.box((x-sign*(w*.5+.16),y+j*d*.177,h*.5),(1.,1.5,h),web)
    for x in (278.,305.,339.,377.,408.,442.,461.):
        for y in (-18.,22.):
            summer_sophora(root.child((x,y,0.)),rng,bark,bark,leaf,scale=1.31,distant=True)
    # Keep the flyover approach distinct from the over-street pedestrian route.
    for y0,y1 in ((-174.,-99.5),(212.,310.)):
        length=y1-y0
        mid=(y1+y0)/2
        root.box((70.,mid,-.16),(218.,length,.32),road)
        root.box((77.5,mid,9.29),(6.95,length,1.88),web)
        root.box((77.5,mid,10.15),(9.4,length,.40),web)
        for x in (72.88,82.12):
            root.box((x,mid,11.65),(.07,length,.072),dark)
            for j in range(int(length/3.)):
                root.box((x,y0+j*3.+1.,11.),(.11,.12,1.31),dark)
        for i in range(round(length/32)):
            y=y0+15.+i*32.
            root.box((77.5,y,4.),(2.12,1.82,8.),web)
            root.box((77.5,y,8.03),(6.,1.98,.69),dark)
