"""A1 district-specific surface synthesis. Procedural maps, no reference image inputs."""
from math import pi, sin, cos
from random import Random

import numpy as np
from PIL import Image, ImageDraw

from .roads_streetscape import RJ_ORIGIN, RJ_BRG, _line_point


def _field(rng, w, h, nx, ny):
    # Mirror the periodic end points through a one-cell apron for seamless filtering.
    a = rng.standard_normal((ny, nx), dtype=np.float32)
    ext = Image.fromarray(np.pad(a, 1, mode="wrap"))
    return np.asarray(ext.resize((w,h), Image.Resampling.BICUBIC,
        box=(1., 1., nx+1., ny+1.)), dtype=np.float32)


def _cast(a):
    return np.clip(a, 0, 255).astype(np.uint8)


def _normal(height, strength):
    dx = np.roll(height,1,1) - np.roll(height,-1,1)
    dy = np.roll(height,1,0) - np.roll(height,-1,0)
    normal = np.stack([dx*strength, dy*strength, np.ones_like(dx)], axis=-1)
    return 128 + 127 * normal / np.linalg.norm(normal,axis=-1,keepdims=True)


def _asphalt(rng):
    w,h = 2048,1024
    xx,yy=np.meshgrid(np.arange(w,dtype='f')/w,np.arange(h,dtype='f')/h)
    # 32m x 14m. Offset bands model bus tyres, oil and water run-off.
    y=yy*14 + .037*_field(rng,w,h,6,2)
    aggregate=rng.standard_normal(xx.shape,dtype='f')
    coarse=_field(rng,w,h,20,10)
    grain=_field(rng,w,h,380,170)
    streaks=_field(rng,w,h,6,126)
    tracks=np.zeros_like(xx)
    for c in (0.97,2.57,4.07,5.67,7.15,8.75,10.18,11.94,13.46):
        tracks+=np.exp(-((y-c)/.26)**2)
    patches=Image.new("L",(w,h),0)
    p=ImageDraw.Draw(patches)
    for _ in range(12):
        x=int(rng.integers(120,w-300)); y0=int(rng.integers(100,h-110))
        length=int(rng.integers(28,220)); th=int(rng.integers(12,88))
        p.polygon([(x,y0),(x+length,y0-1),(x+length+2,y0+th),(x+4,y0+th+1)],fill=int(rng.integers(8,18)),outline=21)
    for _ in range(17):
        x=int(rng.integers(90,w-300)); y0=int(rng.integers(140,h-130))
        pts=[(x,y0)]
        for _ in range(19):
            x+=int(rng.integers(1,10));y0+=int(rng.integers(-6,7));pts.append((x,y0))
        p.line(pts,fill=24,width=2)
    seal=np.asarray(patches,dtype='f')
    val=(75+4.5*coarse+3.4*streaks+8*grain+aggregate*11 - 7.0*tracks - seal
         + _field(rng,w,h,6,5)*3 + _field(rng,w,h,120,64)*3)
    col=val[...,None]+np.array([3.,1.,-1.],dtype='f')
    rough=191+grain*8-22*tracks+coarse*7-seal*.8
    return col,_normal(aggregate*.7+grain*.3-seal*.016,.135),rough


def _facade(rng, cols, rows, tint, mall):
    # Build 32 metres of individual glazing bays with depth behind each pane.
    w,h=1024,1024
    u,v=np.meshgrid(np.arange(w,dtype='f')*cols/w,np.arange(h,dtype='f')*rows/h)
    i,j=u.astype(int),v.astype(int)
    x,y=(u-i).astype('f'),(v-j).astype('f')
    def cell(a,b):
        return rng.uniform(a,b,(rows,cols)).astype("f")[j,i]
    sun=cell(.78,1.17)
    sky=_field(rng,w,h,5,4)*7 + _field(rng,w,h,11,7)*3
    lighting=sky+(1-y)*20-11
    tone=np.array(tint,dtype='f')
    col=(tone+lighting[...,None])*sun[...,None]
    sp=.19 if mall else .225
    # Shades, uneven venetian blinds and occasional warm ceiling fixtures.
    blinds=(y>sp+.04)&(y<cell(.27,.94))&(cell(0,1)>.60)&(x>.042)&(x<.935)
    col[blinds]=col[blinds]*.56+np.array([117,122,119])*.44+3*np.sin(118*y[blinds,None])
    interior=(x>.091)&(x<.907)&(y>sp+.08)&(y<.892)&(~blinds)
    warm=(cell(0,1)<(.28 if mall else .13)) & interior
    col[interior]*=.83
    col[warm]=col[warm]*.83+np.array([44,31,17])
    strip=warm&(y<sp+.119)&(x>.18)&(x<.815)
    col[strip]=[221,204,159]
    col[(y>.855)&(x>.68)&(x<.815)&interior]*=.73
    col[y<sp]=.44*col[y<sp]+.37*tone
    col[(y<.036) | (x<.029)]=[39,45,46]
    frame=((x>.028)&(x<.056))|((y>.035)&(y<(.11 if mall else .06)))
    col[frame]=[176,181,179] if mall else [115,121,121]
    col[(x>.056)&(x<.079)]*=.65
    rough=cell(36,77)+_field(rng,w,h,140,6)*3
    rough[frame]=97
    rough[y<sp]=88
    # Pane bow, drainage streaks and edge gasket normals.
    height=.37*((x-.5)**2 + (y-.5)**2)+frame.astype('f')*.19
    return col,_normal(height,.54),rough


def extract_windows(mesh, folder, name):
    """Separate the translucent panes; only opaque materials can be clustered."""
    from autosim2.citygen.mesh_builder import MeshBuilder
    glass = MeshBuilder("r06_glazing_" + name)
    m = "arch_glass_clear"
    faces = mesh._faces_by_mat.pop(m)
    # OBJ indices are one-based. Remap only the vertices used by the glazing.
    src = [mesh._verts, mesh._uvs, mesh._normals]
    dst = [glass._verts, glass._uvs, glass._normals]
    remap = [{}, {}, {}]
    def ref(i,k):
        if k not in remap[i]:
            dst[i].append(src[i][k-1])
            remap[i][k] = len(dst[i])
        return remap[i][k]
    glass._faces_by_mat[m] = [tuple(tuple(ref(i,k) for i,k in enumerate(pt))
                                    for pt in face) for face in faces]
    glass.export_obj(folder/"meshes"/(glass.name+".obj"))


def finish_scene(scene, folder, r08=False, r09=False):
    from .a1_r06_life import add_traffic_assets
    add_traffic_assets(scene, folder, r08=r08, r09=r09)
    for name in ("mall","station"):
        tag="r06_glazing_"+name
        scene["custom_meshes"].append(dict(id=tag,category="building",source="generated",
            obj_path="meshes/"+tag+".obj",materials=["arch_glass_clear"]))
        scene["props"].append(dict(id=tag,kind="mesh",mesh_id=tag,bearing_deg=90.,
            position_en_m=[0.,0.,0.],cast_shadow=False,source="generated",category="props"))
    rng=np.random.default_rng(451822)
    mats=scene['materials']
    def bind(key, arrays, uv):
        m=mats[key];m['uv_scale']=uv
        for kind,suffix,image in zip(('texture_id','normal_texture_id','roughness_texture_id'),('base','nrm','rough'),arrays):
            tid='r06_'+key+'_'+suffix
            im=Image.fromarray(_cast(image)).convert('RGB')
            rel='textures/'+tid+'.png'
            im.save(folder/rel,compress_level=2)
            scene['textures'].append(dict(id=tid,path=rel,source='generated',srgb=kind=='texture_id'))
            m[kind]=tid
    bind('asphalt_road',_asphalt(rng),[5/32,5/14])
    for k,c,r,color in [
        ('bj_tower_hans_bluegrey',16,8,[76,94,103]),
        ('bj_tower_hans_bluegrey_light',16,8,[89,102,111]),
        ('bj_tower_hans_bluegrey_deep',16,8,[68,80,85]),
        ('bj_tower_gr_darkglass',12,8,[72,82,87]),
        ('bj_podium_mall_teal',20,4,[76,106,105]),
        ('bj_curtain_wall_blue',16,8,[80,101,110])]:
        m=mats[k]
        bind(k,_facade(rng,c,r,color,'mall' in k),[a*.5 for a in m['uv_scale']])
        m.update(metallic=.21,specular=.58)
    for k,v in {
        'plaza_granite_light':[1.39,1.37,1.33],
        'sidewalk_brick_herringbone':[1.14,1.11,1.05],
        'concrete_medium':[.80,.78,.76],
        'concrete_light':[.85,.84,.81],
        'bj_tower_gr_frame_white':[.72,.715,.68],
        'bj_tower_hans_louver':[1.12,1.05,.96],
        'bj_leaf_masked_green':[1.19,1.0,.72],
        'bj_leaf_masked_dark':[1.11,.89,.71],
        'foliage_green':[1.05,.77,.62], 'foliage_dark':[1.09,.83,.71],
        'station_louver_red':[.73,.78,.73]
    }.items():
        mats[k]['texture_tint_linear']=v
    for k,v in [('road_marking_white',[.73,.72,.67]),('guardrail_white',[.785,.774,.747]),
                ('r05_road_fence',[.59,.514,.336]),('white_plaster',[.765,.76,.72])]:
        mats[k]['base_color']=v
    mats['station_louver_red_clean']['base_color']=[.37,.193,.143]
    mats['station_louver_red_baffle']['base_color']=[.331,.158,.12]
    scene["nanite_meshes"]=[m["id"] for m in scene['custom_meshes']
        if not m["id"].startswith(("A1_Cycle","R08_")) and
        not any(mats[k].get('translucent_glass') for k in m['materials'])]
    scene["lighting"].update(sun_azimuth_deg=282.,sun_elevation_deg=32.,sun_intensity=11.5,
        sun_color_rgb=[1.,.923,.813],sky_intensity=1.72,fill_intensity=.75,bounce_intensity=.55,
        saturation=.895,exposure_bias=.57,fog_density=.012,fog_color_rgb=[.73,.79,.84])
    scene['opening_camera']='Crossing'
    if r08:
        from .a1_r08_people import add_walkers
        add_walkers(scene,folder,r09=r09)


def add_road_details(mb):
    def pt(s,r):
        return _line_point(RJ_ORIGIN, RJ_BRG,s,r)
    def slab(s,r,z,l,w,h,mat,rot=0):
        mb.add_box(*pt(s,r),z,l,w,h,mat,bearing_deg=RJ_BRG+rot)
    rng=Random(5819)
    for side in (-1,1):
        for s in range(15,236,13):
            if 150<s<188: continue
            r=13.68*side
            slab(s,r,.019,.83,.49,.009,'metal_dark')
            for k in range(12):
                slab(s-.377+k*.069,r,.028,.029,.437,.009,'concrete_medium')
            slab(s,r,.037,.78,.022,.006,'metal_dark')
        for s in (28,65,93,114,147,186,216):
            r=side*(rng.choice([6.13,9.54,12.93])+rng.uniform(-.25,.25))
            for i,(rad,mat) in enumerate([(.421,'concrete_medium'),(.38,'r05_rubber'),(.346,'metal_dark'),(.318,'concrete_medium'),(.311,'metal_dark')]):
                mb.add_cylinder(*pt(s,r),.018+i*.003,rad,rad,.003,mat,segments=24)
            for j in range(-2,3):
                slab(s+j*.09,r,.033,.024,.41,.004,'r05_rubber',0)
                slab(s,r+j*.09,.033,.41,.024,.004,'r05_rubber',0)
        # Small clusters of dry leaves and curb grit, confined to drainage edges.
        for _ in range(52):
            s=rng.uniform(72,227)
            if 150<s<189: continue
            for _ in range(rng.randrange(3,10)):
                u=s+rng.gauss(0,.57)
                r=side*(13.94-abs(rng.gauss(0,.21)))
                ang=rng.uniform(-pi,pi); a=rng.uniform(.028,.067)
                mb.add_quad((*pt(u+a*cos(ang),r+a*sin(ang)),.021),
                            (*pt(u+a*.43*sin(ang),r-a*.43*cos(ang)),.027),
                            (*pt(u-a*cos(ang),r-a*sin(ang)),.022),
                            (*pt(u-a*.43*sin(ang),r+a*.43*cos(ang)),.019),
                            rng.choice(['r05_road_fence','tree_bark','tactile_paving_yellow']))
