"""Yizhuang Line box spans and station end hardware, inferred from P01/P04 and S01–03.

The bridge retains its district ENU alignment and the original rail elevations.
The curved soffit, construction joints, fixing patterns and wear are scenic
estimates. No reference photos or derived image patches are used as textures.
"""
from __future__ import annotations

from math import ceil, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image

from autosim2.citygen.mesh_builder import MeshBuilder
from .a1_r05_forecourt import box as street_box, xy as street_xy
from .a1_r06_surfaces import _cast, _field, _normal
from .roads_streetscape import ST_BRG, ST_CENTER, _line_point
from .street_life import _add_tube_3d


WEB, BOTTOM = "r15_rail_web", "r15_rail_soffit"
CREAM, PIER = "r15_rail_coping", "r15_rail_pier"
STEEL, DARK, RUBBER = "metal_silver_clad", "metal_dark", "r05_rubber"
GREY, FRAME = "concrete_dark", "r05_cabinet"
_SPANS = ((-290., -57.5, (-276., -244., -212., -180., -148.5, -96.)),
          (57.5, 210., (82., 112., 142., 172., 200.)))


def _concrete(key):
    """Metric formwork, aggregate, rain runnels and local efflorescence."""
    seed, w, h, tone = {
        BOTTOM:(311, 2048, 512, 149.), WEB:(312, 2048, 256, 162.),
        CREAM:(313, 2048, 256, 199.), PIER:(314, 1024, 1024, 177.),
    }[key]
    rng = np.random.default_rng(seed)
    x = (np.arange(w,dtype="f")[None,:]+.5)/w
    y = (np.arange(h,dtype="f")[:,None]+.5)/h

    def noise(a,b):
        return _field(rng,w,h,a,b)

    def seam(p, width):
        return np.exp(-(((p+.5)%1.-.5)/width)**2)

    stone = rng.standard_normal((h,w),dtype="f")
    grain = noise(w//3,h//3)
    cloudy = noise(14,5)
    value = tone+5.1*stone+3.7*grain+4.1*cloudy+3.0*noise(39,12)+2.7*noise(5,2)
    if key == BOTTOM:
        # Vertical stains belong on the web. The underside retains the
        # transverse formwork joints and soot collected near each shoulder.
        joint = seam(x*9,.0065)+.80*seam(y*3,.009)
        stains = 11.*np.exp(-((np.minimum(y,1.-y))/.061)**2)
        stains = stains+4.*noise(32,2)+2.*noise(84,18)
        value += 4.*noise(9,3)
    else:
        pier = key==PIER
        panels = 5 if pier else (8 if key==CREAM else 12)
        u = x*panels
        v = y*(5 if pier else 1)
        joint = seam(u,.006)+(.78*seam(v,.008) if pier else 0.)
        runs = np.clip(noise(w//10,3)*.58+noise(w//5,5)*.36+.16,0.,1.85)
        canopy = np.exp(-y*(5. if pier else 3.6))
        drip = np.exp(-y*(2. if pier else 1.25))
        stains = (12.*canopy+10.*runs*drip
                  + 9.*seam(u,.047)*drip+5.*noise(64,2)*canopy)
        if key==WEB:
            stains += 11.*np.exp(-((1.-y)/.057)**2)
            # Irregular pale concrete leaching rather than uniform dark strips.
            value += 13.*np.clip(noise(126,2)-1.12,0.,2.)*drip
        elif pier:
            stains += (27.+5.*noise(80,4))*np.exp(-(1.-y)*11.)
            stains += 9.*seam(u-.19,.017)*seam(v-.26,.021)
        else:
            stains += 7.*seam(v*4-.265,.035)
    value -= 25.*joint+stains
    height = .58*stone+.4*grain-2.9*joint
    offset = [4.,2.,-3.] if key==CREAM else [1.,.5,-1.]
    rgb = value[...,None]+np.array(offset,dtype="f")
    if key == PIER:
        # A faded strip of paint above the foundation, most visible on S02.
        edge = np.clip(np.minimum(y-.831,.937-y)*480.,0.,1.)
        coverage = edge*np.clip(.50+.23*cloudy+.115*grain,0.,.79)
        warn = np.where(((x*14+y*15)%1.<.5)[...,None],
                        np.array([180.,156.,89.],dtype="f"),np.array([71.,76.,73.],dtype="f"))
        rgb += (warn-rgb)*coverage[...,None]
    rough = 197.+7.*grain+4.*stone-.36*stains+10.*joint
    return rgb, _normal(height,.114), np.repeat(rough[...,None],3,axis=2)


def _materials(scene, folder):
    for key in (WEB,BOTTOM,CREAM,PIER):
        mat = scene["materials"][key] = dict(scene["materials"]["concrete_medium"],
              uv_scale=[1.,1.], texture_tint_linear=[1.,1.,1.], source="generated")
        maps = _concrete(key)
        for suffix,slot,bitmap in zip(("albedo","normal","rough"),
                   ("texture_id","normal_texture_id","roughness_texture_id"),maps):
            name = key+"_"+suffix
            path = "textures/"+name+".png"
            Image.fromarray(_cast(bitmap)).save(folder/path,compress_level=1)
            mat[slot] = name
            scene["textures"].append(dict(id=name,path=path,source="generated",srgb=suffix=="albedo"))


def _xy(u,d=0.):
    return _line_point(ST_CENTER,ST_BRG,u,d)


def _pt(u,d,z):
    return (*_xy(u,d),z)


def _box(mb,u,d,z,l,w,h,mat):
    mb.add_box(*_xy(u,d),z,l,w,h,mat,bearing_deg=ST_BRG,bottom=True)


def _belly(u, supports):
    # Zero slope at the bearing seats, slight rise in the clear span.
    for a,b in zip(supports,supports[1:]):
        if a+1.6 < u < b-1.6:
            return 6.40+min(.515,(b-a)*.0108)*sin(pi*(u-a-1.6)/(b-a-3.2))**2
    return 6.40


def _deck(mb, start, end, piers):
    span = [_xy(start),_xy(end)]
    mb.add_ribbon_strip(span,9.1,7.9,8.02,GREY)
    for d in (-2.77,-1.33,1.33,2.77):
        mb.add_ribbon_strip(span,.11,8.02,8.16,DARK,offset_right_m=d)

    # The corner at the soffit is much tighter than the splay under the
    # wings. Map each sloping face in continuous local coordinates.
    anchors = (start,*piers,end)
    def profile(u):
        z = _belly(u,anchors)
        return [(2.22,z),(2.32,z+.018),(2.421,z+.085),(2.48,z+.186),
                (2.925,7.397),(3.033,7.467),(3.141,7.492),
                (4.908,7.637),(4.998,7.695),(4.998,7.9)]

    for left,right in zip(anchors,anchors[1:]):
        n = max(4,ceil((right-left)/2.9))
        cuts = [left,left+.035]+[left+(right-left)*j/n for j in range(1,n)]+[right-.035,right]
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            seam = (i==0 and left!=start) or (i==len(cuts)-2 and right!=end)
            x = profile(a)
            y = profile(b)
            mb.add_quad(_pt(a,-2.22,x[0][1]),_pt(b,-2.22,y[0][1]),
                        _pt(b,2.22,y[0][1]),_pt(a,2.22,x[0][1]),GREY if seam else BOTTOM,
                        uvs=((a/25.2,.012),(b/25.2,.012),(b/25.2,.988),(a/25.2,.988)))
            for d in (-1,1):
                for j in range(len(x)-1):
                    # Preserve planar UVs on the stiffened overhang.
                    overhang = j==6
                    def uv(u,t):
                        w,z = t
                        if overhang:
                            return u/25.2,.5+d*(w-3.044)/4.44
                        return (u/33.6+.24*d,.02+.96*(z-6.4)/1.5)
                    mat = BOTTOM if overhang else WEB
                    mb.add_quad(_pt(a,d*x[j][0],x[j][1]),_pt(b,d*y[j][0],y[j][1]),
                                _pt(b,d*y[j+1][0],y[j+1][1]),_pt(a,d*x[j+1][0],x[j+1][1]),
                                GREY if seam else mat,flip=d<0,
                                uvs=(uv(a,x[j]),uv(b,y[j]),uv(b,y[j+1]),uv(a,x[j+1])))
    # Close both end diaphragms and the two exposed shoulders beside the ballast.
    for u in (start,end):
        ring = [_pt(u,r,z) for r,z in profile(u)]+[_pt(u,-r,z) for r,z in reversed(profile(u))]
        for j,p in enumerate(ring):
            mb.add_triangle(_pt(u,0.,7.54),ring[j-1],p,GREY,flip=u==end)
    for d in (-1,1):
        mb.add_quad(_pt(start,d*4.998,7.9),_pt(end,d*4.998,7.9),
                    _pt(end,d*4.55,7.9),_pt(start,d*4.55,7.9),WEB,flip=d<0)

    # One continuous folded section per side, with three reveal shadows.
    edge = [(4.68,7.9),(4.98,7.9),(5.022,7.737),(5.156,7.753),(5.177,7.801)]
    for z in (8.094,8.494,8.894):
        edge.extend(((5.177,z),(5.162,z+.018),(5.087,z+.021),
                     (5.087,z+.081),(5.161,z+.085),(5.177,z+.102)))
    edge.extend(((5.177,9.363),(5.151,9.43),(4.712,9.421),(4.68,9.37),(4.68,7.9)))
    for d in (-1,1):
        # Limit aspect ratios on the narrow grooves. Preserve continuous UVs
        # across each batch of precast panels, even at a texture wrap.
        n_segments = ceil((end-start)/12.6)
        for segment in range(n_segments):
            lo,hi = start+segment*12.6,min(start+(segment+1)*12.6,end)
            v0,v1 = (lo-start)/33.6,(hi-start)/33.6
            for (r,z),(s,t) in zip(edge,edge[1:]):
                a,b=(z-7.72)/1.73,(t-7.72)/1.73
                if abs(a-b)<.003:
                    b = a+.024
                mb.add_quad(_pt(lo,d*r,z),_pt(hi,d*r,z),_pt(hi,d*s,t),_pt(lo,d*s,t),
                            CREAM,flip=d<0,uvs=((v0,a),(v1,a),(v1,b),(v0,b)))
        # Thin shadow below the fascia. The stainless return is barely visible
        # from across the road but catches light in the under-deck view.
        mid=(start+end)*.5
        _box(mb,mid,d*4.852,7.565,end-start,.059,.079,GREY)
        _box(mb,mid,d*4.861,7.557,end-start,.073,.014,FRAME)
        for i in range(1,ceil((end-start-2.)/4.2)):
            u=start+i*4.2
            for a,b in ((7.81,8.094),(8.196,8.494),(8.596,8.894),(8.996,9.36)):
                _box(mb,u,d*5.177,a,.025,.018,b-a,GREY)
            if i%6==3 and d>0:
                mb.add_cylinder(*_xy(u,4.838),9.416,.065,.048,3.464,STEEL,segments=8)
                _box(mb,u,4.638,12.74,.26,.46,.11,DARK)
                _box(mb,u,4.522,12.733,.216,.202,.013,"guardrail_white")
    # Flashing at the station recess stays below the name lettering at z=13 m.
    u = -61.11 if start<0 else 61.11
    for d in (-1,1):
        _box(mb,u,d*5.196,7.73,.138,.083,1.757,DARK)
        _box(mb,u,d*5.237,7.764,.072,.022,1.68,FRAME)
        _box(mb,u,d*3.72,7.505,.151,2.61,.124,GREY)
    _box(mb,u,0.,6.381,.152,4.463,.067,GREY)
    _box(mb,u,0.,9.421,.184,10.448,.085,DARK)


def _pier(mb,u):
    # Dimensioned like the R05 foundations, with a short straight capital
    # and a drip above the neck. The original north pier pipes live in the
    # street-furniture mesh and must not be generated twice.
    _box(mb,u,0.,-.10,2.35,3.10,.42,GREY)
    def row(z,l,w,ch):
        return [_pt(u+x,y,z) for x,y in ((-l+ch,w),(l-ch,w),(l,w-ch),(l,-w+ch),
                (l-ch,-w),(-l+ch,-w),(-l,-w+ch),(-l,w-ch))]
    faces=[row(*v) for v in ((.32,.98,1.32,.24),(2.92,.95,1.42,.24),
                              (3.48,.98,1.557,.255),(5.651,1.104,2.658,.365),
                              (5.89,1.119,2.754,.362),(6.082,1.119,2.754,.362))]
    for lower,upper in zip(faces,faces[1:]):
        for i in range(8):
            j=(i+1)%8
            def tex(p):
                e,n,z=p
                a,b=_xy(u)
                east,north = _xy(u+1.)
                x=(e-a)*(east-a)+(n-b)*(north-b)
                y=(e-a)*(north-b)-(n-b)*(east-a)
                t=(x,y,x-y,x+y)[0 if i in (0,4) else 1 if i in (2,6) else 2 if i in (1,5) else 3]
                return (.5+t/7.26+(u%13)/17.,.015+.97*(z-.32)/5.762)
            q=(lower[i],lower[j],upper[j],upper[i])
            mb.add_quad(*q,PIER,uvs=tuple(tex(v) for v in q))
    mb.add_loft([row(6.082,1.125,2.767,.345),row(6.129,1.176,2.838,.287),
                 row(6.216,1.176,2.838,.287)],"concrete_medium",cap_end=True)
    for sign in (-1,1):
        for z,l,w,h,mat in ((6.216,1.252,1.109,.043,GREY),(6.259,1.17,1.015,.034,FRAME),
                            (6.293,1.066,.893,.061,RUBBER),(6.354,1.173,1.037,.051,DARK)):
            _box(mb,u,1.596*sign,z,l,w,h,mat)
    if u not in (-180.,-148.5,-96.,82.,112.):
        return
    for sign in (-1,1):
        x=u+sign*1.35
        for side in (-1,1):
            d=side*.42
            if u != -96.:
                path=[(4.55,7.668),(4.55,7.421),(3.215,7.268),(3.149,7.186),
                      (3.149,6.233),(3.052,6.10),(.42,6.10),(.42,.262)]
                for (r,z),(s,t) in zip(path,path[1:]):
                    _add_tube_3d(mb,_pt(x,side*r,z),_pt(x,side*s,t),.069,FRAME,8)
                for z in (.59,2.073,3.57,5.14):
                    mb.add_cylinder(*_xy(x,d),z,.083,.083,.071,DARK,segments=10)
                    _box(mb,u+sign*1.136,d,z+.013,.446,.071,.038,DARK)
            # Slip sockets and foot grating also terminate the existing A1 run.
            for z,r,h in ((.16,.115,.221),(.389,.09,.073),(5.77,.086,.119)):
                mb.add_cylinder(*_xy(x,d),z,r,r,h,STEEL,segments=12)
            # The north verge is unpaved at z=-.045. Extend the footing
            # down to the original foundation there instead of hovering.
            _box(mb,x,d,-.096,.32,.323,.270,GREY)
            mb.add_cylinder(*_xy(x,4.55*side),7.551,.11,.112,.064,STEEL,segments=12)
            _box(mb,x,side*4.55,7.603,.337,.284,.059,FRAME)
            _box(mb,x,side*.42,6.034,.161,.158,.154,FRAME)
            _box(mb,x,side*1.978,6.025,.073,.091,.382,DARK)


def _equipment(mb):
    # Back and end faces of the three existing R07 electrical enclosures.
    # The road-facing doors, photovoltaic modules and plinths remain in place.
    for s,r,w,h in ((143.72,29.35,2.62,2.25),(145.8,26.98,2.08,1.42),
                    (148.03,27.12,1.18,.93)):
        n=3 if w>2.3 else 2
        for j in range(n):
            c=s+w*((j+.5)/n-.5)
            street_box(mb,c,r+.552,.386,w/n-.053,.024,h-.086,FRAME)
            street_box(mb,c,r+.569,.434,w/n-.097,.012,.274,DARK)
            for k in range(7):
                street_box(mb,c,r+.583,.445+.037*k,w/n-.099,.023,.024,FRAME,bottom=True)
            for z in (.524,h+.174):
                street_box(mb,c+w/n*.433,r+.574,z,.039,.031,.061,STEEL)
            street_box(mb,c-w/n*.398,r+.576,.391+h*.53,.029,.034,.092,DARK)
            if j==0:
                street_box(mb,c,r+.567,.41+h*.658,.212,.01,.087,"guardrail_white")
                street_box(mb,c,r+.573,.435+h*.658,.164,.005,.024,"r05_dock")
        for side in (-1,1):
            x=s+side*(w/2+.008)
            street_box(mb,x,r,.412,.021,.957,h-.124,FRAME)
            for k in range(6):
                street_box(mb,x+side*.014,r,h+.014+.036*k,.017,.677,.013,DARK)
        if h>2:
            for k in (-1,0,1):
                street_box(mb,s,r+k*.222,h+.702,2.129,.011,.01,STEEL)
            for x in (-.845,.845):
                for side in (-1,1):
                    _add_tube_3d(mb,(*street_xy(s+x,r),h+.417),
                                 (*street_xy(s+.77*x,r+.351*side),h+.639),.021,DARK)
    # The two freestanding public information boards are viewed from behind
    # in StreetFront. Narrow support channels, clips and restrained edging.
    for s in (151.65,154.15):
        for z in (1.158,2.127):
            street_box(mb,s,33.984,z,2.218,.049,.074,FRAME,bottom=True)
            for side in (-1,1):
                street_box(mb,s+side*1.091,33.992,z-.043,.076,.12,.149,DARK)
                for x in (.749,.886):
                    street_box(mb,s+side*x,33.951,z+.017,.029,.024,.031,STEEL)


def finish_rail(scene, folder):
    """Rebind just the existing viaduct actor. Leave all source OBJs intact."""
    rail = next(item for item in scene["custom_meshes"] if item["id"]=="yizhuang_viaduct")
    target = "meshes/R15_Rail.obj"
    if rail["obj_path"]==target:
        return
    folder = Path(folder)
    mb = MeshBuilder(rail["id"])
    for start,end,piers in _SPANS:
        _deck(mb,start,end,piers)
        for u in piers:
            _pier(mb,u)
    _equipment(mb)
    _materials(scene,folder)
    missing = set(mb.materials_used)-scene["materials"].keys()
    if missing:
        raise ValueError(f"Missing viaduct materials {missing}")
    mb.export_obj(folder/target)
    rail.update(obj_path=target,materials=mb.materials_used)
    index=scene.setdefault("r15_meshes",[])
    if rail["id"] not in index:
        index.append(rail["id"])
