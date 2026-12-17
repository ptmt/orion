"""R5 separated-bay geometry and line-of-sight control, not a flight layout."""
import math, json, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
import check_r5_reserve_pods as p
r,e=p.r,p.e
OUT=Path(sys.argv[sys.argv.index('--')+1]).resolve()
BASE=r.installed_proxies()
CARGO=r.cargo_pieces(r.c.stepped(r.c.geometry()))
TA=math.tan(math.radians(1))
ROOT=2.0
D=8.0
S=e.S

def envelope(x): return D-.15-x*TA

def geom(L,lt,need):
    x0=26.2
    tx=x0+lt
    end=L-4.8
    stretch=(end-x0)/25
    def mapx(x): return x if x<x0 else (x0+(x-x0)*stretch if x<51.2 else x+L-56)
    base=[(n,[Vector((mapx(v.x),v.y,v.z)) for v in vv],ff) for n,vv,ff in BASE]
    sn=math.sin(math.pi/12); edge=envelope(tx)
    maxr=min((edge-2.05)/2,(edge*sn-.05)/(1+sn))-.025
    p.AXIS_R=edge-maxr
    def volume(a): return 12*.9*math.pi*(a-.05)**2*(lt-.1-(2/3)*(a-.05))
    lo,hi=.051,maxr
    for _ in range(48):
        md=(lo+hi)/2
        if volume(md)<need: lo=md
        else: hi=md
    ar=hi
    def pods(guard):
        return [p.capsule(f"Working mass pod {i+1}",x0,tx,ar,15+30*i,guard) for i in range(12)]
    fins=[]
    for j in range(8):
        a=math.radians(35+45*j)
        # 50mm gap from the nominal bay butt joint; in-plane thickness proxy.
        coords=[(tx+.05,ROOT),(end,ROOT),
                (end,envelope(end)),(tx+.05,envelope(tx+.05))]
        vs=[e.rz(x,rad,a,h) for h in (-.023,.023) for x,rad in coords]
        fins.append((f"Hot fin {j+1}",vs,e.BOX_FACES))
    p.X0=x0; p.X1=end
    guard=pods(.05)
    hits=p.detailed_hits(guard,base+CARGO+fins)
    clear=D-max(math.hypot(v.y,v.z)+v.x*TA for _,vv,_ in guard for v in vv)
    return base,pods(0),fins,hits,clear,maxr,ar,volume(maxr),volume(ar),tx+.05,end

def sky(rows,a,b,ng,nd):
    tree=e.merged(rows+[e.shield(D)])
    report=[]
    for j in range(8):
        u=Vector((1,0,0)); v=e.rz(0,1,math.radians(35+45*j)); n=u.cross(v)
        emit=direct=0.
        for sign in (-1,1):
            normal=n*sign
            for i in range(ng):
                x=a+(b-a)*(i+.5)/ng; width=envelope(x)-ROOT
                temp=1300-50*(i+.5)/ng
                weight=width*temp**4
                for l in range(ng):
                    po=Vector((x,0,0))+v*(ROOT+width*(l+.5)/ng)+normal*.0232
                    for k in range(nd):
                        rs=math.sqrt((k+.5)/nd)
                        t=math.tau*((k*.618033988749895+(i*ng+l)*.38196601125)%1)
                        dr=u*(rs*math.cos(t))+v*(rs*math.sin(t))+normal*math.sqrt(1-rs*rs)
                        emit+=weight
                        if tree.ray_cast(po,dr,250)[0] is None: direct+=weight
        report.append(direct/emit)
    # Integrate the linear width and temperature profile together by midpoint quadrature.
    scale=2*(b-a)/1024*.989*.90*e.SIGMA/1e6*sum(
        (envelope(a+(b-a)*(i+.5)/1024)-ROOT)*(1300-50*(i+.5)/1024)**4 for i in range(1024)
    )
    banks=[sum(report[i::2])*scale for i in (0,1)]
    return dict(face_fractions=report,all_MW=sum(banks),banks_MW=banks,weaker_guarded_MW=.95*min(banks))

def show(L,base,pods,fins):
    def make(row,color):
        n,v,f=row
        m=bpy.data.meshes.new(n)
        m.from_pydata(v,[],f);m.update()
        ob=bpy.data.objects.new(n,m);S.collection.objects.link(ob);ob.color=(*color,1)
    for o in S.objects: o.hide_render=True
    for row in base: make(row,(.29,.35,.41))
    for row in CARGO: make(row,(.30,.42,.45))
    for row in pods: make(row,(.10,.55,.57))
    for row in fins: make(row,(.64,.34,.18))
    v,f=e.cone(Vector((-.35,0,0)),Vector((0,0,0)),D,D,96)
    make(("Shield envelope",v,f),(.56,.36,.19))
    cam=bpy.data.objects.new("Geometry study camera",bpy.data.cameras.new("Geometry study camera"))
    S.collection.objects.link(cam); S.camera=cam
    target=Vector((L/2,0,0));cam.location=target+Vector((-48,-129,82))
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.type="ORTHO";cam.data.ortho_scale=L*1.1
    S.render.engine="BLENDER_WORKBENCH"
    sh=S.display.shading;sh.light='STUDIO';sh.color_type='OBJECT';sh.show_cavity=True
    sh.cavity_type='BOTH';sh.background_type='WORLD';sh.show_shadows=False
    S.world.color=(.055,.065,.09)
    S.render.resolution_x=1720;S.render.resolution_y=650;S.render.resolution_percentage=100
    S.render.film_transparent=False;S.render.image_settings.file_format='PNG'
    S.render.filepath=str(OUT.with_name(f"Orion-separated-{L}.png"))
    bpy.ops.render.render(write_still=True)

results={}
for L,lt,need,dep,br in [(90,35,1725.08345,87.5705,40.34565),(100,40,1818.23123,92.02899,42.25418)]:
    base,pods,fins,hits,clear,maxr,ar,cap,loaded,a,b=geom(L,lt,need)
    rows=base+CARGO+pods+fins
    rr=dict(capacity_m3=cap,loaded_m3=loaded,radial_shadow_after_inflation_m=clear,outer_radius_m=ar,max_outer_radius_m=maxr,
            guarded_surface_hits=hits,hot_stations_m=[a,b],dep_gate_MW=dep,brake_gate_MW=br)
    rr['with_pods_coarse']=sky(rows,a,b,8,48)
    rr['with_pods_fine']=sky(rows,a,b,12,96)
    rr['no_pods_fine']=sky(base+CARGO+fins,a,b,12,96)
    results[L]=rr; print(L,rr,flush=True)
OUT.write_text(json.dumps(results,indent=2)+"\n")
base,pods,fins,*_=geom(100,40,1818.23123)
show(100,base,pods,fins)
