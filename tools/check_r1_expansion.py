"""Screen expanded radiators on the actual R1 hull. Not engineering release."""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT=Path(sys.argv[sys.argv.index('--')+1])
S=bpy.context.scene
S.frame_set(1)
assert S.name.startswith('Orion / Integration R1')
DG=bpy.context.evaluated_depsgraph_get()
X0,X1=26.2,51.2
TAN=math.tan(math.radians(1))
BASE_RADIUS=4.10
SIGMA=5.670374419e-8
BOX_FACES=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]

def cone(p,q,r0,r1,n=48):
    d=(q-p).normalized()
    u=d.cross(Vector((0,0,1))).normalized()
    v=d.cross(u)
    rings=[c+r*(math.cos(k*math.tau/n)*u+math.sin(k*math.tau/n)*v)
           for c,r in ((p,r0),(q,r1)) for k in range(n)]
    faces=[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)]
    return rings,faces+[tuple(reversed(range(n))),tuple(range(n,2*n))]

def merged(rows):
    v,f=[],[]
    for _,p,q in rows:
        k=len(v);v.extend(p);f.extend(tuple(k+j for j in g) for g in q)
    return BVHTree.FromPolygons(v,f)

def hot_name(n):
    return n.startswith(('H1 /','H2 /','H3 /','H4 /'))

base=[]
for ob in S.objects:
    if ob.hide_render or ob.type not in {'MESH','CURVE','SURFACE','FONT'} or hot_name(ob.name):
        continue
    e=ob.evaluated_get(DG); m=e.to_mesh(); m.calc_loop_triangles()
    v=[e.matrix_world @ q.co for q in m.vertices]
    f=[tuple(q.vertices) for q in m.loop_triangles]
    e.to_mesh_clear()
    if v and f:base.append((ob.name,v,f))
aft=[(n,merged([(n,v,f)])) for n,v,f in base
     if max(p.x for p in v)>=X0-.2 and min(p.x for p in v)<=X1+.2]

def rz(x,r,a,h=0):
    return Vector((x,r*math.cos(a)-h*math.sin(a),r*math.sin(a)+h*math.cos(a)))

def profiles(count,phi,inner,wide,grow=0):
    for j in range(count):
        a=math.radians(phi+360*j/count)
        v=[rz(x,r,a,h) for h in (-.023-grow,.023+grow)
           for x,r in ((X0-grow,inner-grow),(X1+grow,inner-grow),
                       (X1+grow,3.05+wide+grow),(X0-grow,3.50+wide+grow))]
        yield (f'plate {j+1}',v,BOX_FACES)
        for name,(r0,r1),rad in [('outer edge',(3.50+wide,3.05+wide),.035),
                                  ('inner header',(inner,inner),.055)]:
            v,f=cone(rz(X0-grow,r0,a),rz(X1+grow,r1,a),rad+grow,rad+grow,24)
            yield (f'{name} {j+1}',v,f)

def overlap(rows):
    result={}
    for n,v,f in rows:
        t=merged([(n,v,f)])
        hits=[q for q,tree in aft if t.overlap(tree)]
        if hits:result[n]=hits
    return result

def shield(rad):
    # Reference stopping plane only; not a new structural mesh.
    return ('ideal disk', [rz(0,rad,k*math.tau/192) for k in range(192)],[tuple(range(192))])

def guard(radius):
    # Use the same 35 degree aperture centers and plume proxy as the fore brake report.
    # An added annulus may have thickness; check a proxy disk at three stations.
    rmin=[]
    for xs in (-.20,0.,.20):
        hits=[]
        vmin=1e9
        for a in map(math.radians,(30,120,210,300)):
            p=rz(2.25,3.70,a)
            d=Vector((-math.cos(math.radians(35)),0,0))+rz(0,math.sin(math.radians(35)),a)
            v,f=cone(p,p+5*d,.25,.25+5*math.tan(math.radians(10)),192)
            for k in range(192):
                p0,p1=v[k],v[k+192]
                if (p0.x-xs)*(p1.x-xs)<=0:
                    p2=p0.lerp(p1,(xs-p0.x)/(p1.x-p0.x))
                    vmin=min(vmin,math.hypot(p2.y,p2.z))
        rmin.append(vmin-radius)
    return min(rmin),rmin

def sky(rows,count,phi,inner,wide,radius,ng=10,nd=80):
    tree=merged(base+rows+[shield(radius)])
    by=[]
    for j in range(count):
        a=math.radians(phi+360*j/count)
        u=Vector((1,0,0));v=rz(0,1,a);n=u.cross(v)
        by_sector=[0.]*4
        total=0.
        for side in (-1,1):
            normal=side*n
            for i in range(ng):
                x=X0+(X1-X0)*(i+.5)/ng
                w=3.50+wide-.45*(x-X0)/(X1-X0)-inner
                for l in range(ng):
                    p=rz(x,inner+w*(l+.5)/ng,a)+normal*.0231
                    for k in range(nd):
                        r=math.sqrt((k+.5)/nd)
                        t=math.tau*((k*.618033988749895+(i*ng+l)*.381966011250105)%1)
                        dr=u*(r*math.cos(t))+v*(r*math.sin(t))+normal*math.sqrt(1-r*r)
                        total+=w
                        if tree.ray_cast(p,dr,120)[0] is None:by_sector[4*i//ng]+=w
        by.append([q/total for q in by_sector])
    return by

def power(area,sections,radius):
    view=[sum(row) for row in sections]
    # Scope: coupled 35 degree departure from the pinned ledger, plus new carried mass.
    unit_jet=92.84412332065541e12/102.75
    extra_disk_t=0.2*math.pi*(radius**2-4.1**2)
    carried=100+.01*area+extra_disk_t
    demand=5+unit_jet*carried*.25e-6/1e6
    factor=area*.989*.90*SIGMA*1200**4/1e6/len(view)
    full=factor*sum(view)
    # Cold but still installed failed blade; occlusion and carried mass remain.
    failed=full-factor*max(view)
    one_of_four_per_blade=full-factor*max(q for row in sections for q in row)
    return dict(extra_disk_t=extra_disk_t,required_MW=demand,all_MW=full,
                one_blade_out_MW=failed,one_sector_out_MW=one_of_four_per_blade,all_margin_MW=full-demand,
                one_out_margin_MW=failed-demand,one_sector_out_margin_MW=one_of_four_per_blade-demand,
                one_out_supported_jet_fraction=max(0,(failed-5)/(demand-5)))

if __name__ == '__main__':
    sweep=[]
    for count in (4,6,8):
        for phase in range(0,360//count,5):
            for inner in (1.90,1.95,2.00,2.05,2.10,2.15,2.20,2.25,2.30,2.35,2.40,2.45,2.50,2.55,2.60,2.65):
                if not overlap(list(profiles(count,phase,inner,0,.05))):
                    sweep.append((count,phase,inner))
    # For each blade count, preserve the lowest inner radius passing the guard;
    # sample all equally good phases at original tips to avoid picking only by area.
    picked={}
    for count in (4,6,8):
        opts=[x for x in sweep if x[0]==count]
        if not opts:continue
        min_r=min(x[2] for x in opts)
        val=[]
        for _,phi,inner in opts:
            if inner!=min_r:continue
            vs=sky(list(profiles(count,phi,inner,0)),count,phi,inner,0,4.1,8,24)
            val.append((sum(map(sum,vs)),phi,inner))
        _,phi,inner=max(val)
        picked[count]=(phi,inner)
    assert 4 in picked

    report=[]
    cases=[('R1 control',4,35,1.90,4.1,0.),('R1 widened control',4,35,1.90,4.30,.20)]
    for count,(phase,inner) in picked.items():
        for radius in (4.10,4.30,4.40,4.55,4.65):
            cases.append(('expansion',count,phase,inner,radius,round(radius-4.10,4)))
    for tag,count,phi,inner,radius,wide in cases:
        nominal=list(profiles(count,phi,inner,wide))
        margins={deg:min(radius-max(math.hypot(p.y,p.z)+p.x*math.tan(math.radians(deg)) for p in v) for n,v,f in nominal) for deg in (0,1,1.15,2)}
        rguard=margins[1]
        br,by=guard(radius)
        collisions=overlap(list(profiles(count,phi,inner,wide,.05)))
        area=2*count*(X1-X0)*(3.275+wide-inner)
        row=dict(tag=tag,blades=count,phi_deg=phi,inner_r_m=inner,tip_growth_m=wide,screen_diameter_m=2*radius,
                 emitting_area_m2=area,shadow_margin_1deg_m=rguard,shadow_margins_m=margins,plume_proxy_at_screen_zones_margin_m=br,
                 plume_plane_margins_m=by,guard_50mm_hits=collisions)
        if not collisions or tag.startswith('R1'):
            s1=sky(nominal,count,phi,inner,wide,radius,8,64)
            s2=sky(nominal,count,phi,inner,wide,radius,12,96)
            row.update(sky_coarse=[sum(x) for x in s1],sky_fine=[sum(x) for x in s2],sky_fine_by_sector=s2,heat=power(area,s2,radius),
                       heat_coarse=power(area,s1,radius))
        report.append(row)
        print(tag,count,phi,inner,radius,round(br,3),row.get('heat'),len(collisions),flush=True)
    OUT.write_text(json.dumps(dict(scene=S.name,picked=picked,passes_50mm_sweep=sweep,cases=report),indent=2)+'\n')
