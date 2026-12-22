"""Block the performance in metres in Mara's bind frame, facing -Y."""

from math import sin, sqrt, tau
from mathutils import Matrix, Vector
from mara import axes, rot, ramp

SEAT = Vector((0.75, 3.315, 0.631))
SCALE = 1.05


def arm(p, side, shoulder, wrist, pole):
    """Two rigid segments, solved in the plane through the elbow pole."""
    a, b, c = (p[x + "." + side] for x in ("upperarm01", "lowerarm01", "wrist"))
    l1, l2 = (b - a).length, (c - b).length
    delta = wrist - shoulder
    length = delta.length
    assert abs(l1 - l2) < length < l1 + l2
    along = (l1 * l1 - l2 * l2 + length * length) / (2 * length)
    axis = delta.normalized()
    out = (pole - axis * axis.dot(pole)).normalized()
    elbow = shoulder + along * axis + sqrt(l1 * l1 - along * along) * out
    old_normal = (b - a).cross(c - b)
    normal = (elbow - shoulder).cross(wrist - elbow)
    return (
        axes(elbow - shoulder, normal) @ axes(b - a, old_normal).transposed(),
        axes(wrist - elbow, normal) @ axes(c - b, old_normal).transposed(),
    )


def pose(mara, frame, t):
    p = mara.joints
    R = {}

    def step(a, b):
        return ramp((t - a) / (b - a))

    reach = step(1.7, 3.36) - step(7.08, 8.85)
    glance = step(3.75, 5.16) - step(7.03, 8.78)
    gaze = step(3.55, 3.78) - step(6.88, 7.16)
    breath = sin(tau * t / 4.7)
    R["spine03"] = rot("X", 0.144 + 0.115 * reach - 0.056 * glance + 0.009 * breath)
    R["spine01"] = rot("Z", -0.052 * reach) @ rot(
        "X", 0.19 + 0.134 * reach - 0.1 * glance + 0.017 * breath
    )
    R["neck01"] = rot("Z", 0.13 - 0.28 * glance) @ rot("X", 0.27 - 0.24 * glance)
    R["head"] = (
        rot("Z", 0.22 - 0.59 * glance)
        @ rot("Y", 0.066 - 0.104 * glance)
        @ rot("X", 0.43 - 0.40 * glance + 0.012 * breath)
    )
    blink = sum(step(b, b + 0.085) - step(b + 0.124, b + 0.27) for b in (1.23, 3.78, 6.99, 8.68))
    R["jaw"] = R["head"] @ rot("X", -0.009 + 0.05 * (step(6.17, 6.29) - step(6.69, 6.9)))
    spine = p["spine03"] + R["spine03"] @ (p["spine01"] - p["spine03"])
    for side, s in (("L", 1), ("R", -1)):
        suffix = "." + side
        R["eye" + suffix] = rot("Z", 0.24 - 0.65 * gaze - 0.036 * s) @ rot("X", 0.59 - 0.51 * gaze)
        R["orbicularis03" + suffix] = R["head"] @ rot("X", 0.14 + 0.072 * (1 - gaze) + 0.56 * blink)
        R["orbicularis04" + suffix] = R["head"] @ rot("X", -0.18 * blink)
        R["upperleg01" + suffix] = rot("X", -1.49 + 0.032 * s)
        R["lowerleg01" + suffix] = rot("X", 0.29 + 0.082 * s)
        R["foot" + suffix] = rot("X", 0.18)
        shoulder = spine + R["spine01"] @ (p["upperarm01" + suffix] - p["spine01"])
        if side == "L":
            wrist = Vector(
                (
                    1.028 - 0.057 * reach,
                    3.085 - 0.105 * reach,
                    0.897 + 0.033 * reach + 0.029 * sin(reach * 3.14159),
                )
            )
        else:
            wrist = Vector((0.356 + 0.011 * glance, 3.031 + 0.009 * glance, 0.875))
        upper, lower = arm(
            p, side, shoulder, (wrist - SEAT) / SCALE, Vector((s * 0.48, 0.86, -0.71))
        )
        R["upperarm01" + suffix] = upper
        R["lowerarm01" + suffix] = lower
        rest = axes(
            p["finger3-1" + suffix] - p["wrist" + suffix],
            p["finger5-1" + suffix] - p["finger2-1" + suffix],
        )
        palm = axes(
            (-0.18 * s if s < 0 else -0.10 * (1 - reach), -1, -0.02 - 0.13 * reach * (s > 0)),
            (s, 0, 0),
        )
        hand = palm @ rest.transposed()
        R["wrist" + suffix] = hand
        for i in range(1, 6):
            curl = (0.04 if i == 1 else 0.13 + 0.022 * i) * (1 - 0.83 * reach * (s > 0))
            for j in (1, 2, 3):
                R[f"finger{i}-{j}" + suffix] = rot("X", curl * j) @ hand
    bake(mara, frame, R)


def bake(mara, frame, R):
    I = Matrix.Identity(3)
    for name, r in R.items():
        local = R.get(mara.parents[name], I).transposed() @ r
        q = local.to_quaternion()
        if name in mara.previous and mara.previous[name].dot(q) < 0:
            q.negate()
        mara.previous[name] = q
        bone = mara.rig.pose.bones[name]
        bone.rotation_quaternion = q
        bone.keyframe_insert("rotation_quaternion", frame=frame)
