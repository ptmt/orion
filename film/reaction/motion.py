"""Finite valve openings, ship-relative velocity changes in m/s.
Axes in local cradle space. Y is inward. A pulse vents in the opposite direction.
"""

from math import copysign

# Midpoint, duration, axis and net velocity change. RCS roll is a couple.
BURNS = [
    (0.41, 0.25, 1, 0.056),
    (0.92, 0.24, 2, -0.085),
    (1.54, 0.21, 0, -0.093),
    (2.16, 0.22, 1, -0.078),
    (2.62, 0.26, 2, 0.106),
    (3.04, 0.2, 0, 0.068),
    (3.57, 0.29, 1, -0.119),
    (4.23, 0.23, 2, -0.058),
    (4.76, 0.17, 0, -0.041),
    (5.16, 0.23, 1, -0.091),
    (5.76, 0.16, 2, 0.022),
    (6.16, 0.15, 0, 0.012),
    (6.51, 0.17, 1, -0.06),
    (7.81, 0.16, 1, -0.039),
]
ROLL = [(0.88, 0.16, 3, -0.069), (1.82, 0.16, 3, 0.069), (4.61, 0.12, 3, 0.029), (5.33, 0.12, 3, -0.029)]


def events(side):
    for mid, duration, axis, dv in BURNS + ROLL:
        if side < 0 and axis != 1:
            mid += 0.081
            dv *= -0.79
        yield mid + (0.66 if side < 0 else 0), duration, axis, dv


def motion(t, side):
    # Analytic double integral of constant thrust over each valve opening.
    # Integrate backwards from rest in the cradle. No positional snap at capture.
    pos = [0.0] * 4
    speed = [0.0] * 4
    jets = {}
    for mid, width, axis, dv in events(side):
        a, b = mid - width / 2, mid + width / 2
        if t >= b:
            continue
        if t < a:
            speed[axis] -= dv
            pos[axis] += dv * (mid - t)
        else:
            speed[axis] -= dv * (b - t) / width
            pos[axis] += 0.5 * dv * (b - t) ** 2 / width
            phase = (t - a) / width
            opening = min(1.0, phase * 5, (1 - phase) * 5)
            jets[axis, -int(copysign(1, dv))] = opening
    return pos, speed, jets


if __name__ == "__main__":
    for side in [1, -1]:
        speeds = []
        for i in range(1001):
            t = i / 100
            p, v, jets = motion(t, side)
            speeds.append(v[1])
            assert p[1] <= 0 and v[1] >= 0
            if p[1] > -0.022:
                assert max(abs(p[k]) for k in (0, 2, 3)) < 1e-6
            if i % 100 == 0:
                print(side, t, [round(q, 4) for q in p])
        print("Peak inward speed", max(speeds))
