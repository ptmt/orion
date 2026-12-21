"""Orion fictional exterior retrofit: geometry and direct-sky diagnostics.

Run: blender -b --python-exit-code 1 -P tools/probe_exterior_integration.py
No changes to the selected mission, Blender hero, or existing evidence.
"""
from itertools import product
from math import hypot, pi, cos, sin, tan, radians, sqrt
from pathlib import Path
import json
import sys

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from probe_mission import build, layout, warm_view, basis, X, sleeve
from probe_headers import network
from probe_magnetic_shield import windings
from magnetic_shield import LAYOUTS

OUT = Path(__file__).resolve().parents[1] / "docs/evidence/mission"
BASE = "7506dcbed06e7fd20c4abec9f3cd3c5663ade7e6"
HEAD = .065


def box(name, x_bounds, radial_bounds, az, width):
    r, t = basis(az)
    v = [x * X + rho * r + w * t for x, rho, w in
         product(x_bounds, radial_bounds, (-width/2, width/2))]
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4),
         (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return name, v, f


def bounds(part):
    return [(min(v[i] for v in part[1]), max(v[i] for v in part[1])) for i in range(3)]


def inside(tree, point):
    # Closed, individually watertight envelope; use odd/even along a generic ray.
    direction = Vector((.928, .307, .211)).normalized()
    count = 0
    while (hit := tree.ray_cast(point, direction)[0]) is not None:
        count += 1
        point = hit + 0.00003 * direction
    return count % 2 == 1


def contact(part, named):
    tree = layout.tree([part])
    a = bounds(part)
    return [p[0] for p, bt, b in named
            if all(x[0] <= y[1] and y[0] <= x[1] for x, y in zip(a, b))
            and (tree.overlap(bt) or inside(bt, part[1][0]) or inside(tree, p[1][0]))]


def shadow(part):
    return 9.75*cos(pi/96) - max(hypot(v.y, v.z) + layout.TA*v.x for v in part[1])


def occluders(trees, p, d, length):
    return [key for key, tree in trees if tree.ray_cast(p, d, length)[0] is not None]


def count_views(rows, targets, blockers, fixed, fixed_heads):
    counts = [[0, 0] for _ in targets]
    for i, h in enumerate(rows):
        p, axis = map(Vector, (h["position"], h["axis"]))
        heads = fixed_heads + [Vector(o["position"]) for j, o in enumerate(rows) if i != j]
        for j, t in enumerate(targets):
            d = t - p
            u = d.normalized()
            px = .1*1920/(sqrt(3)*d.length)
            if px < 8 or u.dot(axis) < .5 or fixed.ray_cast(p,u,d.length-.01)[0] is not None:
                continue
            if occluders(blockers, p, u, d.length-.01):
                continue
            if any((o-p-u*min(d.length, max(0,(o-p).dot(u)))).length < HEAD for o in heads):
                continue
            counts[j][h["bus"]] += 1
    return counts


def cameras(zones, baseline, coils, additions):
    half = zones["habitat"]
    targets = list(map(Vector, half["targets"]))
    trees = [(c[0], layout.tree([c])) for c in coils]
    failures = []
    remaining = [[0, 0] for _ in targets]
    for i, h in enumerate(half["sensors"]):
        p = Vector(h["position"])
        for j in map(int, h["pixels"]):
            d = targets[j]-p
            hit = occluders(trees, p, d.normalized(), d.length)
            if hit:
                failures.append(dict(head=i+1,target=j,bus=h["bus"],windings=hit))
            else:
                remaining[j][h["bus"]] += 1
    # Recast every ray (not just historical credits), keeping azimuth and
    # bus labels. Both common-ring and individual displacements remain reversible.
    extras = [(p[0], layout.tree([p])) for p in additions]
    fixed = layout.tree(baseline)
    other_heads = [Vector(h["position"]) for k,row in zones.items()
                   if k != "habitat" for h in row["sensors"]]
    blockers = trees + extras
    control = count_views(half["sensors"], targets, blockers, fixed, other_heads)
    moves = []
    for dx, angle in product((0,-.25,.25,-.5,.5,-1.,1.,-2.,2.,-3.,3.),
                             (0,-2.5,2.5,-5.,5.,-7.5,7.5,-10.,10.)):
        a = radians(angle)
        rows = []
        for h in half["sensors"]:
            x,y,z = h["position"]
            p = Vector((x+dx,y*cos(a)-z*sin(a),z*cos(a)+y*sin(a)))
            axis = Vector((30,0,0))-p
            rows.append(dict(bus=h["bus"],position=list(p),axis=list(axis.normalized())))
        heads = [Vector(h["position"]) for h in rows]
        clear = not any(fixed.find_nearest(p, HEAD)[0] is not None or
                        any(t.find_nearest(p,HEAD)[0] is not None for _,t in blockers)
                        for p in heads)
        shadow_m = min(9.75*cos(pi/96)-hypot(p.y,p.z)-layout.TA*p.x-HEAD for p in heads)
        views = count_views(rows, targets, blockers, fixed, other_heads) if clear else []
        moves.append(dict(dx_m=dx, az_shift_deg=angle, head_clear=clear, shadow_m=shadow_m, by_bus=views))
    return dict(blocked=failures, historical_remaining=remaining, recast_control=control, moves=moves)


def main():
    report,q,parts = build(19.5)
    _,_,_,plumes,_,_,_ = network(q,19.5)
    base = [q["nose"],q["keepout"],q["core"],*q["guarded"],*q["fins"],*parts]
    coils = [p for zone in LAYOUTS["wrap"] for p in windings(zone)]
    occupied = [(p,layout.tree([p]),bounds(p)) for p in base+coils+plumes]

    nose = []
    for x0,x1,outside in ((.42,1.55,9.3),(.42,2.,9.5),(.42,3.,9.5),(.42,4.,9.5),
                            (1.45,2.,9.3),(1.45,2.,9.5)):
        reserve = sleeve("Forward annular placeholder",(x0,x1,7.5,outside))
        slope = radians(20-10)
        rim = (6-x1)*tan(slope)-.6-.25
        plume_outer_clear = rim + (9.75-outside)
        hits = contact(reserve,occupied)
        nose.append(dict(bounds_m=[x0,x1,7.5,outside], contacts=hits,
                         shadow_m=shadow(reserve), plume_analytic_m=plume_outer_clear))
    for row in nose:
        sleeve_part = sleeve("Forward annular placeholder",tuple(row["bounds_m"]))
        tree = layout.tree([sleeve_part])
        zone = report["service_layout"]["shield"]
        counts = [[0,0] for _ in zone["targets"]]
        for h in zone["sensors"]:
            p = Vector(h["position"])
            for i in map(int,h["pixels"]):
                d = Vector(zone["targets"][i])-p
                if tree.ray_cast(p,d.normalized(),d.length-.01)[0] is None:
                    counts[i][h["bus"]] += 1
        row["shield_camera_min"] = min(map(min,counts))
    selected = next(row for row in nose if not row["contacts"]
                    and row["shadow_m"] >= .15 and row["shield_camera_min"] >= 2)
    forward = sleeve("Forward annular placeholder",tuple(selected["bounds_m"]))

    bays = []
    # Trial uncrewed canister: 1.8 m axial × 1.2 m radial × 1.2 m tangential.
    # 1.2 m launch corridor is swept radially to r=10 m, evaluated separately.
    for region,x,r0 in (("near-axis",11.8,1.45),("near-axis",13.1,1.45),
                        ("near-axis",16.,1.45),("side",11.8,6.65),
                        ("side",13.1,6.65),("side",16.,6.65),
                        ("side",20.,6.65),("side",38.8,6.65)):
        for az in (0,15,45,75,90,135,180,195,225,255,270,315):
            body = box("Robot lock", (x-.9,x+.9),(r0,r0+1.2),az,1.2)
            path = box("Exit sweep", (x-.6,x+.6),(r0+1.2,10),az,1.2)
            bays.append(dict(region=region,x_m=x,inner_r_m=r0,az_deg=az,
                             shadow_m=shadow(body),body=contact(body,occupied),
                             exit=contact(path,occupied)))
    trials = {}
    for region in ("near-axis","side"):
        pairs = [(r, s) for r in bays for s in bays
                 if r["region"] == s["region"] == region and r["x_m"] == s["x_m"]
                 and s["az_deg"] == r["az_deg"] + 180
                 and not (r["body"] or r["exit"] or s["body"] or s["exit"])
                 and min(r["shadow_m"],s["shadow_m"]) >= .15]
        if pairs:
            pair = max(pairs,key=lambda p:min(v["shadow_m"] for v in p))
            pp = [box("Robot lock "+str(v["az_deg"]),(v["x_m"]-.9,v["x_m"]+.9),
                      (v["inner_r_m"],v["inner_r_m"]+1.2),v["az_deg"],1.2) for v in pair]
            trials[region] = (pair,pp)
    thermal = {}
    for tag, stuff in [("baseline",[]),("wrap",coils),
                       *[(k,[*coils,forward,*p]) for k,(_,p) in trials.items()]]:
        sky = layout.sky(q,False,18,96,parts+stuff)
        thermal[tag] = dict(sky=sky,warm_view=warm_view(base+stuff))
    extras = [forward,*trials["near-axis"][1]]
    zones = report["service_layout"]
    cam = cameras(zones,base+plumes,coils,extras)
    candidate = next(m for m in cam["moves"] if m["head_clear"] and m["shadow_m"] >= .15
                     and min(map(min,m["by_bus"]),default=0) >= 2)
    shield_tree = layout.tree([*coils,*extras])
    habitat_heads = []
    a = radians(candidate["az_shift_deg"])
    for h in zones["habitat"]["sensors"]:
        x,y,z = h["position"]
        habitat_heads.append(Vector((x+candidate["dx_m"],y*cos(a)-z*sin(a),
                                    z*cos(a)+y*sin(a))))
    others = [(name,Vector(h["position"])) for name,row in zones.items()
              if name != "habitat" for h in row["sensors"]]
    all_zones = {"habitat":candidate["by_bus"]}
    for name,row in zones.items():
        if name == "habitat":
            continue
        counts = [[0,0] for _ in row["targets"]]
        new_heads = [*habitat_heads,*[p for zone,p in others if zone != name]]
        for h in row["sensors"]:
            p = Vector(h["position"])
            for i in map(int,h["pixels"]):
                d = Vector(row["targets"][i])-p
                u = d.normalized()
                if shield_tree.ray_cast(p,u,d.length-.01)[0] is None and not any(
                        (o-p-u*min(d.length,max(0,(o-p).dot(u)))).length < HEAD
                        for o in new_heads):
                    counts[i][h["bus"]] += 1
        all_zones[name] = counts
    cam["selected"] = candidate
    cam["combined_zone_views"] = all_zones
    scan = dict(base=BASE, nose=nose, nose_selected=selected, locks=bays,
                opposed_pairs={k: pair for k,(pair,_) in trials.items()},
                thermal=thermal, cameras=cam)
    (OUT/"exterior-integration.json").write_text(json.dumps(scan,indent=2)+"\n")
    print("NOSE",nose)
    print("PAIRS",scan["opposed_pairs"])
    print("THERMAL",thermal)
    print("CAMERA",[(r["dx_m"],r["az_shift_deg"],r["shadow_m"],min(map(min,r["by_bus"])))
                    for r in scan["cameras"]["moves"] if r["by_bus"] and min(map(min,r["by_bus"])) >= 2])


if __name__ == "__main__":
    main()
