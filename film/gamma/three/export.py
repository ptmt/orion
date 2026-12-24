"""Blender background export of the visible Ascent set in metres, Y up, D4 at zero."""
from collections import defaultdict
from pathlib import Path
import bpy
import numpy as np
import struct
import zlib

out = Path(__file__).resolve().parents[3] / "renders/gamma/build"
out.mkdir(exist_ok=True, parents=True)
for label in bpy.data.curves:
    if isinstance(label, bpy.types.TextCurve):
        label.resolution_u = 2
        label.extrude = 0
graph = bpy.context.evaluated_depsgraph_get()
groups = defaultdict(list)
for obj in bpy.context.scene.objects:
    if obj.hide_render or obj.type not in ('MESH', 'CURVE', 'FONT'):
        continue
    deck = min(6, max(1, round((obj.location.x - 21.9) / 3) + 1))
    for col in obj.users_collection:
        if col.name.startswith('D') and col.name[1].isdigit():
            deck = int(col.name[1])
    o = obj.evaluated_get(graph)
    mesh = o.to_mesh()
    if not mesh or not mesh.polygons:
        o.to_mesh_clear()
        continue
    mesh.calc_loop_triangles()
    xyz = np.empty(len(mesh.vertices)*3, np.float32)
    mesh.vertices.foreach_get("co", xyz)
    matrix = np.array(o.matrix_world)
    world = xyz.reshape(-1,3) @ matrix[:3,:3].T + matrix[:3,3]
    coords = np.column_stack((-world[:,1], 32.3-world[:,0], -world[:,2]))
    pos = np.rint(coords * 2000).astype('<i2')
    faces = np.empty(len(mesh.loop_triangles)*3, np.int32)
    mesh.loop_triangles.foreach_get('vertices', faces)
    faces = faces.reshape(-1, 3)
    if np.linalg.det(matrix[:3,:3]) < 0:
        faces = faces[:,::-1]
    materials = np.empty(len(faces), np.int32)
    mesh.loop_triangles.foreach_get('material_index', materials)
    for slot in np.unique(materials):
        mat = mesh.materials[slot].name if len(mesh.materials) else "Stone"
        tri = faces[materials==slot]
        uv = None
        if mat.endswith('archive'):
            uv = np.zeros((len(pos),2), '<u2')
            for loop in mesh.loops:
                uv[loop.vertex_index] = np.rint(np.array(mesh.uv_layers.active.data[loop.index].uv)*65535)
        groups[deck,mat].append((pos,tri,uv))
    o.to_mesh_clear()

data = bytearray()
def header(name, n, m):
    data.extend(struct.pack('<32sII',name.encode(),n,m))

for (deck,mat),parts in sorted(groups.items()):
    points,indices,uvs = [],[],[]
    count = 0
    for p,t,uv in parts:
        points.append(p)
        indices.append(t+count)
        count += len(p)
        if uv is not None:
            uvs.append(uv)
    assert count < 65536
    triangles = np.concatenate(indices).astype('<u2')
    header(str(deck)+mat,count,triangles.size)
    # Delta streams compress the many repeated panels and bevels.
    for array in [*np.concatenate(points).T, triangles.ravel()]:
        data.extend(np.diff(array,prepend=0).astype('<i2').tobytes())
    if uvs:
        data.extend(np.concatenate(uvs).tobytes())
for name in ['Lake archive','Orbit archive']:
    im = bpy.data.images[name]
    buf = np.empty(len(im.pixels),np.float32)
    im.pixels.foreach_get(buf)
    tex = buf.reshape(im.size[1],im.size[0],4)[::4,::4,:3]
    header('@'+name,tex.shape[1],tex.shape[0])
    data.extend(np.rint(tex.clip(0,1)*255).astype('u1').tobytes())
path = out/'ascent.bin'
path.write_bytes(zlib.compress(data,9))
print(len(groups), 'draw groups,', len(data), 'raw bytes,', path.stat().st_size, 'compressed')
