"""Read the H2 .blend and lay out six parallel cuts without saving scene changes."""
import bpy
import bmesh
import sys
from pathlib import Path
from mathutils import Matrix, Vector

scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
scene.world = bpy.data.worlds.new('Section backdrop')
scene.world.color = (.009,.017,.032)
sh = scene.display.shading
sh.background_type = 'WORLD'
sh.light = 'STUDIO'
sh.show_cavity = True
sh.cavity_type = 'BOTH'
sh.color_type = 'MATERIAL'
scene.render.resolution_x = 2400
scene.render.resolution_y = 1780
scene.render.resolution_percentage = 100
camera = bpy.data.cameras.new("H2 plans")
cam = bpy.data.objects.new("H2 plans",camera)
scene.collection.objects.link(cam)
cam.location = (-20,0,0)
cam.rotation_euler = Matrix(((0,0,-1),(-1,0,0),(0,1,0))).to_euler()
camera.type = 'ORTHO'
camera.ortho_scale = 43
camera.clip_start = 17.99
scene.camera = cam


def label(text, u, v, size, color):
    data = bpy.data.curves.new(text, 'FONT')
    data.body = text
    data.size = size
    data.align_x = 'CENTER'
    mat = bpy.data.materials.new(text)
    mat.diffuse_color = (*color, 1)
    data.materials.append(mat)
    obj = bpy.data.objects.new(text, data)
    scene.collection.objects.link(obj)
    obj.rotation_euler = cam.rotation_euler
    obj.location = (-1.9,-u,v)


white = (.91,.95,1)
orange = (1,.48,.12)
for i in range(6):
    collection = next(c for c in scene.collection.children if c.name.startswith(f"D{i+1} "))
    floor = 23.3 + i*3
    u, v = 13.8*(i%3-1), 7.0 - 14.3*(i//3)
    for obj in collection.objects:
        # Cap cut wall and cabinet faces so thin vertical partitions remain visible.
        if obj.type == "MESH":
            xs = [(obj.matrix_world @ Vector(v)).x for v in obj.bound_box]
            if min(xs) < floor-2 < max(xs):
                mesh = obj.data.copy()
                obj.data = mesh
                bm = bmesh.new()
                bm.from_mesh(mesh)
                cuts = bmesh.ops.bisect_plane(
                    bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                    plane_co=obj.matrix_world.inverted() @ Vector((floor-2,0,0)),
                    plane_no=obj.matrix_world.to_3x3().transposed() @ Vector((1,0,0)),
                    clear_inner=True, dist=1e-6,
                )
                edges = [e for e in cuts["geom_cut"] if isinstance(e,bmesh.types.BMEdge) and e.is_valid]
                if edges:
                    bmesh.ops.holes_fill(bm, edges=edges)
                bm.to_mesh(mesh)
                bm.free()
        obj.location.x -= floor
        obj.location.y -= u
        obj.location.z += v
    label(collection.name, u, v+6.32, .62, white)
    label(f"X   {floor:.1f} m", u, v-6.57, .41, orange)
label("H2    /    TRANSVERSE DECKS       +       NOSE TO STERN       /       2 m ABOVE DEPARTURE FLOORS",
      0,15,.53,orange)
label("UP   +Z      /      RIGHT   -Y          •          TWIN TRUNKS AT Y = ±2.2 m          •          3 m DECK PITCH",
      0,-15.27,.41,white)
scene.render.filepath = str(Path(sys.argv[sys.argv.index("--")+1]).resolve() / "plans.png")
bpy.ops.render.render(write_still=True)
