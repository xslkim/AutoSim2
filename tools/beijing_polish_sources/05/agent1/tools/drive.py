import sys,math,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render import setup,examine,renderer
from mathutils import Vector
from r5 import *
def gates():
    a=math.atan2(61.014,134.229)
    def q(s,v):return [-13179.417+math.cos(a)*s-math.sin(a)*v,14322.06+math.sin(a)*s+math.cos(a)*v]
    return [('original_gate',[[-13155,14333.1],[-13073,14370.1]],False),
            ('east_approach',[q(18,-1.53),q(106,-1.53)],False),
            ('west_through',[q(135,1.56),q(114,1.78),q(95,1.48),q(18,1.48)],False),
            ('east_through',[q(18,-1.53),q(81,-1.53),q(109,-2.58),q(129,-2.58)],False)]
def getlines(c):
    if c=='joint':return paths_joint()
    if c=='H02':return gates()
    if c in DUO:
        lines=p.lines(c)
        if c=='H03':
            a=math.atan2(54.87,177.94)
            lines.append(('eastjoin',[[-13866.44+math.cos(a)*s-math.sin(a)*4.65,15596.41+math.sin(a)*s+math.cos(a)*4.65] for s in (196,178)],False))
        return lines
    job=JOBS[c[:3]]
    lines=[('path'+str(i),q,False) for i,q in enumerate(read(base(c[:3])/'assignment.json')['paths'])]
    if c=='F01':
        lines+=[('trolley_south',[[-5180.2,-10566],[-5178.95,-10593]],False),('trolley_bridge',[[-5180.2,-10566],[-5181.75,-10529]],False)]
    if c=='H06':
        lines+=[('station_west',[[-12788.0,14245],[-12816.5,14293]],False),('station_east',[[-12783,14259],[-12803.,14292.5]],False)]
    return lines
def checks(c,ver):
    sc,gpu=setup(1);parts=[]
    if c=='joint':
        parts=[CPU/(('union' if ver=='after' else 'union-before') if job==JOBS['H02'] else ver)/job/'core' for job in read(p.JOIN/'sources.json')]+[CPU/ver/'joined/shangdi/tower']+([CPU/'apron'] if ver=='after' else [])
    elif c=='C09north':parts=[paths('C09',ver)[0],p.OLD/'taiyanggong-north/core']
    else:parts=paths(c,ver)
    for f in parts:renderer.load_section(sc,f,True,preview=f.name=='context')
    bpy.context.view_layer.update()
    lines=getlines(c)
    result=examine(sc,lines)
    result.update(parts=[key(x)for x in parts],lines=lines)
    if c in JOBS:
        views0=read(paths(c,ver)[0].parent/'views.json')
        result['coverage']=renderer.coverage(sc,views0)
    if c=='C09':
        bpy.context.view_layer.update()
        graph=bpy.context.evaluated_depsgraph_get()
        def top(x,y):
            a=math.radians(-38.6)
            v=Vector((-1370.8+math.cos(a)*x-math.sin(a)*y,6653.1+math.sin(a)*x+math.cos(a)*y,1.75))
            ok,pt,_,idx,obj,_=sc.ray_cast(graph,v,Vector((0,0,-1)),distance=2.)
            return (obj.name,round(pt.z,3),obj.material_slots[obj.data.polygons[idx].material_index].name) if ok else None
        result['steps']={y:[top(x,y) for x in [19.72,20.06,20.45,20.81,21.15]] for y in [34.2,35.9,37.6]}
    save(A/(c+'-'+ver+'-drive.json'),result)
    print(c,[(v['id'],v['bad'],v['hits']) for s in ['runs','fixed'] for v in result[s] if v['bad'] or v['hits']],flush=True)

def paths_joint():
    spec=p.read(p.JOIN/'plan.json')
    paths=[]
    for key,xy,bearing,_,offset in spec['seams']:
        a=math.radians(bearing)
        f=Vector((math.sin(a),math.cos(a)))
        c=Vector(xy)+offset*Vector((f.y,-f.x))
        paths.append((key,[list(c+n*f) for n in (-10,10)],True))
    for job in p.read(p.JOIN/'sources.json'):
        for i,row in enumerate(p.read(p.OLD/job/'assignment.json')['paths']):
            paths.append((job+'-'+str(i+1),row,False))
    paths.extend((k,pts,False) for k,pts in spec['special'].items())
    assert [k for k,_,_ in paths]==spec['directions']+spec['routes']+list(spec['special'])
    return paths


ver,*sites=sys.argv[sys.argv.index('--')+1:]
for c in sites or ['H02','C09','C09north','F01','H06','H01','H03','joint']:checks(c,ver)
