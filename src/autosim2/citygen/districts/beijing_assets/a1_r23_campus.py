"""Street-facing elevations of the existing Rongjing and Hongda office plots.

S11 constrains the light workshop fascia and strip glazing. S08 supports a
low building beside the footbridge. The subdivisions, doors, services and
window treatments are visual estimates. Existing plot footprints, traffic,
mall, station, planting and the R18 tower penthouses remain unchanged.
"""
from pathlib import Path

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r11_showroom import HD_BRG, _xy as _hongda
from .a1_r16_frontage import (
    _Front, STONE, TILE, SILL, SMOKE, SEAM, EDGE, ALU, LIGHT, LINER, BLIND,
)
from .roads_streetscape import RJ_ORIGIN, RJ_BRG, _line_point

_COOL = "r23_smoked_igu"
_WARM = "r23_bronze_igu"
_RIBBON = "r23_workshop_glass"


class _Wall(_Front):
    """Work along a wall with the street on the right, including chamfers."""
    def __init__(self, parts, s, r, angle=0, *, hongda=False):
        super().__init__(parts, s, r, "north")
        if hongda:
            self.origin = _hongda(s, r)
            self.bearing = HD_BRG + angle
        else:
            self.origin = _line_point(RJ_ORIGIN, RJ_BRG, s, r)
            self.bearing = RJ_BRG + angle

    def p(self, t, d, z):
        return (*_line_point(self.origin, self.bearing, t, d), z)

    def box(self, t, d, z, l, w, h, mat, underside=False):
        self.m.add_box(*self.p(t, d, z), l, w, h, mat, bearing_deg=self.bearing,
                       bottom=underside, uv_scale_m=2.5)

    def lights(self, a, b, d, z, top, n, seed, mat):
        """One floor of exterior laminated glass, selected by room and floor."""
        u, v = (seed*7+seed//3) % 24, (seed*5+seed//7) % 24
        # R15 industrial sheet has 24 panes in one row, R22 has 28 x 24.
        if mat == _RIBBON:
            x, y, dx, dy = u/24, 0., n/24, 1.
        else:
            x, y, dx, dy = u/28, v/24, n/28, 1/24
        self.m.add_quad(self.p(a,d,z), self.p(b,d,z), self.p(b,d,top), self.p(a,d,top),
                        mat, uvs=((x,y), (x+dx,y), (x+dx,y+dy), (x,y+dy)))

    def screen(self, t, d, z, w, h):
        self.box(t, d, z, w, .128, h, SEAM, True)
        n = max(4, round(h/.21))
        for k in range(n):
            self.box(t, d+.085, z+h*(k+.3)/n, w-.07, .149, .065, EDGE, True)
        for k in (-1, 1):
            self.box(t+k*w*.26, d+.126, z, .061, .088, h-.015, SEAM)

    def shop(self, a, b, cap, seed, *, entry=False, d=0., canopy=0.):
        """Shallow lobby, split doors, bulkhead, frames and inner fittings.

        d is the plane of the existing wall behind the fit-out. The strip at
        the sill is solid all the way back to that wall, including at doors.
        """
        c, w = .5*(a+b), b-a
        n = 4 if entry else max(2, round(w/1.42))
        low = .18 if entry else (.51 if seed % 2 else .74)
        top = cap-.46
        transom = min(2.96, top-.54)
        depth = d+(.365 if entry else .51)
        box = self.box
        box(c,d+.253,-.035,w,.585,low+.035,SILL)
        box(c,d+.285,top,w,.631,cap-top,SEAM,True)
        self.pane(a,b,d+.609,top+.05,cap-.017,STONE if seed%3 else SILL)
        box(c,d+.553,top-.057,w-.32,.076,.052,LIGHT,True)
        for x in (a+.073,b-.073):
            box(x,d+.26,low,.145,.612,top-low+.013,EDGE)
        q = (w-.28)/n
        for i in range(n):
            x = a+.14+i*q
            t = x+q*.5
            door = entry and i in (1,2)
            front = depth+.063 if door else depth
            self.pane(x,x+q,d+.023,low,top,LINER if (i+seed)%3 else SMOKE)
            if not entry:
                drop = (.52,1.39,.78,1.67)[(seed+i//2)%4]
                if (seed+i)%5 < 3:
                    box(t,d+.138,transom-drop,q-.069,.035,drop,BLIND)
                    box(t,d+.156,transom-drop,q-.066,.065,.059,ALU)
                else:
                    box(t,d+.172,low,q*.66,.251,.68,STONE)
                    box(t,d+.172,low+.68,q*.73,.288,.05,EDGE)
            self.pane(x+.022,x+q-.022,front,low,transom)
            self.pane(x+.022,x+q-.022,depth,transom+.075,top)
            if i:
                box(x,depth,low,.069,.156,top-low+.016,SEAM)
                box(x,depth+.085,low,.036,.024,top-low+.026,ALU)
            if entry:
                box(t,front+.024,1.306,q-.075,.034,.053,ALU)
                box(t,front+.021,low,q-.06,.074,.157,EDGE)
            if door:
                grip = c+(-.144 if i==1 else .144)
                box(grip,front+.128,.852,.043,.049,1.09,ALU)
                for h in (.923,1.84):
                    box(grip,front+.064,h,.036,.129,.04,EDGE)
        box(c,depth,transom,w-.17,.193,.075,SEAM,True)
        if canopy:
            box(c,d+canopy*.49,3.54,w+.92,canopy,.21,SEAM,True)
            box(c,d+canopy,3.602,w+.94,.074,.175,ALU,True)
            for side in (-1,1):
                box(c+side*.248*w,d+.7*canopy,3.494,.4*w,.093,.048,LIGHT,True)
                box(c+side*.411*w,d+.5*canopy,3.436,.126,.918*canopy,.111,EDGE,True)


def _low_office(parts):
    """R06 low block between the chamfered tower and the footbridge."""
    # The original 17 x 32 m plinth steps in by 0.50 m above 4.535 m.
    for wall, span, count, front in (
        (_Wall(parts,54.,-28.),17.,3,True),
        (_Wall(parts,45.5,-44.,90),32.,6,False),
        (_Wall(parts,62.5,-44.,-90),32.,6,False),
    ):
        step = span/count
        for i in range(count):
            center = (i+.5)*step-span*.5
            entry = front and i==1
            wall.shop(center-step*.5+.36, center+step*.5-.36, 4.486, i+2,
                      entry=entry, canopy=2.73 if entry else 0.)
        for j in range(count+1):
            x = (span-.675)*(j/count-.5)
            wall.box(x,.29,-.027,.66,.693,4.56 if front else 4.58,STONE)
            wall.box(x,.316,-.031,.682,.714,.582 if front else .573,SILL)
        wall.box(0.,.024,4.498 if front else 4.51,span+.23,1.227,.126,EDGE,True)
        # The old grid is painted on. Span its openings with continuous
        # insulating glass strips, backed stone panels and metal returns.
        half = .5*span-.532
        for row in range(2):
            z = 4.59+row*3.69
            wall.pane(-half,half,-.454,z,z+3.689,STONE)
            wall.lights(-half+.39,half-.39,-.401,z+.314,z+2.867,
                        count*4,11*row+count,_RIBBON)
            for k in range(2*count+1):
                x = (half-.39)*(k/count-1)
                wall.box(x,-.361,z+.31,.09,.326,2.57,EDGE)
            wall.box(0.,-.296,z+.227,half*2-.47,.482,.092,ALU,True)
            wall.box(0.,-.241,z+2.864,half*2-.33,.564,.164,SEAM,True)
        wall.box(0.,-.266,12.494 if front else 12.48,span-.45,.184,.173,EDGE,True)
    # Wrap the existing penthouse, rather than stacking a second on top.
    roof = _Wall(parts,56.24,-44.)
    roof.box(0,0,15.177,8.05,17.15,.174,EDGE,True)
    roof.screen(0,8.394,13.022,5.82,1.78)
    for i in range(3):
        _Wall(parts,52.4,-44.,90).screen(4.74*i-4.74,.035,13.06,4.18,1.72)
    for r in (-4.,0.,4.):
        roof.box(-6.03,r,12.776,2.16,2.64,.24,SILL)
        roof.box(-6.03,r,13.016,1.77,2.33,.828,ALU)
        roof.box(-6.03,r,13.844,1.52,1.923,.081,SEAM)


def _chamfer(parts):
    # The tower footprint has 3.40 m corner cuts and no fenestration below
    # the white branching ribs. Keep all parts below the 6.40 m reveal.
    for face, width, count in (
        (_Wall(parts,22.,-49.),29.2,5),
        (_Wall(parts,40.,-64.,-90),23.2,4),
        (_Wall(parts,4.,-64.,90),23.2,4),
        (_Wall(parts,38.3,-50.7,-45),4.8083,1),
        (_Wall(parts,5.7,-50.7,45),4.8083,1),
    ):
        step = width/count
        for i in range(count):
            x = step*(i+.5)-width*.5
            gate = count==5 and i==2
            face.shop(x-step*.5+.211,x+step*.5-.211,4.797,i+6,
                      entry=gate,canopy=3.04 if gate else 0.)
            face.lights(x-step*.5+.16,x+step*.5-.16,.077,4.824,6.216,4,i+17,_COOL)
        face.box(0,.185,6.201 if count==1 else 6.214,width+.08,.479,.162,EDGE,True)
        for j in range(count+1):
            x = (width-.32)*(j/count-.5)
            face.box(x,.249,-.018,.311,.591,6.248 if count==1 else 6.235,SILL)
            face.box(x,.556,.422,.086,.073,5.77,ALU)


def _tower(parts, s, r, h, handed):
    """Keep the 7 x 4 pier spacing and 12 m structural belts of buildings.py."""
    # R16 fitted out the long street frontage. Here we turn that frontage
    # onto each previously blind return, keeping both existing cornices.
    for sign in (-1,1):
        side = _Wall(parts,s+sign*24.4,r,-sign*90)
        for j in range(5):
            t = (j-2)*5.94
            entry = sign!=handed and j==2
            side.shop(t-2.671,t+2.671,4.568,j+3,d=-.5,entry=entry,
                      canopy=2.883 if entry else 0.)
            for k,(low,high) in enumerate(((5.388,8.04),(9.602,12.128),(14.102,16.064))):
                if j==1 and sign!=handed and k!=2:
                    side.screen(t,.037,low,4.703,high-low)
                    continue
                side.lights(t-2.431,t+2.431,.048,low,high,4,7*j+3*k+sign,_WARM)
                for shift in (-2.43,0.,2.43):
                    side.box(t+shift,.068,low,.107,.206,high-low,EDGE)
                side.box(t,.101,low-.095,5.027,.392,.102,ALU,True)
                side.box(t,.117,high,5.067,.397,.14,SEAM,True)
        for i in range(6):
            side.box((i-2.5)*5.94,-.21,-.012,.513,.688,4.603,TILE)
        side.box(0.,.053,4.582,31.58,.415,.149,SEAM,True)
        side.box(0.,.279,12.751,32.823,.113,.261,EDGE,True)
    # The deep grey building behind the bridge uses light piers with slim
    # bronze jambs. Its companion has taller blue-grey lights, paired at
    # the corners, and wider opaque panels around the service bays.
    for wall, span, bays in (
        (_Wall(parts,s,r+14.),44.,7),
        (_Wall(parts,s-22.,r,90),28.,4),
        (_Wall(parts,s+22.,r,-90),28.,4),
    ):
        for j in range(bays):
            outer = j==0 or j==bays-1
            a = span*(j/bays-.5)+(.747 if j==0 else .371)
            b = span*((j+1)/bays-.5)-(.747 if j==bays-1 else .371)
            jamb = .168 if handed<0 else .311
            # Floor openings are grouped by the original 3-floor reveals.
            for k in range(12):
                bottom = 17.2+4*k
                floor = bottom+(.547 if k%3==0 else .024)
                top = min(bottom+3.99,h-.801)
                wall.pane(a,b,.041,floor,top,SILL if handed<0 and outer else STONE)
                sill = bottom+(.851 if handed<0 or outer else 1.192)
                lintel = min(bottom+3.705,top-.096)
                wall.lights(a+jamb,b-jamb,.081,sill,lintel,4,
                            k*7+j+(4 if handed<0 else 1),_COOL if handed<0 else _WARM)
                if k<4 or outer or k%3==0:
                    wall.box((a+b)*.5,.12,sill-.066,b-a-.099,.298,.082,EDGE,True)
                if (k+j)%3==0 or outer:
                    wall.box((a+b)*.5,.126,sill,.066,.163,lintel-sill,SEAM)
            if h>66:
                wall.pane(a,b,.047,65.766,h-.71,SILL)
            for k in range(4):
                low = 17.745+k*12
                for x in (a+.066,b-.066):
                    wall.box(x,.104,low,.119,.24,min(11.44,h-.737-low),EDGE)
        for z in (29.2,41.2,53.2):
            wall.box(0.,.271,z+.027,span-.07,.079,.126,SEAM,True)
        if handed>0:
            wall.box(0.,.257,65.241,span-.073,.099,.226,EDGE,True)


def _corner(parts):
    """The independent louvred office seen across the road in drive 336-432."""
    # Keep the R06 fascia, shop transoms and existing corner marquee.
    # The eight storefronts sit just outside the sill between the piers.
    street = _Wall(parts,-74.,40.4,180)
    for i in range(8):
        x = (i-3.5)*5.712
        street.shop(x-2.334,x+2.334,4.591,i+4,d=-.93,entry=i==4)
    turn = _Wall(parts,-50.2,56.,-90)
    for i in range(5):
        x = (i-2)*5.9904
        turn.shop(x-2.438,x+2.438,4.817,i+1,d=-1.15,entry=i==3,
                  canopy=3.311 if i==3 else 0.)
    for face, span, count in ((street,47.6,16),(turn,31.2,10)):
        for i in range(count):
            a = span*.98*(i/count-.5)
            b = a+span*.98/count
            for row in range(3):
                z = 5.52+row*3.625
                face.lights(a+.119,b-.119,.068,z+.162,z+3.187,2,i+5*row+3,_COOL)
        face.box(0,.137,4.931 if face is street else 4.92,span+.15,.662,.189,EDGE,True)
    # Small plant screen under the louvred wing's silhouette.
    roof = _Wall(parts,-72.,57.2)
    roof.box(3.,0.,58.879,10.18,9.2,1.88,EDGE)
    roof.box(3.,0.,60.759,10.59,9.58,.21,ALU,True)
    _Wall(parts,-63.91,57.2,-90).screen(0,.023,59.16,7.633,1.326)
    _Wall(parts,-69.,52.6,180).screen(0,.023,59.19,8.14,1.274)


def _workshop(parts):
    """S11. Fold the showroom clerestory around onto the low service hall."""
    # R11 gallery ends on d=-31.11. Its short, previously opaque return at
    # t=-45.20 overlooks the parked vehicles and needs no extra doorway.
    end = _Wall(parts,-45.2,-27.915,90,hongda=True)
    for z, top in ((.892,4.35),(5.844,7.788)):
        end.lights(-2.802,2.802,.057,z,top,5,8,_RIBBON)
        for j in range(6):
            end.box((j-2.5)*1.12,.127,z,.078,.259,top-z,ALU)
        end.box(0,.088,z-.102,5.83,.315,.111,EDGE,True)
        end.box(0,.093,top,5.86,.324,.105,SEAM,True)
    end.box(0,.012,.11,6.02,.166,.516,SILL)
    end.box(0,.42,4.649,6.08,.901,.152,ALU,True)
    end.box(0,.776,4.58,4.89,.115,.075,LIGHT,True)
    # Tight, warm-grey flashings trace the existing workshop rim and each
    # glazed gallery. Leave the sign pylons, service yard and fence intact.
    for a,b,d in ((-112.45,-92.03,-30.91),(-92.03,-70.21,-30.06),
                  (-70.21,-46.12,-31.91),(-45.2,-25.18,-24.81)):
        side = _Wall(parts,.5*(a+b),d,hongda=True)
        w = b-a
        side.box(0,.213,8.142 if a>-46 else 8.319,w-.088,.391,.168,SEAM,True)
        side.box(0,.31,8.912,w-.034,.381,.116,EDGE,True)
        if a < -46:
            for j in range(1,8):
                side.box(w*(j/8-.5),.301,5.505,.037,.091,.788,EDGE)
    roof = _Wall(parts,-35.19,-39.89,hongda=True)
    roof.box(-1.81,2.3,9.854,8.27,5.228,1.518,EDGE)
    roof.box(-1.81,2.3,11.372,8.524,5.457,.13,ALU,True)
    roof.screen(-1.81,4.932,10.051,6.846,1.088)
    _Wall(parts,-41.135,-37.59,90,hongda=True).screen(0.,.023,10.069,4.187,1.053)


def finish_campus(scene, folder):
    """Append opaque facade details and separately imported translucent glass."""
    opaque = MeshBuilder("R23_Campus")
    glass = MeshBuilder("R23_CampusGlass")
    if any(item["id"] == opaque.name for item in scene["custom_meshes"]):
        return
    parts = opaque, glass
    _low_office(parts)
    _chamfer(parts)
    _tower(parts,94.,-62.,68.,1)
    _tower(parts,-48.,-60.,66.,-1)
    _corner(parts)
    _workshop(parts)

    mats = scene["materials"]
    for key, tint, specular in ((_COOL,[1.22,.862,.692],.574),
                                (_WARM,[1.56,.927,.651],.496)):
        mats[key] = dict(mats["r22_hans_sky"], texture_tint_linear=tint,
                         metallic=.286, specular=specular)
    mats[_RIBBON] = dict(mats["bj_office_window_glass"], uv_scale=[1.,1.],
                         texture_tint_linear=[1.46,1.07,.852])
    for mb in parts:
        if len(mb.materials_used)>60 or set(mb.materials_used)-mats.keys():
            raise ValueError(f"Unbound campus materials for {mb.name}")
        path = f"meshes/{mb.name}.obj"
        mb.export_obj(Path(folder)/path)
        scene["custom_meshes"].append(dict(id=mb.name, obj_path=path, category="building",
                                          materials=mb.materials_used, source="generated"))
        scene["props"].append(dict(id=mb.name, mesh_id=mb.name, category="props",
                                   kind="mesh", bearing_deg=90., position_en_m=[0.,0.,0.],
                                   source="generated", cast_shadow=mb is opaque))
        scene.setdefault("r23_meshes",[]).append(mb.name)
        scene.setdefault("r09_import_normals",[]).append(mb.name)
    scene.setdefault("nanite_meshes",[]).append(opaque.name)
