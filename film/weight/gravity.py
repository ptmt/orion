"""One fixed camera in the D1 set. Load decks.blend and pass --keep."""

from math import pi, sin, cos, tau
from pathlib import Path
import sys
import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "inserts")]
import stage
from stage import scene, paint, obj, solid, text, tube, light, key, camera, X
from drop import PROPS, START, LENGTH, FPS, RAMP, thrust

stage.OUT = stage.ROOT / "renders/voyage23"
stage.OUT.mkdir(parents=True, exist_ok=True)
assert "D1 | Earth" in scene.objects
scene.timeline_markers.clear()
# Hold the crew in their post-tap poses. Continue the planet's ground track.
for col in scene.collection.children:
    if col.name.startswith("D6") or col.name == "Mara":
        col.hide_render = True
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for pt in curve.keyframe_points:
                        pt.co_ui.x -= 155
                    curve.update()

rubber = paint("Soft grip", (0.014, 0.019, 0.028), rough=0.56, grain=640)
alloy = paint("Brushed aluminium", (0.48, 0.51, 0.56), 0.88, 0.27, 540)
paper = paint("Ivory", (0.93, 0.84, 0.63), rough=0.72, grain=350)
yellow = paint("Saffron", (1.0, 0.31, 0.009), 0.16, 0.29, 300)
red = paint("Cloth", (0.51, 0.042, 0.014), rough=0.56, grain=350)
binding = paint("Canvas", (0.035, 0.095, 0.125), rough=0.63, grain=370)
mint = paint("Photoluminescent", (0.115, 0.82, 0.65), glow=2.1)
ice = paint("Readout", (0.72, 0.89, 1.0), glow=2.2)
dim = paint("Unlit segment", (0.071, 0.148, 0.17), glow=0.29)
amber = paint("Ignition", (1.0, 0.37, 0.055), glow=2.7)


def book(p):
    for z in (0.002, 0.023):
        solid(p, red, (0, 0, z), (0.163, 0.106, 0.004), 0.0019)
    solid(p, binding, (0.077, 0, 0.0125), (0.012, 0.106, 0.025), 0.004)
    for i in range(6):
        solid(p, paper, (0, 0, 0.00545 + i * 0.0028), (0.156, 0.100, 0.0028), 0.00055)
    solid(p, rubber, (-0.059, 0, 0.013), (0.009, 0.108, 0.026), 0.0014)
    solid(p, paper, (0.019, -0.006, 0.0252), (0.083, 0.037, 0.0004))
    text(p, binding, (0.019, -0.006, 0.0255), "D1   /   LOG", 0.011, (0, 0, pi))
    solid(p, yellow, (0.021, 0.057, 0.013), (0.011, 0.017, 0.0008))


def tape(p):
    # A roll of marking tape with a paper core, open down the Y axis.
    for inside, outside, m, width in [
        (0.023, 0.025, red, 0.027),
        (0.025, 0.038, paper, 0.026),
    ]:
        verts, faces = [], []
        for i in range(128):
            a = i * tau / 128
            for j, (r, y) in enumerate([(outside, -1), (outside, 1), (inside, 1), (inside, -1)]):
                verts.append((r * sin(a), y * width / 2, r * cos(a)))
                a0 = 4 * i
                a1 = 4 * ((i + 1) % 128)
                k = (j + 1) % 4
                faces.append((a0 + j, a1 + j, a1 + k, a0 + k))
        mesh = bpy.data.meshes.new(m.name)
        mesh.from_pydata(verts, [], faces)
        mesh.materials.append(m)
        obj(m.name, mesh, (0, 0, 0), p)
    solid(p, red, (0, 0, 0.038), (0.013, 0.026, 0.0003))


def pen(p):
    tube(p, yellow, (0, 0, 0), 0.0096, 0.151, X, bevel=0.0013)
    for x, r, length, m in [
        (0.052, 0.010, 0.035, rubber),
        (0.075, 0.009, 0.012, alloy),
        (0.084, 0.0063, 0.008, rubber),
        (0.090, 0.0037, 0.007, alloy),
        (-0.067, 0.010, 0.009, rubber),
        (-0.077, 0.0094, 0.008, alloy),
        (-0.083, 0.0068, 0.005, red),
    ]:
        tube(p, m, (x, 0, 0), r, length, X, bevel=0.0007)
    for x in (-0.054, -0.050, 0.029):
        tube(p, binding, (x, 0, 0), 0.0097, 0.002, X)
    text(p, rubber, (-0.009, 0.0097, 0), "ORION", 0.0085, (pi / 2, 0, pi))


def instrument():
    for o in list(scene.objects):
        if abs(o.location.x) < 0.23 and -3.587 < o.location.y < -3.58 and 1 < o.location.z < 1.2:
            o.hide_render = o.hide_viewport = True

    def change(o, first, last=LENGTH + 2):
        for f, scale in [(first - 1, 0), (first, 1), (last - 1, 1), (last, 0)]:
            key(o, f, scale=(scale,) * 3)
        return o

    def label(m, x, z, value, height):
        return text(None, m, (x, -3.584, z), value, height, (pi / 2, 0, pi))

    label(ice, 0.03, 1.208, "D1    /    MAIN DRIVE", 0.026)
    change(label(amber, 0.03, 1.011, "STANDBY", 0.029), 1, START + 1)
    steady = START + 1 + round(FPS * RAMP)
    change(label(amber, 0.03, 1.011, "IGNITION", 0.029), START + 1, steady)
    change(label(mint, 0.03, 1.011, "THRUST", 0.029), steady)
    samples = [round(thrust((i - START) / FPS) * 10) for i in range(LENGTH)]
    for i in range(11):
        first = samples.index(i) + 1
        end = first + samples.count(i)
        change(label(ice, 0.03, 1.126, f"{i/100:.2f} g", 0.082), first, end)
        if i:
            pos = (0.03 + (5.5 - i) * 0.030, -3.584, 1.058)
            size = (0.024, 0.002, 0.006)
            change(solid(None, dim, pos, size), 1, first)
            change(solid(None, mint, pos, size), first)


instrument()
bpy.data.objects["D1   /   EARTH     •     ENHANCED"].location.x += 0.20
for part, make in zip(PROPS, (book, tape, pen)):
    root = obj(part.name + " | D1", None, (0, 0, 0))
    make(root)
    times = {(i - START) / FPS for i in range(LENGTH)}
    times.update(t for t, _ in part.hits())
    for t in sorted(times):
        loc, rot = part.pose(t)
        key(root, START + 1 + FPS * t, location=loc, rotation_euler=rot)
    ad = root.animation_data
    for curve in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
        for pt in curve.keyframe_points:
            pt.interpolation = "LINEAR"

light(
    "Sun on the desk", (-0.83, -3.64, 1.58), (-0.34, -3.43, 0.89), 7.5, (1, 0.69, 0.4), 0.26, 0.075
)
scene.render.resolution_x, scene.render.resolution_y = 1440, 600
scene.render.use_motion_blur = False
camera(1, "First weight", (-0.426, -2.556, 1.113), (-0.264, -3.456, 1.066), 22, 2.5)
stage.render("gravity", LENGTH)
