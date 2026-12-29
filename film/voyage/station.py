"""Fixed camera at the far-side zenith station. The Sun is below the horizon."""

import random
from math import sin, cos, tau, radians, tan
import bpy
from mathutils import Vector
from closeup import Build, paint
from common import Shot
from yard import Yard


def make(camera):
    k = Yard.__new__(Yard)
    Shot.__init__(k, 0.002)
    rng = random.Random(137)
    alloy = paint(k, (0.51, 0.49, 0.43), 0.34, 0.42)
    graphite = paint(k, (0.11, 0.12, 0.13), 0.46, 0.53)
    bronze = paint(k, (0.52, 0.245, 0.023), 0.55, 0.37)
    running = k.mat((0.86, 0.2, 0.04), glow=8)
    steel, foil, black, led = Build(), Build(), Build(), Build()
    gravel = paint(k, (0.23, 0.225, 0.21), 0.04, 0.89, 0.92, 8)
    n = 221
    verts, faces = [], []
    for j in range(n):
        for i in range(n):
            x = (i - 110) * 0.055 * (1 + 0.08 * j)
            y = -3 + 0.09 * j + 0.004 * j * j
            z = (0.04 + 0.013 * y) * (
                sin(x * 0.39 + y * 0.18) + 0.36 * cos(x * 0.79 - y) + rng.uniform(-0.45, 0.45)
            )
            z += max(0, y - 76) * (0.076 + 0.046 * cos(0.043 * x) + 0.021 * sin(0.116 * x))
            verts.append((x, y, z))
            v = len(verts) - 1
            if j and i:
                faces.append((v - n - 1, v - n, v, v - 1))
    k.mesh("Ridge and regolith", verts, faces, gravel, smooth=True)
    rocks = Build()
    for i in range(3900):
        x, y = rng.uniform(-22, 22), rng.uniform(1, 38)
        r = 0.018 + 0.34 * rng.random() ** 6
        rocks.lathe(
            (x, y, -0.29),
            (x + 0.42 * r, y - 0.37 * r, r * 0.59),
            [(0, r * 1.6), (0.78, r), (0.88, 0.81 * r), (1, 0.24 * r)],
            5,
        )
        for v in rocks.verts[-20:]:
            v.x += rng.uniform(-r, r) * 0.27
            v.z += rng.uniform(-r, r) * 0.22
    rocks.smooth = [False] * len(rocks.smooth)
    rocks.make(k, "Ejecta", gravel)
    for x, y, z in [(8, 19, 3.8), (13, 20, 2.4)]:
        steel.lathe(
            (x - 2, y, z * 0.45),
            (x + 2, y, z * 0.45),
            [(0, z * 0.29), (0.1, z * 0.45), (0.9, z * 0.45), (1, z * 0.31)],
            20,
        )
        for t in range(8):
            a = x - 1.6 + t * 0.43
            black.rod((a, y, z * 0.45), (a + 0.07, y, z * 0.45), z * 0.46, 22)
        steel.rod((x, y, z * 0.84), (x, y, z + 1.51), 0.031)
        led.rod((x, y, z + 1.5), (x, y, z + 1.68), 0.044)
    for x, y, s in [(-7.3, 17, 0.94), (4, 29, 0.65)]:
        p = Vector((x, y, 5.3 * s))
        normal = Vector((0.56, 0.74, 0.38)).normalized()
        u = normal.orthogonal().normalized()
        v = normal.cross(u)

        def dish(a, r):
            return p + (normal * (0.082 * r * r) + r * (u * cos(a) + v * sin(a))) * s

        for i in range(36):
            a, b = tau * i / 36, tau * (i + 1) / 36
            points = [dish(c, 0.36 + j * 0.323) for j in range(12) for c in (a + 0.002, b - 0.002)]
            k.mesh("Reflector", points, [(j, j + 1, j + 3, j + 2) for j in range(0, 22, 2)], alloy)
            for j in range(11):
                steel.rod(points[2 * j], points[2 * j + 2], 0.03 * s, 6)
            black.rod(points[-1], points[-2], 0.074 * s)
            if i % 9 == 0:
                steel.rod(dish(a, 3.61), p + normal * 3.1 * s, 0.035 * s)
                black.rod(p - normal * 0.58 * s, dish(a, 3), 0.062 * s)
        foil.rod(p + normal * 2.85 * s, p + normal * 3.51 * s, 0.25 * s)
        black.rod(p - normal * 1.3 * s, p + normal * 0.22 * s, 0.66 * s, 24)
        for sign in (-1, 1):
            steel.rod(p - Vector((1.1 * sign, 0, 5.5 * s)), p - normal * s, 0.22 * s)
            foil.box(p - Vector((sign * 0.55, 0, 2.1 * s)), (0.41, 0.8, 1.66 * s))
        black.box((x, y, 0.43), (3.3, 3.1, 0.88))
        led.box((x, y - 1.57, 0.79), (1.4, 0.03, 0.046))
    for part, title, mat in [
        (steel, "Array", alloy),
        (black, "Base", graphite),
        (led, "Markings", running),
        (foil, "Insulation", bronze),
    ]:
        part.make(k, title, mat)
    for pos, energy, color in [
        ((0, 3, 7), 3700, (0.59, 0.77, 1)),
        ((-11, 10, 3), 1700, (1, 0.58, 0.23)),
        ((7, 13, 5), 2100, (1, 0.89, 0.74)),
    ]:
        lamp = bpy.data.lights.new("Flood", "POINT")
        lamp.energy, lamp.color, lamp.shadow_soft_size = energy, color, 0.49
        k.add(bpy.data.objects.new("Site lighting", lamp)).location = pos
    stars = Build()
    for i in range(850):
        a, b = rng.uniform(-810, 810), rng.uniform(37, 680)
        r = 0.18 + 0.69 * rng.random() ** 6
        stars.box((a, 1000, b), (r, 0.1, r))
    stars.make(k, "Stars", k.mat((0.71, 0.85, 1), glow=1.2))
    eye = (0, 0, 1.25)
    aim = (0, 10, 1.25 + 10 * tan(radians(11)))
    return k, [camera(k, "dish", 1, 2, 23, eye, eye, aim, aim)]
