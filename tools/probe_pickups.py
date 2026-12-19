"""Blender fit of fore brake supports and guarded service routes."""
from math import cos, sin, pi, radians, hypot
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).parent))
from probe_fore_drive import AZIMUTHS, X, basis, layout, nozzle, reservations, sleeve
from fore_pickups import FRONT, REAR, OUTER, node


def tube(name, start, end, radius):
    axis = (end - start).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    n = 48
    # Circumscribe the specified guard.
    vertices = [p + radius / cos(pi/n) * (cos(2*pi*i/n)*u + sin(2*pi*i/n)*v)
                for p in (start, end) for i in range(n)]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
    faces.extend((i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n))
    return name, vertices, faces


def build(q, diameter, headers=None):
    arms, feeds, engines, plumes = [], [], [], []
    lengths = {}
    angle = radians(20)
    x, radius = node(diameter)
    for az in AZIMUTHS:
        radial, lateral = basis(az)

        def point(station, r, offset=0):
            return station*X + r*radial + offset*lateral

        housing, plume = nozzle(diameter/2, 6, 20, az)
        engines.append(housing)
        plumes.append(plume)
        for anchor in (FRONT, REAR):
            arms.append(tube(f"Arm {az} {anchor}", point(x, radius), point(anchor, 1.2), OUTER))
        for name, sign in [("Source", -1), ("Fluid", 1)]:
            path = [point(x-.32*cos(angle), radius+.32*sin(angle), sign*.24),
                    point(x-.32*cos(angle), radius+.32*sin(angle), sign*.5),
                    point(x+.5, radius, sign*.5),
                    point(11, 6.55, sign*.45), point(39.8, 6.55, sign*.45)]
            if name == "Source":
                path += [point(40.9, 6.55, -.45), point(41.5, 5, -.45),
                         point(42.5, 3.4, -.45), point(45.21, 3.4, -.45)]
            elif headers:
                station, r = headers[az]
                path[-1:] = [point(station, 6.55, .45), point(station, r, .45)]
            else:
                path += [point(40.6, q["axis"]*cos(pi/12), q["axis"]*sin(pi/12)),
                         point(41.07, q["axis"]*cos(pi/12), q["axis"]*sin(pi/12))]
            key = f"{name} {az}"
            lengths[key] = sum((b-a).length for a,b in zip(path, path[1:]))
            for i, (a, b) in enumerate(zip(path, path[1:])):
                # Extend both sides at bends to enclose a 100 mm joint sphere.
                delta = (b-a).normalized() * .10
                feeds.append(tube(f"{key} {i}", a-delta if i else a,
                                  b+delta if i < len(path)-2 else b, .10))
    return arms, feeds, engines, plumes, lengths


def probe(d):
    q = layout.shape(d, 115, 40, True, fin_inset=.001 if d > 17 else 0)
    gap = q["axis"] - q["rr"] - .05 - 1.92
    bays = [sleeve(k, v) for k,v in reservations(gap).items()]
    frame = layout.frame_members()
    arms, feeds, engines, plumes, lengths = build(q, d)
    collisions = []
    fixed = [*frame, *q["fins"], q["keepout"], q["nose"], *plumes, *engines,
             q["core"], *q["guarded"], *bays]
    intended = []
    trees = {s[0]: layout.tree([s]) for s in fixed + arms + feeds}

    def joint(a, b):
        kind, az, index = a.split()
        if kind == "Arm":
            return b in (q["core"][0], f"Housing {az}") or b.startswith(f"Arm {az} ")
        if index == "0" and b == f"Housing {az}":
            return True
        if kind == "Fluid" and index == "5" and b == f"Working fluid {int(az)//30+1:02d}A":
            return True
        if kind == "Source" and index == "7" and b == "Cartridges":
            return True
        return b.startswith(f"{kind} {az} ") and abs(int(b.split()[2]) - int(index)) == 1

    added = arms + feeds
    for i, (name, _, _) in enumerate(added):
        for other, _, _ in fixed + added[i+1:]:
            if trees[name].overlap(trees[other]):
                (intended if joint(name, other) else collisions).append([name, other])
    shadow = d/2*cos(pi/96) - .15 - max(
        hypot(v.y,v.z) + layout.TA*v.x for _,verts,_ in added for v in verts)
    sky = layout.sky(q, False, 18, 96, frame + bays + engines + added)
    return dict(diameter_m=d, collisions=collisions, lengths_m=lengths,
                intended=intended, shadow_m=shadow, sky=sky)


if __name__ == "__main__":
    out = Path(sys.argv[sys.argv.index("--")+1])
    rows = [probe(d) for d in (17, 19, 19.5)]
    out.mkdir(parents=True, exist_ok=True)
    (out / "fit.json").write_text(json.dumps(rows, indent=2) + "\n")
    for row in rows:
        print(row["diameter_m"], len(row["collisions"]), row["collisions"][:6],
              len(row["intended"]), row["intended"][20:29])
