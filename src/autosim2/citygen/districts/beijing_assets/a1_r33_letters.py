"""Channel letters on the A1 end, reusing the two existing mounting rails.

Build from the same local typeface as the station signage. Fall back to the
previous caps if the optional outline libraries or Chinese font are absent.
"""
from collections import Counter
from pathlib import Path
import numpy as np

from autosim2.citygen.mesh_builder import MeshBuilder
from autosim2.citygen.texture_gen import load_cjk_font
from .a1_r13_mall import _retain
from .a1_r15_station import SHELL, NAME, FWD, RIGHT, ST_CENTER, _local


RETURN="r33_painted_return"
EDGE="r33_channel_trim"


def _outlines():
    from fontTools.ttLib import TTFont
    from fontTools.pens.basePen import BasePen
    from shapely import Polygon,orient_polygons,constrained_delaunay_triangles
    from shapely.affinity import affine_transform

    class Curves(BasePen):
        def __init__(self,glyphs):
            super().__init__(glyphs)
            self.loops=[]
            self.current=[]
        def _moveTo(self,p):
            self.current=[p]
        def _lineTo(self,p):
            self.current.append(p)
        def _qCurveToOne(self,p1,p2):
            x,y,z=map(np.asarray,(self._getCurrentPoint(),p1,p2))
            n=min(14,1+int(np.linalg.norm(x-2*y+z)**.5/2.9))
            for i in range(1,n+1):
                t=i/n
                self.current.append(tuple(x*(1-t)**2+2*t*(1-t)*y+t*t*z))
        def _curveToOne(self,p1,p2,p3):
            p0,p1,p2,p3=map(np.asarray,(self._getCurrentPoint(),p1,p2,p3))
            for i in range(1,11):
                t=i/10
                self.current.append(tuple(p0*(1-t)**3+3*p1*t*(1-t)**2+3*p2*t*t*(1-t)+p3*t**3))
        def _closePath(self):
            if len(self.current)>=3:
                self.loops.append(Polygon(self.current).buffer(0))
        _endPath=_closePath

    f=load_cjk_font(60,"sans_bold")
    if not getattr(f,"path",None):
        return []
    shapes=[]
    with TTFont(f.path,fontNumber=getattr(f,"index",0)) as font:
        glyphs=font.getGlyphSet()
        em=font["head"].unitsPerEm
        for i,ch in enumerate("荣京东街"):
            name=font.getBestCmap().get(ord(ch))
            if not name:
                return []
            pen=Curves(glyphs)
            glyphs[name].draw(pen)
            full=Polygon()
            for ring in sorted(pen.loops,key=lambda x:-x.area):
                full=full.symmetric_difference(ring)
            x,y,u,v=full.bounds
            sc=1.246/em
            glyph=affine_transform(full,[sc,0.,0.,sc,(i-1.5)*1.658-.5*(u+x)*sc,
                                          13.97-.5*(y+v)*sc])
            shapes.append(orient_polygons(glyph.simplify(.0008)))
    return shapes


def _old_shell(spec,root):
    old=MeshBuilder(SHELL)
    _retain(old,(root/spec["obj_path"]).read_text("utf8"),Counter())
    local=_local(old)
    replaced={}
    for key in ("metal_silver_clad",NAME):
        faces=old._faces_by_mat[key]
        xyz=local[np.asarray(faces)[:,:,0]-1]
        u,v,z=xyz.transpose(2,0,1)
        test=((u < -61.07)&(u > -61.33)&(abs(v)<3.6)&(z>13.1)&(z<14.8)).all(axis=1)
        replaced[key]=int(test.sum())
        old._faces_by_mat[key]=[f for f,b in zip(faces,test) if not b]
    if set(replaced.values())!={714}:
        raise ValueError(f"Unexpected legacy channel geometry: {replaced}")
    return old


def _sweep(mesh,shape):
    from shapely import constrained_delaunay_triangles as triangles,Point
    from shapely.geometry.polygon import orient
    from shapely import get_parts

    def p(x,z,d):
        return (ST_CENTER[0]-(61+d)*FWD[0]+x*RIGHT[0],
                ST_CENTER[1]-(61+d)*FWD[1]+x*RIGHT[1],z)

    def cap(area,mat,depth,reverse=False):
        for face in triangles(area).geoms:
            points=list(orient(face,1.).exterior.coords)[:3]
            mesh.add_triangle(*(p(x,z,depth(x,z)) for x,z in points),mat,flip=reverse)

    inner=shape.buffer(-.007,join_style="mitre")
    if inner.area<.72*shape.area:
        raise ValueError("Label return too wide")
    cap(inner,NAME,lambda x,z:.268)
    cap(shape,RETURN,lambda x,z:.082,True)
    border=shape.boundary
    cap(shape.difference(inner),EDGE,lambda x,z:.261 if border.distance(Point(x,z))<.0001 else .268)
    for poly in get_parts(shape):
        for loop in [poly.exterior,*poly.interiors]:
            pts=list(loop.coords)
            for a,b in zip(pts,pts[1:]):
                for d0,d1,mat in ((.082,.245,RETURN),(.245,.261,EDGE)):
                    mesh.add_quad(p(*a,d0),p(*b,d0),p(*b,d1),p(*a,d1),mat)


def finish_letters(scene,folder):
    if scene.get("r33_letters"):
        return
    try:
        shapes=_outlines()
    except ImportError:
        shapes=[]
    if not shapes:
        scene["r33_letters"]=dict(vector=False)
        return
    root=Path(folder)
    spec=next(m for m in scene["custom_meshes"] if m["id"]==SHELL)
    mb=_old_shell(spec,root)
    for letter in shapes:
        _sweep(mb,letter)
    mats=scene["materials"]
    mats[NAME].update(roughness=.528,specular=.213,metallic=.071,
                      emissive_strength=.29,base_color=[.139,.395,.748])
    mats[RETURN]=dict(mats[NAME],base_color=[.069,.177,.312],roughness=.396,
                      specular=.369,metallic=.38,emissive_strength=0.)
    mats[EDGE]=dict(mats[RETURN],base_color=[.319,.463,.557],roughness=.34,metallic=.55)
    if len(mb.materials_used)>64:
        raise ValueError("Station material limit")
    path="meshes/rongjing_station_r33.obj"
    mb.export_obj(root/path)
    spec.update(obj_path=path,materials=mb.materials_used)
    scene.setdefault("r33_meshes",[]).append(SHELL)
    scene["r33_letters"]=dict(vector=True,glyphs=len(shapes),cap_area_m2=sum(g.area for g in shapes))
