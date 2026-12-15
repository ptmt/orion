"""Install trial hot wings in the evaluated Orion film hull; do not save over it."""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).parent))
import check_brake_fit as bf

X0,X1,R0,R1=26.2,51.2,3.50,3.05
ALPHA=math.tan(math.radians(1))
HOT=("Emitter surface","Panel backing seam","Longitudinal radiator header","Panel standoff")
def outer(x):
    return R0+(R1-R0)*(x-X0)/(X1-X0)
def radial(x,r,a,h=0):
    return Vector((x,r*math.cos(a)-h*math.sin(a),r*math.sin(a)+h*math.cos(a)))
def make(v,f):
    return BVHTree.FromPolygons(v,f)
def merged(rows):
    v,f=[],[]
    for _,p,q in rows:
        k=len(v)
        v.extend(p)
        f.extend(tuple(k+j for j in face) for face in q)
    return make(v,f)
def hull(p):
    p=sorted(set((round(v.y,5),round(v.z,5)) for v in p))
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

bpy.context.scene.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
raw=[]
for o in bpy.context.scene.objects:
    if o.type not in {'MESH','CURVE','SURFACE','FONT'} or o.hide_render:
        continue
    e=o.evaluated_get(dg)
    m=e.to_mesh()
    m.calc_loop_triangles()
    v=[e.matrix_world @ w.co for w in m.vertices]
    f=[tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    if v and f:
        raw.append((o.name,v,f))
base=[r for r in raw if not r[0].startswith(HOT)]
flanges=[(n,v,f) for n,v,f in base if 'racetrack cryostat flange' in n]
assert len(flanges)==8 and len(raw)-len(base)==134
aft=[(n,v,f,make(v,f)) for n,v,f in base if max(p.x for p in v)>=X0-.1 and min(p.x for p in v)<=X1+.1]
def wing(phi,inner,guard=0.):
    meshes=[]
    for j in range(4):
        a=math.radians(phi+90*j)
        v=[radial(x,r,a,h) for h in (-.023-guard,.023+guard) for x,r in [(X0-guard,inner-guard),(X1+guard,inner-guard),(X1+guard,R1+guard),(X0-guard,R0+guard)]]
        meshes.append((f'plate {j+1}',v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]))
        for name,rs,rad in [('outer edge',(R0,R1),.035),('inner header',(inner,inner),.055)]:
            v,f=bf.rings(radial(X0-guard,rs[0],a),radial(X1+guard,rs[1],a),rad+guard,rad+guard)
            meshes.append((f'{name} {j+1}',v,f))
        # Mounts are tested separately: existing contact is not a designed joint.
    return meshes
def contacts(meshes):
    hits={}
    for n,v,f in meshes:
        tree=make(v,f)
        c=[name for name,_,_,t in aft if tree.overlap(t)]
        if c: hits[n]=sorted(c)
    return hits

def mounts(phi,inner):
    meshes=[]
    for j in range(4):
        a=math.radians(phi+90*j)
        for i,x in enumerate((X0+.1,(X0+X1)/2,X1-.1)):
            v,f=bf.rings(radial(x,1.36,a),radial(x,inner+.06,a),.055,.055)
            meshes.append((f'mount {j+1}.{i+1}',v,f))
    return meshes
def sky(tree,phi,inner,ngrid,ndir):
    clear=total=0.
    for j in range(4):
        a=math.radians(phi+90*j)
        u=Vector((1,0,0))
        v=radial(0,1,a)
        n=u.cross(v)
        for side in (-1,1):
            normal=side*n
            for i in range(ngrid):
                x=X0+(X1-X0)*(i+.5)/ngrid
                width=outer(x)-inner
                for l in range(ngrid):
                    p=radial(x,inner+width*(l+.5)/ngrid,a)+normal*.024
                    for k in range(ndir):
                        r=math.sqrt((k+.5)/ndir)
                        phase=math.tau*((k*.618033988749895+(i*ngrid+l)*.381966011250105)%1)
                        dr=u*(r*math.cos(phase))+v*(r*math.sin(phase))+normal*math.sqrt(1-r*r)
                        total+=width
                        if tree.ray_cast(p,dr,120)[0] is None: clear+=width
    return clear/total
def front(meshes):
    # All film geometry except the old hot assemblies, plus the new hot geometry.
    bf.meshes=base+meshes
    bf.fore=[r for r in base if min(v.x for v in r[1])<4]
    ans=[]
    for az in (30,120,210,300):
        row=bf.check(2.25,az,35)
        row.update(azimuth_deg=az,aperture=bf.shadow(*bf.config(2.25,az,35)))
        ans.append(row)
    return ans
report={'evaluated_objects':len(raw),'removed_hot_objects':len(raw)-len(base),'variants':[]}
report['flanges']=[dict(name=n,axial_radius=max(math.hypot(p.y,p.z) for p in v),
    tilted_radius=max(math.hypot(p.y,p.z)+p.x*ALPHA for p in v), hull=hull(v)) for n,v,_ in flanges]
for phi in range(0,90,5):
    for inner in (1.55,1.70,1.85,2.0):
        w=wing(phi,inner)
        c=contacts(w)
        guard=tuple(round(4.1-max(math.hypot(p.y,p.z)+p.x*ALPHA for n,v,f in w if n.startswith(k) for p in v),6) for k in ('plate','outer edge','inner header'))
        report['variants'].append(dict(phi=phi,inner=inner,crossings=c,guard=guard))
opts=[x for x in report['variants'] if not x['crossings']]
opts.sort(key=lambda t:(t['inner'],abs(t['phi']-45)))
guarded=[]
for phi in range(0,90,5):
    for inner in (1.85,1.9,1.95,2.0):
        c=contacts(wing(phi,inner,.05))
        if not c: guarded.append((phi,inner))
report['guard_50mm_clear']=guarded
guarded.sort(key=lambda t:(t[1],abs(t[0]-45)))
probes=[(45,1.55),(35,1.85),(35,1.9),(35,1.95)]+guarded[:2]
probes=list(dict.fromkeys(probes))
report['fit_guards']=[dict(phi=phi,inner=inner,crossings={str(mm):contacts(wing(phi,inner,mm/1000)) for mm in (0,20,50,100)}) for phi,inner in probes]
nx=192
disk=[Vector((0,4.1*math.cos(i*math.tau/nx),4.1*math.sin(i*math.tau/nx))) for i in range(nx)]
report['probes']=[]
for phi,inner in dict.fromkeys(probes):
    wingrows=wing(phi,inner)
    m=mounts(phi,inner)
    tree=merged(base+wingrows+m+[('ideal disk',disk,[tuple(range(nx))])])
    area=8*(X1-X0)*((R0+R1)/2-inner)
    vals=[sky(tree,phi,inner,8,64),sky(tree,phi,inner,12,96)]
    heat=area*vals[-1]*.9*5.670374419e-8*1200**4/1e6
    report['probes'].append(dict(phi=phi,inner=inner,area=area,sky=vals,direct_MW=heat,
        drive_ppm=(heat-5)/(.708983846644*(100+.01*area)),mount_crossings=contacts(m),front=front(wingrows+m)))
Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(report,indent=2)+'\n')
