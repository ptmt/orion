"""Orion: reproducible geometry-derived look development, not release CAD."""
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
out = Path(args[0]).resolve()
out.mkdir(parents=True, exist_ok=True)
preview = "--preview" in args
s = bpy.context.scene
s.frame_set(1)
s.name = "Orion / Integration R1 / engineering lookdev"


def group(name):
    col = bpy.data.collections.new(name)
    s.collection.children.link(col)
    return col


def mat(name, rgb, rough, metallic=0, texture=.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    nodes = m.node_tree.nodes
    p = nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metallic
    if texture:
        geom = nodes.new("ShaderNodeNewGeometry")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 46
        noise.inputs["Detail"].default_value = 3
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = texture
        bump.inputs["Distance"].default_value = .009
        m.node_tree.links.new(geom.outputs["Position"], noise.inputs["Vector"])
        m.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        m.node_tree.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def mesh(col, name, verts, faces, m):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    o = bpy.data.objects.new(name, data)
    col.objects.link(o)
    data.materials.append(m)
    return o


def tube(col, name, pts, radius, m, cyclic=False):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = radius
    data.bevel_resolution = 5
    data.use_fill_caps = not cyclic
    p = data.splines.new("POLY")
    p.points.add(len(pts) - 1)
    for vertex, v in zip(p.points, pts):
        vertex.co = (*v, 1)
    p.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, data)
    col.objects.link(o)
    data.materials.append(m)
    return o


def rz(x, r, a, h=0):
    return Vector((x, r*math.cos(a)-h*math.sin(a), r*math.sin(a)+h*math.cos(a)))


def tip(x):
    return 3.50 - .45*(x-26.2)/25


def plate(a, x0, x1, col, name, m):
    v = [rz(x, r, a, z) for z in (-.023, .023)
         for x, r in [(x0, 1.90), (x1, 1.90), (x1, tip(x1)), (x0, tip(x0))]]
    return mesh(col, name, v, [(0,3,2,1), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)], m)


def racetrack(x, z, hx, hy, r):
    pts = []
    for u,v,a in ((hx-r,hy-r,0),(-hx+r,hy-r,math.pi/2),(-hx+r,-hy+r,math.pi),(hx-r,-hy+r,3*math.pi/2)):
        for j in range(13):
            t = a + j*math.pi/24
            pts.append((x+u+r*math.cos(t),v+r*math.sin(t),z))
    return pts


def nozzle(col, phi, steel, carbon):
    a = math.radians(phi)
    p = rz(2.25, 3.70, a)
    d = Vector((-math.cos(math.radians(35)), 0, 0)) + rz(0,math.sin(math.radians(35)),a)
    u = Vector((0, -math.sin(a), math.cos(a)))
    v = d.cross(u).normalized()
    profile = [(-.72,.16),(-.58,.22),(-.43,.22),(-.30,.20),(-.09,.24),
               (0,.235),(0,.15),(-.15,.12),(-.36,.10)]
    n = 48
    verts = [p+x*d+r*(math.cos(k*math.tau/n)*u + math.sin(k*math.tau/n)*v)
             for x,r in profile for k in range(n)]
    faces = [(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k)
             for j in range(len(profile)-1) for k in range(n)]
    faces.append(tuple((len(profile)-1)*n+k for k in range(n)))
    o = mesh(col, f"Brake housing envelope / {phi:03d} deg", verts, faces, steel)
    o.data.materials.append(carbon)
    for f in o.data.polygons:
        f.material_index = int(f.index >= 6*n)
        f.use_smooth = (f.index < len(faces)-1)


# Keep the objects recoverable in the .blend. The legacy A/B/C channels remain
# failed-fit alternatives and are deliberately absent from the hero view.
for o in list(s.objects):
    if (o.type == "LIGHT" or o.name.startswith(
            ("Emitter surface", "Panel backing seam", "Longitudinal radiator header", "Panel standoff",
             "A upper /","A lower /","A /","B upper /","B lower /","B /","C upper /","C lower /","C /",
             "D upper /","D lower /","D /","22 m protected section outline",
             "Hot return guide, not cryogenic channel"))):
        o.hide_render = True
        o.hide_set(True)

hot = group("R1 / Hot loop / 35 deg / nominal 275 m2")
coil = group("R1 / Compact D / flange and winding only")
brake = group("R1 / Fore brake / housing only / no plume or joints")
rig = group("R1 / Film lighting and two cameras")
tile = [mat("SiC look / dark ribbed panel", (.12,.058,.035), .55, .23,.22),
        mat("SiC look / alternate panel", (.16,.080,.045), .62, .18,.26)]
steel = mat("Machined titanium look", (.42,.49,.54), .35,.58,.15)
dark = mat("Dark hot-end ceramic look",(.043,.047,.051),.52,.11,.14)
pipe = mat("Heat loop / insulated header appearance", (.26,.125,.063),.38,.55,.13)
cool = mat("D cryostat / dull silver", (.44,.53,.58),.38,.56,.14)
wind = mat("D / cool winding appearance", (.085,.28,.31),.48,.46)
for j in range(4):
    a = math.radians(35+90*j)
    for k in range(16):
        # The 18 mm visual seams omit ~1% of the nominal plate footprint.
        x0=26.2+25*k/16 + (.009 if k else 0)
        x1=26.2+25*(k+1)/16 - (.009 if k<15 else 0)
        plate(a,x0,x1,hot,f"H{j+1} / ceramic tile {k+1:02d}",tile[(k+j)%2])
    tube(hot,f"H{j+1} / edge", [rz(26.2,3.50,a),rz(51.2,3.05,a)], .035,dark)
    tube(hot,f"H{j+1} / return manifold", [rz(26.2,1.90,a),rz(51.2,1.90,a)], .055,pipe)
    for x in (26.30,38.70,51.10):
        tube(hot,f"H{j+1} / mount reservation {x:.2f}",[rz(x,1.36,a),rz(x,1.96,a)],.055,steel)
for sign,side in ((1,"upper"),(-1,"lower")):
    tube(coil,f"D / {side} / flange",racetrack(13.37,sign*2.40,.86,2.45,.57),.244,cool,True)
    for j in range(8):
        tube(coil,f"D / {side} / drawn winding {j+1}",
             racetrack(13.37,sign*(2.40+.21+.013*j),.73+.02*j,2.32+.02*j,.49+.02*j),.025,wind,True)
for phi in (30,120,210,300):
    nozzle(brake,phi,steel,dark)


def aim(o, at):
    o.rotation_euler = (Vector(at)-o.location).to_track_quat("-Z","Y").to_euler()


def light(name, typ, pos, at, power, color, size):
    d = bpy.data.lights.new(name,typ)
    d.energy,d.color = power,color
    if typ=="SUN": d.angle = math.radians(.53)
    else: d.shape, d.size = "DISK",size
    o=bpy.data.objects.new(name,d)
    rig.objects.link(o)
    o.location=pos
    aim(o,at)


def camera(name, pos, at, scale):
    d=bpy.data.cameras.new(name)
    d.type,d.ortho_scale,d.clip_end="ORTHO",scale,250
    o=bpy.data.objects.new(name,d)
    rig.objects.link(o)
    o.location=pos
    aim(o,at)
    return o


s.world.use_nodes=True
b=s.world.node_tree.nodes.get("Background")
b.inputs["Color"].default_value=(.24,.35,.55,1)
b.inputs["Strength"].default_value=.06
light("Sun / hard sidelight","SUN",(-35,-34,51),(19,0,0),3.1,(1,.94,.85),0)
light("Broad blue bounce / artistic","AREA",(32,21,-24),(22,0,0),3750,(.58,.71,1),28)
light("Broad aft bounce / artistic","AREA",(82,-6,32),(47,0,0),5500,(.78,.86,1),25)
light("Diffuse shield bounce / artistic","AREA",(-25,10,6),(1,0,0),2800,(.72,.80,1),22)

shots = [("Orion-R1-Fore",1,camera("R1 / fore quarter",(-19,-77,28),(27,0,0),62)),
         ("Orion-R1-Aft",101,camera("R1 / aft quarter",(78,-70,24),(29,0,0),66))]
s.render.engine="CYCLES"
s.render.film_transparent=True
s.render.image_settings.file_format="PNG"
s.render.image_settings.color_mode="RGBA"
s.render.resolution_x,s.render.resolution_y=(1152,576) if preview else (2560,1120)
s.render.resolution_percentage=100
s.cycles.samples=12 if preview else 72
s.cycles.adaptive_threshold=.09 if preview else .018
s.cycles.use_denoising=False
for layer in s.view_layers:
    layer.cycles.use_denoising=False
s.view_settings.view_transform="AgX"
s.view_settings.exposure=.3
s.timeline_markers.clear()
bpy.context.view_layer.update()
corners=[o.matrix_world@Vector(v) for o in s.objects if o.type in {"MESH","CURVE"} and not o.hide_render for v in o.bound_box]
assert len(corners)>2000
for name,frame,cam in shots:
    s.timeline_markers.new(cam.name,frame=frame).camera=cam
    coords=[world_to_camera_view(s,cam,p) for p in corners]
    bbox = tuple(round(q,4) for q in (min(v.x for v in coords),max(v.x for v in coords),min(v.y for v in coords),max(v.y for v in coords)))
    print(name,bbox,flush=True)
    assert min(bbox[0],bbox[2])>.025 and max(bbox[1],bbox[3])<.975, bbox
s.frame_set(1)
s.camera=shots[0][2]
s.render.filepath="//Orion-R1-Fore.png"
s["Scope"]="Look development. Nominal 275 m2 hot blades; bare D; A/B/C hidden until repackaged; brake housing only."
if not preview:
    for scr in bpy.data.screens:
        for a in scr.areas:
            if a.type=="VIEW_3D" and a.spaces.active.region_3d:
                a.spaces.active.region_3d.view_perspective="CAMERA"
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"Orion-Integration-R1.blend"),compress=True)
for name,frame,cam in shots:
    s.frame_set(frame)
    s.camera=cam
    s.render.filepath=str(out/(name+".png"))
    bpy.ops.render.render(write_still=True)
