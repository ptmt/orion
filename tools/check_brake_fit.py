import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.context.scene.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
meshes=[]
for o in bpy.context.scene.objects:
 if o.type!='MESH' or o.hide_render: continue
 e=o.evaluated_get(dg)
 m=e.to_mesh()
 m.calc_loop_triangles()
 v=[e.matrix_world @ w.co for w in m.vertices]
 p=[tuple(t.vertices) for t in m.loop_triangles]
 e.to_mesh_clear()
 if v and p: meshes.append((o.name,v,p))
fore=[(n,v,p) for n,v,p in meshes if min(w.x for w in v)<4.0]
N=96
def rings(a,b,r,s):
 ax=(b-a).normalized()
 u=ax.cross(Vector((0,0,1))).normalized()
 v=ax.cross(u).normalized()
 return ([o + radius*(math.cos(k*math.tau/N)*u+math.sin(k*math.tau/N)*v)
          for o,radius in [(a,r),(b,s)] for k in range(N)],
         [tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]+
         [(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)])
def query(a,b,r,s):
 ax=(b-a).normalized()
 length=(b-a).length
 v,p=rings(a,b,r,s)
 tree=BVHTree.FromPolygons(v,p)
 def hit(w):
  t=(w-a).dot(ax)
  return 0<=t<=length and ((w-a)-t*ax).length <= r+(s-r)*t/length
 def box(v):
  return [(min(w[i] for w in v),max(w[i] for w in v)) for i in range(3)]
 bb=box(v)
 hits=[]
 for name,w,p2 in meshes:
  wb=box(w)
  if any(hi<lo2 or hi2<lo for (lo,hi),(lo2,hi2) in zip(bb,wb)):continue
  t=BVHTree.FromPolygons(w,p2,all_triangles=True)
  if tree.overlap(t) or any(hit(x) for x in w): hits.append(name)
 return sorted(hits)
def config(x,phi,ang,r=3.7):
 radial=Vector((0,math.cos(math.radians(phi)),math.sin(math.radians(phi))))
 p=x*Vector((1,0,0))+r*radial
 th=math.radians(ang)
 axis=Vector((-math.cos(th),0,0))+math.sin(th)*radial
 return p,axis
def check(x,phi,ang,rad=3.7):
 p,d=config(x,phi,ang,rad); L=5
 r=.15
 # 100 mm enlargement along radii normal to plume axis; not heat or backflow.
 return dict(plume=query(p,p+d*L,r,r+L*math.tan(math.radians(10))),
             guarded=query(p,p+d*L,r+.1,r+.1+L*math.tan(math.radians(10))),
             housing=query(p-d*.75,p,.26,.26))
def shadow(p, d):
    _, v, f = next(z for z in fore if z[0]=="Placeholder absorber envelope")
    tree = BVHTree.FromPolygons(v,f,all_triangles=True)
    circle = rings(p,p+d,.15,.15)[0][:N]
    angles = [Vector((-1,0,0))] + [
        Vector((-1, math.tan(math.radians(1))*math.cos(i*math.tau/32),
                 math.tan(math.radians(1))*math.sin(i*math.tau/32))).normalized()
        for i in range(32)]
    hits = sum(tree.ray_cast(q, t, 5)[0] is not None
               for q in [p]+circle for t in angles)
    return dict(blocked=hits, rays=(1+N)*len(angles))


def report():
    results=[]
    for x in [2,2.25,2.5]:
        for az in range(0,180,15):
            results.append(dict(x_m=x, azimuth_deg=az, pair=[
                check(x,az+i,35) for i in [0,180]]))
    return dict(screened_mesh_objects=len(meshes), results=results,
                direct_pair=[check(-.85,i,0,2.7) for i in [0,180]],
                direct_shadow=[shadow(*config(-.85,i,0,2.7)) for i in [0,180]],
                tucked_shadow=[shadow(*config(2.25,i,35)) for i in [45,225]])


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    with open(args[0],'w') as f:
        json.dump(report(),f,indent=2)
