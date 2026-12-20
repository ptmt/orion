"""Directional material coverage at H2 sample points. No radiation transport."""
import argparse
import csv
from math import cos, sin, sqrt, pi, prod
import sys

if __package__:
    from . import ship_model as model
else:
    import ship_model as model

OUTER = ((29.5, 32.3), (-3.2, 3.2), (1.15, 3.85))
def interior(depth):
    return tuple((a+depth,b-depth) for a,b in OUTER)


INNER = interior(.1)
DOORS = tuple(((29.9, 31.9), (y-.45, y+.45), (1.15, 1.25)) for y in (-2.2, 2.2))
BAND = (20.5, 37.6, 6.8, 6.9)
# Allow 200 mm to either side of the warm pump stations at x=22 and 35 m.
WATER_SECTIONS = tuple((a, b, *BAND[2:]) for a, b in (
    (BAND[0], 21.8), (22.2, 34.8), (35.2, BAND[1])
))


def water_sections(depth_cm):
    """Keep the outer surface fixed within the measured 10 cm envelope."""
    if depth_cm not in (8, 10):
        raise ValueError("use 8 or 10 cm of water")
    return tuple((a, b, outer-depth_cm/100, outer) for a,b,_,outer in WATER_SECTIONS)


def volume(box):
    return prod(b-a for a,b in box)


def chord(p, v, box):
    """Length of forward half-ray inside a box, including origins outside."""
    lo, hi = 0, float("inf")
    for x, u, (a,b) in zip(p, v, box):
        if u == 0:
            if x < a or x > b:
                return 0
            continue
        t, w = (a-x)/u, (b-x)/u
        lo, hi = max(lo, min(t,w)), min(hi, max(t,w))
        if hi <= lo:
            return 0
    return hi-lo


SHELTER_INNER = interior(0.2)
SHELTER_PLUGS = [(a, b, (1.15, 1.35)) for a, b, _ in DOORS]


def jacket(p, v):
    """Water path with closed plugs, port A open and both ports open."""
    closed = chord(p, v, OUTER) - chord(p, v, SHELTER_INNER)
    one = closed - chord(p, v, SHELTER_PLUGS[0])
    return closed, max(0, one), max(0, one - chord(p, v, SHELTER_PLUGS[1]))


def band_path(p, v, band=BAND):
    """Path through an uncapped annulus for points inside its inner radius."""
    a,b,r,R = band
    x,y,z = p
    u,w,h = v
    t = w*w+h*h
    if not t:
        return 0
    dot = y*w+z*h

    def crossing(radius):
        return (sqrt(dot*dot + t*(radius**2-y*y-z*z))-dot)/t

    lo, hi = crossing(r), crossing(R)
    if not u:
        return hi-lo if a <= x <= b else 0
    left, right = (a-x)/u, (b-x)/u
    return max(0, min(hi, max(left,right)) - max(lo, min(left,right)))


def tank_capsules():
    """Outer capsule shapes, even counting wall, ullage and all 24 tanks as full."""
    q = next(q for q in model.load(model.INPUTS) if (q["D"], q["L"]) == (19.5,115))
    axis = q["cell_axis_m"]
    r = axis - 1.92 - q["guarded_core_gap_m"] - .05
    for i in range(12):
        theta = pi/12 + i*pi/6
        for start,end in [(41.1,60.9), (61.3,81.1)]:
            yield start+r, end-r, axis*cos(theta), axis*sin(theta), r


def intersects(p, v, capsule):
    """Minimize distance from a forward ray to the tank centerline segment."""
    a,b,y,z,r = capsule
    x = p[0]
    dy, dz = y-p[1], z-p[2]
    u,w,h = v
    if u <= 0:  # every sample point is ahead of the first capsule
        return False
    lateral = w*w+h*h
    dot = w*dy+h*dz
    station = min(b, max(a, x+u*dot/lateral)) if lateral else a
    t = max(0, u*(station-x)+dot)
    return (station-x-u*t)**2 + (dy-w*t)**2 + (dz-h*t)**2 <= r*r


def directions(n):
    for i in range(n):
        u = 1 - 2*(i+.5)/n
        t = sqrt(1-u*u)
        angle = pi*(3-sqrt(5))*i
        yield u, t*cos(angle), t*sin(angle)


def samples():
    for deck in range(6):
        yield f"D{deck+1}", (21.9+3*deck, 0, 2.5)
    # Torso points above the four pads, common to both jacket layouts.
    for y in (-1.84, 1.84):
        for h in (.99, 2.15):
            yield f"cot_{y}_{h}", (32.3-h, y, 3.18)
    for i, y in enumerate([-2.2, 2.2]):
        for j, z in enumerate([1.55, 3.45]):
            yield f"D4_{i+1}_{j+1}", (30.9, y, z)


def compare(n):
    tanks = list(tank_capsules())
    for name,p in samples():
        aft = side = side10 = closed = opened = gap = deep = deep_open = 0
        thick = interior(.2)
        plugs = [(a,b,(1.15,1.35)) for a,b,_ in DOORS]
        for v in directions(n):
            if v[0] > 0 and any(intersects(p,v,c) for c in tanks):
                aft += 1
            path = band_path(p,v)
            side += path > 0
            side10 += path >= .1-1e-10
            total = chord(p,v,OUTER)
            water = total-chord(p,v,INNER)
            full = total-chord(p,v,thick)
            deep += full >= .2-1e-10
            deep_open += full - sum(chord(p,v,d) for d in plugs) >= .2-1e-10
            closed += water >= .1-1e-10
            unsealed = water - sum(chord(p,v,door) for door in DOORS)
            opened += unsealed >= .1-1e-10
            gap += unsealed <= 1e-10
        yield dict(sample=name, x_m=p[0], y_m=p[1], z_m=p[2], rays=n,
                   **{key:round(100*count/n, 4) for key,count in [
                       ("aft_tank_hit_pct",aft), ("band_hit_pct",side),
                       ("band_10cm_pct",side10), ("water_closed_10cm_pct",closed),
                       ("water_open_10cm_pct",opened), ("water_open_zero_pct",gap),
                       ("water_closed_20cm_pct",deep), ("water_open_20cm_pct",deep_open)]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rays", type=int, default=10000)
    args = parser.parse_args()
    if args.rays < 1:
        parser.error("positive sample count required")
    rows = list(compare(args.rays))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
