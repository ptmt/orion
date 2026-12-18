"""Five-second chase camera. Coordinates in metres, headings in degrees."""

import math
from mathutils import Vector, Quaternion

# Equally spaced control poses, half a second apart. Position, yaw from +X,
# depression below the local horizontal, roll, focus distance.
POSES = [
    (-1.68, -5.45, 1.30, -28, 13, -12, 1.38),
    (-1.85, -6.12, 1.24, -22, 11, -11, 1.55),
    (-2.15, -7.22, 1.21, -7, 9, -9, 1.76),
    (-2.7, -9.12, 1.5, 12, 8, -6, 2.7),
    (-3.35, -12.45, 2.26, 23, 5, -3, 8),
    (-4.2, -17.5, 3.8, 30, 6.6, 0, 26),
    (-5.1, -24.6, 5.4, 35, 7, 2, 38),
    (-6.7, -33, 7, 41, 9, 3, 44),
    (-8, -42, 8, 48, 9, 4, 50),
    (-10, -51, 9, 54, 9, 4, 59),
    (-12, -59, 9.6, 58, 9, 4, 67),
]


def pose(frame):
    return interpolate(POSES, (frame - 1) / 12)


def interpolate(keys, t):
    i = min(len(keys) - 2, max(0, int(t)))
    u = t - i

    def point(j):
        if j < 0:
            return 2 * Vector(keys[0]) - Vector(keys[1])
        if j >= len(keys):
            return 2 * Vector(keys[-1]) - Vector(keys[-2])
        return Vector(keys[j])

    a, b, c, d = map(point, range(i - 1, i + 3))
    return b + 0.5 * u * (
        (c - a) + u * ((2 * a - 5 * b + 4 * c - d) + u * (3 * (b - c) + d - a))
    )


def animate(s, cam):
    bake(s, cam, pose, 120, 0.19, 7.1)


def bake(s, cam, sample, frames, shutter, fstop):
    s.frame_start, s.frame_end, s.render.fps = 1, frames, 24
    cam.data.lens = 34
    cam.data.clip_start = 0.035
    cam.data.clip_end = 16_000_000
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    cam.rotation_mode = "QUATERNION"
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = shutter
    for frame in range(0, frames + 2):
        x, y, z, yaw, pitch, roll, focus = sample(frame)
        a, b, r = map(math.radians, (yaw, pitch, roll))
        direction = Vector(
            (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), -math.sin(b))
        )
        cam.location = (x, y, z)
        cam.rotation_quaternion = direction.to_track_quat("-Z", "Y") @ Quaternion(
            (0, 0, 1), r
        )
        cam.data.dof.focus_distance = focus
        cam.keyframe_insert("location", frame=frame)
        cam.keyframe_insert("rotation_quaternion", frame=frame)
        cam.data.dof.keyframe_insert("focus_distance", frame=frame)
