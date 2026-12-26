"""West base of the second Han's Plaza tower, seen across Rongjing Street.

The setback and screen proportions are scenic estimates. The lobby, reading
room and setback office wing are original infill. No street-view imagery is
sampled at generation time.
"""
from collections import Counter
from math import pi, sin
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r09_storefront import _Face, DARK, STEEL, SILVER, WOOD, BRASS, STRIP, PALE
from .a1_r11_shelter import _text
from .a1_r13_mall import _panel, _retain, _xy, COAT, EDGE, IGU, SEAM
from .roads_streetscape import RJ_BRG


MALL, PODIUM, GLASS = "R14_Hans", "R31_Podium", "R31_PodiumGlass"
FLASH, METAL = "r22_hans_flash", "r22_hans_aluminium"
SMOKE, SPANDREL = "r22_hans_reveal", "r22_hans_strip"
STONE, SLATE, TILE = "r16_limestone", "r16_basalt", "r15_flame_granite"
LINE, LIGHT, SHADE = "r09_mall_line", "r09_mall_opal", "r09_mall_shade"
WALNUT, CLEAR = "dark_wood", "arch_glass_clear"
SIGN, ART = "r31_office", "r31_reading"
WEST, FRONT = -16.94, 46.12
LEVELS = ((4.441, 8.09), (8.241, 11.78))


def _open_base(root, source):
    """Only remove the original solid box and 22 bars. Preserve all slabs."""
    old = MeshBuilder()
    f = _Face(old, _xy, RJ_BRG, 0.)
    f.box(-2.66,61.02,0.,28.56,29.8,11.95,COAT)
    for i in range(22):
        f.box(-16.91+i*1.354,46.073,.0,.089,.151,11.95,EDGE)
    pos = [None]+[f"v {x*100:.3f} {y*100:.3f} {z*100:.3f}" for x,y,z in old._verts]
    remove = Counter((key,*(pos[j] for j,_,_ in tri))
                     for key,faces in old._faces_by_mat.items() for tri in faces)
    kept = MeshBuilder(MALL)
    _retain(kept, (root/source["obj_path"]).read_text(encoding="utf8"), remove)
    if any(remove.values()):
        raise ValueError("West podium no longer matches the original R13 tower")
    return kept


def _artwork(scene,root):
    header = Image.new("RGB",(2048,128),"#162533")
    d = ImageDraw.Draw(header)
    _text(d,(966,61),"办 公 入 口",76,"#f6ecdc","rm")
    d.line((1024,25,1024,103),"#a99168",width=3)
    _text(d,(1078,63),"OFFICE LOBBY",53,"#e7dfcf",bold=False)
    # A paper fan of turning pages, on a dark petrol ground.
    poster = Image.new("RGB",(1024,1536),"#102339")
    d = ImageDraw.Draw(poster)
    for i in range(1536):
        d.line((0,i,1024,i),(17+int(8*i/1536),35+int(28*i/1536),57+int(23*i/1536)))
    d.ellipse((477,258,782,563),"#e59770")
    for i in range(24):
        t = i/23
        a = 83+834*t
        y = 671-222*sin(pi*t)+63*sin(2*pi*t)
        d.polygon(((456,1013),(a,y),(a+39,y+82),(508,1132)),
                  (92+int(123*t),166+int(52*t),181+int(24*t)))
        d.line(((456,1013),(a,y),(a+39,y+82),(508,1132)), "#f1e4c9", width=4)
    _text(d,(75,132),"冬日共读",96,"#f6efe2")
    _text(d,(80,234),"WINTER READING",36,"#9fcbc6",bold=False)
    d.line((80,1256,935,1256),"#b1c7bd",width=3)
    _text(d,(79,1346),"在书页间遇见亦庄",56,"#f6efe2")
    _text(d,(81,1439),"北京   /   荣京东街",34,"#adc7c4",bold=False)
    for key,im,strength in ((SIGN,header,.72),(ART,poster,.50)):
        path=f"textures/{key}.png"
        im.save(root/path,compress_level=2)
        scene["textures"].append(dict(id=key,path=path,srgb=True,source="generated"))
        scene["materials"][key]=dict(scene["materials"]["r13_hans_window"],texture_id=key,
            texture_tint_linear=[1.]*3,emissive_strength=strength,emissive_textured=True,
            emissive_color=[1.,.975,.942],roughness=.364,metallic=.025,specular=.31)


class _West(_Face):
    """At the outside corner, t runs back towards the avenue, depth east."""
    def __init__(self,mb):
        super().__init__(mb,_xy,RJ_BRG-90.,WEST)

    def at(self,t,d):
        return _xy(WEST+d,-t)


def _curtain(f,g,a,b,count,ground=False):
    """Storey-deep reveals, recessed frames, IGU, back shades and diffusers."""
    span = (b-a)/count
    c = (a+b)*.5
    box = f.box
    if ground:
        box(c,.038,.175,b-a,.162,.202,SLATE)
        box(c,-.029,.376,b-a,.079,.047,FLASH)
        box(c,.015,3.943,b-a,.19,.341,SMOKE,True)
        box(c,-.082,4.194,b-a,.055,.072,FLASH)
        for z in (3.125,3.917):
            box(c,.014,z,b-a,.125,.049,EDGE)
        for i in range(count):
            t=a+span*(i+.5)
            _panel(g,t,0.,.421,span-.038,2.702,CLEAR)
            _panel(g,t,0.,3.169,span-.038,.747,IGU)
            box(t,-.006,1.157,span-.164,.016,.019,PALE)
            for j in range(3):
                box(t+(j-1)*.061,-.006,1.232,.031,.017,.029,LIGHT)
    for lo,hi in LEVELS:
        box(c,.046,lo,b-a,.114,.323,SPANDREL)
        box(c,.005,hi-.249,b-a,.071,.246,SMOKE)
        for z in (lo+.289,hi-.274):
            box(c,-.049,z,b-a,.072,.041,FLASH)
        rise=(hi-lo-.59)*.5
        box(c,.012,lo+.31+rise,b-a,.087,.039,EDGE)
        for i in range(count):
            t=a+span*(i+.5)
            for j in range(2):
                _panel(g,t,.012,lo+.339+j*rise,span-.038,rise-.042,IGU)
            # Blinds sit behind the glass, never on the reflective surface.
            idx=(i//2+int(lo))%8
            if idx in (1,3,6):
                drop=(.75,1.88,2.48)[(1,3,6).index(idx)]
                box(t,.302,hi-.29-drop,span-.057,.026,drop,SHADE)
                box(t,.284,hi-.316-drop,span-.053,.063,.043,EDGE)
            if i%4==2:
                box(t,1.78,hi-.336,span*1.34,.128,.068,LINE,True)
    for i in range(count+1):
        if i == 0 and not ground:
            continue
        if i == count and (not ground or isinstance(f,_West)):
            continue
        t=a+i*span
        lo=.183 if ground else 4.441
        box(t,.041,lo,.058,.152,11.774-lo,SEAM)
        box(t,-.042,lo,.036,.027,11.774-lo,FLASH)
    for z in (4.312,8.122,11.806):
        box(c,-.094,z,b-a,.337,.084,METAL,True)
        box(c,-.251,z-.045,b-a,.043,.046,SEAM,True)


def _entrance(f,g):
    """A recessed two-stage entrance and staffed-building reception area."""
    c = -4.65
    box = f.box
    for x in (-9.17,-.13):
        box(x,.719,.18,.54,1.736,4.11,STONE)
        box(x,-.154,.18,.574,.068,.251,SLATE)
        for i in range(4):
            box(x,-.157,.51+i*.887,.539,.035,.859,METAL)
        box(x,.716,3.76,.715,2.314,.367,FLASH,True)
    # Cantilever soffit with recessed strips and a thin folded metal edge.
    box(c,.08,3.813,10.54,4.306,.344,SEAM,True)
    for i in range(16):
        s=c+(i-7.5)*.644
        box(s,.045,3.777,.631,4.127,.054,FLASH,True)
        if i%3==0:
            box(s,-.176,3.757,.062,2.987,.024,LINE,True)
    box(c,-2.074,3.747,10.557,.117,.519,EDGE,True)
    box(c,-2.107,4.222,10.608,.091,.056,METAL)
    _panel(f,c,-2.136,3.766,8.49,.486,SIGN)
    box(c,.218,4.119,8.81,.336,.16,SMOKE,True)
    class _Doors(_Face):
        def pane(self,a,b,lo,hi,depth=0.):
            g.pane(a,b,lo,hi,self.line-FRONT+depth)
    for depth,span in ((1.48,8.498),(3.684,7.218)):
        gate = _Doors(f.mb,_xy,RJ_BRG,FRONT+depth)
        gate.glazing(c-span*.5,c+span*.5,6,doors=True)
        box(c,depth,3.54,span,.251,.327,EDGE,True)
        for side in (-1,1):
            x=c+side*span*.5
            box(x,depth+.02,.177,.138,.187,3.609,EDGE)
    for sign in (-1,1):
        x=c+sign*3.597
        box(x,2.594,.18,.085,2.008,3.545,SMOKE)
        for i in range(3):
            box(x-sign*.042,1.941+i*.61,.303,.046,.601,3.163,STONE)
    box(c,2.661,.181,6.913,1.67,.011,SLATE)
    for i in range(28):
        box(c,1.886+.058*i,.192,6.88,.013,.003,EDGE)
    # Angled views through the two door sets see a cross passage and a
    # service desk with an oak batten wall, monitors and lift surrounds.
    box(c,8.738,.18,9.696,.19,3.89,WOOD)
    for i in range(46):
        box(c+(i-22.5)*.091,8.581,.21,.041,.159,3.733,WALNUT)
    box(c,8.464,2.993,4.172,.034,.043,LINE)
    box(c,6.408,.18,3.822,.768,1.008,STONE)
    box(c,6.396,1.174,4.004,.865,.074,SLATE,True)
    box(c,6.011,.334,3.81,.038,.077,BRASS)
    for x in (c-.834,c+.701):
        box(x,6.324,1.245,.054,.074,.27,SEAM)
        box(x,6.336,1.419,.487,.044,.30,DARK)
    for x in (c-3.38,c+3.38):
        box(x,8.503,.18,1.722,.45,2.669,SEAM)
        for sign in (-1,1):
            box(x+sign*.351,8.262,.18,.689,.057,2.534,FLASH)
        box(x,8.221,2.824,.47,.061,.102,LINE)
        box(x,6.023,.18,.439,.444,3.907,STONE)
    for z in (3.698,3.934):
        box(c,6.2,z,7.922,.218,.046,LINE,True)
    for x in (c-3.506,c+3.506):
        box(x,6.2,3.741,.022,.022,.354,EDGE)


def _library(f):
    """Low display tables, uneven runs of books, window stools and lamps."""
    box=f.box
    rng=Random(31004)
    box(5.651,5.102,.18,11.57,.163,3.897,WALNUT)
    colors=(PALE,WOOD,BRASS,SMOKE,"foyer_booth_burgundy",SEAM,STONE)
    for bay in range(5):
        c=1.16+bay*2.123
        box(c,4.974,.322,2.07,.151,2.893,WOOD)
        for side in (-1,1):
            box(c+side*1.001,4.778,.287,.056,.426,2.948,WALNUT)
        for j in range(6):
            z=.323+j*.483
            box(c,4.763,z,2.018,.437,.045,WOOD,True)
            if j in (2,5):
                box(c,4.589,z-.023,1.85,.031,.024,LINE,True)
            if j==5:
                continue
            for k in range(2):
                first = c-.901+.936*k+rng.uniform(0.,.12)
                if rng.random()<.32:
                    for h in range(4):
                        box(first+.367,4.723,z+.045+.055*h,.404-.017*h,.307,.054,
                            rng.choice(colors))
                else:
                    for h in range(rng.randint(5,9)):
                        box(first+.09*h,4.702,z+.045,.083,.226,rng.uniform(.223,.369),
                            rng.choice(colors))
    for x in (1.98,5.872,9.65):
        box(x,2.148,.18,1.434,.565,.644,WALNUT)
        box(x,2.148,.822,1.604,.767,.077,WOOD,True)
        for i in range(3):
            t=x+.47*(i-1)
            for j in range(2+i):
                box(t,2.067,.899+j*.041,.35-.012*j,.418,.04,rng.choice(colors))
        f.drum(x,2.147,3.05,.014,.014,1.042,DARK)
        f.drum(x,2.147,2.822,.274,.064,.274,BRASS,20)
        f.drum(x,2.147,2.808,.249,.249,.018,LINE,18)
    for x in (3.86,7.72):
        f.drum(x,1.114,.18,.244,.244,3.91,STONE,16)
        f.drum(x,1.114,.18,.258,.258,.175,FLASH,16)


def _lounge(f):
    box = f.box
    box(-12.984,6.715,.18,7.80,.217,3.914,STONE)
    box(-9.174,4.107,.18,.209,5.234,3.913,SLATE)
    box(.004,3.227,.18,.195,3.849,3.913,STONE)
    for x in (-15.41,-12.69,-10.84):
        box(x,6.563,.286,1.39,.146,3.459,WALNUT)
        for i in range(7):
            box(x+(i-3)*.178,6.404,1.141,.061,.233,2.639,WOOD)
        box(x,6.153,3.485,1.175,.045,.052,LINE)
    box(-12.95,4.94,.18,5.36,.799,1.091,WALNUT)
    box(-12.95,4.939,1.271,5.476,.96,.079,STONE,True)
    box(-12.95,4.512,1.137,5.354,.086,.052,LINE)
    for i,x in enumerate((-15.19,-12.82,-10.737)):
        y=1.653+.372*(i%2)
        f.drum(x,y,.18,.253,.272,.056,SEAM,16)
        f.drum(x,y,.221,.057,.057,.703,FLASH)
        f.drum(x,y,.921,.476,.476,.043,WOOD,20)
        for d in (-1,1):
            t=x+d*.687
            for side in (-1,1):
                box(t,y+.18*side,.18,.042,.038,.444,SEAM)
            box(t,y,.592,.38,.442,.094,WALNUT)
            box(t+d*.18,y,.674,.055,.442,.331,WOOD)
        f.drum(x,y,2.714,.012,.012,1.38,DARK)
        f.drum(x,y,2.643,.26,.14,.26,STRIP,20)
    # A corner screen with a deep frame, clamped to the slab edges.
    for x in (-16.39,-13.65):
        for z in (4.372,8.167,11.627):
            box(x,-.206,z,.162,.627,.099,EDGE,True)
        box(x,-.426,4.347,.163,.154,7.37,SEAM)
    box(-15.02,-.57,5.108,4.168,.23,6.211,EDGE,True)
    _panel(f,-15.02,-.689,5.206,3.999,6.0,ART)


def _upper(f):
    box = f.box
    for k,(lo,hi) in enumerate(LEVELS):
        box(-2.66,5.223,lo,28.42,.178,hi-lo,SMOKE)
        box(-2.66,2.62,hi-.271,28.445,5.167,.249,SLATE,True)
        for t in (-15.39,-9.19,-3.03,3.14,9.3):
            box(t,1.481,lo,.408,.456,hi-lo-.162,METAL)
            box(t+.119,4.146,lo,.171,2.17,hi-lo-.194,FLASH)
            box(t+.074,4.95,lo+.442,.981,.055,2.232,LIGHT)
        for i in range(5):
            x = -13.641+4.998*i
            y = 2.433+.269*((i+k)%2)
            box(x,y,lo+.776,2.729,.921,.068,WOOD)
            for side in (-1,1):
                box(x+.984*side,y,lo,.073,.719,.791,EDGE)
            for j in range(3):
                t = x+(j-1)*.827
                box(t,y-.47,lo,.147,.182,.253,SEAM)
                box(t,y-.47,lo+.246,.381,.341,.232,SLATE)
                box(t,y-.655,lo+.418,.414,.073,.543,WALNUT)
                if (i+j+k)%3:
                    box(t,y+.166,lo+.837,.041,.106,.169,DARK)
                    box(t,y+.166,lo+.984,.481,.057,.291,SEAM)


def _connector(mb):
    """Add depth behind the R13 link panes without touching the shops below."""
    f = _Face(mb,_xy,RJ_BRG,43.80)
    for lo,hi in ((4.338,7.916),(8.057,11.80)):
        f.box(20.3,1.404,lo,17.01,.047,hi-lo,SLATE)
        for i in range(7):
            t=12.843+i*2.486
            f.box(t,1.366,lo+.341,1.981,.012,hi-lo-.911,SMOKE if i%3==0 else LIGHT)
            f.box(t,.498,hi-.053,1.467,.085,.054,LINE,True)
            f.box(t-.975,.854,lo,.141,.296,hi-lo,FLASH)
            for dx in (-.773,.773):
                f.box(t+dx,.334,lo,.023,.036,1.133,STEEL)
        for dz in (.498,1.133):
            f.box(20.3,.334,lo+dz,17.079,.056,.043,METAL)


def _rear_wing(mb):
    """Set back beyond the link, between the two existing tower footprints."""
    f = _Face(mb,_xy,RJ_BRG,57.37)
    c = 19.075
    f.box(c,8.605,.011,11.714,15.91,30.223,SMOKE)
    for i in range(12):
        # A shallow, folded glazed bay visible above the existing link roof.
        def point(t,z):
            return (*f.at(c+(t-6.)*.984,.016*(t-6.)**2),z)
        def panel(z,h,mat,uv=None):
            mb.add_quad(point(i+1,z),point(i,z),point(i,z+h),point(i+1,z+h),mat,uvs=uv)
        panel(.009,11.94,SPANDREL)
        panel(11.949,18.096,"r22_hans_side",
              ((.78-(i+1)/28,.21),(.78-i/28,.21),(.78-i/28,.412),(.78-(i+1)/28,.412)))
        for j in range(6):
            z=11.957+3.597*j
            f.box(c+(i-5.5)*.984,.016*(i-5.5)**2-.062,z,.992,.242,.117,FLASH,True)
    for i in range(13):
        f.box(c+(i-6.)*.984,.016*(i-6.)**2-.035,11.953,.061,.144,18.178,EDGE)
    for k in (-1,1):
        f.box(c+k*5.911,8.608,.02,.187,16.176,30.187,METAL)
        f.box(c+k*5.842,.272,11.911,.341,.712,18.219,STONE)
    f.box(c,8.26,30.084,12.114,16.93,.254,EDGE,True)
    f.box(c,10.52,30.338,6.169,7.21,1.582,FLASH)


def _build():
    mb, glass = MeshBuilder(PODIUM), MeshBuilder(GLASS)
    f = _Face(mb,_xy,RJ_BRG,FRONT)
    g = _Face(glass,_xy,RJ_BRG,FRONT)
    # The original floor plates remain at z=4.29, 8.09 and 11.78.
    f.box(-2.69,19.632,.009,28.411,20.325,11.766,SMOKE)
    f.box(11.493,5.96,.174,.118,7.734,11.603,FLASH)
    f.box(11.47,1.121,.174,.074,2.243,11.602,SLATE)
    f.box(-2.713,4.763,.018,28.403,9.799,.162,TILE)
    f.box(-2.681,4.761,4.077,28.354,9.479,.213,SLATE,True)
    for j in range(19):
        f.box(-16.163+j*1.498,-1.475,.134,1.491,2.644,.044,TILE)
    _curtain(f,g,WEST,-9.44,6,True)
    _curtain(f,g,-9.44,.14,8)
    _curtain(f,g,.14,11.526,9,True)
    _curtain(_West(mb),_West(glass),-55.61,-FRONT,8,True)
    _entrance(f,g)
    _library(f)
    _lounge(f)
    _upper(f)
    _connector(mb)
    _rear_wing(mb)
    return mb,glass


def finish_podium(scene,folder):
    """After R30. Retain the current main mall OBJ and split translucent panes."""
    root=Path(folder)
    specs={m["id"]:m for m in scene["custom_meshes"]}
    if PODIUM in specs:
        return
    kept=_open_base(root,specs[MALL])
    podium, glass=_build()
    _artwork(scene,root)
    for mb in (kept,podium,glass):
        slots=set(mb.materials_used)
        if not slots<=scene["materials"].keys() or len(slots)>64:
            raise ValueError(f"Unexpected R31 materials on {mb.name}: {slots-scene['materials'].keys()}")
        if mb is not kept and any(scene["materials"][k]["translucent_glass"]!=(mb is glass)
                                  for k in slots):
            raise ValueError(f"Mixed glazing on {mb.name}")
        rel=f"meshes/{mb.name}_r31_west.obj"
        mb.export_obj(root/rel)
        if mb is kept:
            specs[MALL].update(obj_path=rel, materials=mb.materials_used)
        else:
            category, src = ("props","r06_glazing_mall") if mb is glass else ("buildings",MALL)
            actor=next(a for a in scene[category] if a.get("mesh_id")==src)
            scene[category].append(dict(actor,id=mb.name,mesh_id=mb.name,
                                        tags=["hans_plaza",mb.name],cast_shadow=mb is podium))
            scene["custom_meshes"].append(dict(specs[src],id=mb.name,obj_path=rel,
                                                materials=mb.materials_used))
            if mb is podium:
                scene["nanite_meshes"].append(PODIUM)
        ids=scene.setdefault("r31_meshes",[])
        if mb.name not in ids:
            ids.append(mb.name)
    for s,r,h,radius,lumens,temp in ((-13.19,49.38,3.61,4.31,799,3320),
                                     (-4.65,51.68,3.47,5.12,982,3920),
                                     (2.936,49.12,3.58,4.48,678,3360),
                                     (8.123,49.11,3.58,4.36,698,3410)):
        scene["r09_local_lights"].append(dict(position_en_m=[*_xy(s,r),h],
                                               radius_m=radius,lumens=lumens,kelvin=temp))
