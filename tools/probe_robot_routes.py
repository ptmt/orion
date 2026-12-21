"""Static service corridors for fictional Orion, not manipulator/flight dynamics.

blender -b --python-exit-code 1 -P tools/probe_robot_routes.py
"""
from collections import defaultdict, deque
from itertools import product
from math import ceil, cos, hypot, pi, sqrt
from pathlib import Path
import json
import sys
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).parent))
from probe_exterior_integration import OUT, box, inside, basis, sleeve, X, layout
from probe_headers import network
from probe_mission import build
from probe_magnetic_shield import windings
from magnetic_shield import LAYOUTS

STEP = .06
HEAD_RADIUS = .065
SKIN_GUARD = .15
ROBOT_GUARD = .10
SCREEN = 9.75*cos(pi/96)


def point(x,r,az):
    return x*X+r*basis(az)[0]


def segments(points):
    for a,b in zip(points,points[1:]):
        n = max(1,ceil((b-a).length/STEP))
        for i in range(n):
            yield a.lerp(b,(i+.5)/n), (b-a).length/2/n


def guarded_clearance(points, scene):
    """Lipschitz bound between sampled points, exact polygonal centerline."""
    nearest = float("inf")
    shadow = float("inf")
    limit = None
    for p,pad in segments(points):
        _,_,index,d = scene[0].find_nearest(p)
        if d-pad < nearest:
            nearest,limit = d-pad,scene[1][index]
        shadow = min(shadow,SCREEN-hypot(p.y,p.z)-layout.TA*p.x-pad*sqrt(1+layout.TA**2))
    return dict(obstacle_radius_m=nearest,obstacle=limit,shadow_radius_m=shadow,
                length_m=sum((b-a).length for a,b in zip(points,points[1:])))


def edge(name,a,b,pts,scene):
    return dict(id=name,a=a,b=b,xyz=[list(p) for p in pts],
                **guarded_clearance(pts,scene))


def path(graph, endpoints, target, *, failed=(), minimum=.4):
    q = deque((a,[]) for a in endpoints)
    seen = set(endpoints)
    edges = defaultdict(list)
    for e in graph:
        if e["id"] not in failed and min(e["obstacle_radius_m"],
                                         e["shadow_radius_m"]-SKIN_GUARD) >= minimum:
            edges[e["a"]].append((e["b"],e["id"]))
            edges[e["b"]].append((e["a"],e["id"]))
    while q:
        u,via = q.popleft()
        if u == target:
            return via
        for v,i in edges[u]:
            if v not in seen:
                seen.add(v)
                q.append((v,via+[i]))
    return None


def routing(scene,x,r,az0=0):
    starts = ("LOCK-A","LOCK-B")
    nodes = ("A","P","B","Q")
    branches = []
    for i,inc in enumerate((0,180)):
        angle = inc+az0
        # The portal plane at r=2.65 is a separate interface. The free-space
        # centerline begins far enough outside not to include the closed box.
        branches.append(edge("feed-"+nodes[2*i],starts[i],nodes[2*i],
                             [point(11.8,3.27,angle),point(11.8,r,angle),
                              point(x,r,angle)],scene))
    for j in range(4):
        left,right = nodes[j],nodes[(j+1)%4]
        branches.append(edge(left+"-"+right,left,right,
                             [point(x,r,az0+90*j+90*k/60) for k in range(61)],scene))
    damage = [("none",starts,()),("lock A blocked",starts[1:],()),
              ("lock B blocked",starts[:1],())]
    damage.extend((e["id"]+" blocked",starts,(e["id"],)) for e in branches)
    cases = {tag:{t:path(branches,roots,t,failed=lost) for t in ("P","Q")}
             for tag,roots,lost in damage}
    # These are capacities with the stated guard, not aperture tolerances.
    max_physical = min(.60,*(min(e["obstacle_radius_m"],
                                  e["shadow_radius_m"]-SKIN_GUARD) for e in branches))-ROBOT_GUARD
    return dict(x_m=x,r_m=r,azimuth_deg=az0,edges=branches,single_cases=cases,
                continuous_centerline_physical_radius_m=max_physical,
                single_fault_pass=all(v is not None for c in cases.values() for v in c.values()))


def lock_views(rows, locks, tree, extra=()):
    # A point just outside each outer lock face; consider the existing service
    # sensor orientations. This does not model glare or the backing door mesh.
    fixed = [h for row in rows.values() for h in row["sensors"]] + list(extra)
    result = []
    for lock in locks:
        t = point(lock["x_m"],lock["inner_r_m"]+1.23,lock["az_deg"])
        views = [[],[]]
        for i,h in enumerate(fixed):
            p = Vector(h["position"])
            axis = Vector(h["axis"])
            d = t-p
            u = d.normalized()
            px = .1*1920/(sqrt(3)*d.length)
            if px < 8 or u.dot(axis) < .5 or tree.ray_cast(p,u,d.length-.01)[0] is not None:
                continue
            if any((o-p-u*min(d.length,max(0,(o-p).dot(u)))).length < HEAD_RADIUS
                   for j,q in enumerate(fixed) if j != i
                   for o in [Vector(q["position"])]):
                continue
            views[h["bus"]].append(dict(head_index=i+1,pixels=px))
        result.append(dict(point=list(t),by_bus=views))
    return result


def local_heads(locks, lower_radius, selected, tree):
    """Four fixture positions per lock; no mount or branch independence claim."""
    for xoff,r,angle in product((1.1,1.4,1.7),(3.5,3.8,4.2),(10,15,20)):
        extra = []
        for lock in locks:
            x,az = lock["x_m"],lock["az_deg"]
            target = point(x,lock["inner_r_m"]+1.23,az)
            for bus,s1 in enumerate((-1,1)):
                for s2 in (-1,1):
                    p = point(x+s1*xoff,r,az+s2*angle)
                    tree_gap = tree.find_nearest(p)[3]-HEAD_RADIUS
                    paths = ([Vector(v) for v in e["xyz"]] for e in selected["edges"])
                    swept_gap = min((p-m).length-pad for poly in paths
                                    for m,pad in segments(poly))-HEAD_RADIUS-lower_radius
                    if tree_gap < .15 or swept_gap < .15:
                        continue
                    u = (target-p).normalized()
                    extra.append(dict(bus=bus,position=list(p),axis=list(u),
                                      mesh_gap_m=tree_gap,corridor_gap_m=swept_gap))
        if len(extra)==8:
            yield extra


def route_scene():
    report,q,parts = build(19.5)
    _,_,_,plumes,_,_,_ = network(q,19.5)
    prev = json.loads((OUT/"exterior-integration.json").read_text())
    locks = prev["opposed_pairs"]["near-axis"]
    winding = [p for zone in LAYOUTS["wrap"] for p in windings(zone)]
    reserve = sleeve("Thin nose reserve",tuple(prev["nose_selected"]["bounds_m"]))
    bodies = [box("Lock "+str(a["az_deg"]), (a["x_m"]-.9,a["x_m"]+.9),
                  (a["inner_r_m"],a["inner_r_m"]+1.2),a["az_deg"],1.2) for a in locks]
    obstacles = [q["nose"],q["keepout"],q["core"],*q["guarded"],*q["fins"],
                 *parts,*winding,reserve,*bodies,*plumes]
    # Convert stage point clearance to named mesh faces in the same BVH.
    names = [name for name,_,faces in obstacles for _ in faces]
    tree = layout.tree(obstacles)
    for az in (0,180):
        assert not any(inside(layout.tree([p]),point(11.8,3.27,az)) for p in obstacles)
    return report,prev,locks,obstacles,(tree,names)


def service_heads(report,prev):
    historical = report["service_layout"]
    turn = prev["cameras"]["selected"]
    for h in historical["habitat"]["sensors"]:
        x,y,z = h["position"]
        u,v = basis(turn["az_shift_deg"])
        p = Vector((x+turn["dx_m"],y*u.y+z*v.y,y*u.z+z*v.z))
        h.update(position=list(p),axis=list((30*X-p).normalized()))
    return historical


def main():
    report,prev,locks,_,(tree,names) = route_scene()
    rows = [routing((tree,names),x,r) for x,r in product((19,22,26,28,30,32,34,36,38),
                                                         (7.5,7.7,7.9,8.0,8.1,8.3,8.5))]
    valid = [r for r in rows if r["single_fault_pass"]]
    # Compare all stations, but prioritize next to the eight prior habitat
    # sample targets at x=30. These two holds do not reach all eight targets.
    selected = (max([r for r in valid if r["x_m"] == 30],
                    key=lambda r:r["continuous_centerline_physical_radius_m"],default=None))
    historical = service_heads(report,prev)
    base_lock_views = lock_views(historical,locks,tree)
    candidate = None
    if selected:
        for extra in local_heads(locks,.4,selected,tree):
            coverage = lock_views(historical,locks,tree,extra)
            if all(len(hits)>=2 for row in coverage for hits in row["by_bus"]):
                candidate = dict(heads=extra,coverage=coverage)
                break
    data = dict(scope="geometric static reservation only",sample_step_max_m=STEP,
                assumed_physical_radius_m=.30,motion_guard_m=ROBOT_GUARD,
                face_guard_m=SKIN_GUARD,selected=selected,
                cases=[{k:v for k,v in row.items() if k != "edges"} for row in rows],
                new_lock_views=base_lock_views, trial_local_heads=candidate)
    (OUT/"robot-routes.json").write_text(json.dumps(data,indent=2)+"\n")
    print("PASS",len(valid),"of",len(rows))
    if selected:
        print("SELECTED",selected["x_m"],selected["r_m"],selected["continuous_centerline_physical_radius_m"])
        for e in selected["edges"]:
            print(e["id"],e["obstacle_radius_m"],e["obstacle"],e["shadow_radius_m"],e["length_m"])
    print("LOCK CAMERA",data["new_lock_views"],candidate)


if __name__ == "__main__":
    main()
