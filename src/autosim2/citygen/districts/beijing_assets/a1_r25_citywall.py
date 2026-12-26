"""R25. Re-clad the visible edges of distant office and factory blocks.

R04 P05b and R05 S07/S08 leave the western road axis open between low
buildings. S10 and S11 constrain the dominance of the station, dealership
and viaduct. The secondary silhouettes, floors and colours are inferred.
No source imagery or additional texture files are needed.

Inspection views: Avenue (east approach), NorthRoad and StreetFront
(south campus), Workday (southwest through the gap under the guideway).
"""
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r18_skyline import _Frame
from .roads_streetscape import RJ_BRG

_ID = "R25_Citywall"
_SEA, _BRONZE, _GREY = "r25_green_igu", "r23_bronze_igu", "r23_smoked_igu"
_STRIP = "r23_workshop_glass"
_DARK, _MID, _CAP = "portal_metal_dark", "r22_hans_flash", "metal_silver_clad"
_STONE, _WARM = "r16_basalt", "r16_limestone"


class _Face:
    """The positive transverse coordinate of a building is its first face."""
    def __init__(self, frame, side, length, width):
        # Travelling along each elevation, positive depth is always outside.
        self.frame = frame
        self.side = side
        self.span,self.radius = ((length,width*.5) if side%2==0 else (width,length*.5))

    def point(self, x, depth, z):
        y = self.radius+depth
        return self.frame.point(*((x,y),(-y,x),(-x,-y),(y,-x))[self.side],z)

    def box(self, x, d, z, l, w, h, mat):
        self.frame.mb.add_box(*self.point(x,d,z),l,w,h,mat,
                              bearing_deg=self.frame.bearing+90*self.side,
                              bottom=True,uv_scale_m=3.55)

    def glass(self, a, b, d, z, top, mat, floors, offset):
        """Map the procedural IGU sheet in physical bays instead of box UVs."""
        panes = max(2,round((b-a)/1.585))
        if mat==_STRIP:
            u,du,v,dv = offset/24,panes/24,0.,1.
        else:
            u,du,v,dv = offset/28,panes/28,(offset%11)/24,floors/24
        points = [self.point(x,d,h) for x,h in ((a,z),(b,z),(b,top),(a,top))]
        self.frame.mb.add_quad(*points,mat,uvs=((u,v),(u+du,v),(u+du,v+dv),(u,v+dv)))

    def facade(self, base, h, style, phase, cover=0.):
        """Two different depths meet in one narrow solid corner return."""
        left,right = -.5*self.span,.5*self.span
        n = max(4,round((h-base)/4.06))
        step = (h-base)/n
        trim = (_MID,_STONE,_CAP,_WARM)[style]
        glass = (_SEA,_GREY,_BRONZE,_GREY)[style]
        # A cover is needed on the older 1.65 m corner piers of the two
        # R&D blocks. The R06 distant boxes have no projecting bands.
        back = cover+.061
        front = back+.38
        split = self.span*((.174,-.211,.096,-.126)[style] if self.side%2 else
                           (-.223,.117,-.161,.164)[style])
        w = (1.36,2.61,1.17,2.03)[style]
        self.box(split,back*.47,base,w,back+1.09,h-base+.117,trim)
        for a,b,j in ((left+.15,split-w*.5,0),(split+w*.5,right-.15,1)):
            # A continuous glazed face on one side and a shorter projected
            # bank on the other. Reveal edges return all the way to the core.
            edge = front if j==(phase%2) else back
            for x in (a+.097,b-.097):
                self.box(x,edge*.49,base-.025,.211,edge+.11,h-base+.063,_DARK)
            light = _GREY if j and style==0 else glass
            self.glass(a+.18,b-.18,edge,base,h,light,n,phase*3+j*7)
            if style==1 and not j:
                # One bay of deeper, stone-faced mechanical strips.
                self.box(a+.86,edge+.061,base,1.12,.171,h-base,_MID)
            stride = ((3,4),(4,2),(2,3),(3,5))[style][j]
            for k in range(1+(phase+j)%stride,n,stride):
                t = base+step*k
                self.box(.5*(a+b),edge+.045,t-.491,b-a,.373,.497,trim)
                self.box(.5*(a+b),edge+.206,t-.582,b-a-.077,.144,.105,_DARK)
            # A recessed strip returning behind the projecting crown.
            crown = h-.013*(self.side%2)
            self.box(.5*(a+b),edge*.5,crown-.327,b-a+.061,edge+.36,.346,_DARK)
            self.box(.5*(a+b),edge*.5,crown+.019,b-a+.148,edge+.47,.221,trim)
        self.box(0.,back*.5,base-.42-.012*(self.side%2),self.span+.208,
                 back+.656,.437,_MID)
        return front


# (s, r, length, width, podium, height, bearing, visible faces, style,
# extra setback to clear projecting fins on the original shaft). Side 0 is
# +r, 1 is -s, 2 is -r, 3 is +s when the building is aligned with Rongjing.
_PLOTS = (
    (286,-64,50,28,5.916,52,58.3,(0,1),0,.934),
    (403,-55,37,53,4.578,40,58.3,(0,1),3,0.),
    (358,72,52,28,5.43,64,147.8,(0,1),1,0.),
    (219,373,53,30,4.57,56,58.3,(1,2),2,0.),
    (148,366,47,34,4.573,34,58.3,(2,3),0,0.),
    (-37,271,54,32,4.56,47,58.3,(2,3),1,0.),
    (-290,-67,60,39,4.576,34,58.3,(3,0),2,0.),
    (-196,-64,46,28,5.73,44,148.,(2,3),3,.94),
)


def _cladding(mb):
    for phase,(s,r,l,w,base,h,bearing,sides,style,cover) in enumerate(_PLOTS):
        f = _Frame(mb,s,r,bearing)
        for side in sides:
            wall = _Face(f,side,l,w)
            relief = wall.facade(base,h,style,phase+side,cover)
            # Wrap the exposed corners. The shared corner receives a
            # single projecting member so the returns do not z-fight.
            if side==sides[0]:
                wall.box(wall.span*.5,cover*.5,base-.041,.458+cover,.66+cover,h-base+.18,_MID)
            else:
                wall.box(-wall.span*.5,cover*.5,base-.039,.432+cover,.71+cover,h-base+.23,_MID)
        corner = _Face(f,sides[0],l,w)
        x = -.5*corner.span
        corner.box(x-relief*.33,relief*.31,base-.049,relief*1.51,relief*1.63,
                   h-base+.394,(_MID,_CAP,_DARK,_STONE)[style])
        # Raised cap over a setback ventilation bay. Keep clear of the
        # original penthouse and of the secondary wing of the older offices.
        if not cover:
            roof = h+(1. if s==358 else .79)
            f.plant(-.349*l,.165*w,roof,.181*l,.392*w,
                    (2.81,3.73,2.26,3.24)[style],_MID)
            for i in range(1+phase%3):
                f.box((i*.102-.35)*l,-.349*w,roof,.083*l,.152*w,
                      1.192+.522*i,_DARK)
        else:
            # The existing auxiliary shaft has an exposed printed cap.
            # The northeast lot carries a 4.14 m raised wing on the west.
            if s==286:
                f.box(-12.,1.4,56.124,25.36,26.03,.387,_MID)
                f.box(-12.,1.4,56.511,25.68,26.41,.162,_DARK)
                flank = _Face(f,1,l,w)
                flank.glass(-11.36,14.09,-.461,53.176,56.116,_GREY,1,8)
                front = _Face(f,0,l,w)
                front.glass(-24.475,.469,.331,53.176,56.123,_GREY,1,13)
                f.plant(-15.,2.32,56.673,11.75,7.51,1.773,_MID)
            else:
                f.plant(.371*l,-.212*w,h+1.15,.172*l,.258*w,2.118,_MID)


def _factory(mb):
    # StreetFront sees the short elevations of two low R06 campus buildings.
    # Leave the original doorway and canopy on the centre of the long face.
    for s,r,l,w,floors,side in ((46,153,47,26,4,3),(212,220,44,28,3,1)):
        f = _Frame(mb,s,r,RJ_BRG)
        roof = 5.26+(floors-1)*3.88
        for face in (side,2):
            wall = _Face(f,face,l,w)
            span = wall.span
            count = round(span/6.)
            for j in range(count):
                a = span*(j/count-.5)+(.63 if j==0 else .284)
                b = span*((j+1)/count-.5)-(.63 if j==count-1 else .284)
                if face==2 and a<5.63 and b>-5.63:
                    continue
                mid = .5*(a+b)
                wall.box(mid,-.222,.151,b-a,.551,.712,_STONE)
                wall.glass(a,b,-.178,.863,3.853,_STRIP,1,j+side)
                wall.box(mid,-.189,3.853,b-a,.586,.649,_WARM)
                wall.box(mid,-.087,.822,b-a+.035,.416,.085,_MID)
                wall.box(mid,-.08,2.99,b-a,.268,.096,_DARK)
                for x in (a,b,mid):
                    wall.box(x,-.169,.853,.106,.486,3.104,_MID)
            for j in range(floors-1):
                z = 4.9+j*3.88
                wall.box(0,.029,z+2.354,span-.298,.21,.086,_DARK)
                if face==side:
                    for t in (-.347,.152):
                        wall.box(t*span,.079,z+.092,.231,.717,3.66,_MID)
            wall.box(0,.218,roof-.232,span+.26,.16,.127,_MID)
        # Louver blades and a thin top flashing on the original lift core.
        f.box(-.19*l,.05*w,roof+2.462,.37*l+.294,.55*w+.336,.187,_MID)
        for j in range(5):
            f.box(-.19*l,-.225*w-.081,roof+.414+.329*j,.29*l,.216,.121,_DARK)
        f.box(-.19*l,-.225*w-.231,roof+.347,.041*l,.1,1.641,_CAP)


# Beyond the last low R09 sheds, outside the RJ pedestrian
# reserve (|r|<=22.295 m) and inside the R16 ground plane. Keep the axis open.
_BUFFER = ((-519.,-44.,37.,31.,9,3),(-548.,46.,38.,37.,6,1))


def _west(mb):
    for s,r,l,w,n,side in _BUFFER:
        f = _Frame(mb,s,r,RJ_BRG)
        # The end faces are stepped, the rear service walls mostly opaque.
        f.box(0,0,-.051,l+.21,w+.21,4.28,_STONE)
        spacing = 3.83 if side==3 else 4.04
        h = 4.229+n*spacing
        f.box(0,0,4.316,l-.47,w-.51,n*spacing-.082,_WARM)
        for j in range(n):
            z = 4.229+j*spacing
            f.box(0,0,z-.024,l,w,1.116,_MID if j in (0,n-1) else _WARM)
            for face in (3,0 if r<0 else 2):
                wall = _Face(f,face,l,w)
                edge = wall.span*.5
                wall.glass(-edge+.413,edge-.413,-.13,z+1.089,z+spacing,
                           _STRIP if side==1 else _SEA,1,j+face*7)
                if j in (2,5):
                    wall.box(0.,-.035,z+(.937 if face==3 else .921),wall.span+.07,.528,.166,_DARK)
        f.box(.18*l,0.,4.193,2.75,w+.63,h-3.76,_STONE)
        f.box(0.,0.,h,l+.449,w+.504,.432,_MID)
        f.plant(-.146*l,-.161*w,h+.432,.414*l,.448*w,2.65,_MID)
        f.box(.258*l,.194*w,h+.432,.26*l,.33*w,1.11,_DARK)


def finish_citywall(scene,folder):
    """Register one opaque mesh. Reuse existing generated window atlases."""
    if any(k["id"]==_ID for k in scene["custom_meshes"]):
        return
    mb = MeshBuilder(_ID)
    _cladding(mb)
    _factory(mb)
    _west(mb)
    mats = scene["materials"]
    mats[_SEA] = dict(mats[_GREY],texture_tint_linear=[1.26,1.03,.775],
                      metallic=.242,specular=.537)
    if set(mb.materials_used)-mats.keys():
        raise ValueError("R25 citywall material is not registered")
    path = f"meshes/{_ID}.obj"
    mb.export_obj(Path(folder)/path)
    scene["custom_meshes"].append(dict(id=_ID,obj_path=path,category="building",
                                      source="generated",materials=mb.materials_used))
    scene["buildings"].append(dict(id=_ID,mesh_id=_ID,kind="mesh",category="buildings",
                                   position_en_m=[0.,0.,0.],size_m=[1.,1.,1.],bearing_deg=90.,
                                   pitch_deg=0.,roll_deg=0.,material="concrete_light",cast_shadow=True,
                                   source="generated",tags=["office", "campus"],material_overrides={}))
    for key in ("r25_meshes","r09_import_normals","nanite_meshes"):
        scene.setdefault(key,[]).append(_ID)
