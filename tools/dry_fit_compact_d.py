"""D-only winding/flange envelope dry-fit against the Orion film geometry."""
import json, math, sys
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).parent))
import check_brake_fit as bf

def path(x,z,hx,hy,r):
    points=[]
    for u,v,a in ((hx-r,hy-r,0),(-hx+r,hy-r,math.pi/2),(-hx+r,-hy+r,math.pi),(hx-r,-hy+r,3*math.pi/2)):
        for j in range(13):
            t=a+j*math.pi/24
            points.append((x+u+r*math.cos(t),v+r*math.sin(t),z))
    return points

def evaluated(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    m=e.to_mesh()
    m.calc_loop_triangles()
    v=[e.matrix_world @ w.co for w in m.vertices]
    f=[tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    return o.name,v,f

def tube(name,pts,r):
    c=bpy.data.curves.new(name,'CURVE')
    c.dimensions='3D'
    c.bevel_depth=r
    c.bevel_resolution=5
    p=c.splines.new('POLY')
    p.points.add(len(pts)-1)
    for vertex,v in zip(p.points,pts):
        vertex.co=(*v,1)
    p.use_cyclic_u=True
    o=bpy.data.objects.new(name,c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    row=evaluated(o)
    bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.curves.remove(c)
    return row

def cutoff(vertices):
    return min(4.1-math.hypot(w.y,w.z)-w.x*math.tan(math.radians(1)) for w in vertices)

def signed_b(packs):
    x=np.arange(-80,.00001,.02)
    points=np.c_[x,np.zeros(len(x)),np.zeros(len(x))]
    vals=np.zeros_like(x)
    for path in packs:
        p=np.array(path)
        v=np.roll(p,-1,axis=0)-p
        for t in (1/6,.5,5/6):
            r=points[:,None,:]-(p+t*v)[None,:,:]
            vals+=1e-7/8*np.sum(np.cross(v[None,:,:]/3,r)[:,:,2]/np.linalg.norm(r,axis=-1)**3,axis=1)
    return 1e9*float(np.sum((vals[:-1]+vals[1:])*.5*np.diff(x)))

bpy.context.scene.frame_set(1)
full=[evaluated(o) for o in bpy.context.scene.objects
      if o.type in {'MESH','CURVE','SURFACE','FONT'} and not o.hide_render]
full=[r for r in full if r[1] and r[2]]
assert len(full)==583
removed=[r for r in full if r[0].startswith(('D upper /','D lower /','D /'))]
assert any('separated feed' in n for n,v,f in removed)
base=[r for r in full if not r[0].startswith(('D upper /','D lower /','D /'))]
fixed=[(n,BVHTree.FromPolygons(v,f,all_triangles=True)) for n,v,f in base
       if min(p.x for p in v)<15 and max(p.x for p in v)>12]
results=[]
for hy,z in ((4.47,4.18),(2.15,2.7),(2.45,2.4)):
    pack=[]
    rows=[]
    for sign,side in ((1,'upper'),(-1,'lower')):
        rows.append(tube(side+' flange',path(13.37,sign*z,.86,hy,.57),.244))
        for j in range(8):
            w=path(13.37,sign*(z+.21+.013*j),.73+.02*j,hy-.13+.02*j,.49+.02*j)
            pack.append(w)
            rows.append(tube(side+f' winding {j+1}',w,.025))
    hit={}
    for n,v,f in rows:
        t=BVHTree.FromPolygons(v,f,all_triangles=True)
        cross=[k for k,g in fixed if t.overlap(g)]
        if cross: hit[n]=sorted(cross)
    bf.meshes=base+rows
    bf.fore=[r for r in base if min(v.x for v in r[1])<4]
    brake={az:bf.check(2.25,az,35) for az in (30,120,210,300)}
    results.append(dict(half_y=hy,abs_z=z,
        flange_margin_m=min(cutoff(v) for n,v,f in rows if 'flange' in n),
        winding_margin_m=min(cutoff(v) for n,v,f in rows if 'winding' in n),
        external_triangle_crossings=hit,brake=brake,signed_Bz_x_minus80_to_0_nTm_per_Aturn=signed_b(pack)))
r=dict(evaluated=len(full),removed_D=[n for n,_,_ in removed],results=results)
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(r,indent=2)+'\n')
