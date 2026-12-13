"""Film cameras and finish pass over the existing wider-fin dry-fit, not CAD."""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def camera(label, position, target, lens=None, ortho=None):
    data = bpy.data.cameras.new(label)
    ob = bpy.data.objects.new(label, data)
    rig.objects.link(ob)
    ob.location = position
    aim(ob, target)
    data.clip_end = 450
    if ortho is None:
        data.lens = lens
    else:
        data.type = 'ORTHO'
        data.ortho_scale = ortho
    return ob

def aim(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()

def area(name, pos, target, energy, size, color):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy, data.shape, data.size, data.color = energy, 'DISK', size, color
    ob = bpy.data.objects.new(name, data)
    rig.objects.link(ob)
    ob.location = pos
    aim(ob, target)

def finish(mat_name, color, metallic, rough, texture=False):
    m = bpy.data.materials.get(mat_name)
    if not m or not m.use_nodes:
        raise ValueError(mat_name)
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    if texture:
        ns = m.node_tree.nodes
        links = m.node_tree.links
        coords = ns.new('ShaderNodeTexCoord')
        noise = ns.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 18
        noise.inputs['Detail'].default_value = 3
        bump = ns.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .24
        bump.inputs['Distance'].default_value = .035
        links.new(coords.outputs['Generated'], noise.inputs['Vector'])
        links.new(noise.outputs['Fac'], bump.inputs['Height'])
        links.new(bump.outputs['Normal'], p.inputs['Normal'])

src, out = map(Path, sys.argv[sys.argv.index('--')+1:])
src, out = src.resolve(), out.resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(src))
s = bpy.context.scene
s.name = 'Orion | Exterior look development'
rig = bpy.data.collections.new('FILM | Cameras and lighting')
s.collection.children.link(rig)
study_only = ('22 m protected section outline', 'Hot return guide, not cryogenic channel')
for ob in s.objects:
    if ob.type == 'LIGHT' or ob.name.startswith(study_only):
        ob.hide_render = True
        ob.hide_set(True)
    if ob.name.startswith('COOL | added') and ob.data.materials:
        ob.data.materials[0] = bpy.data.materials['Low-temperature panel']

finish('Graphite sectors', (.055,.066,.081), .27,.53,True)
finish('Warm ceramic', (.75,.79,.81), .23,.34,True)
finish('Satin titanium', (.37,.42,.49), .66,.29,True)
finish('Radiator dark ceramic', (.17,.075,.05), .20,.50,True)
finish('Low-temperature panel', (.10,.30,.34), .34,.43)
s.world.use_nodes = True
background = s.world.node_tree.nodes.get('Background')
background.inputs['Color'].default_value = (.31,.43,.65,1)
background.inputs['Strength'].default_value = .11
sun = bpy.data.lights.new('Sun key | narrow neutral', 'SUN')
sun.energy, sun.angle, sun.color = 3.2, math.radians(.52), (1,.94,.85)
ob = bpy.data.objects.new(sun.name, sun)
rig.objects.link(ob)
ob.location = (9,-45,60)
aim(ob, (25,0,0))
area('Deliberate film bounce | cool aft', (65,20,20),(29,0,0), 7200, 25, (.64,.78,1))
area('Deliberate film bounce | shield',(-22,-7,11),(4,0,0),5800,16,(.82,.9,1))

shots = [
    ('fore', 1, camera('01 | Fore quarter',(-33,-56,30),(19,0,.0),lens=57),1920,1080),
    ('side', 101, camera('02 | Side elevation',(28,-94,8),(28,0,0),ortho=61),1920,740),
    ('aft', 201, camera('03 | Aft quarter',(83,-61,34),(35,0,0),lens=53),1920,1080),
]
# The same visible meshes must stay fully in frame for all three shots.
s.render.engine = 'CYCLES'
s.render.film_transparent = True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.render.resolution_percentage=100
s.cycles.samples=64
s.cycles.adaptive_threshold=.026
s.cycles.use_denoising=False
for layer in s.view_layers:
    layer.cycles.use_denoising=False
s.view_settings.view_transform='AgX'
s.view_settings.exposure=.20
s.timeline_markers.clear()
samples=[]
bpy.context.view_layer.update()
for ob in s.objects:
    if ob.type in ('MESH','CURVE','FONT') and not ob.hide_render:
        samples.extend(ob.matrix_world @ Vector(v) for v in ob.bound_box)
if len(samples)<100:
    raise RuntimeError('Missing ship geometry')
for name, frame, cam, w, h in shots:
    mark=s.timeline_markers.new(cam.name,frame=frame)
    mark.camera=cam
    s.frame_set(frame)
    s.camera=cam
    s.render.resolution_x,s.render.resolution_y=w,h
    pts=[world_to_camera_view(s,cam,p) for p in samples]
    bounds=[min(v.x for v in pts),max(v.x for v in pts),min(v.y for v in pts),max(v.y for v in pts)]
    print(name, 'projected bounding corners', bounds, flush=True)
    if min(bounds[0],bounds[2])<.018 or max(bounds[1],bounds[3])>.982:
        raise ValueError(f'{name} framing: {bounds}')
    s.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
s.frame_set(1)
s.camera=shots[0][2]
s.render.resolution_x,s.render.resolution_y=1920,1080
s.render.filepath='//Orion-Fore-Quarter.png'
s['Scope']='Exterior look development only. No validated structure, shielding, engine, or energy store.'
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D' and a.spaces.active.region_3d:
            a.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Orion-Exterior.blend'),compress=True)
