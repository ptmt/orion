"""Compare saved film meshes against the current Orion at frame one in Blender."""

from pathlib import Path
import sys

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film"))
from ship_library import SHIP, COILS, HULL


def values(items, attribute, size=1, dtype=np.int32):
    data = np.empty(len(items) * size, dtype)
    items.foreach_get(attribute, data)
    return data.tobytes()


def snapshot(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), load_ui=False)
    scene = bpy.context.scene
    scene.frame_set(1)
    groups = {"hull": {}, "windings": {}}
    for collection in scene.collection.children:
        if collection.name[:2] in HULL:
            group = groups["hull"]
        elif collection.name == COILS:
            group = groups["windings"]
        else:
            continue
        for obj in collection.all_objects:
            if obj.type != "MESH":
                continue
            mesh = obj.data
            shape = (
                values(mesh.vertices, "co", 3, np.float32),
                values(mesh.loops, "vertex_index"),
                values(mesh.polygons, "loop_start"),
            )
            group[obj.name] = shape, np.array(obj.matrix_world)
    return groups


def compare(reference, path):
    scene = snapshot(path)
    print(path)
    for name, source in reference.items():
        current = scene[name]
        if name == "windings" and not current:
            print("  No experimental windings")
            continue
        changed, moved = [], []
        for key, (shape, pose) in source.items():
            if key not in current or current[key][0] != shape:
                changed.append(key)
            elif not np.allclose(pose, current[key][1], rtol=0, atol=1e-5):
                moved.append(key)
        print(f"  {name}  {len(source)-len(changed)}/{len(source)} source meshes match")
        if changed:
            print("  Missing or changed", *changed)
        if moved:
            print("  Different placement", *moved)


if __name__ == "__main__":
    if not bpy.app.background or "--" not in sys.argv:
        raise SystemExit(
            "Use blender -b -P film/stern/check_hull.py -- SCENE.blend ..."
        )
    reference = snapshot(SHIP)
    for filename in sys.argv[sys.argv.index("--") + 1 :]:
        compare(reference, Path(filename))
