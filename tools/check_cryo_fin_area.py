"""Blender 4.3: compare added radiating area in the frozen cryocooler layout."""
import bpy, math, sys, json, random
from pathlib import Path
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
baseline, out = (Path(arg).resolve() for arg in sys.argv[sys.argv.index('--')+1:])
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(baseline))
s=bpy.context.scene
s.name='Orion / Cryocooler radiator area trade'
def mat(name,rgb,m=.3):
    q=bpy.data.materials.new(name);q.diffuse_color=(*rgb,1);q.use_nodes=True
    p=q.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=.43
    return q
clear=mat('Low-temperature panel',(.10,.51,.61))
added=mat('Added active area',(.93,.43,.09))
def part(n,center,dim,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=center)
    o=bpy.context.object;o.name=n;o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(m)
    return o
MODES = {
    'baseline': ((12,18.2,-.65,.65), []),
    'wider': ((12,18.2,-.75,.75), [(12,18.2,-.75,-.65),(12,18.2,.65,.75)]),
    'longer': ((12,19.3,-.65,.65), [(18.2,19.3,-.65,.65)]),
}
def panel(name,rect,side,m):
    x0,x1,y0,y1=rect
    return part('COOL | '+name+' '+str(side),((x0+x1)/2,(y0+y1)/2,side*3.165),(x1-x0,y1-y0,.07),m)
def active_mode(mode, display=False):
    for o in list(s.objects):
        if o.name.startswith('COOL | '):
            bpy.data.objects.remove(o,do_unlink=True)
    total,extras=MODES[mode]
    qs=[]
    for side in (-1,1):
        if display:
            qs.append(panel('original',MODES['baseline'][0],side,clear))
            for i, patch in enumerate(extras):
                qs.append(panel('added '+str(i+1),patch,side,added))
        else:
            qs.append(panel(mode,total,side,clear))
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
def view(side,rect,n=60000,seed=2047):
    x0,x1,y0,y1=rect
    rng=random.Random(seed)
    hit=Counter()
    for _ in range(n):
        a,b,u,v=(rng.random() for j in range(4))
        r,phi=math.sqrt(u),2*math.pi*v
        p=Vector((x0+(x1-x0)*a,y0+(y1-y0)*b,side*(3.2+1e-4)))
        d=Vector((r*math.cos(phi),r*math.sin(phi),side*math.sqrt(1-u)))
        _,_,i,_=bvh.ray_cast(p,d,1000)
        hit['clear']+=i is None
        if i is not None:hit[idx[i]]+=1
    return dict(hit)

SIGMA=5.670374419e-8
POWER_DENSITY=.90*SIGMA*275**4
N=60000
result={'temperature_k':275,'emissivity':.9,'reference_load_w':4050,'samples_per_patch':N,'modes':{}}
for mode,(total,extras) in MODES.items():
    record={'geometry':diagnostics(mode,active_mode(mode)),'patches':[]}
    for side in (-1,1):
        for i,rect in enumerate([MODES['baseline'][0],*extras]):
            x0,x1,y0,y1=rect
            counts=view(side,rect,n=N,seed=2047+side if i==0 else 2047+side+100*i)
            area=(x1-x0)*(y1-y0)
            record['patches'].append({'face_sign':side,'rect_xy_m':rect,'area_m2':area,'first_hit_counts':counts})
    record['area_m2']=sum(p['area_m2'] for p in record['patches'])
    record['sky_equivalent_area_m2']=sum(p['area_m2']*p['first_hit_counts']['clear']/N for p in record['patches'])
    record['direct_to_space_w']=POWER_DENSITY*record['sky_equivalent_area_m2']
    result['modes'][mode]=record
(out/'cryo-fin-area.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
assert all(p['first_hit_counts']['clear']==n for p,n in zip(result['modes']['baseline']['patches'],(47233,47428)))
close=bpy.data.objects['C1 | both trial orientations']
close.location=(16,-26,24)
close.rotation_euler=(Vector((14.7,0,0))-close.location).to_track_quat('-Z','Y').to_euler()
close.data.ortho_scale=16.5
wide=bpy.data.objects['C2 | whole ship']
s.render.film_transparent=True
s.cycles.samples=24
s.cycles.use_denoising=False
for l in s.view_layers:
    l.cycles.use_denoising=False
def render(n,c,w,h):
    s.camera=c
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.resolution_percentage=100
    s.render.filepath=str(out/(n+'.png'))
    bpy.ops.render.render(write_still=True)
for mode in ('wider','longer'):
    active_mode(mode, display=True)
    render(mode,close,1200,680)
active_mode('wider', display=True)
render('whole',wide,1800,680)
s.render.filepath='//cryo-fin-area.png'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Orion-Cryo-Fin-Area.blend'),compress=True)
