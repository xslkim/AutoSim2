"""Preview-only atmospheric depth north and south of the paired BRT shelters."""
from random import Random
from beijing_assets.foliage import summer_sophora


def build_context(ir,root):
    road=ir.mat("AN_X_road","#45474b",kind="asphalt",rough=.84)
    stone=ir.mat("AN_X_stone","#b3a795",kind="stone",rough=.65)
    clay=ir.mat("AN_X_clay","#986f5d",rough=.75)
    glass=ir.mat("AN_X_glass","#445764",kind="facade_glass",rough=.24,metal=.29)
    bark=ir.mat("AN_X_bark","#655445",rough=.8)
    leaf=[ir.mat("AN_X_leaf"+str(i),v,kind="leaf",rough=.8)
          for i,v in enumerate(("#52632e","#70833f","#536633"))]
    rng=Random(316)
    for s,lo,hi in ((1,335.,647.),(-1,145.,284.)):
        root.box((0.,s*(lo+hi)/2,-.12),(288.,hi-lo,.24),road)
        for sign in (-1,1):
            for y in range(int(lo)+12,int(hi)-12,27):
                summer_sophora(root.child((22.*sign,s*y,0.)),rng,bark,bark,leaf,
                               scale=rng.uniform(.95,1.44),distant=True)
            for k in range(int((hi-lo)/46)):
                x=sign*rng.uniform(49.,64.)
                y=s*(lo+24.+k*46.)
                h=rng.randrange(7,21)*3.
                root.box((x,y,h/2),(34.,31.,h),stone if k%3 else clay)
                root.box((x,y,h+1.2),(22.,16.,2.4),stone)
                for f in range(3,int(h),3):
                    root.box((x,y-15.56*s,f),(30.,.15,1.51),glass)
                    root.box((x-17.*sign,y,f),(.18,28.,1.66),glass)
                for j in (-10.,0.,10.):
                    root.box((x+j,y-15.73*s,h*.5),(1.7,.61,h),stone)
    for x,y,h in ((-51,679,23.),(-11,697,36.),(29,711,28.),(65,675,46.)):
        root.box((x,y,h*.5-.2),(34.,34.,h+.4),stone)
        for f in range(3,int(h),3):
            root.box((x,y-17.,f),(30.,.27,1.46),glass)
    root.box((0.,685.,-.22),(207.,76.,.42),road)
