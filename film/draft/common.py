"""Shared grey-draft kit. Metres unless a shot says otherwise. Ship nose points to -X."""

import json
import random
import sys
from math import asin, atanh, cos, pi, sin, sqrt, tau
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "renders/draft"
EARTH_MAP = ROOT / "renders/flyby/8k_earth_daymap.jpg"
C, G, YEAR = 299_792_458, 9.80665, 365.25 * 86400
MISSION = json.loads((ROOT / "ship_model.json").read_text())["mission"]
ACCEL = MISSION["acceleration_g"] * G
BETA = MISSION["cruise_c"]
BURN_YEARS = C / ACCEL * atanh(BETA) / YEAR
BURN_LY = C / ACCEL * (1 / sqrt(1 - BETA**2) - 1) / YEAR
COAST_YEARS = (MISSION["distance_ly"] - 2 * BURN_LY) / BETA * sqrt(1 - BETA**2)


STILLS = "--stills" in sys.argv


def review_frames(count):
    return [max(1, round(count * 0.12)), round(count * 0.75)]


def ease(u):
    u = min(1, max(0, u))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return Vector(a).lerp(Vector(b), u)


class Shot:
    def __init__(self, ambient=0.03):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.s = bpy.context.scene
        self.s.world = bpy.data.worlds.new("World")
        self.s.world.use_nodes = True
        self.s.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
        self.s.world.node_tree.nodes["Background"].inputs[1].default_value = ambient
        # Ambient light only. The camera sees black behind the set.
        tree = self.s.world.node_tree
        path = tree.nodes.new("ShaderNodeLightPath")
        level = tree.nodes.new("ShaderNodeMath")
        level.operation = "MULTIPLY_ADD"
        level.inputs[1].default_value = -ambient
        level.inputs[2].default_value = ambient
        tree.links.new(path.outputs["Is Camera Ray"], level.inputs[0])
        tree.links.new(level.outputs[0], tree.nodes["Background"].inputs[1])
        self.moving, self.labels = set(), {}
        data = bpy.data.cameras.new("Camera")
        self.cam = self.add(bpy.data.objects.new("Camera", data))
        self.s.camera = self.cam
        data.clip_start, data.clip_end = 0.5, 5e6
        self.lens(35)

    def add(self, ob):
        self.s.collection.objects.link(ob)
        return ob

    def lens(self, mm):
        self.cam.data.lens = mm

    def look(self, eye, target, up="Y"):
        self.cam.location = eye
        self.cam.rotation_euler = (
            (Vector(target) - Vector(eye)).to_track_quat("-Z", up).to_euler()
        )

    def mat(self, grey, glow=0, alpha=1):
        m = bpy.data.materials.new("Grey")
        m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = (grey,) * 3 + (1,)
        p.inputs["Roughness"].default_value = 0.7
        p.inputs["Emission Color"].default_value = (1, 1, 1, 1)
        p.inputs["Emission Strength"].default_value = glow
        p.inputs["Alpha"].default_value = alpha
        if alpha < 1:
            m.surface_render_method = "BLENDED"
        return m

    def _last(self, m, loc):
        ob = bpy.context.object
        ob.location = loc
        ob.data.materials.append(m)
        return ob

    def box(self, m, loc, size):
        bpy.ops.mesh.primitive_cube_add(size=1)
        ob = self._last(m, loc)
        ob.scale = size
        return ob

    def ball(self, m, loc, r, segments=48):
        bpy.ops.mesh.primitive_uv_sphere_add(
            radius=r, segments=segments, ring_count=segments // 2
        )
        ob = self._last(m, loc)
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
        return ob

    def cone(self, m, base, tip, r1, r2):
        base, tip = Vector(base), Vector(tip)
        bpy.ops.mesh.primitive_cone_add(
            radius1=r1, radius2=r2, depth=(tip - base).length, vertices=32,
            end_fill_type="NOTHING" if r2 else "TRIFAN",
        )
        ob = self._last(m, (base + tip) / 2)
        ob.rotation_euler = (tip - base).to_track_quat("Z", "Y").to_euler()
        return ob

    def person(self, loc, seated=False, m=None):
        m = m or self.mat(0.6)
        x, y, z = loc
        if seated:
            return [
                self.ball(m, (x, y, z + 1.2), 0.115, 24),
                self.box(m, (x, y, z + 0.78), (0.26, 0.42, 0.56)),
                self.box(m, (x + 0.24, y, z + 0.46), (0.5, 0.36, 0.16)),
                self.box(m, (x + 0.45, y, z + 0.2), (0.14, 0.34, 0.42)),
            ]
        return [
            self.ball(m, (x, y, z + 1.68), 0.12, 24),
            self.box(m, (x, y, z + 1.17), (0.26, 0.46, 0.68)),
            self.box(m, (x, y, z + 0.42), (0.2, 0.34, 0.84)),
        ]

    def sun(self, toward, power=4, angle=0.0093):
        """Light arriving from the given direction."""
        data = bpy.data.lights.new("Sun", "SUN")
        data.energy, data.angle = power, angle
        ob = self.add(bpy.data.objects.new("Sun", data))
        ob.rotation_euler = Vector(toward).to_track_quat("Z", "Y").to_euler()
        return ob

    def ship(self):
        """Current stand-in. Returns its parent empty, parts and measurements."""
        with bpy.data.libraries.load(str(OUT / "ship.blend")) as (src, dst):
            dst.objects = list(src.objects)
        root = self.add(bpy.data.objects.new("Ship", None))
        parts = {}
        for ob in dst.objects:
            self.add(ob).parent = root
            parts[ob.name.removeprefix("ship_")] = ob
        return root, parts, json.loads((OUT / "ship.json").read_text())

    def earth(self, sun, scale=1e-3):
        """Earth at one unit per km, so 420 km sits 420 units away.

        Its own shader handles daylight. Scene lights would cast the metre-scale
        ship's shadow onto the kilometre-scale ground.
        """
        m = self.mat(0)
        t = m.node_tree
        shader = t.nodes["Principled BSDF"]
        shader.inputs["Specular IOR Level"].default_value = 0
        day = t.nodes.new("ShaderNodeVectorMath")
        day.operation = "DOT_PRODUCT"
        day.inputs[1].default_value = Vector(sun).normalized()
        t.links.new(t.nodes.new("ShaderNodeNewGeometry").outputs["Normal"], day.inputs[0])
        lit = t.nodes.new("ShaderNodeMapRange")
        lit.inputs["To Max"].default_value = 1.2
        t.links.new(day.outputs["Value"], lit.inputs["Value"])
        t.links.new(lit.outputs[0], shader.inputs["Emission Strength"])
        shader.inputs["Emission Color"].default_value = (0.3, 0.3, 0.3, 1)
        if EARTH_MAP.exists():
            tex = t.nodes.new("ShaderNodeTexImage")
            tex.image = bpy.data.images.load(str(EARTH_MAP))
            bw = t.nodes.new("ShaderNodeRGBToBW")
            t.links.new(tex.outputs[0], bw.inputs[0])
            t.links.new(bw.outputs[0], shader.inputs["Emission Color"])
        ob = self.ball(m, (0, 0, 0), 6371e3 * scale, 256)
        ob.name = "Earth"
        ob.visible_shadow = False
        return ob

    def stars(self, beta=0.0, count=1600, radius=2e6, forward=(-1, 0, 0)):
        """Fixed random sky. At speed, aberration gathers it toward the nose."""
        rng = random.Random(7)
        fwd = Vector(forward).normalized()
        verts, faces = [], []
        for _ in range(count):
            z, a = rng.uniform(-1, 1), rng.uniform(0, tau)
            d = Vector((sqrt(1 - z * z) * cos(a), sqrt(1 - z * z) * sin(a), z))
            mu = d.dot(fwd)
            side = (d - mu * fwd).normalized()
            mu = (mu + beta) / (1 + beta * mu)
            d = mu * fwd + sqrt(max(0, 1 - mu * mu)) * side
            size = radius * 0.0006 * (1 + 2 * rng.random() ** 6)
            u = d.orthogonal().normalized() * size
            v = d.cross(u)
            i = len(verts)
            verts += [d * radius + p for p in (u, v, -u, -v)]
            faces.append((i, i + 1, i + 2, i + 3))
        mesh = bpy.data.meshes.new("Stars")
        mesh.from_pydata(verts, [], faces)
        mesh.materials.append(self.mat(0, glow=1.2))
        ob = self.add(bpy.data.objects.new("Stars", mesh))
        ob.visible_shadow = False
        return ob

    def plume(self, base, direction, length, half_angle, parent):
        """Placeholder marker for thrust. The real exhaust look is undecided."""
        d = Vector(direction).normalized()
        base = Vector(base)
        m = self.mat(0, glow=1.0, alpha=0.3)
        # Fade from the outlet to nothing at the open end.
        t = m.node_tree
        axis = t.nodes.new("ShaderNodeSeparateXYZ")
        fade = t.nodes.new("ShaderNodeMapRange")
        fade.inputs["To Min"].default_value = 0.45
        fade.inputs["To Max"].default_value = 0
        t.links.new(t.nodes.new("ShaderNodeTexCoord").outputs["Generated"], axis.inputs[0])
        t.links.new(axis.outputs["Z"], fade.inputs["Value"])
        t.links.new(fade.outputs[0], t.nodes["Principled BSDF"].inputs["Alpha"])
        ob = self.cone(m, base, base + d * length, 0.3, length * half_angle)
        # Put the origin at the outlet so scaling grows the plume outward.
        shift = length / 2
        for v in ob.data.vertices:
            v.co.z += shift
        ob.location = base
        ob.parent = parent
        ob.visible_shadow = False
        return ob

    def run(self, name, title, seconds, fps, update, fade_out=0):
        """Bake update(t) into keyframes, save an editable scene and render it."""
        from bpy_extras.object_utils import world_to_camera_view

        frames = round(seconds * fps)
        s = self.s
        s.render.fps, s.frame_start, s.frame_end = fps, 1, frames
        notes = []
        for f in range(1, frames + 1):
            s.frame_set(f)
            t = (f - 1) / fps
            text = update(t) or ""
            for ob in {self.cam, *self.moving}:
                for path in ("location", "rotation_euler", "scale"):
                    ob.keyframe_insert(path, frame=f)
            bpy.context.view_layer.update()
            tags = []
            for label, ob in self.labels.items():
                x, y, z = world_to_camera_view(s, self.cam, ob.matrix_world.translation)
                crowded = any(
                    abs(x - a) < 0.08 and abs(1 - y - b) < 0.05 for _, a, b in tags
                )
                if z > 0 and 0 < x < 1 and 0 < y < 1 and not crowded:
                    tags.append([label, round(x, 4), round(1 - y, 4)])
            fade = min(1, (seconds - t) / fade_out) if fade_out else 1
            notes.append({"text": text, "labels": tags, "fade": round(fade, 3)})
        folder = OUT / "frames" / name
        folder.mkdir(parents=True, exist_ok=True)
        if STILLS:
            folder = OUT / "stills" / name
            folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob("[0-9]*.png"):
            old.unlink()
        (folder / "notes.json").write_text(
            json.dumps({"title": title, "fps": fps, "frames": notes})
        )
        r = s.render
        r.engine = "BLENDER_EEVEE"
        s.eevee.taa_render_samples = 8
        r.resolution_x, r.resolution_y, r.resolution_percentage = 960, 400, 100
        r.image_settings.file_format = "PNG"
        r.image_settings.color_mode = "RGB"
        r.image_settings.compression = 15
        s.view_settings.view_transform = "AgX"
        if STILLS:
            for f in review_frames(frames):
                s.frame_set(f)
                r.filepath = str(folder / f"{f:04d}.png")
                bpy.ops.render.render(write_still=True)
            return
        r.filepath = str(folder) + "/"
        (OUT / "scenes").mkdir(exist_ok=True)
        bpy.ops.wm.save_as_mainfile(
            filepath=str(OUT / "scenes" / (name + ".blend")), compress=True
        )
        bpy.ops.render.render(animation=True)


def escape(limit_km=400_000):
    """Continuous 0.10 g along the velocity from a 420 km circular orbit.

    Two-body Earth gravity only. Returns (seconds, radius km, speed km/s).
    """
    mu = 398_600.4418
    a = ACCEL / 1000
    x, y = 6791.0, 0.0
    vx, vy = 0.0, sqrt(mu / x)
    t, dt, rows = 0.0, 2.0, []

    def acc(x, y, vx, vy):
        r3, v = (x * x + y * y) ** 1.5, sqrt(vx * vx + vy * vy)
        return -mu * x / r3 + a * vx / v, -mu * y / r3 + a * vy / v

    while True:
        r = sqrt(x * x + y * y)
        rows.append((t, r, sqrt(vx * vx + vy * vy)))
        if r > limit_km:
            return rows
        ax, ay = acc(x, y, vx, vy)
        mx, my = x + vx * dt / 2, y + vy * dt / 2
        mvx, mvy = vx + ax * dt / 2, vy + ay * dt / 2
        bx, by = acc(mx, my, mvx, mvy)
        x, y, vx, vy = x + mvx * dt, y + mvy * dt, vx + bx * dt, vy + by * dt
        t += dt
