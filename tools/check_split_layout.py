"""Civilian Orion exterior envelope & direct-sky checks; no propulsion hardware."""
import bpy, math, sys, json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from itertools import combinations
from math import sin, cos, pi, hypot, sqrt

TA=math.tan(pi/180)
PROFILE=[(18.5,1.6),(18.94,3.45),(19.71,5.12),(20.5,5.94),(38.5,5.94),(39.84,4),(40.5,1.6)]

def lathe(name, profile, cy=0, cz=0, n=64):
    vertices=[Vector((x,cy+r*cos(2*pi*j/n),cz+r*sin(2*pi*j/n))) for x,r in profile for j in range(n)]
    faces=[tuple(range(n-1,-1,-1))]
    for k in range(len(profile)-1):
        faces.extend((k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j) for j in range(n))
    faces.append(tuple((len(profile)-1)*n+j for j in range(n)))
    return (name,vertices,faces)

def capsule(name,a,b,r,y,z,g=0):
    a0=a+r
    b0=b-r
    q=r+g
    ring=[(a0-q*cos(pi*j/32),max(.00001,q*sin(pi*j/32))) for j in range(17)]
    ring += [(b0+q*sin(pi*j/32),max(.00001,q*cos(pi*j/32))) for j in range(17)]
    return lathe(name,ring,y,z,48)

def tree(items):
    vv=[]; ff=[]
    for _,v,f in items:
        ff.extend(tuple(len(vv)+i for i in p) for p in f);vv.extend(v)
    return BVHTree.FromPolygons(vv,ff)

def shape(D,L,lt,split,fin_inset=0):
    half=D/2
    x0=41.1; tx=x0+lt; xf=tx+.05; end=L-4.8
    edge=half-.15-TA*tx
    R=lambda x:half-.15-TA*x-fin_inset
    rr=min((edge-2.05)/2,(edge*sin(pi/12)-.05)/(1+sin(pi/12)))-.025
    axis=edge-rr
    # Keep slot centers and derate capsule radius 32 mm to preserve 150 mm
    # in the forward screen after 50 mm mesh inflation.
    rr-=.032
    ir=rr-.05
    mid=(x0+tx)/2
    spans=[(x0,mid-.2),(mid+.2,tx)] if split else [(x0,tx)]
    tanks=[]; guarded=[]
    for j in range(12):
        ang=pi/12+j*pi/6
        for slot,(a,b) in enumerate(spans):
            name=f"Working fluid {j+1:02d}{'AB'[slot]}" if split else f"Working fluid {j+1:02d}"
            y=axis*cos(ang); z=axis*sin(ang)
            tanks.append(capsule(name,a,b,rr,y,z))
            guarded.append(capsule(name,a,b,rr,y,z,.05))
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    fins=[]
    for j in range(8):
        theta=math.radians(35+45*j)
        v=Vector((0,cos(theta),sin(theta)))
        n=Vector((0,-sin(theta),cos(theta)))
        verts=[Vector((x,0,0))+r*v+t*n for t in (-.023,.023) for x,r in [(xf,2),(end,2),(end,R(end)),(xf,R(xf))]]
        fins.append((f"Radiator fin {j+1}",verts,faces))
    shell=lathe("H1 habitat external shell",PROFILE)
    fitting_profile=[(18.21,6.185),(40.79,6.185)]
    keepout=lathe("Habitat fittings conservative box cylinder",fitting_profile)
    collars=[lathe(f"Habitat bay datum {i+1}",[(x-.065,6.01),(x+.065,6.01)]) for i,x in enumerate([20.5+3*j for j in range(7)])]
    core=lathe("Axial structure envelope",[(.24,1.28),(18.21,1.28),(18.22,.78),(40.79,.78),(40.80,1.92),(end,1.92),(L-.25,.94)])
    nose=lathe("Forward geometric screen",[(0,half),(.22,half)],n=96)
    obstacles=[keepout,core,*fins]
    tg=[tree([g]) for g in guarded]
    pairHits=[(guarded[i][0],guarded[j][0]) for i,j in combinations(range(len(tg)),2) if tg[i].overlap(tg[j])]
    other=tree(obstacles)
    otherHits=[g[0] for g,t in zip(guarded,tg) if t.overlap(other)]
    items=[*guarded,*obstacles]
    def critical(offset):
        return max((hypot(v.y,v.z)+offset(v.x)*TA,n) for n,vv,_ in items for v in vv)
    forward,fore_item=critical(lambda x:x)
    back,back_item=critical(lambda x:L-x)
    ar=back+.15
    aft=lathe("Aft geometric screen / optional reverse control",[(L,ar),(L+.22,ar)],n=96)
    vol=len(tanks)*.9*pi*ir*ir*((lt-.1-(.4 if split else 0))/len(spans)-2*ir/3)
    return locals()

def frame_members():
    # Keep the 12 rails between the cell azimuths. Build closed cylinders.
    sys.path.insert(0,str(Path(__file__).parent))
    from check_split_frame import ARM, N, ENDS
    members=[]
    for j in range(N):
        a=2*pi*j/N
        def point(x,r):
            return Vector((x,r*cos(a),r*sin(a)))
        for tag,start,finish,radius in [
            ("H1 rail",point(18.21,ARM),point(40.8,ARM),.09),
            *[(name,point(x,ARM),point(x+dx,r),.12) for name,x,dx,r in ENDS]
        ]:
            axis=(finish-start).normalized()
            u=axis.orthogonal().normalized()
            v=axis.cross(u)
            verts=[p+radius*(u*cos(i*pi/24)+v*sin(i*pi/24)) for p in (start,finish) for i in range(48)]
            faces=[tuple(range(47,-1,-1)),tuple(range(48,96))]
            faces.extend((i,(i+1)%48,48+(i+1)%48,48+i) for i in range(48))
            members.append((f"{tag} {j+1}",verts,faces))
    for x in [18.21, *[20.5+i*3 for i in range(7)], 40.8]:
        r=.12 if x in (18.21,40.8) else .05
        verts=[]
        faces=[]
        for i in range(144):
            ca,sa=cos(i*pi/72),sin(i*pi/72)
            for k in range(16):
                radial=ARM+r*cos(k*pi/8)
                verts.append(Vector((x+r*sin(k*pi/8),radial*ca,radial*sa)))
                a=i*16+k
                b=i*16+(k+1)%16
                faces.append((a,(a+16)%2304,(b+16)%2304,b))
        members.append((f"Rail tie {x}",verts,faces))
    return members

def sky(q, aft, nx, rays, members=()):
    items=[q['nose'],q['keepout'],q['core'],*q['guarded'],*q['fins']]
    items.extend(members)
    if aft: items.append(q['aft'])
    bvh=tree(items); xf=q['xf']; end=q['end']; R=q['R']
    report=[]
    for j in range(8):
        theta=math.radians(35+45*j)
        radial=Vector((0,cos(theta),sin(theta)))
        axis=Vector((1,0,0))
        n=axis.cross(radial)
        weighted_clear=ideal=0.
        for ix in range(nx):
            f=(ix+.5)/nx
            x=xf+(end-xf)*f; width=R(x)-2; temp=1300-50*f
            weight=width*temp**4
            for iy in range(6):
                rad=2+width*(iy+.5)/6
                for sign in (-1,1):
                    face=sign*n
                    o=x*axis+rad*radial+.025*face
                    hits=0
                    for k in range(rays):
                        v=(k+.5)/rays; phi=(k*2.39996323+ix*.61+iy*.91+j*.37)%(2*pi)
                        d=sqrt(1-v)*face+sqrt(v)*(cos(phi)*axis+sin(phi)*radial)
                        hits+=bvh.ray_cast(o,d,10000.)[0] is None
                    weighted_clear+=hits/rays*weight
                    ideal+=weight
        mw=weighted_clear/(nx*6)*(end-xf)*.989*.90*5.670374419e-8/1e6
        report.append((weighted_clear/ideal,mw))
    powers=[p[1] for p in report]
    result={"sky":[p[0] for p in report],"all_mw":sum(powers),"bank_mw":.95*min(sum(powers[::2]),sum(powers[1::2]))}
    if members:
        result["damaged_bank_mw"]=.95*min(sum(powers[i::2])-max(powers[i::2]) for i in (0,1))
    return result

def analyze(q):
    D,L,lt,C=[q[k] for k in ('D','L','lt','vol')]
    lr=L-45.9-lt
    area=16*lr*(q['R'](41.1+lt+lr/2)-2)
    m0=112.45+.2*pi*((D/2)**2-25)+.6*(L-56)+.01*(area-730)
    dry=m0+40+.05*C
    n=len(q['tanks'])
    Z=C/n
    b=.65; g=1/sqrt(1-b*b); k=(g-1)/.5
    R=math.exp(math.atanh(.5)/(g*b/(1+k)))
    pw=(g-1)/(g*b)*.980665*299792458/1e9
    # Same ideal straight bookkeeping; affects gates only, not the ray result.
    gates=[5+.25*pw*R**i*(dry+Z) for i in (2,1)]
    f=sky(q,False,12,56); a=sky(q,True,12,56); fine=sky(q,True,18,96)
    d=dict(D=D,L=L,tank_length=lt,split=q['split'],capacity=C,guarded_mesh_pair_contacts=q['pairHits'],
        guarded_mesh_other_contacts=q['otherHits'],tank_to_habitat_x_gap_m=41.1-.05-40.79,
        fore_residual_m=D/2-q['forward'],fore_limiter=q['fore_item'],aft_disk_diameter_m=2*q['ar'],aft_limiter=q['back_item'],
        single_trapped_margin_m3=C-4.371206*dry-5.371206*Z,
        common_slot_margin_m3=C-4.371206*dry-5.371206*Z*(2 if q['split'] else 1),
        legacy_load_mw=gates,sky_forward_only=f,sky_with_aft=a,sky_with_aft_fine=fine)
    if "--frame-sweep" in sys.argv: d["base_dry_t"]=dry
    print(json.dumps(d),flush=True)
    return d

def render(q, members=(), stem="Orion-split-115"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.unit_settings.system='METRIC'
    colors={}
    def add(row,label,color,smooth=False):
        name,v,f=row
        if label not in colors:
            m=bpy.data.materials.new(label);m.diffuse_color=(*color,1);colors[label]=m
        mesh=bpy.data.meshes.new(name);mesh.from_pydata([tuple(x) for x in v],[],f);mesh.update()
        o=bpy.data.objects.new(name,mesh);s.collection.objects.link(o);o.data.materials.append(colors[label])
        if smooth:
            for p in mesh.polygons: p.use_smooth=len(p.vertices)==4
        return o
    add(q['nose'],"Forward screen",(.58,.28,.10),True)
    add(q['shell'],"Habitat",(.69,.72,.74),True)
    for row in ([] if members else q['collars']): add(row,"Bay index",(.25,.32,.38),True)
    add(q['core'],"Structural proxy",(.22,.25,.30),True)
    for row in q['tanks']: add(row,"Working fluid A" if row[0].endswith('A') else "Working fluid B",(.17,.61,.66) if row[0].endswith('A') else (.09,.38,.55),True)
    for row in q['fins']: add(row,"Radiators",(.67,.42,.25))
    for member in members:
        add(member,"Frame trial",(.96,.27,.055),True)
    last=add(q['aft'],"Aft screen comparison",(.44,.19,.09),True)
    last["scope"]="Optional disk for reverse shadow control. Does not fit a drive."
    c=bpy.data.cameras.new("Envelope profile")
    o=bpy.data.objects.new("Envelope profile",c);s.collection.objects.link(o)
    o.location=(14,-127,70)
    o.rotation_euler=(Vector((q['L']/2,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
    c.type='ORTHO';c.ortho_scale=q['L']*1.12;s.camera=o
    s.render.engine='BLENDER_WORKBENCH'
    sh=s.display.shading
    sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_shadows=False;sh.show_cavity=True;sh.cavity_type='BOTH'
    sh.background_type='WORLD';s.world=bpy.data.worlds.new("Charcoal stage");s.world.color=(.045,.055,.075)
    s.render.resolution_x=2000;s.render.resolution_y=900;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.filepath="//"+stem+".png"
    for sc in bpy.data.screens:
        for a in sc.areas:
            if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA'
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(stem+".blend")),compress=True)
    bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    OUT.mkdir(parents=True,exist_ok=True)
    if "--frame-sweep" in sys.argv:
        # Preserve the measured controls and camera. Keep new variants out of the
        # published model until their load and mission budgets have been reviewed.
        cases=[(17,115,40),(16,130,50)]+[(d,115,40) for d in (17.5,18,18.5,19,19.5,20,20.5,21)]
        results=[]
        for D,L,t in cases:
            q=shape(D,L,t,True,fin_inset=.001 if D>17 else 0)
            row=analyze(q)
            row.update(cell_axis_m=q["axis"], guarded_core_gap_m=q["axis"]-q["rr"]-.05-1.92)
            members=frame_members()
            other=tree([q['shell'],*q['guarded'],*q['fins']])
            row['member_contacts']=[m[0] for m in members if tree([m]).overlap(other)]
            for _,verts,_ in members:
                assert all(hypot(v.y,v.z)+TA*v.x<=q['forward'] and
                           hypot(v.y,v.z)+TA*(L-v.x)<=q['back'] for v in verts)
            row['braced_sky']=sky(q,True,18,96,members)
            results.append(row)
        if "--draw-frame" in sys.argv:
            render(shape(19,115,40,True,fin_inset=.001),members,"Orion-frame-trial-19")
        (OUT/"frame-sweep.json").write_text(json.dumps(results,indent=2)+"\n")
    else:
        results=[analyze(shape(D,L,t,split)) for D,L,t in [(17,115,40),(16,130,50)] for split in (False,True)]
        (OUT/"summary.json").write_text(json.dumps(results,indent=2)+"\n")
        render(shape(17,115,40,True))
