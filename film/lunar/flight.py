"""Powered Earth departure, near-polar flyby and a surface camera. km and seconds."""

import json
from math import asin, atan, cos, degrees, log10, pi, radians, sin, sqrt, tan
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
MODEL = json.loads((ROOT / "ship_model.json").read_text())
ACC = MODEL["mission"]["acceleration_g"] * 0.00980665
LENGTH = MODEL["hull"]["length_m"] / 1000
EARTH, MOON = 398600.435507, 4902.800118
R, D, ORBIT = 1737.4, 384400, 6371 + 420
N = sqrt((EARTH + MOON) / D**3)
HEIGHT = 100
LEAD, OFFSET = radians(7), radians(10)
HFOV, TILT = radians(45), radians(7)
SUN = np.array([0.0, -1.0, 0.0])
POLE = np.array([0.0, 0.0, 1.0])


def norm(a):
    return sqrt(a @ a)


def unit(a):
    return a / norm(a)


def rotate(a):
    return np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]])


def moon(t):
    # Circular orbit, near +X when the ship arrives.
    a = N * (t - 27240)
    return D * np.array([cos(a), sin(a), 0.0])


def step(p, v, t, dt):
    def accel(x, u, s):
        m = moon(s)
        a = ACC * unit(u) - EARTH * x / norm(x) ** 3
        return a + MOON * ((m - x) / norm(m - x) ** 3 - m / D**3)

    h = dt / 2
    a = accel(p, v, t)
    u = v + h * a
    b = accel(p + h * v, u, t + h)
    w = v + h * b
    c = accel(p + h * u, w, t + h)
    z = v + dt * c
    d = accel(p + dt * w, z, t + dt)
    return p + dt * (v + 2 * u + 2 * w + z) / 6, v + dt * (a + 2 * b + 2 * c + d) / 6


def approach(angle, tilt, dt, roll=0.0):
    basis = np.array([[cos(tilt), 0, 0], [0, 1, 0], [sin(tilt), 0, 0]]) @ rotate(angle)
    # Rotate the departure plane about the Earth-to-encounter axis.
    basis = (
        np.array([[1, 0, 0], [0, cos(roll), -sin(roll)], [0, sin(roll), cos(roll)]])
        @ basis
    )
    p = ORBIT * basis[:, 0]
    v = sqrt(EARTH / ORBIT) * basis[:, 1]
    t = 0.0
    while norm(p) < D:
        h = min(dt, 1.0) if norm(p) > D - 10000 else dt
        p, v = step(p, v, t, h)
        t += h
    for _ in range(6):
        m = moon(t)
        u = v - N * np.cross(POLE, m)
        h = -(p - m) @ u / (u @ u)
        if abs(h) < 1e-8:
            return p, v, t, u
        p, v = step(p, v, t, h)
        t += h
    raise ValueError("No perilune")


def target(dt=10.0, roll=0.0):
    # Adjust ignition angle and inclination. Initial guess points along +X on escape.
    angle, tilt = radians(119.4), radians(0.27)
    aim = np.array([0.0, sin(radians(12)), cos(radians(12))])
    for _ in range(8):
        p, v, t, u = approach(angle, tilt, dt, roll)
        normal = unit(aim - (aim @ u) * u / (u @ u))
        error = p - moon(t) - (R + HEIGHT) * normal
        if norm(error) < 1e-5:
            return p, v, t, u
        angle -= (cos(roll) * error[1] + sin(roll) * error[2]) / D
        tilt -= (-sin(roll) * error[1] + cos(roll) * error[2]) / D
    raise ValueError("Flyby targeting failed")


class Pass:
    def __init__(self, dt=10.0):
        self.p, self.v, self.t, u = target(dt)
        self.speed = norm(u)
        b = unit(self.p - moon(self.t))
        side = np.cross(unit(u), b)
        self.right = cos(LEAD) * unit(u) - sin(LEAD) * b
        self.up = (
            cos(OFFSET) * (cos(LEAD) * b + sin(LEAD) * unit(u)) + sin(OFFSET) * side
        )
        self.forward = np.cross(self.up, self.right)
        self.middle = self.solve_x(0)

    def at(self, s):
        t = self.t + s
        p, v = step(self.p, self.v, self.t, s)
        m = moon(t)
        rot = rotate(-N * s)
        q = rot @ (p - m)
        u = rot @ (v - N * np.cross(POLE, p))
        ray = q - R * self.up
        d = norm(ray)
        radial = ray @ u / d
        angular = norm(np.cross(ray, u)) / d**2
        x, y, z = ray @ self.right, ray @ self.forward, ray @ self.up
        depth = y * cos(TILT) + z * sin(TILT)
        scale = 2 * depth * tan(HFOV / 2)
        # Local image derivative along the aft axis, in frame widths per kilometre.
        aft = -(rot @ unit(v))
        dv = aft @ self.forward
        dw = aft @ self.up
        slope = (dv * cos(TILT) + dw * sin(TILT)) / depth
        vertical = z * cos(TILT) - y * sin(TILT)
        jet_x = (aft @ self.right - x * slope) / scale
        jet_y = (dw * cos(TILT) - dv * sin(TILT) - vertical * slope) / scale
        sun = rot @ SUN
        clearance = degrees(asin(sun @ unit(q)) + atan(sqrt(norm(q) ** 2 - R**2) / R))
        return dict(
            x=x / scale,
            y=vertical / scale,
            jet_x=jet_x,
            jet_y=jet_y,
            range_km=d,
            altitude_km=norm(q) - R,
            elevation=degrees(asin(z / d)),
            rate=degrees(angular),
            speed=norm(u),
            radial=radial,
            length_arcmin=60
            * degrees(LENGTH / d * norm(np.cross(unit(ray), rot @ unit(v)))),
            sun_clearance=clearance,
            phase_angle=90 + degrees(asin(sun @ unit(ray))),
            sun_elevation=degrees(asin(sun @ self.up)),
            far_side_km=(p - m) @ unit(m),
            base_far_deg=degrees(asin(self.up @ (rot @ unit(m)))),
        )

    def solve_x(self, x):
        lo, hi = -15.0, 30.0
        for _ in range(45):
            mid = (lo + hi) / 2
            if self.at(mid)["x"] < x:
                lo = mid
            else:
                hi = mid
        return mid


def mag(distance, area, albedo):
    return -26.75 - 2.5 * log10(albedo * area / (pi * (1000 * distance) ** 2))


if __name__ == "__main__":
    f = Pass()
    print("Perilune s, Earth km/s, Moon km/s", f.t, norm(f.v), f.speed)
    for s in [0, f.solve_x(-0.5), f.middle, f.solve_x(0.5)]:
        print(round(s, 4), {k: round(float(v), 5) for k, v in f.at(s).items()})
    print("Transit", f.solve_x(0.5) - f.solve_x(-0.5))
    for d in (100, f.at(f.middle)["range_km"], 1000, 5000):
        print(d, degrees(f.speed / d), mag(d, 300, 0.1), mag(d, 1000, 0.35))
