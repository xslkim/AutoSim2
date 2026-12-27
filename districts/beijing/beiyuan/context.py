"""Preview approach only. No inference of a direct connection to the Datun tile."""
from random import Random
from beijing_assets.foliage import summer_sophora


def build_context(ir,root):
    road=ir.mat("BY_X_road","#44474b",kind="asphalt",rough=.83)
    trim=ir.mat("BY_X_edge","#d4d3cf",rough=.54)
    web=ir.mat("BY_X_web","#898780",kind="concrete",rough=.79)
    stone=ir.mat("BY_X_wall","#b4a999",rough=.71)
    glass=ir.mat("BY_X_glass","#475a66",kind="facade_glass",rough=.21,metal=.27)
    bark=ir.mat("BY_X_bark","#53483d",rough=.88)
    leaf=[ir.mat(f"BY_X_leaf{i}",v,kind="leaf",rough=.87)
          for i,v in enumerate(("#566d2c","#748642","#536637"))]
    rng=Random(318)
    for lo,hi in ((-487.,-142.),(281.,362.)):
        ym=.5*(lo+hi)
        l=hi-lo
        root.box((18.,ym,-.126),(252.,l,.252),road)
        root.box((11.60,ym,9.19),(6.34,l,1.88),web)
        root.box((11.60,ym,10.18),(9.8,l,.4),stone)
        for x in (6.82,16.38):
            root.box((x,ym,10.76),(.12,l,.76),trim)
            root.box((x,ym,11.70),(.083,l,1.12),glass)
            root.box((x,ym,12.52),(.125,l,.52),trim)
            for k in range(int(l/3.)):
                root.box((x,lo+1.+k*3.,11.54),(.21,.17,2.37),trim)
        for y in range(int(lo)+19,int(hi),28):
            root.box((11.6,y,3.78),(2.25,2.55,7.56),stone)
            root.box((11.6,y,7.82),(4.46,2.71,.88),web)
        for y in range(int(lo)+6,int(hi)-5,17):
            for x in (-14.,17.):
                summer_sophora(root.child((x,y,0.)),rng,bark,bark,leaf,scale=1.04,distant=True)
    # Layered residential silhouettes at the turn in the street.
    for x,y,levels in ((-41.,304.,14),(-14.,348.,8),(42.,337.,13),
                       (-51.,-197.,7),(-72.,-272.,15),(-44.,-338.,10),
                       (-10.,-451.,21),(67.,-216.,15),(88.,-340.,19)):
        h=levels*3.22
        root.box((x,y,h*.5),(28.,26.,h),stone)
        root.box((x,y,h+.84),(20.,16.,1.7),web)
        sign=1 if y>0 else -1
        for k in range(levels):
            z=k*3.22+1.56
            root.box((x,y-13.*sign,z),(26.42,.17,1.72),glass)
            root.box((x+(14 if x<0 else -14),y,z),(.16,23.66,1.77),glass)
        for i in (-10.,-4.,4.,10.):
            root.box((x+i,y-13.28*sign,h*.5),(1.35,.59,h),trim)
