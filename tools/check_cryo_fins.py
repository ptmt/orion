"""Blender 4.3: dry-fit two cryocooler radiator orientations on a combined study."""
import bpy, math, sys, json, random
from pathlib import Path
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r0, layout, out=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:])
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(layout))
s=bpy.context.scene
s.name='Orion / Cryocooler radiator orientation study'
fore=next(c for c in s.collection.children if c.name.startswith('02'))
for o in list(fore.objects):
    if 'Secondary shield' not in o.name:
        bpy.data.objects.remove(o,do_unlink=True)
with bpy.data.libraries.load(str(r0),link=False) as (src,dst):
    dst.collections=[n for n in src.collections if n[:2] in {'04','05','06','07','08'}]
rc=s.collection.children
for c in dst.collections:
    c.name='R0 | '+c.name
    c.hide_render=False
    rc.link(c)
def mat(name,rgb,m=.3):
    q=bpy.data.materials.new(name);q.diffuse_color=(*rgb,1);q.use_nodes=True
    p=q.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=.43
    return q
clear=mat('Low-temperature panel',(.10,.51,.61))
conflict=mat('Interference diagnostic',(.85,.12,.038))
def part(n,center,dim,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center)
    o=bpy.context.object;o.name=n;o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(m)
    return o
def active_mode(mode):
    old=[o for o in s.objects if o.name.startswith('COOL |')]
    for o in old: bpy.data.objects.remove(o,do_unlink=True)
    qs=[]
    for side in (-1,1):
        p=(15.1,side*3.165,0) if mode=='lateral' else (15.1,0,side*3.165)
        dim=(6.2,.07,1.30) if mode=='lateral' else (6.2,1.30,.07)
        qs.append(part('COOL | '+mode+' '+str(side),p,dim,conflict if mode=='lateral' else clear))
    bpy.context.view_layer.update()
    return qs
def geometry():
    g=bpy.context.evaluated_depsgraph_get()
    ans={}
    for o in s.objects:
        if o.type not in {'MESH','CURVE','FONT'} or o.name.startswith('COOL |'):
            continue
        ev=o.evaluated_get(g);me=ev.to_mesh()
        if not me: continue
        me.calc_loop_triangles()
        coords=[ev.matrix_world@v.co for v in me.vertices]
        faces=[tuple(f.vertices) for f in me.loop_triangles]
        ev.to_mesh_clear()
        if faces: ans[o.name]=coords,faces
    return ans
g=geometry()
def intersect_box(tr,low,high):
    p=list(tr)
    for k in range(3):
        for edge,sig in ((low[k],1),(high[k],-1)):
            if not p:return False
            new=[]
            for a,b in zip(p,p[1:]+p[:1]):
                da,db=(a[k]-edge)*sig,(b[k]-edge)*sig
                if da>=0:new.append(a)
                if (da>=0)!=(db>=0):new.append(a.lerp(b,da/(da-db)))
            p=new
    return bool(p)
def bounds(points):
    return [min(p[k] for p in points) for k in range(3)],[max(p[k] for p in points) for k in range(3)]
def disjoint(a,b,c,d):
    return any(b[k]<c[k] or d[k]<a[k] for k in range(3))
box_bounds={n:bounds(vs) for n,(vs,fs) in g.items()}
def diagnostics(mode,panels):
    res={}
    for oq in panels:
        vs=[oq.matrix_world@Vector(v) for v in oq.bound_box]
        lo,hi=bounds(vs)
        padded=([x-.10 for x in lo],[x+.10 for x in hi])
        record={}
        for label,(a,b) in [('surface_intersections',(lo,hi)),('padded_envelope_intersections',padded)]:
            found=[]
            for n,(v,f) in g.items():
                lo2,hi2=box_bounds[n]
                if disjoint(a,b,lo2,hi2):continue
                if any(intersect_box([v[j] for j in indices],a,b) for indices in f):
                    found.append(n)
            record[label]=sorted(found)
        record['padded_disc_margin_m']={str(deg):4.10-max(math.hypot(y,z)+x*math.tan(math.radians(deg))
            for x in [padded[0][0],padded[1][0]]
            for y in [padded[0][1],padded[1][1]]
            for z in [padded[0][2],padded[1][2]]) for deg in (1,2)}
        res[oq.name]=record
    return res
v_all=[];f_all=[];idx=[]
for name,(vs,fs) in g.items():
    i=len(v_all);v_all.extend(vs);f_all.extend(tuple(i+j for j in f) for f in fs);idx.extend([name]*len(fs))
bvh=BVHTree.FromPolygons(v_all,f_all,all_triangles=True)
def view(side,n=60000,seed=2047):
    rng=random.Random(seed)
    hit=Counter()
    for _ in range(n):
        a,b,u,v=(rng.random() for j in range(4))
        r,phi=math.sqrt(u),2*math.pi*v
        p=Vector((12+6.2*a,-.65+1.30*b,side*(3.2+1e-4)))
        d=Vector((r*math.cos(phi),r*math.sin(phi),side*math.sqrt(1-u)))
        _,_,i,_=bvh.ray_cast(p,d,1000)
        hit['clear']+=i is None
        if i is not None:hit[idx[i]]+=1
    return dict(hit)
def camera(n,eye,aim,scale):
    d=bpy.data.cameras.new(n);d.type='ORTHO';d.ortho_scale=scale
    o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=eye
    o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
close=camera('C1 | both trial orientations',(2,-30,18),(9,0,0),27.5)
wide=camera('C2 | whole ship',(1,-73,34),(27,0,0),63)
s.render.film_transparent=True
s.cycles.samples=24
s.cycles.use_denoising=False
for l in s.view_layers:l.cycles.use_denoising=False
def render(n,c,w,h):
    s.camera=c;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
result={}
for mode in ('lateral','rolled'):
    panel=active_mode(mode)
    result[mode]=diagnostics(mode,panel)
    render(mode,close,1200,630)
result['rolled_view_60000_per_face']={str(i):view(i,seed=2047+i) for i in (-1,1)}
render('whole',wide,1800,680)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Orion-Cryo-Fin-Study.blend'),compress=True)
(out/'cryo-fin-diagnostics.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')

