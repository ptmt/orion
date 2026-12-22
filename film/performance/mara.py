"""A clothed, skinned MPFB character. Rest axes match the local galley frame."""

import gzip
import json
from math import cos, exp, pi, sin, sqrt, tau
from pathlib import Path
from random import Random

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


def finish(name, rgb, roughness=0.5, grain=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    bs = nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*rgb, 1)
    bs.inputs["Roughness"].default_value = roughness
    if grain:
        texture = nodes.new("ShaderNodeTexNoise")
        texture.inputs["Scale"].default_value = grain
        texture.inputs["Detail"].default_value = 2
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.35
        bump.inputs["Distance"].default_value = 0.00065
        links.new(nodes.new("ShaderNodeTexCoord").outputs["Object"], texture.inputs["Vector"])
        links.new(texture.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


def axes(direction, side):
    a = Vector(direction).normalized()
    c = a.cross(Vector(side)).normalized()
    return Matrix((a, c.cross(a), c)).transposed()


def rot(axis, angle):
    return Matrix.Rotation(angle, 3, axis)


def ramp(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


class Mara:
    def __init__(self, transform):
        with gzip.open(Path(__file__).with_name("mara.json.gz")) as f:
            data = json.load(f)
        self.col = bpy.data.collections.new("MARA   /   D3")
        bpy.context.scene.collection.children.link(self.col)
        self.joints = {name: Vector(p) for name, (p, _) in data["joints"].items()}
        self.parents = {name: parent for name, (_, parent) in data["joints"].items()}
        bones = bpy.data.armatures.new("Mara • seated")
        self.rig = self.add("Mara", bones)
        bpy.context.view_layer.objects.active = self.rig
        self.rig.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        for key, p in self.joints.items():
            b = bones.edit_bones.new(key)
            b.head, b.tail = p, p + Vector((0, 0.027, 0))
        for key, parent in self.parents.items():
            if parent:
                bones.edit_bones[key].parent = bones.edit_bones[parent]
        bpy.ops.object.mode_set(mode="OBJECT")
        bones.display_type = "STICK"
        self.skin = finish("Mara • complexion", (0.45, 0.19, 0.105), 0.49, 630)
        nodes = self.skin.node_tree.nodes
        paint = nodes.new("ShaderNodeVertexColor")
        paint.layer_name = "Tint"
        bs = nodes["Principled BSDF"]
        self.skin.node_tree.links.new(paint.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Subsurface Weight"].default_value = 0.065
        bs.inputs["Subsurface Scale"].default_value = 0.006
        self.hair = finish("Espresso", (0.024, 0.009, 0.006), 0.53, 410)
        self.highlight = finish("Copper strands", (0.068, 0.025, 0.014), 0.41)
        self.iris = finish("Hazel", (0.09, 0.052, 0.025), 0.25)
        self.pupil = finish("Limbal", (0.004, 0.002, 0.001), 0.18)
        self.white = finish("Sclera", (0.49, 0.43, 0.38), 0.19)
        self.orange = finish("Burnt orange • twill", (0.42, 0.066, 0.007), 0.77, 450)
        self.dark = finish("Graphite • ripstop", (0.023, 0.037, 0.052), 0.65, 570)
        self.tape = finish("Reflective piping", (0.62, 0.67, 0.59), 0.39)
        self.zip = finish("Binding", (0.082, 0.043, 0.032), 0.6)
        for key, part in data["parts"].items():
            self.surface(key, part)
        self.profile(data["parts"]["body"])
        self.trim()
        self.rig.matrix_world = transform
        self.previous = {}

    def add(self, name, data):
        ob = bpy.data.objects.new(name, data)
        self.col.objects.link(ob)
        return ob

    def mesh(self, name, points, faces, m):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(points, [], faces)
        mesh.materials.append(m)
        mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
        return self.add(name, mesh)

    def bind(self, ob, key):
        ob.parent = self.rig
        ob.parent_type = "BONE"
        ob.parent_bone = key
        ob.location -= self.joints[key] + Vector((0, 0.027, 0))
        return ob

    def ellipsoid(self, name, center, radii, mat, bone="head", n=28):
        verts = []
        for i in range(n + 1):
            lat = pi * (i / n - 0.5)
            for j in range(2 * n):
                a = pi * j / n
                verts.append(
                    (
                        radii[0] * cos(lat) * cos(a),
                        radii[1] * cos(lat) * sin(a),
                        radii[2] * sin(lat),
                    )
                )
        ob = self.mesh(name, verts, rings(n + 1, 2 * n), mat)
        ob.location = center
        return self.bind(ob, bone)

    def line(self, name, paths, m, r, bone="head"):
        data = bpy.data.curves.new(name, "CURVE")
        data.dimensions = "3D"
        data.bevel_depth = r
        data.bevel_resolution = 2
        for path in paths:
            curve = data.splines.new("POLY")
            curve.points.add(len(path) - 1)
            for p, v in zip(curve.points, path):
                p.co = (*v[:3], 1)
                if len(v) > 3:
                    p.radius = v[3]
        data.materials.append(m)
        return self.bind(self.add(name, data), bone)

    def surface(self, key, part):
        fabric = key == "helper-tights"
        pts = [Vector(v) for v in part["vertices"]]
        faces = part["faces"]
        if fabric:
            # Ease across the front of the jacket and bunch the knit at the elbows.
            for v in pts:
                x, y, z = v
                if abs(x) < 0.16 and 0.1 < z < 0.45:
                    v.y -= 0.019 * ramp(-y / 0.09) * ramp((0.16 - abs(x)) / 0.05)
                    if 0.24 < z < 0.415:
                        v.y -= 0.024 * exp(-((x / 0.05) ** 2)) * ramp(-y / 0.1)
                if abs(x) > 0.23 and z > 0.16:
                    v.y += 0.004 * sin(z * 173 + x * 41)
            # Cut straight cuffs normal to each forearm.
            for v in pts:
                if abs(v.x) < 0.31:
                    continue
                side = "L" if v.x > 0 else "R"
                wrist = self.joints["wrist." + side]
                along = (wrist - self.joints["lowerarm01." + side]).normalized()
                advance = (v - wrist).dot(along)
                if advance > -0.061:
                    axis = wrist + along * advance
                    v[:] = axis + (v - axis) * (0.91 - 0.24 * ramp((advance + 0.061) / 0.06))

            def below_cuff(i):
                v = pts[i]
                if abs(v.x) < 0.31:
                    return v.z < 0.55
                side = "L" if v.x > 0 else "R"
                wrist = self.joints["wrist." + side]
                return (v - wrist).dot(
                    (wrist - self.joints["lowerarm01." + side]).normalized()
                ) < -0.013

            faces = [f for f in faces if all(below_cuff(i) for i in f)]
        material = (
            self.skin
            if key == "body"
            else self.orange if fabric else (self.hair if "eyelash" in key else self.white)
        )
        ob = self.mesh(key, pts, faces, material)
        ob.parent = self.rig
        if key == "body":
            paint = ob.data.color_attributes.new("Tint", "FLOAT_COLOR", "POINT")
            for p, (x, y, z) in zip(paint.data, pts):
                # Blush, eyelid shadow and lip vermilion in bind space.
                lip = (
                    ramp((0.027 - abs(x)) / 0.011)
                    * ramp((-y - 0.126) / 0.013)
                    * ramp((0.011 - abs(z - 0.621)) / 0.006)
                )
                cheek = exp(-(((abs(x) - 0.046) / 0.027) ** 2) - ((z - 0.653) / 0.022) ** 2) * ramp(
                    -y / 0.1
                )
                shadow = exp(-(((abs(x) - 0.032) / 0.019) ** 2) - ((z - 0.68) / 0.014) ** 2)
                p.color = (
                    0.49 - 0.12 * lip - 0.17 * shadow,
                    0.208 - 0.15 * lip - 0.045 * cheek - 0.11 * shadow,
                    0.122 - 0.07 * lip - 0.05 * shadow,
                    1,
                )
        if fabric:
            ob.data.materials.append(self.dark)
            ob.data.materials.append(self.zip)
            for poly in ob.data.polygons:
                x, y, z = poly.center
                if z < 0.103:
                    poly.material_index = 1
                elif 0.104 < z < 0.125 or z > 0.555:
                    poly.material_index = 2
        for key in self.joints:
            group = ob.vertex_groups.new(name=key)
            for i, weights in enumerate(part["weights"]):
                if key in weights:
                    group.add([i], weights[key], "REPLACE")
        mod = ob.modifiers.new("Mara", "ARMATURE")
        mod.object = self.rig
        mod.use_deform_preserve_volume = True
        sub = ob.modifiers.new("Smooth", "SUBSURF")
        sub.levels = sub.render_levels = 2 if fabric else 1
        if fabric:
            hem = ob.modifiers.new("Jacket thickness", "SOLIDIFY")
            hem.offset = 1
            hem.thickness = 0.0065

    def profile(self, part):
        rng = Random(72)
        bvh = BVHTree.FromPolygons(part["vertices"], part["faces"])
        for side, s in (("L", 1), ("R", -1)):
            key = "eye." + side
            center = self.joints[key]
            # Paint the curved corneal surface instead of flat pieces over the eye.
            eye = self.ellipsoid("Cornea", center, (0.01675,) * 3, self.white, key, 54)
            for m in [self.iris, self.pupil]:
                eye.data.materials.append(m)
            for f in eye.data.polygons:
                x, y, z = f.center
                if y < 0 and x * x + z * z < 0.0068**2:
                    f.material_index = 1 if 0.0032**2 < x * x + z * z < 0.0062**2 else 2
            brows = []
            for j in range(14):
                path = []
                for i in range(21):
                    u = i / 20
                    x = s * (0.013 + 0.043 * u)
                    z = (
                        0.698
                        + 0.005 * sin(pi * u)
                        - 0.007 * u * u
                        + 0.005 * (j / 13 - 0.5) * (1 - u**2)
                    )
                    hit = bvh.ray_cast((x, -0.3, z), (0, 1, 0))[0]
                    path.append((x, hit.y - 0.001, z, 0.3 + 0.8 * sin(pi * u) ** 0.5))
                brows.append(path)
            self.line("Brow", brows, self.hair, 0.00053)
        # Comb the hair back from a changing hairline into a tied coil.
        origin = Vector((0, -0.046, 0.70))

        def strand(a, u, layer):
            boundary = 0.54 - 1.42 * (1 - cos(a)) / 2 - 0.40 * exp(-(((cos(a) - 0.45) / 0.22) ** 2))
            lat = boundary + (pi / 2 - boundary) * u
            d = Vector((sin(a) * cos(lat), -cos(a) * cos(lat), sin(lat)))
            hit = bvh.ray_cast(origin + d * 0.20, -d)[0]
            p = hit if hit is not None else origin + d * 0.08
            return p + d * (0.003 + (0.011 + layer) * sin(pi * u) ** 0.55 + layer)

        n = 144
        cap = [strand(tau * i / n, j / 24, 0) for j in range(25) for i in range(n)]
        self.bind(self.mesh("Pulled back", cap, rings(25, n), self.hair), "head")
        for m, num in [(self.hair, 440), (self.highlight, 132)]:
            paths = []
            for j in range(num):
                a = tau * rng.random()
                layer = rng.uniform(0.0003, 0.0021)
                paths.append([strand(a + 0.18 * (i / 24), i / 24, layer) for i in range(25)])
            self.line("Comb", paths, m, 0.00043 if m == self.hair else 0.00019)
        self.ellipsoid("Bun", (0, 0.047, 0.754), (0.061, 0.053, 0.057), self.hair)
        loops = []
        for j in range(60):
            a = tau * j / 60
            loops.append(
                [
                    (
                        0.062 * sin(a) * cos(b),
                        0.047 + 0.055 * sin(b),
                        0.754 + 0.059 * cos(a) * cos(b),
                    )
                    for b in (pi * (i / 32 - 0.5) for i in range(33))
                ]
            )
        self.line("Coil", loops, self.highlight, 0.00048)

    def trim(self):
        def tube(name, bone, center, axis, width, profile, material):
            rotation = Vector(axis).to_track_quat("Z", "Y")
            mesh = [
                center + rotation @ Vector((width * r * cos(a), r * sin(a), h))
                for h, r in profile
                for a in (tau * i / 64 for i in range(64))
            ]
            self.bind(self.mesh(name, mesh, rings(len(profile), 64), material), bone)

        tube(
            "Rib knit",
            "spine01",
            Vector((0, -0.021, 0.535)),
            (0, -0.07, 1),
            1.02,
            [
                (-0.042, 0.085),
                (-0.019, 0.077),
                (0.011, 0.069),
                (0.024, 0.068),
                (0.026, 0.066),
                (0.025, 0.056),
                (0.006, 0.053),
            ],
            self.dark,
        )
        for z, r, m in [(0.546, 0.071, self.zip), (0.558, 0.069, self.tape)]:
            self.line(
                "Piping",
                [
                    [
                        (r * cos(a), -0.021 + r * sin(a), z + 0.004 * sin(a))
                        for a in (tau * i / 48 for i in range(49))
                    ]
                ],
                m,
                0.0014,
                "spine01",
            )
        for side in ("L", "R"):
            bone = "lowerarm01." + side
            wrist = self.joints["wrist." + side]
            axis = (wrist - self.joints[bone]).normalized()
            tube(
                "Cuff",
                bone,
                wrist,
                axis,
                1.01,
                [
                    (-0.073, 0.042),
                    (-0.065, 0.047),
                    (-0.041, 0.046),
                    (-0.024, 0.041),
                    (0.002, 0.038),
                    (0.004, 0.037),
                    (0.005, 0.021),
                    (-0.002, 0.016),
                ],
                self.dark,
            )
            tube(
                "Cuff seam", bone, wrist, axis, 1.01, [(-0.048, 0.047), (-0.044, 0.047)], self.tape
            )
        # Fit seam tape, name patch and slider directly to the suit surface.
        dg = bpy.context.evaluated_depsgraph_get()
        jacket = self.col.objects["helper-tights"].evaluated_get(dg)
        mesh = jacket.data
        bvh = BVHTree.FromPolygons(
            [v.co for v in mesh.vertices], [p.vertices[:] for p in mesh.polygons]
        )

        def at(x, z, offset=0.0015):
            p = bvh.ray_cast((x, -0.4, z), (0, 1, 0))[0]
            return p + Vector((0, -offset, 0))

        def strip(name, x0, z0, w, h, m):
            pts = [at(x0 + w * i / 14, z0 + h * j / 12) for j in range(13) for i in range(15)]
            faces = [
                (j * 15 + i, j * 15 + i + 1, j * 15 + i + 16, j * 15 + i + 15)
                for j in range(12)
                for i in range(14)
            ]
            self.bind(self.mesh(name, pts, faces, m), "spine01")

        strip("ORION patch", -0.134, 0.411, 0.097, 0.038, self.dark)
        face = bpy.data.curves.new("Unit", "FONT")
        face.body = "ORION   /   03"
        face.size = 0.013
        face.materials.append(self.tape)
        label = self.add("Crew insignia", face)
        label.location = at(-0.126, 0.424, 0.009)
        label.rotation_euler = (1.03, 0, -0.13)
        self.bind(label, "spine01")
        for x, m, r in [(0, self.dark, 0.006), (-0.006, self.zip, 0.001), (0.006, self.zip, 0.001)]:
            self.line("Zip", [[at(x, 0.265 + 0.248 * i / 45) for i in range(46)]], m, r, "spine01")
        self.ellipsoid("Slider", at(0, 0.477, 0.008), (0.004, 0.003, 0.012), self.tape, "spine01")
        for s in (-1, 1):
            self.line(
                "Yoke",
                [
                    [
                        at(s * (0.012 + 0.15 * i / 32), 0.47 - 0.018 * (i / 32) ** 2)
                        for i in range(33)
                    ]
                ],
                self.zip,
                0.0015,
                "spine01",
            )


def rings(rows, n):
    return [
        (j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i)
        for j in range(rows - 1)
        for i in range(n)
    ]
