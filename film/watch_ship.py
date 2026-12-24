"""Run after opening a film scene with blender SCENE.blend -P film/watch_ship.py."""

from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ship_library import SHIP


def version(path):
    stat = path.stat()
    return stat.st_mtime_ns, stat.st_size, stat.st_ino


def watcher(path):
    """Wait for two stable polls after a save. Never reload the working file."""
    path = path.resolve()
    applied = pending = version(path)

    def poll():
        nonlocal applied, pending
        try:
            current = version(path)
        except OSError:
            return 1.0
        if current == applied or current != pending or not current[1]:
            pending = current
            return 1.0
        if (
            bpy.context.mode != "OBJECT"
            or bpy.app.is_job_running("RENDER")
            or any(w.is_interface_locked for w in bpy.data.window_managers)
        ):
            return 1.0
        for library in bpy.data.libraries:
            if Path(bpy.path.abspath(library.filepath)).resolve() == path:
                library.reload()
                applied = current
                print(f"Reloaded {path}", flush=True)
                return 1.0
        return None

    return poll


if __name__ == "__main__":
    bpy.app.timers.register(watcher(SHIP), first_interval=1.0)
