"""D1 at the terminator. The two seated performers and the monitor share a clock."""

from math import sin, pi
import sys
from pathlib import Path
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from stage import (
    ROOT,
    OUT,
    bpy,
    scene,
    key,
    paint,
    obj,
    solid,
    text,
    tube,
    wire,
    light,
    camera,
    render,
    Y,
)

sys.path.insert(0, str(ROOT / "film/performance"))
from observer import Mara, Observer, black, bronze

LENGTH = 132
grey = paint("Pressure lining", (0.165, 0.173, 0.18), 0.42, 0.52, 114)
navy = paint("Casing", (0.039, 0.051, 0.069), 0.48, 0.35, 96)
silver = paint("Titanium", (0.31, 0.33, 0.36), 0.79, 0.25, 210)
pale = paint("Piping", (0.65, 0.39, 0.163), 0.03, 0.51)
leather = paint("Saffron headrest", (0.365, 0.146, 0.039), 0, 0.62, 410)
seat = paint("Seat weave", (0.105, 0.066, 0.044), 0, 0.71, 590)
lamp = paint("Tungsten", (1, 0.39, 0.095), glow=6)
led = paint("Power", (1, 0.26, 0.034), glow=4)
white = paint("Silk screen", (0.74, 0.73, 0.68), glow=0.22)


def panel(x, z, w, h):
    solid(None, grey, (x, 1.655, z), (w, 0.132, h), 0.023)
    for sx in (-1, 1):
        for sz in (-1, 1):
            tube(
                None,
                navy,
                (x + sx * (w / 2 - 0.032), 1.586, z + sz * (h / 2 - 0.032)),
                0.009,
                0.008,
                Y,
                6,
            )


def daylight():
    # A 148 km swath over a moving orthorectified map. The light on the
    # actors follows the display, while the other fixtures stay at full power.
    m = paint("Belly camera", (0.006, 0.009, 0.017), 0.12, 0.29)
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    bs = nodes["Principled BSDF"]
    bs.inputs["Emission Strength"].default_value = 1.65
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(OUT / "strip/0001.png"))
    tex.image.pack()
    tex.extension = "EXTEND"
    coords = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (148 / 360, 0.82, 1)
    for f in (1, LENGTH):
        offset = mapping.inputs["Location"]
        offset.default_value = ((118 - 27.32 * (f - 1) / 24) / 360, 0.09, 0)
        offset.keyframe_insert(data_path="default_value", frame=f)
    act = m.node_tree.animation_data
    curves = act.action.layers[0].strips[0].channelbag(act.action_slot).fcurves
    for curve in curves:
        for point in curve.keyframe_points:
            point.interpolation = "LINEAR"
    coords.location, mapping.location, tex.location = (-1040, 0), (-830, 0), (-550, 0)
    link(coords.outputs["UV"], mapping.inputs["Vector"])
    link(mapping.outputs[0], tex.inputs[0])
    link(tex.outputs[0], bs.inputs["Emission Color"])
    mesh = bpy.data.meshes.new("Survey display")
    mesh.from_pydata(
        [(-0.94, 0, -0.469), (0.94, 0, -0.469), (0.94, 0, 0.469), (-0.94, 0, 0.469)], [], [(0, 1, 2, 3)]
    )
    uv = mesh.uv_layers.new()
    for loop, p in zip(uv.data, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        loop.uv = p
    mesh.materials.append(m)
    obj("D1 | Nadir", mesh, (0, 1.451, 1.349))
    bounce = light("Panel fill", (0, 1.433, 1.37), (0, 0, 1.22), 12, (0.5, 0.71, 1), 1.68, 0.74)
    for f, power in [(1, 17), (47, 11), (84, 4), (118, 0.32)]:
        key(bounce.data, f, energy=power)


solid(None, black, (0, 1.79, 1.26), (5, 0.21, 3))
for side in (-1, 1):
    for i in range(5):
        panel(1.38 * side, 0.36 + 0.467 * i, 0.51, 0.46)
        for k in range(5):
            solid(
                None,
                navy,
                (1.463 * side, 1.571, 0.316 + 0.467 * i + 0.024 * k),
                (0.165, 0.014, 0.014),
                0.006,
            )
    for i in range(3):
        panel((0.185 + i * 0.37) * side, 0.529, 0.36, 0.359)
        panel((0.185 + i * 0.37) * side, 2.1, 0.36, 0.35)
    x = 1.18 * side
    solid(None, navy, (x, 1.543, 1.464), (0.108, 0.105, 0.574), 0.022)
    solid(None, bronze, (x, 1.484, 1.464), (0.075, 0.052, 0.497), 0.013)
    solid(None, lamp, (x, 1.452, 1.464), (0.042, 0.027, 0.449), 0.008)
    for z in [1.32, 1.61]:
        solid(None, navy, (x, 1.438, z), (0.096, 0.04, 0.019), 0.008)
    light(
        "Wall wash", (x, 1.405, 1.464), (x + side * 0.19, 1.6, 1.464), 3.7, (1, 0.38, 0.09), 0.12, 0.39
    )
    for j in range(3):
        x1 = side * (0.24 + j * 0.096)
        solid(None, black, (x1, 1.437, 0.819), (0.087, 0.054, 0.056), 0.007)
        solid(None, grey, (x1, 1.406, 0.818), (0.069, 0.025, 0.038), 0.005)
        solid(None, pale, (x1, 1.392, 0.818), (0.031, 0.004, 0.004))
    for z in [0.819, 1.857]:
        for dx in [0.985, 0.924]:
            tube(None, silver, (side * dx, 1.449, z), 0.013, 0.018, Y, 8, 0.002)
            tube(None, black, (side * dx, 1.439, z), 0.006, 0.002, Y, 6)
solid(None, navy, (0, 1.54, 1.339), (2.064, 0.16, 1.147), 0.048)
solid(None, silver, (0, 1.462, 1.349), (1.942, 0.011, 0.993), 0.005)
solid(None, black, (0, 1.456, 1.349), (1.935, 0.008, 0.986), 0.003)
solid(None, black, (0, 1.433, 0.818), (0.21, 0.045, 0.054), 0.008)
solid(None, led, (0, 1.407, 0.818), (0.117, 0.012, 0.013), 0.004)
text(None, white, (-0.69, 1.454, 0.819), "D1    /    NADIR", 0.027)
text(None, white, (0.704, 1.454, 0.819), "CAM    04", 0.027)
solid(None, navy, (0, 1.096, 0.705), (2.43, 0.813, 0.078), 0.039)
solid(None, grey, (0, 1.064, 0.744), (2.36, 0.71, 0.009), 0.004)
daylight()


def crew(s):
    yan = s > 0
    x = s * 0.379
    actor = Observer(Matrix.Translation((x, 0, 0.52)) @ Matrix.Rotation(pi, 4, "Z"))
    actor.rig.scale = (1.05, 1, 1.01) if yan else (1.18, 1.06, 1.085)
    actor.rig.name = actor.col.name = "Li Yan" if yan else "Ilya"
    actor.style(yan)

    def pose(bone, frame, angles):
        pb = actor.rig.pose.bones[bone]
        pb.rotation_mode = "XYZ"
        key(pb, frame, rotation_euler=angles)

    for side, sign in [("L", 1), ("R", -1)]:
        pose("upperleg01." + side, 1, (-1.48, 0, 0))
        pose("lowerleg01." + side, 1, (1.48, 0, 0))
        pose("upperarm01." + side, 1, (0.03, 0.57 * sign, 0))
        pose("lowerarm01." + side, 1, (-0.81, 0.06 * sign, 0))
    for f in range(1, LENGTH + 1, 4):
        pose("spine01", f, (0.021 + 0.009 * sin(f * 0.056 + s), 0, 0))
    # He leans aside, she turns to include him. Return to the monitor together.
    poses = (
        [
            (1, 0.049, 0.18),
            (19, 0.052, 0.19),
            (41, 0.012, 0.69),
            (65, 0.041, 0.65),
            (87, 0.082, 0.23),
            (106, 0.07, 0.22),
            (128, 0.014, 0.79),
            (132, 0.012, 0.79),
        ]
        if yan
        else [
            (1, 0.064, -0.18),
            (28, 0.047, -0.21),
            (50, 0.037, -0.42),
            (70, 0.031, -0.43),
            (91, 0.05, -0.16),
            (114, 0.072, -0.145),
            (132, 0.022, -0.52),
        ]
    )
    for f, pitch, yaw in poses:
        pose("head", f, (pitch, -0.078 * sin(f * 0.034) * s, yaw))
    if not yan:
        for f, lean in [(1, 0), (20, 0), (44, 0.167), (63, 0.147), (89, 0.018), (132, 0)]:
            pose("spine03", f, (0, lean, 0))
    solid(None, seat, (x, 0.011, 0.415), (0.583, 0.538, 0.149), 0.064)
    solid(None, leather, (x, -0.191, 0.764), (0.57, 0.154, 0.589), 0.072)
    solid(None, seat, (x, -0.246, 0.733), (0.515, 0.099, 0.472), 0.043)
    solid(None, navy, (x, -0.29, 0.738), (0.415, 0.05, 0.312), 0.022)
    for k in (-1, 1):
        solid(None, navy, (x + k * 0.184, -0.296, 0.902), (0.061, 0.03, 0.106), 0.013)
        tube(None, silver, (x + k * 0.184, -0.312, 0.928), 0.012, 0.011, Y, 12)
    solid(None, black, (x, -0.299, 0.906), (0.262, 0.017, 0.05), 0.007)
    for j in range(9):
        solid(None, bronze, (x - 0.106 + 0.0265 * j, -0.31, 0.905), (0.014, 0.007, 0.026), 0.002)
    for k in [-1, 1]:
        solid(None, navy, (x + k * 0.309, 0.08, 0.644), (0.061, 0.48, 0.082), 0.029)
    light("Reading lamp", (x + s * 0.345, 0.28, 1.63), (x, 0, 1.15), 14, (1, 0.407, 0.124), 0.28, 0.071)

    return actor


if __name__ == "__main__":
    for s in [-1, 1]:
        crew(s)
    light("Ceiling return", (0, -0.83, 1.91), (0, 0, 1), 5.9, (0.68, 0.77, 1), 1.64, 0.34)
    light("Console", (0, 0.48, 1.98), (0, 1.43, 0.84), 6.2, (1, 0.64, 0.34), 1.2, 0.23)
    camera(1, "Two seats", (0.03, -1.79, 1.276), (-0.012, 0.64, 1.233), 38, 5.6)
    camera(73, "Last ridge", (-0.41, 0.295, 1.147), (0.352, 1.448, 1.018), 32, 3.8)
    # Return to the still two-shot after the last highlight leaves the panel.
    scene.timeline_markers.new("Dark side", frame=111).camera = scene.camera
    scene.view_settings.exposure = -0.32
    render("watch", LENGTH)
