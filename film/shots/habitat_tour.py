"""One continuous first-person ascent through the departure-oriented habitat."""
import bpy
import json
from math import cos, sin, pi, radians
from mathutils import Matrix, Vector
from pathlib import Path
import sys

args = sys.argv[sys.argv.index('--')+1:]
out = Path(args[0]).resolve()
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
fps = 24
sys.path.insert(0,str(Path(__file__).resolve().parent))
from habitat_fit import refit
refit()
names = {6:'Camera repair & life support', 5:'Exercise & hygiene', 4:'Medical shelter',
         3:'Galley & lounge', 2:'Private quarters', 1:'Focus room'}
# Time, lateral position, distance from shaft, yaw, pitch, focal length.
# The same local frame is used by render_habitat_h2. Angles in degrees.
rooms = {
 6: [(0,-.82,1.06,14,-19,19),(2.7,-1.76,1.28,44,-14,19),
     (5.6,-2.20,.14,18,-6,18)],
 5: [(0,-2.20,.14,-5,-6,18),(2.3,-1.97,-.19,-39,-4,17),
     (4.4,-2.38,.68,8,-13,17),(6.8,-2.68,1.23,57,-8,18),
     (9.1,-2.2,.14,15,-5,18)],
 4: [(0,-2.2,.14,0,-4,18),(1.7,-2.25,1.49,14,-4,17),
     (4.4,-2.67,1.69,56,-7,18),(7.2,-.63,1.73,29,-9,19),
     (9.1,-.28,1.75,6,-5,20),(11.9,-2.23,1.66,39,-6,18),
     (14,-2.2,.14,0,-4,18)],
 3: [(0,-2.2,.14,0,-5,18),(2.6,-2.25,2.13,18,-11,22),
     (5.4,-2.96,1.14,52,-10,19),(7.6,-3.56,.19,98,-7,18),
     (10.4,-3.56,-1.29,151,1,19),(12.8,-3.50,.30,65,-6,18),
     (15.5,-2.2,.14,6,-4,18)],
 2: [(0,-2.2,.14,0,-5,18),(2.2,-2.44,1.79,9,6,17),
     (4.9,-2.47,1.61,29,-5,19),(7.6,-2.42,1.51,20,-7,18),
     (9.7,-2.2,.14,0,-4,18)],
 1: [(0,-2.2,.14,0,-6,18),(2.4,-2.62,1.23,49,-7,20),
     (5.7,-.54,1.61,19,-7,20),(8,-.81,1.33,15,-5,17)],
}
# Use the port through-route with its fall bars and medical plug stowed
# off set. Ladder rungs remain visible. The opposite trunk is unchanged.
removed = []
for obj in list(scene.objects):
    if obj.location.y > 1.5 and obj.name.startswith(('Closed plug','Plug ','LATCHED','Gate proxy')):
        removed.append(obj.name)
        obj.hide_render = True
        obj.hide_set(True)
assert len([n for n in removed if n.startswith('Closed plug')]) == 1

# Stencil the underside of each landing in the climber's line of sight.
for deck in range(1,6):
    x = 23.50 + (deck-1)*3
    for z, width, material in [(.884,.232,'Carbon'),(.780,.025,'Marigold')]:
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x+(.012 if material=="Carbon" else .024),2.2,z))
        plate = bpy.context.object
        plate.name = f'Landing {deck} / {material}'
        plate.dimensions = (.01,1.24,width)
        plate.data.materials.append(bpy.data.materials[material])
    text = bpy.data.curves.new('Landing number','FONT')
    text.body = f'LEVEL   0{deck}'
    text.size = .14
    text.align_x = text.align_y = 'CENTER'
    text.materials.append(bpy.data.materials['Lettering'])
    sign = bpy.data.objects.new(text.body,text)
    scene.collection.objects.link(sign)
    sign.location = (x+.023,2.2,.898)
    sign.rotation_euler = Matrix(((0,0,1),(-1,0,0),(0,-1,0))).to_euler()

data = bpy.data.cameras.new('Ascent')
camera = bpy.data.objects.new('Ascent',data)
scene.collection.objects.link(camera)
camera.rotation_mode = 'QUATERNION'
data.clip_start = .025
data.clip_end = 80
scene.camera = camera
scene.render.fps = fps
scene.frame_start = 1

def smooth(x):
    return x*x*(3-2*x)


def interpolate(keys, time):
    # Shape-preserving Hermite curves avoid overshooting the narrow D4 door.
    j = next((i for i in range(len(keys)-1) if time <= keys[i+1][0]), len(keys)-2)
    a,b = keys[j:j+2]
    dt = b[0]-a[0]
    f = min(1,max(0,(time-a[0])/dt))

    def slope(i,k):
        if i in (0,len(keys)-1):
            return 0
        l,m,r = keys[i-1:i+2]
        p,q = (m[k]-l[k])/(m[0]-l[0]), (r[k]-m[k])/(r[0]-m[0])
        return 2*p*q/(p+q) if p*q > 0 else 0

    return [a[k]+(b[k]-a[k])*smooth(f) +
            dt*f*(1-f)*((1-f)*slope(j,k)-f*slope(j+1,k))
            for k in range(1,len(a))]


def pose(deck,t):
    keys = rooms[deck]
    duration = keys[-1][0]
    if t <= duration:
        u,v,yaw,pitch,lens = interpolate(keys,t)
        rise = .18*smooth(t/duration) if deck == 1 else 0
    else:
        f = (t-duration)/6
        lift = smooth(min(1,max(0,(f-.14)/.72)))
        rise = 3*lift
        stride = lift*10*pi
        bob = sin(pi*lift)
        u = -2.2+.034*sin(stride)*bob
        v = .14+.062*bob+.016*cos(stride*2)*bob
        yaw,pitch,lens = interpolate([
            (0,*keys[-1][3:]),(.36,0,97,16),(.60,0,103,16),
            (1,*rooms[deck-1][0][3:])],f)
    wobble = .011*sin(2*pi*t*1.52)*sin(pi*t/duration)**2 if t < duration else 0
    location = Vector((23.3+(deck-1)*3-1.56-rise-wobble,-u,v))
    y,p = radians(yaw),radians(pitch)
    right = Vector((0,-cos(y),-sin(y)))
    look = Vector((-sin(p),-sin(y)*cos(p),cos(y)*cos(p)))
    rotation = Matrix((right,right.cross(look),-look)).transposed().to_quaternion()
    return location,rotation,lens

# Bake every camera sample to keep the route editable without a driver script.
segments = []
frame = 1
previous = None
positions = []
for deck,keys in rooms.items():
    duration = keys[-1][0]
    count = round((duration+(6 if deck>1 else 0))*fps)
    segments.append(dict(deck=deck,name=names[deck],start=frame,room_frames=round(duration*fps),
                         end=frame+count-1))
    scene.timeline_markers.new(f'D{deck}   {names[deck]}',frame=frame)
    for i in range(count):
        loc,rot,lens = pose(deck,i/fps)
        if previous is not None and previous.dot(rot)<0:
            rot.negate()
        previous = rot
        positions.append(loc)
        camera.location = loc
        camera.rotation_quaternion = rot
        data.lens = lens
        camera.keyframe_insert('location',frame=frame)
        camera.keyframe_insert('rotation_quaternion',frame=frame)
        data.keyframe_insert('lens',frame=frame)
        frame += 1
scene.frame_end = frame-1
scene.frame_set(1)

# Bound the camera body against static evaluated geometry at all samples.
from mathutils.bvhtree import BVHTree
deps = bpy.context.evaluated_depsgraph_get()
verts, faces = [],[]
for obj in scene.objects:
    if obj.hide_render or obj.type not in ('MESH','CURVE','FONT'):
        continue
    ev = obj.evaluated_get(deps)
    mesh = ev.to_mesh()
    base = len(verts)
    verts.extend(ev.matrix_world @ v.co for v in mesh.vertices)
    faces.extend(tuple(base+i for i in p.vertices) for p in mesh.polygons)
    ev.to_mesh_clear()
bvh = BVHTree.FromPolygons(verts,faces)
clearances = [bvh.find_nearest(p)[3] for p in positions]
hits = [i+1 for i,(a,b) in enumerate(zip(positions,positions[1:]))
        if (b-a).length and bvh.ray_cast(a,b-a,(b-a).length)[0] is not None]
print('Clearance',min(clearances),clearances.index(min(clearances))+1,'contacts',hits[:24],flush=True)
(out/'timeline.json').write_text(json.dumps(dict(fps=fps,segments=segments,stowed=removed,
    min_clearance_m=min(clearances),contacts=hits),indent=2)+'\n')

scene.render.engine='BLENDER_WORKBENCH'
scene.render.resolution_x=1280
scene.render.resolution_y=720
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=96
scene.display.render_aa='8'
sh=scene.display.shading
sh.color_type='TEXTURE'
sh.light='STUDIO'
sh.show_cavity=True
sh.cavity_type='WORLD'
sh.cavity_valley_factor=2.1
sh.cavity_ridge_factor=.19
scene.display.matcap_ssao_distance=.38
scene.display.matcap_ssao_samples=24
sh.studio_light='paint.sl'
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.view_settings.exposure=.5
scene.render.filepath=str(out/'frames')+'/'
if '--preview' in args:
    scene.render.resolution_percentage=40
    scene.frame_step=24
else:
    assert not hits and min(clearances) > .10
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Orion-Ascent.blend'),compress=True)
bpy.ops.render.render(animation=True)
