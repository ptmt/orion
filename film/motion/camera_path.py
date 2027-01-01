"""Camera paths shared by the exterior and interior sets."""
import math
import bpy
import numpy as np
from mathutils import Quaternion, Vector

s = bpy.context.scene


def curve(t, *points):
    """A Bezier in world space. Intermediate controls shape the whole move."""
    n = len(points) - 1
    return sum(
        math.comb(n, i) * (1 - t) ** (n - i) * t**i * np.asarray(p) for i, p in enumerate(points)
    )


def ease(t):
    x = np.clip(t, 0.0, 1.0)
    return x * x * x * (10 + x * (6 * x - 15))


def shot(name, a, b, lens, aperture, pose):
    data = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, data)
    s.collection.objects.link(cam)
    cam.rotation_mode = "QUATERNION"
    data.clip_start = 0.009
    data.clip_end = 35000
    data.lens = lens
    data.dof.use_dof = aperture > 0
    data.dof.aperture_fstop = aperture or 11
    data.dof.aperture_blades = 8
    s.timeline_markers.new(name, frame=a).camera = cam
    if len(s.timeline_markers) == 1:
        s.camera = cam
    # Match the slopes on either side of each editable key. Handles are
    # independent of the speed profile, including when a cut is made in motion.
    last = None

    def sample(f):
        p, look, roll, subject = pose((f - a) / (b - a))
        p = Vector(p)
        d = (Vector(look) - p).normalized()
        q = d.to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(roll))
        if last is not None and last.dot(q) < 0:
            q.negate()
        depth = d.dot(Vector(subject) - p) if subject is not None else 10
        assert depth > data.clip_start
        return p, q, depth

    frames = sorted(set([*range(a, b, 3), b]))
    slopes = {}
    for f in frames:
        p, q, depth = sample(f)
        last = q.copy()
        cam.location = p
        cam.rotation_quaternion = q
        data.dof.focus_distance = depth
        for prop in ["location", "rotation_quaternion"]:
            cam.keyframe_insert(prop, frame=f)
        if aperture:
            data.dof.keyframe_insert("focus_distance", frame=f)
        before, after = sample(f - 0.05), sample(f + 0.05)
        for key, x, y in zip(
            ["location", "rotation_quaternion", "dof.focus_distance"], before, after
        ):
            slopes[f, key] = (np.atleast_1d(y) - np.atleast_1d(x)) * 10
    for ob in [cam, data] if aperture else [cam]:
        action = ob.animation_data.action
        for ch in action.layers[0].strips[0].channelbags[0].fcurves:
            for i, k in enumerate(ch.keyframe_points):
                f, y = k.co
                slope = slopes[int(f), ch.data_path][ch.array_index]
                l = (f - frames[i - 1]) / 3 if i else 1
                h = (frames[i + 1] - f) / 3 if i < len(frames) - 1 else 1
                k.interpolation = "BEZIER"
                k.handle_left_type = k.handle_right_type = "FREE"
                k.handle_left = (f - l, y - l * slope)
                k.handle_right = (f + h, y + h * slope)
            ch.update()
    return cam
