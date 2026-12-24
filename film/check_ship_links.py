"""Test Blender library updates on disposable copies of saved film scenes."""

from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from ship_library import SHIP, COILS, HULL

ROOT = HERE.parent


def check(paths):
    with TemporaryDirectory() as folder:
        # Keep the relative layout. Absolute links or local snapshots must fail.
        root = Path(folder)
        master = root / SHIP.relative_to(ROOT)
        master.parent.mkdir(parents=True)
        shutil.copyfile(SHIP, master)
        bpy.ops.wm.open_mainfile(filepath=str(master), load_ui=False)
        probes = {}
        for collection in bpy.context.scene.collection.children:
            key = collection.name if collection.name == COILS else collection.name[:2]
            if key not in (*HULL, COILS):
                continue
            original = {}
            for obj in collection.objects:
                if obj.type != "MESH":
                    continue
                obj.data.vertices[0].co.x += 0.125
                original[obj.name] = obj.data.vertices[0].co.x
            probes[key] = original
        assert set(probes) == {*HULL, COILS}
        bpy.ops.wm.save_as_mainfile(filepath=str(master), compress=True)

        for path in paths:
            copy = root / path.resolve().relative_to(ROOT)
            copy.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, copy)
            bpy.ops.wm.open_mainfile(filepath=str(copy), load_ui=False)
            scene = bpy.context.scene
            keys = set()
            count = 0
            for collection in scene.collection.children:
                key = (
                    collection.name if collection.name == COILS else collection.name[:2]
                )
                if key not in probes:
                    continue
                keys.add(key)
                for name, x in probes[key].items():
                    obj = collection.objects[name]
                    assert obj.data.library and not obj.data.is_missing, (path, name)
                    assert Path(bpy.path.abspath(obj.data.library.filepath)).samefile(
                        master
                    )
                    assert obj.data.vertices[0].co.x == x, (path, name)
                    count += 1
            assert keys in (set(probes), {"01"}, {"03", COILS}), (path, keys)
            print(f"PASS {path}  {count} meshes updated", flush=True)


if __name__ == "__main__":
    if not bpy.app.background or "--" not in sys.argv or sys.argv[-1] == "--":
        raise SystemExit(
            "Use blender -b -P film/check_ship_links.py -- SCENE.blend ..."
        )
    check([Path(name) for name in sys.argv[sys.argv.index("--") + 1 :]])
