"""Restore the high-detail yard hardware and stage a contact witness on the inboard cradle."""

import math
import bpy
from mathutils import Matrix, Vector
from yard import Yard, bearing, seat
import closeup
from closeup import Build


def dress(s):
    # Reuse the saved assembly and the same animation of the load and both handlers.
    k = Yard.__new__(Yard)
    k.s = s
    k.lamp = k.mat((1, 0.78, 0.5), glow=6)
    k.red = k.mat((1, 0.06, 0.025), glow=4)
    k.cyan = k.mat((0.03, 0.82, 1), glow=4)
    k.tanks = {n: s.objects[f"Working fluid {n:02d}B"] for n in (5, 6)}
    closeup.TANK = 1.5897
    for name in ("Tug body", "Tug body.001"):
        g = s.objects[name]
        for ob in list(g.children):
            bpy.data.objects.remove(ob, do_unlink=True)
        g.location.y = closeup.TANK + 1.5
        closeup.handler(k, g)
    closeup.boom(k)
    if s.objects.get("Welder body"):
        closeup.crawler(k)
    closeup.label(k, 6, "B", 67.2, 0.115, 0.39)
    closeup.label(k, 5, "B", 69.2, 0.68, 0.5)
    mats = closeup.finishes(k)
    carrier = s.objects["Tank path"]
    center = seat(6)
    amber = k.mat((1, 0.24, 0.02), glow=0.22)
    metal = mats["alloy"]
    frame = mats["frame"]
    rubber = mats["rubber"]
    led = k.mat((0.96, 0.14, 0.012), glow=3)
    led.name = "Seat sensor"
    socket = led.node_tree.nodes["Principled BSDF"].inputs["Emission Color"]
    for f, col in [(119, (1, 0.19, 0.02, 1)), (120, (0.04, 1, 0.71, 1))]:
        socket.default_value = col
        socket.keyframe_insert("default_value", frame=f)
    for station in (64.6, 77.8):
        for a in (math.pi - 0.411, math.pi + 0.411):
            # Replaceable sliding faces, equal arc tessellation and matched radii.
            mid = bearing(6) + a

            def band(name, mat, x, r, w, h, arc, moving=False):
                return k.band(
                    name,
                    station + x,
                    center,
                    r,
                    w,
                    mid - arc,
                    mid + arc,
                    mat,
                    h,
                    carrier if moving else None,
                )

            band("06B load shoe", metal, -0.062, 1.581, 0.454, 0.013, 0.155, True)
            band("06B cradle liner", rubber, -0.005, 1.594, 0.413, 0.007, 0.155)
            band("06B shoe stripe", amber, -0.048, 1.594, 0.022, 0.001, 0.155, True)
            band("06B reinforced lip", frame, -0.014, 1.602, 0.015, 0.082, 0.148)
            if a > math.pi:
                continue
            # The instrument is mounted to the fixed saddle. The bright strip on
            # the moving shoe remains clear of the pad throughout the approach.
            turn = Matrix.Rotation(mid, 3, "X")

            def p(x, r, side):
                return center + turn @ Vector((station + x, r, side))

            def plate(name, mat, x, r, z, w, h, d, bevel=0.001):
                block = Build()
                block.box(p(x, r, z), (w, h, d), turn)
                block.make(k, name, mat, bevel=bevel)

            plate("Witness body", frame, -0.04, 1.674, 0, 0.056, 0.127, 0.242, 0.005)
            plate("Witness frame", metal, -0.069, 1.674, 0, 0.006, 0.114, 0.231, 0.002)
            plate("Recess", rubber, -0.073, 1.668, 0, 0.004, 0.067, 0.145)
            plate("Sensor lens", led, -0.075, 1.667, 0, 0.003, 0.021, 0.108)
            for i in [-1, 1]:
                plate("Index", amber, -0.073, 1.64, 0.084 * i, 0.003, 0.041, 0.009)
                for j in [-1, 1]:
                    at = 1.674 + 0.036 * j
                    for mat, x0, x1, rad, sides in [
                        (rubber, -0.072, -0.075, 0.012, 24),
                        (metal, -0.075, -0.084, 0.009, 6),
                        (frame, -0.084, -0.085, 0.004, 6),
                    ]:
                        pin = Build()
                        pin.rod(p(x0, at, 0.097 * i), p(x1, at, 0.097 * i), rad, sides)
                        pin.make(k, "Fastener", mat)
            cable = Build()
            cable.cable(
                [
                    p(-0.041, 1.717, -0.11),
                    p(-0.04, 1.72, -0.15),
                    p(0.003, 1.724, -0.18),
                    p(0.088, 1.72, -0.185),
                    p(0.21, 1.71, -0.182),
                    p(0.24, 1.684, -0.18),
                ],
                0.009,
            )
            cable.make(k, "Sensor harness", rubber)
