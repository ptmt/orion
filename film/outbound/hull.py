"""Pack the actual Orion library as static triangles, grouped by material."""

from pathlib import Path
import bpy, struct
import numpy as np
from collections import defaultdict


def pack(path, allowed=None):
    graph = bpy.context.evaluated_depsgraph_get()
    groups = defaultdict(list)
    for item in graph.object_instances:
        if allowed is not None and item.object.original not in allowed:
            continue
        obj = item.object
        if obj.hide_render or obj.type not in ("MESH", "CURVE", "FONT"):
            continue
        mesh = obj.to_mesh()
        if not mesh:
            continue
        mesh.calc_loop_triangles()
        xyz = np.empty((len(mesh.vertices), 3), "f")
        mesh.vertices.foreach_get("co", xyz.ravel())
        transform = np.asarray(item.matrix_world, "f")
        xyz = xyz @ transform[:3, :3].T + transform[:3, 3]
        if (
            not len(xyz)
            or xyz[:, 0].min() < -3
            or xyz[:, 0].max() > 119
            or np.max(np.abs(xyz[:, 1:])) > 30
        ):
            obj.to_mesh_clear()
            continue
        ix = np.empty((len(mesh.loop_triangles), 3), np.int32)
        mesh.loop_triangles.foreach_get("vertices", ix.ravel())
        mat = np.empty(len(ix), np.int32)
        mesh.loop_triangles.foreach_get("material_index", mat)
        for k in np.unique(mat):
            m = obj.material_slots[k].material if k < len(obj.material_slots) else None
            name = m.name if m else "Titanium"
            groups[name].append(xyz[ix[mat == k]])
        obj.to_mesh_clear()
    with path.open("wb") as file:
        for name, blocks in sorted(groups.items()):
            arr = np.concatenate(blocks).reshape(-1, 3)
            print(name, len(arr) // 3, arr.min(axis=0).round(1), arr.max(axis=0).round(1))
            data = np.rint((arr - [57, 0, 0]) * [520, 1000, 1000]).astype("<i2")
            tag = name.encode()
            file.write(struct.pack("<IH", len(arr), len(tag)))
            file.write(tag)
            file.write(data.tobytes())


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[2] / "renders/voyage6"
    out.mkdir(exist_ok=True, parents=True)
    pack(out / "hull.bin")
