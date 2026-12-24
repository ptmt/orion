"""One real-time track through the local vertical. Camera space is right, up, back."""

from math import atan, asin, cos, sin, tan, radians, degrees, sqrt

import numpy as np
from flight import ROOT, R, N, SUN, POLE, target, step, unit, norm, moon, rotate

OUT = ROOT / "renders/lunar/zenith"
W, H, FPS = 1920, 1080, 24
START, CUT, END = -12.5, -6, 5
TOTAL = int((END - START) * FPS)
COUNT = int((END - CUT) * FPS)
FIELD = radians(0.145)
C = 299792.458


def ease(a):
    t = min(1.0, max(0.0, a))
    return t * t * (3 - 2 * t)


class Track:
    def __init__(self, dt=10.0):
        self.p, self.v, self.t, u = target(dt, roll=radians(-65))
        self.up = unit(self.p - moon(self.t))
        self.along = unit(u)
        self.speed = norm(u)
        self.cross = unit(np.cross(self.along, self.up))
        self.far = degrees(asin(self.up @ unit(moon(self.t))))
        self.sun_alt = degrees(asin(self.up @ SUN))

    def pose(self, arrival, reference=False):
        # The clock reads zero when the light from perilune arrives at the station.
        s = arrival + 100 / C
        observer = R * (rotate(N * s) @ self.up)
        dt = s
        for _ in range(2):
            p, v = step(self.p, self.v, self.t, dt)
            q = p - moon(self.t + dt)
            ray = q - observer
            d = norm(ray)
            dt = s - d / C
        sight = unit(ray)
        axis = -unit(v)
        side = unit(np.cross(self.up, axis))
        body = np.stack((axis, side, np.cross(axis, side)))
        raytrack = unit(np.cross(sight, self.cross))
        # Smooth field rotation avoids an azimuth flip at zenith.
        roll = radians(
            71 - 60 * ease((arrival + 6.6) / 8.4) - 10 * ease((arrival - 1) / 5)
        )
        right = cos(roll) * raytrack - sin(roll) * self.cross
        up = sin(roll) * raytrack + cos(roll) * self.cross
        camera = np.stack((right, up, -sight))
        # The plates cover the tightest reference field. Ease the final focal
        # length itself, so the rate of magnification falls gently at zenith.
        zoom = 1 / (0.105 + 0.545 * ease((arrival + 5.9) / 5.65))
        if reference:
            zoom = 1 + 6.8 * (1 - ease((arrival + 5.7) / 3.3))
        pixel = 2 * d * 1000 * tan(FIELD / 2) / W
        u = v - N * np.cross(POLE, moon(self.t + dt) + observer)
        angular = degrees(norm(np.cross(ray, u)) / d**2)
        return dict(
            cam=camera,
            body=body,
            d=d,
            ray=sight,
            px=pixel,
            zoom=zoom,
            rate=angular,
            height=norm(q) - R,
            angle=degrees(atan((ray @ self.along) / (ray @ self.up))) + 90,
            clear=degrees(asin(unit(q) @ SUN) + atan(sqrt(norm(q) ** 2 - R**2) / R)),
        )


if __name__ == "__main__":
    f = Track()
    print("Station beyond limb, sun elevation, speed", f.far, f.sun_alt, f.speed)
    for t in (START, CUT, -2.4, 0, END):
        a = f.pose(t)
        print(
            t,
            {
                k: round(float(a[k]), 5)
                for k in ("angle", "rate", "height", "d", "clear", "px", "zoom")
            },
            a["cam"] @ a["body"][0],
        )
