"""Twin forward-cell header trial for the two balanced engine pairs."""
import json
import sys
from pathlib import Path
from math import hypot, cos, sin, pi

sys.path.insert(0, str(Path(__file__).parent))
from probe_pickups import layout, build, basis, X, tube, reservations, sleeve


def ring(name, x, r):
    verts, faces = [], []
    for i in range(192):
        radial, _ = basis(i*360/192)
        for j in range(24):
            a = 2*pi*j/24
            verts.append((x+.102*sin(a))*X + (r+.102*cos(a))*radial)
            k = i*24+j
            n = i*24+(j+1)%24
            faces.append((k,n,(n+24)%4608,(k+24)%4608))
    return name, verts, faces


def network(q, d):
    rings = [("A", 38, 7.25, -1, (30,210)), ("B", 39.3, 7.65, 1, (120,300))]
    ends = {az: (x, r) for _,x,r,_,pair in rings for az in pair}
    arms, feeds, engines, plumes, lengths = build(q, d, ends)
    connections = []
    headers = []
    for label, x, r, sign, pair in rings:
        name = "Header " + label
        headers.append(ring(name, x, r))
        lengths[name] = 2*pi*r
        for i in range(12):
            radial, lateral = basis(15+30*i)
            a = x*X + r*radial + sign*.25*lateral
            b = 41.12*X + q["axis"]*radial + sign*.25*lateral
            key = f"Tap {label} {i+1}"
            headers.append(tube(key, a, b, .10))
            lengths[key] = (b-a).length
            connections.extend([(key,name),(key,f"Working fluid {i+1:02d}A")])
        for az in pair:
            connections.append((f"Fluid {az} 4", name))
            connections.append((f"Fluid {az} 0", f"Housing {az}"))
            connections.extend((f"Fluid {az} {i}", f"Fluid {az} {i+1}") for i in range(4))
    return arms, feeds, engines, plumes, lengths, headers, connections


def probe(d):
    q = layout.shape(d, 115, 40, True, fin_inset=.001 if d > 17 else 0)
    arms, feeds, engines, plumes, lengths, headers, connections = network(q, d)
    bays = [sleeve(k, v) for k,v in reservations(q["axis"]-q["rr"]-.05-1.92).items()]
    frame = layout.frame_members()
    fixed = [*frame, *q["fins"], q["keepout"], q["nose"], *plumes, *engines,
             q["core"], *q["guarded"], *bays, *arms]
    changed = headers + [f for f in feeds if f[0].startswith("Fluid ")]
    fixed += [f for f in feeds if f[0].startswith("Source ")]
    trees = {s[0]: layout.tree([s]) for s in fixed + changed}
    collisions = []
    for i,(name,_,_) in enumerate(changed):
        for other,_,_ in fixed + changed[i+1:]:
            if not trees[name].overlap(trees[other]):
                continue
            if (name,other) in connections or (other,name) in connections:
                continue
            collisions.append((name,other))
    missing = [(a,b) for a,b in connections if not trees[a].overlap(trees[b])]
    shadow = d/2*cos(pi/96) - .15 - max(
        hypot(v.y,v.z) + layout.TA*v.x for _,verts,_ in arms+feeds+headers for v in verts)
    sky = layout.sky(q, False, 18, 96, frame + bays + engines + arms + feeds + headers)
    return dict(diameter_m=d, collisions=collisions, missing=missing, lengths_m=lengths,
                shadow_m=shadow, sky=sky)


if __name__ == "__main__":
    out = Path(sys.argv[sys.argv.index("--")+1])
    rows = [probe(d) for d in (17, 19, 19.5)]
    (out / "headers.json").write_text(json.dumps(rows, indent=2) + "\n")
    for row in rows:
        print(row["diameter_m"], row["shadow_m"], row["collisions"][:6], row["missing"][:6])
