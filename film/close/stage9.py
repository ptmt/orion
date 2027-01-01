"""Non-destructive finishing passes on the animated Cycles sets."""

from pathlib import Path
import sys
import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "film/inserts"))
import stage

OUT = ROOT / "renders/voyage9"
OUT.mkdir(exist_ok=True, parents=True)
stage.OUT = OUT
scene = stage.scene
assert stage.args.keep and Path(bpy.data.filepath).parent == ROOT / "renders/voyage8"
scene.frame_set(1)
scene.cycles.use_animated_seed = False
