"""Re-stage the lunar watch, D4 performances and cutoff on the Living set."""

from pathlib import Path
import sys
import bpy
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "inserts"))
args = sys.argv[sys.argv.index("--") + 1 :]
sys.argv = [__file__, "--", "--keep"] + ([] if "--cpu" in args else ["--metal"])
import stage

R = stage.ROOT / "renders"
OUT = R / "voyage24"
LIVING = str(R / "living/Orion-Living.blend")
SHOTS = {
    "watch": (10, [(1, 132)], [9, 119]),
    "portrait": (9, [(1, 120)], [29, 82]),
    "alarm": (11, [(1, 158)], [32, 65, 112]),
    "descent": (11, [(1, 110), (136, 190)], [43, 86, 170]),
    "grip": (17, [(111, 135)], [125]),
    "contact": (17, [(1, 146)], [11, 44, 74, 95, 137]),
    "ward": (11, [(1, 52), (92, 138)], [24, 111]),
    "bedside": (17, [(1, 211)], [15, 66, 136, 179]),
    "awake": (9, [(1, 47)], [34]),
    "console": (0, [(384, 480)], [391, 479]),
}


def finishes():
    with bpy.data.libraries.load(LIVING) as (src, dst):
        dst.materials = [
            "Ash print",
            "Smoked vertical grain",
            "Juniper",
            "Madder",
            "Deep petrol",
            "Champagne anodised",
            "Shielded light",
            "Flax",
        ]
    return {m.name: m for m in dst.materials}


def nadir(s, portrait):
    mats = finishes()
    for old, new in {
        "Seat weave": "Juniper",
        "Saffron headrest": "Madder",
        "Casing": "Deep petrol",
        "Pressure lining": "Ash print",
        "Anodised": "Champagne anodised",
        "D1 bulkhead": "Smoked vertical grain",
    }.items():
        if old in bpy.data.materials:
            bpy.data.materials[old].user_remap(mats[new])
    for sign in (-1, 1):
        for j in range(9):
            x = sign * (1.285 + 0.047 * j)
            stage.solid(
                None,
                mats["Smoked vertical grain"],
                (x, 1.544, 1.34),
                (0.033, 0.06, 1.43),
                0.006,
            )
        stage.solid(
            None,
            mats["Ash print"],
            (sign * 1.085, 1.538, 1.34),
            (0.088, 0.103, 1.43),
            0.014,
        )
        stage.solid(
            None,
            mats["Champagne anodised"],
            (sign * 1.078, 1.484, 1.34),
            (0.004, 0.006, 1.38),
            0.001,
        )
    stage.solid(None, mats["Ash print"], (0, 0.676, 0.704), (2.43, 0.052, 0.075), 0.02)
    stage.solid(
        None, mats["Shielded light"], (0, 0.69, 0.661), (2.23, 0.009, 0.006), 0.002
    )
    if not portrait:
        s.camera.data.lens = 31
    for o in s.objects:
        if o.name.startswith("Reading lamp"):
            o.data.color = (1, 0.568, 0.272)
            o.data.energy *= 0.74
        if o.name.startswith("Cabin softbox"):
            o.data.color = (1, 0.697, 0.47)
            o.data.energy *= 0.81
        if o.name.startswith("Ceiling strip"):
            o.data.energy *= 0.48
        if o.name.startswith("Reflected display"):
            o.data.color = (0.5, 0.74, 1)
    s.view_settings.exposure -= 0.19


def medical(s, shaft, dawn):
    levels = ("D4", "D2") if shaft else ("D4",)
    old = [
        o
        for o in s.objects
        if o.type == "MESH" and o.name.startswith(levels) and o.name[2].isalpha()
    ]
    assert old
    for o in old:
        bpy.data.objects.remove(o, do_unlink=True)
    with bpy.data.libraries.load(LIVING) as (src, dst):
        dst.collections = [
            n
            for n in src.collections
            if any(
                n == f"Living | {d}" or n.startswith(d + "   ") and "Detail" not in n
                for d in levels
            )
        ]
    assert len(dst.collections) == 2 * len(levels)
    # The emergency stages use the medical deck as datum, facing aft.
    change = Matrix(((-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 1, 9), (0, 0, 0, 1)))
    for room in dst.collections:
        s.collection.children.link(room)
        for o in room.all_objects:
            if not o.parent:
                o.matrix_world = change @ o.matrix_basis
            if o.type == "LIGHT":
                o.data.energy *= 0 if "D2" in room.name else (0.23 if dawn else 0.055)
            elif o.type == "MESH":
                for m in o.data.materials:
                    if not m or not m.node_tree:
                        continue
                    for node in m.node_tree.nodes:
                        if (
                            node.type == "BSDF_PRINCIPLED"
                            and node.inputs["Emission Strength"].default_value > 0
                        ):
                            node.inputs["Emission Strength"].default_value = (
                                0.016 if "D2" in room.name else (0.84 if dawn else 0.29)
                            )
    for o in s.objects:
        if o.type == "LIGHT" and o.name.startswith("Reading strip"):
            o.data.color = (1, 0.61, 0.32) if dawn else (1, 0.45, 0.18)
    s.view_settings.exposure -= 0.15


def console(s):
    mats = finishes()
    for o in s.objects["Orion / live plan"].children:
        o.hide_render = True
    for im in bpy.data.images:
        if im.source == "MOVIE":
            name = Path(im.filepath).name
            source = (
                stage.ROOT / "references/Orion-flight-display.mp4"
                if name == "instruments.mp4"
                else R / "stern/long" / name
            )
            assert source.exists()
            im.filepath = str(source)
    for i in range(1, 4):
        wing = s.objects[f"DU {i}"]
        stage.solid(
            wing, mats["Ash print"], (0, -0.013, 0.203), (0.617, 0.042, 0.026), 0.006
        )
        stage.solid(
            wing,
            mats["Champagne anodised"],
            (0, -0.033, 0.192),
            (0.613, 0.007, 0.004),
            0.001,
        )
        stage.solid(
            wing, mats["Deep petrol"], (0, 0.016, -0.245), (0.618, 0.035, 0.1), 0.008
        )
        stage.solid(
            wing, mats["Ash print"], (0, -0.031, -0.299), (0.616, 0.11, 0.027), 0.01
        )
        if i != 2:
            stage.solid(
                wing,
                mats["Smoked vertical grain"],
                (0, -0.003, -0.242),
                (0.616, 0.021, 0.083),
                0.006,
            )
    s.objects["Panel light"].data.color = (1, 0.58, 0.28)
    s.objects["Cabin bounce"].data.color = (1, 0.51, 0.25)
    s.camera.data.lens *= 0.89


def shoot(name):
    version, ranges, tests = SHOTS[name]
    source = (
        R / f"voyage{version}/{name}.blend"
        if version
        else R / "stern/long/Orion-console.blend"
    )
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    s = stage.scene = bpy.context.scene
    stage.meshes.clear()
    if name in ("watch", "portrait"):
        nadir(s, name == "portrait")
    elif name == "console":
        console(s)
    elif name == "awake":
        s.objects["Bedside"].data.color = (1, 0.68, 0.43)
        s.objects["Patient monitor"].data.color = (0.45, 0.78, 1)
        s.objects["Bounce"].data.energy *= 0.58
    else:
        medical(s, name in ("descent", "grip"), name in ("ward", "bedside"))
    r = s.render
    r.engine = "CYCLES"
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.use_overwrite = False
    r.use_persistent_data = True
    r.use_motion_blur = name in ("contact", "grip", "descent")
    r.motion_blur_shutter = 0.36
    r.resolution_percentage = 100
    fine = name in ("console", "portrait", "awake", "bedside")
    r.resolution_x, r.resolution_y = (1200, 500) if fine else (960, 400)
    c = s.cycles
    c.samples = 6 if fine and name != "bedside" else 4
    c.use_denoising = True
    c.use_animated_seed = False
    c.device = "CPU" if "--cpu" in args else "GPU"
    c.max_bounces = 3
    c.diffuse_bounces = 2
    s.frame_start, s.frame_end = ranges[0][0], ranges[-1][1]
    s.frame_set(s.frame_start)
    if "--proof" in args:
        r.resolution_x, r.resolution_y = 720, 300
        c.samples = 3
        for frame in tests:
            s.frame_set(frame)
            r.filepath = str(OUT / "proofs" / f"{name}-{frame:03}.png")
            bpy.ops.render.render(write_still=True)
        return
    r.filepath = str(OUT / name / "####")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / (name + ".blend")), compress=True)
    for a, b in ranges:
        s.frame_start, s.frame_end = a, b
        bpy.ops.render.render(animation=True)


for name in [a for a in args if not a.startswith("--")] or SHOTS:
    shoot(name)
