"""Rebuild the remaining cameras natively on the six-deck set."""

from pathlib import Path
import bpy, sys, json
import numpy as np
from math import tan, radians, cos, pi
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from look import R, OUT, setup, shoot
from cache import surface, place_head, material, corrective
from mathutils import Quaternion

MOTION = OUT / "motion"
DECKS = {
    "optics": [6],
    "climb": [1, 2, 3, 4, 5, 6],
    "gym": [5],
    "wardSolo": [4],
    "mess": [3],
    "lake": [2],
    "memory": [2],
    "ladder": [1],
    "glasses": [1],
    "power": [5],
    "react": [1],
    "brace": [5],
    "run": [5],
    "pause": [3],
    "dizzy": [3],
    "ilya": [3],
    "spoon": [3],
    "stumble": [6],
    "mara": [6],
    "lift": [6],
    "haul": [1, 2, 3, 4, 5, 6],
    "cot": [4],
    "wake": [4],
    "return": [4],
}
HERO = {
    "optics",
    "brace",
    "glasses",
    "react",
    "pause",
    "dizzy",
    "stumble",
    "wake",
    "return",
}
SAFE = {
    "optics",
    "climb",
    "gym",
    "wardSolo",
    "mess",
    "lake",
    "memory",
    "ladder",
    "glasses",
}
RECOVERY = {"cot", "wake", "return"}
Y_UP = Matrix.Rotation(pi / 2, 4, "X")
BIND = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
STAGE = Matrix(((-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 1, 9), (0, 0, 0, 1)))


def matrix(values):
    return Y_UP @ Matrix(np.array(values).reshape(4, 4).T)


def animate(s, folder, poses, samples):
    groups = json.loads((folder / "groups.json").read_text())
    if not groups:
        return

    def coords(f):
        points = np.fromfile(folder / f"{f:04d}.xyz", dtype="<f4")
        for id, values in poses[f - 1]["heads"]:
            if id in (1, 3):
                delta = corrective(id)
                rotation = (matrix(values) @ BIND).to_3x3()
                points.reshape(-1, 3)[: len(delta)] += delta @ np.array(rotation).T
        return points

    faces = np.fromfile(folder / "faces", dtype="<u4").reshape(-1, 3)
    mesh = bpy.data.meshes.new("Performance")
    mesh.from_pydata(coords(samples[0]).reshape(-1, 3).tolist(), [], faces.tolist())
    mesh.update()
    mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), bool))
    tint = mesh.color_attributes.new("Tint", "FLOAT_COLOR", "POINT")
    tint.data.foreach_set("color", np.fromfile(folder / "color", dtype="<f4"))
    surface(mesh, groups)
    player = bpy.data.objects.new("Performance", mesh)
    s.collection.objects.link(player)
    if len(samples) > 1:
        player.shape_key_add(name="Bind")
        for idx, f in enumerate(samples[1:], 1):
            key = player.shape_key_add(name=f"Pose {f:03}", from_mix=False)
            key.data.foreach_set("co", coords(f))
            for j in range(idx - 1, min(idx + 2, len(samples))):
                key.value = float(j == idx)
                key.keyframe_insert("value", frame=samples[j])
    for n, (id, _) in enumerate(poses[0]["heads"]):
        keys = [(i, matrix(poses[i - 1]["heads"][n][1]) @ BIND) for i in samples]
        place_head(s, id, keys)


def camera(s, name, poses):
    data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, data)
    s.collection.objects.link(cam)
    s.camera = cam
    data.clip_start = 0.012
    data.clip_end = 52
    data.lens = 36 / (4.8 * tan(radians(poses[0]["fov"]) / 2))
    data.dof.use_dof = name not in {"power", "lift", "mara", "run", "climb", "haul"}
    data.dof.aperture_fstop = 8.5 if name in HERO else 7
    cam.rotation_mode = "QUATERNION"
    for i, rec in enumerate(poses, 1):
        cam.matrix_world = matrix(rec["matrix"])
        if name in {"wardSolo", "lake"}:
            # A quiet forward move into the empty ward and the bedside recording.
            cam.location += (
                (cam.matrix_world.to_quaternion() @ Vector((0, 0, -0.106)))
                * (i - 1)
                / len(poses)
            )
        cam.keyframe_insert("location", frame=i)
        cam.keyframe_insert("rotation_quaternion", frame=i)
        data.dof.focus_distance = max(0.16, rec["distance"])
        data.dof.keyframe_insert("focus_distance", frame=i)
    return cam


def architecture(s, name):
    levels = DECKS[name]
    with bpy.data.libraries.load(str(R / "living/Orion-Living.blend")) as (src, dst):
        dst.collections = [
            n
            for n in src.collections
            if any(
                n == f"Living | D{i}" or n.startswith(f"D{i}   ") and "Detail" not in n
                for i in levels
            )
        ]
    assert len(dst.collections) == 2 * len(levels)
    for room in dst.collections:
        s.collection.children.link(room)
        for o in room.all_objects:
            if not o.parent:
                o.matrix_world = STAGE @ o.matrix_basis
            if o.type == "LIGHT":
                o.data.animation_data_clear()
                o.data.energy *= (
                    0.36
                    if name in SAFE or name == "power"
                    else (0.14 if name in RECOVERY else 0)
                )
                if name == "power":
                    outage(o.data, "energy", o.data.energy)
    for m in bpy.data.materials:
        if not m.node_tree:
            continue
        for bs in m.node_tree.nodes:
            if bs.type != "BSDF_PRINCIPLED":
                continue
            socket = bs.inputs["Emission Strength"]
            if socket.default_value <= 0:
                continue
            if name in SAFE:
                continue
            if name == "power":
                outage(socket, "default_value", socket.default_value)
            elif name in RECOVERY:
                socket.default_value *= 0.32
            else:
                socket.default_value *= 0.009


def outage(obj, attr, full):
    for frame, gain in ((1, 1), (7, 1), (10, 0.001), (17, 0.001), (22, 0.018)):
        setattr(obj, attr, full * gain)
        obj.keyframe_insert(attr, frame=frame)


def lamp(s, label, pos, aim, power, rgb, w, h):
    data = bpy.data.lights.new(label, "AREA")
    data.shape = "RECTANGLE"
    data.size = w
    data.size_y = h
    data.energy = power
    data.color = rgb
    o = bpy.data.objects.new(label, data)
    s.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return data


def light(s, name, poses):
    s.view_settings.exposure = -0.68
    warm = (1, 0.678, 0.41)
    blue = (0.46, 0.727, 1)
    if name in {"climb", "haul"}:
        for i in range(6):
            z = 9 - 3 * i
            lamp(
                s,
                "Shaft",
                (-2.66, -0.48, z + 2.32),
                (-2.14, 0.2, z + 1.3),
                7,
                blue,
                0.12,
                0.6,
            )
            lamp(
                s,
                "Guide",
                (-1.72, 0.35, z + 0.61),
                (-2.2, -0.12, z + 1.33),
                4,
                (1, 0.24, 0.048),
                0.34,
                0.08,
            )
        return
    pose = poses[len(poses) // 2]
    m = matrix(pose["matrix"])
    aim = m @ Vector((0, 0, -pose["distance"]))
    if name in {"wardSolo", "lake", "memory"}:
        return
    if name in SAFE:
        positions = {
            "optics": (-1.04, 1.98, -3.96),
            "mess": (-1.1, 3.54, 4.87),
            "gym": (-1.8, 3.86, -1.34),
            "ladder": (-2.76, -0.28, 11.38),
            "glasses": (-2.76, -0.28, 11.38),
        }
        lamp(
            s,
            "Screen return",
            positions[name],
            aim,
            11 if name != "gym" else 24,
            blue,
            1.22,
            0.58,
        )
        if name in {"ladder", "glasses"}:
            lamp(
                s,
                "Landing strip",
                (-3.15, -1.34, 11.44),
                (-2.2, -1.1, 10.55),
                31,
                (0.75, 0.85, 1),
                0.34,
                1.27,
            )
            lamp(
                s,
                "Door bounce",
                (-1.43, -2.36, 10.81),
                (-2.26, -1.2, 10.5),
                12,
                warm,
                0.53,
                0.72,
            )
        lamp(s, "Overhead", aim + Vector((0.45, 0.25, 0.68)), aim, 6, warm, 1.4, 0.31)
    elif name in RECOVERY:
        lamp(
            s,
            "Reading light",
            (-1.92, 3.43, 1.27),
            (-1.85, 3.08, 0.87),
            1.25,
            warm,
            1.01,
            0.07,
        )
        lamp(
            s,
            "Monitor bounce",
            (-1.91, 2.54, 1.19),
            (-1.85, 3.06, 1),
            0.98,
            blue,
            0.4,
            0.21,
        )
        if name == "cot":
            lamp(s, "Upper tier", (2, 2.45, 2.4), (2, 3, 1.94), 7, warm, 1, 0.26)
    else:
        z = 3 * (4 - DECKS[name][0])
        base = Vector((aim.x, aim.y, min(z + 2.31, max(z + 1, aim.z))))
        alarm = lamp(
            s,
            "Alert",
            base + Vector((0.64, 0.52, 0.24)),
            aim,
            4,
            (1, 0.173, 0.047),
            0.43,
            0.17,
        )
        fill = lamp(
            s, "Bus B", base + Vector((-0.85, -0.56, 0.31)), aim, 7.4, blue, 0.71, 0.38
        )
        low = lamp(
            s,
            "Egress",
            base + Vector((0.28, -0.48, -0.51)),
            aim,
            1.1,
            (1, 0.62, 0.34),
            0.6,
            0.19,
        )
        for i in range(1, len(poses) + 1):
            p = max(0, min(1, (i - 15) / 6)) if name == "power" else 1
            alarm.energy = (3.5 + 5 * (0.5 + 0.5 * cos(0.17 * i)) ** 3) * p
            alarm.keyframe_insert("energy", frame=i)
            if name == "power":
                fill.energy = 7.4 * p
                low.energy = 1.1 * p
                for l in (fill, low):
                    l.keyframe_insert("energy", frame=i)
        wash = lamp(
            s,
            "Standby strip",
            base + Vector((0.12, 0.14, 0.56)),
            aim,
            14,
            blue,
            1.92,
            0.28,
        )
        if name in {"lift", "mara", "power", "run", "ilya", "spoon"}:
            light = lamp(
                s,
                "Doorway",
                m @ Vector((-0.5, 0.2, 0.08)),
                aim,
                16,
                (0.68, 0.85, 1),
                1.25,
                0.84,
            )
            if name == "power":
                for f, gain in ((1, 0), (15, 0), (21, 1)):
                    light.energy = 16 * gain
                    light.keyframe_insert("energy", frame=f)
        if name == "power":
            for f, gain in ((1, 0), (15, 0), (21, 1)):
                wash.energy = 14 * gain
                wash.keyframe_insert("energy", frame=f)
    if name in HERO:
        # A soft return below the lens keeps the far eye just above black.
        eye = m @ Vector((-0.39, 0.18, 0.07))
        watts = {
            "optics": 4,
            "brace": 14,
            "glasses": 5,
            "react": 7,
            "pause": 8,
            "dizzy": 8,
            "stumble": 7,
            "wake": 5,
            "return": 7,
        }
        bounce = lamp(
            s,
            "Bounce",
            eye,
            aim,
            watts[name] * (pose["distance"] ** 2 + 0.13),
            (1, 0.807, 0.658),
            0.56,
            0.37,
        )
        bounce.use_shadow = False
        if name in RECOVERY:
            lamp(
                s,
                "Window reflection",
                m @ Vector((0.29, 0.19, -0.06)),
                aim,
                1.34,
                (0.66, 0.84, 1),
                0.23,
                0.12,
            )


def box(s, name, mat, parent, point, size):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name = name
    o.parent = parent
    o.location = point
    for v in o.data.vertices:
        for j in range(3):
            v.co[j] *= size[j]
    o.data.materials.append(mat)
    bevel = o.modifiers.new("Edge", "BEVEL")
    bevel.width = 0.002
    bevel.segments = 3
    return o


def playback(s, name):
    pivot = bpy.data.objects.new("Player", None)
    s.collection.objects.link(pivot)
    pivot.location = (-1.71, 3.015, 7.42)
    pivot.rotation_euler.z = -0.19
    frame = material("Enclosure", (0.012, 0.021, 0.027), 0.36, 0.42)
    steel = material("Support", (0.176, 0.24, 0.28), 0.38, 0.67)
    box(s, "Frame", frame, pivot, (0, 0, 0), (0.333, 0.025, 0.176))
    box(s, "Arm", steel, pivot, (0, 0.09, -0.309), (0.038, 0.03, 0.47))
    box(s, "Support", steel, pivot, (0, 0.049, -0.076), (0.206, 0.112, 0.014))
    m = material("Recorded message", (0.008, 0.01, 0.015), 0.22)
    tree = m.node_tree
    bs = tree.nodes["Principled BSDF"]
    texture = tree.nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(OUT / "wave/0142.png"))
    texture.image.source = "SEQUENCE"
    user = texture.image_user
    user.frame_start = 34 if name == "lake" else 1
    user.frame_duration = 52
    user.frame_offset = 141
    user.use_auto_refresh = True
    tree.links.new(texture.outputs[0], bs.inputs["Emission Color"])
    bs.inputs["Emission Strength"].default_value = 1.17
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.object
    o.name = "Message"
    o.parent = pivot
    o.rotation_euler.x = pi / 2
    o.scale = (0.31, 0.12917, 1)
    o.location = (0, -0.013, 0)
    o.data.materials.append(m)


def render(name, proof):
    folder = MOTION / ("ward" if name == "wardSolo" else name)
    poses = json.loads((folder / "camera.json").read_text())
    n = len(poses)
    tests = [n // 2 + 1]
    if name == "power":
        tests = [3, 12, 25]
    if name == "memory":
        tests = [1, 43]
    if name == "react":
        tests = [10, 30, 51]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.world = bpy.data.worlds.new("Void")
    s.world.color = (0.002, 0.003, 0.004)
    s.frame_end = n
    setup(s, proof, name in HERO)
    s.render.use_motion_blur = name in {
        "run",
        "mara",
        "lift",
        "gym",
        "ilya",
        "spoon",
        "haul",
    }
    s.render.motion_blur_shutter = 0.38
    architecture(s, name)
    camera(s, name, poses)
    light(s, name, poses)
    if name in {"lake", "memory"}:
        playback(s, name)
    animate(s, folder, poses, tests if proof else list(range(1, n + 1)))
    shoot(s, name, [(1, n)], tests, proof)


args = sys.argv[sys.argv.index("--") + 1 :]
for name in [a for a in args if not a.startswith("--")] or DECKS:
    render(name, "--proof" in args)
