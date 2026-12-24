import bpy


def export_mesh(scene, path, types=("MESH",)):
    """World-space geometry for depth testing between Cycles keyframes."""
    import numpy as np

    scene.frame_set(1)
    graph = bpy.context.evaluated_depsgraph_get()
    with path.open("wb") as stream:
        for obj in scene.objects:
            if obj.type not in types or obj.hide_render or not obj.visible_camera:
                continue
            evaluated = obj.evaluated_get(graph)
            mesh = evaluated.to_mesh()
            pos = np.empty(len(mesh.vertices) * 3, np.float32)
            mesh.vertices.foreach_get("co", pos)
            mat = np.array(obj.matrix_world, np.float32)
            xyz = pos.reshape(-1, 3) @ mat[:3, :3].T + mat[:3, 3]
            indices = np.empty(3 * len(mesh.loop_triangles), np.int32)
            mesh.loop_triangles.foreach_get("vertices", indices)
            xyz[indices].tofile(stream)
            evaluated.to_mesh_clear()
