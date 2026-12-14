"""Blender 4.3: screen hot-wing layouts on the same saved Orion film mesh."""
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out=Path(sys.argv[sys.argv.index("--")+1])
out.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
hot_prefix=("Emitter surface","Panel backing seam","Longitudinal radiator header","Panel standoff")
def read(ob):
    ev=ob.evaluated_get(dg)
    m=ev.to_mesh()
    p=[ev.matrix_world@v.co for v in m.vertices]
    f=[tuple(q.vertices) for q in m.polygons]
    ev.to_mesh_clear()
    return p,f

rows=[(ob,*read(ob)) for ob in s.objects if ob.type in ("MESH","CURVE") and not ob.hide_render]
hot=[(ob,p,f) for ob,p,f in rows if ob.name.startswith(hot_prefix)]
plates=[ob for ob,_,_ in hot if ob.name.startswith("Emitter surface")]
flanges=[(ob.name,p) for ob,p,_ in rows if "racetrack cryostat flange" in ob.name]
assert len(hot)==134 and len(plates)==22 and len(flanges)==8

def bvh(meshes):
    verts,faces=[],[]
    for pts,faces0 in meshes:
        n=len(verts); verts.extend(pts)
        faces.extend(tuple(i+n for i in f) for f in faces0)
    return BVHTree.FromPolygons(verts,faces)

def tube(a,b,r):
    axis=(b-a).normalized()
    u=axis.cross(Vector((1,0,0))).normalized()
    v=axis.cross(u)
    n=12
    pts=[end + r*(u*math.cos(j*math.tau/n)+v*math.sin(j*math.tau/n))
         for end in (a,b) for j in range(n)]
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return pts,faces

def hull(points):
    p=sorted(set((round(a,6),round(b,6)) for a,b in points))
    def half(seq):
        chain=[]
        for x in seq:
            while len(chain)>1:
                a,b=chain[-2:]
                if (b[0]-a[0])*(x[1]-a[1])-(b[1]-a[1])*(x[0]-a[0])>0: break
                chain.pop()
            chain.append(x)
        return chain
    return half(p)[:-1]+half(reversed(p))[:-1]

# Cosine-weighted hemisphere, same deterministic grid and directions per face.
def clear_sky(tree, tr, cant, grid, ndir):
    clear=[0,0]; total=[0,0]
    for ob in plates:
        x,y,_=ob.location
        sg=1 if y>0 else -1
        u=Vector((1,0,0))
        v=Vector((0,math.cos(cant),sg*math.sin(cant)))
        n=u.cross(v)
        if cant:
            n=-n  # first canted face points away from the ship centerline
        center=tr(ob.location,sg)
        for k,face in enumerate((1,-1)):
            normal=n*face
            for i in range(grid):
                for j in range(grid):
                    p=center+u*(1.95*((i+.5)/grid-.5))+v*(1.65*((j+.5)/grid-.5))+normal*.026
                    for a in range(ndir):
                        r=math.sqrt((a+.5)/ndir)
                        phi=math.tau*((a*.618033988749895+(i*grid+j)*.381966011250105)%1)
                        dr=u*(r*math.cos(phi))+v*(r*math.sin(phi))+normal*math.sqrt(1-r*r)
                        clear[k]+=tree.ray_cast(p,dr,120)[0] is None
                        total[k]+=1
    return [clear[k]/total[k] for k in range(2)]

variants=[("Current wings",4.10,0,0),("Larger nose disk",4.695,0,0),
          ("Bring wings inward",4.10,.65,0),("Cant plates 85 degrees",4.10,0,85)]
data=[]
for title,rad,inward,a in variants:
    cant=math.radians(a)
    def tr(p,side):
        yp=p.y*side-2.825
        return Vector((p.x,side*(2.825-inward+yp*math.cos(cant)-p.z*math.sin(cant)),
                       yp*math.sin(cant)+p.z*math.cos(cant)))
    transformed=[]
    for ob,p,f in hot:
        side=1 if ob.location.y>0 else -1
        if not (inward or a):
            pp,ff=p,f
        elif ob.name.startswith("Panel standoff"):
            tie=ob.name.startswith("Panel standoff tie")
            x=ob.location.x
            near=Vector((x,side*1.09,-.8 if tie else .83))
            far=tr(Vector((x,side*(1.97 if tie else 3.68),0)),side)
            pp,ff=tube(near,far,.068 if tie else .07)
        else:
            pp,ff=[tr(v,side) for v in p],f
        transformed.append((ob.name,side,pp,ff))
    gain=math.tan(math.radians(1))
    allpoints=[p for _,_,pp,_ in transformed for p in pp]
    g=rad-max(math.hypot(p.y,p.z)+p.x*gain for p in allpoints)
    disk=[Vector((0,rad*math.cos(i*math.tau/128),rad*math.sin(i*math.tau/128))) for i in range(128)]
    tree=bvh([(p,f) for ob,p,f in rows if not ob.name.startswith(hot_prefix)]
             + [(p,f) for _,_,p,f in transformed]+[(disk,[tuple(range(128))])])
    sky=clear_sky(tree,tr,cant,6,48)
    sky_check=clear_sky(tree,tr,cant,8,64)
    dirs=[]
    for dy,dz in ((gain,0),(0,gain)):
        def project(p):
            return p.y+p.x*dy,p.z+p.x*dz
        edge=[hull(project(p) for _,sign,pts,_ in transformed if sign==side for p in pts) for side in (-1,1)]
        fl=[hull(project(p) for p in pts) for _,pts in flanges]
        m=rad-max(math.hypot(*project(p)) for p in allpoints)
        dirs.append({"margin":m,"hot":edge,"flanges":fl})
    data.append({"name":title,"radius":rad,"worst":g,"sky":sky,
                 "sky_check":sky_check,"dirs":dirs,
                 "flange_axial":rad-max(math.hypot(p.y,p.z) for _,pts in flanges for p in pts)})
    print(title,round(g,3),[round(t["margin"],3) for t in dirs],sky,sky_check,flush=True)
(out/"shadow-review.json").write_text(json.dumps(data,indent=2)+"\n")
