"""Desk frame in metres. Time zero is the first engine cue, frame 49 at 24 fps."""

from dataclasses import dataclass
from math import sin, cos

FPS = 24
START = 48
LENGTH = 120
BURN = 48
G = 0.980665
RAMP = 1.0
PAD = 0.880


def thrust(t):
    return min(1.0, max(0.0, t / RAMP))


def travel(t):
    """Twice integrate a linear rise to G, then constant acceleration."""
    u = thrust(t) * RAMP
    tail = max(0.0, t - RAMP)
    return G * (u**3 / (6 * RAMP) + tail * (RAMP + tail) / 2)


@dataclass(frozen=True)
class Prop:
    name: str
    x: float
    y: float
    clearance: float
    vx: float
    vy: float
    vz: float
    yaw: float
    spin: float
    bounce: float
    radius: float = 0  # Axis parallel to Y for the roll, X for the pen.

    def hits(self):
        # The low book may touch before full thrust. Invert the same displacement
        # used by the animation so the audio never has to guess a contact frame.
        lo, hi = 0.0, 3.0
        for _ in range(52):
            t = (lo + hi) / 2
            if travel(t) < self.clearance + self.vz * t:
                lo = t
            else:
                hi = t
        u = thrust(hi) * RAMP
        speed = G * (u**2 / (2 * RAMP) + max(0, hi - RAMP)) - self.vz
        contacts = [(hi, speed)]
        while speed * self.bounce > 0.045:
            assert hi >= RAMP
            speed *= self.bounce
            hi += 2 * speed / G
            contacts.append((hi, speed))
        return contacts

    def pose(self, t):
        hits = self.hits()
        first = hits[0][0]
        free = min(first, t)
        x, y = self.x + self.vx * free, self.y + self.vy * free
        yaw = self.yaw + self.spin * free
        height = self.clearance + self.vz * t - travel(t)
        roll = 0
        if t >= first:
            height = 0
            for (hit, _), (end, _) in zip(hits, hits[1:]):
                if hit <= t < end:
                    height = G * (t - hit) * (end - t) / 2
            if self.radius:
                # After the first impact, damp the rolling component of drift.
                a, b = (cos(yaw), sin(yaw)) if self.name == "Tape" else (-sin(yaw), cos(yaw))
                duration = 1.0
                dt = min(duration, t - first)
                d = (a * self.vx + b * self.vy) * dt * (1 - dt / (2 * duration))
                x, y = x + d * a, y + d * b
                roll = d / self.radius
        rot = (0, roll, yaw)
        if self.name == "Pen":
            rot = (-roll, 0.13 * (first - free), yaw)
        return (x, y, PAD + height + self.radius), rot


PROPS = [
    Prop("Log", -0.391, -3.526, 0.119, -0.013, 0.008, -0.006, -0.29, -0.26, 0.06),
    Prop("Tape", -0.595, -3.332, 0.218, 0.031, -0.006, 0.009, -0.37, 0.32, 0.18, 0.038),
    Prop("Pen", -0.343, -3.261, 0.361, -0.012, 0.010, 0.012, -0.11, 0.16, 0.25, 0.010),
]
