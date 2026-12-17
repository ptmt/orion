"""Render a reversible R5/730 m² engineering candidate; does not change the R1 source."""
import json,math,sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from check_r5_layout import e,cargo_pieces

def build_r5(data):
    s=bpy.context.scene
    for o in s.objects:
        if e.hot_name(o.name):
            o.hide_render=True
            o.hide_set(True)
        if o.name.startswith("Brake housing envelope /"):
            a=math.radians(float(o.name.split("/")[-1].strip().split()[0]))
            o.location+=Vector((0,.7*math.cos(a),.7*math.sin(a)))
    col=bpy.data.collections.new("R5 provisional / Ø10 m / 730 m2")
    s.collection.children.link(col)
    def add(name,v,f,mat):
        m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update()
        o=bpy.data.objects.new(name,m);col.objects.link(o);o.data.materials.append(mat);return o
    def mat(name,color,met=.2):
        m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
        bs=m.node_tree.nodes.get("Principled BSDF");bs.inputs["Base Color"].default_value=(*color,1)
        bs.inputs["Metallic"].default_value=met;bs.inputs["Roughness"].default_value=.38
        return m
    bronze=mat("Diagnostic R5 rim",(.3,.16,.052),.69)
    store=[mat("Store casing A",(.089,.29,.26),.45),mat("Store casing B",(.062,.205,.195),.45)]
    marks=[bpy.data.materials[n] for n in ("SiC look / dark ribbed panel","SiC look / alternate panel","Heat loop / insulated header appearance","Dark hot-end ceramic look")]
    for name,v,f in e.profiles(8,35,2.0,.55):
        if not name.startswith("plate"):add(name,v,f,marks[2 if "header" in name else 3])
    for j in range(8):
        a=math.radians(35+45*j)
        for k in range(16):
            lo=26.2+25*k/16+(.009 if k else 0);hi=26.2+25*(k+1)/16-(.009 if k<15 else 0)
            w=lambda x:4.05-.45*(x-26.2)/25
            v=[e.rz(x,r,a,z) for z in (-.023,.023) for x,r in ((lo,2.),(hi,2.),(hi,w(hi)),(lo,w(lo)))]
            add(f"R5 blade {j+1} tile {k+1}",v,e.BOX_FACES,marks[(j+k)%2])
    n=192
    v=[e.rz(x,r,k*math.tau/n) for x,r in ((-.18,4.10),(-.18,5),(.18,5),(.18,4.10)) for k in range(n)]
    f=[(j*n+k,j*n+(k+1)%n,((j+1)%4)*n+(k+1)%n,((j+1)%4)*n+k) for j in range(4) for k in range(n)]
    add("R5 rim envelope / no shield material selected",v,f,bronze)
    for j,(name,v,f) in enumerate(cargo_pieces(data["cargo"])):
        # Display seams only: shrink x a few mm without changing the assessed cargo geometry.
        mid=(max(p.x for p in v)+min(p.x for p in v))/2
        for p in v:p.x=mid+(p.x-mid)*.95
        add(f"R5 store cell {j+1}",v,f,store[j%2])
    warm=mat("Habitat warm sink / envelope only",(.10,.29,.48),.45)
    for side in (-1,1):
        y=side*3.20
        v=[Vector((x,yy,zz)) for yy in (y-.05,y+.05)
                for x,zz in ((11.65,-1.43),(18.15,-1.43),(18.15,1.43),(11.65,1.43))]
        add(f"R5 warm radiator bank {side} / proxy",v,e.BOX_FACES,warm)
    s.timeline_markers.clear()
    return s


if __name__ == "__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    out=Path(args[0]).resolve()
    data=json.loads(Path(args[1]).read_text())
    s=build_r5(data)
    cam=bpy.data.objects["R1 / fore quarter"]
    cam.location=(-32,-58,30)
    cam.rotation_euler=(Vector((27,0,0))-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.ortho_scale=57
    s.camera=cam
    s.render.resolution_x,s.render.resolution_y=1900,950
    s.render.resolution_percentage=100
    s.cycles.samples=32
    s.cycles.adaptive_threshold=.055
    s.render.filepath=str(out)
    bpy.ops.render.render(write_still=True)
