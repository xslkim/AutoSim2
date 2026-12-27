"""Estimated park edges at the horizon, only for independent previews."""
from random import Random
from beijing_assets import foliage


def build_context(ir,root):
    stone = ir.mat("OA_C_Stone","#807e77",kind="stone",rough=.84)
    bark = ir.mat("OA_C_Bark","#463b33",rough=.87)
    needles = tuple(ir.mat("OA_C_Needles%d"%i,c,kind="leaf",rough=.8)
                    for i,c in enumerate(("#293528","#405036","#51583b")))
    rng = Random(529)
    for xa,xb,ya,yb in ((-116.,-48.2,-555.,124.),(365.,547.,-555.,24.),
                        (-116.,547.,128.5,209.),(486.,547.,24.,128.5)):
        root.box(((xa+xb)*.5,(ya+yb)*.5,-.135),(xb-xa,yb-ya,.23),stone)
    for x,y in [(-52.,j) for j in (-436.,-422.,-397.,-389.,-379.)]+[(j,-354.) for j in (389.,401.,432.,447.)]:
        foliage.evergreen_cypress(root.child((x+rng.uniform(-1.,1.),y,-.02)),rng,
                                  bark,needles,height=rng.uniform(4.,8.),radius=1.7)
    glass = ir.mat("OA_C_Ribbon","#596673",kind="facade_glass",rough=.36)
    wall = ir.mat("OA_C_Wall","#b6b3a6",rough=.75)
    for x,y,n in ((509.,-378.,10),(510.,-323.,16),(511.,-268.,12),
                  (506.,-92.,6),(502.,-43.,7),(519.,13.,5),(-79.,-213.,4)):
        root.box((x,y,n*1.7-.02),(34.,41.,3.4*n),wall)
        for j in range(n):
            root.box((x,y,1.85+3.4*j),(34.22,41.2,1.96),glass)
