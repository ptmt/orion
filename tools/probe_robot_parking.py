"""Static geometric fixture for tandem maintenance recovery on fictional Orion.

Run with Blender; does not modify any .blend or the selected mission:
blender -b --python-exit-code 1 -P tools/probe_robot_parking.py
"""
from itertools import product
from math import ceil, hypot, sqrt
from pathlib import Path
import json
import sys
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).parent))
from probe_robot_routes import (OUT, SCREEN, SKIN_GUARD, point, guarded_clearance,
                                path, build, network, sleeve, box, layout,
                                LAYOUTS, windings)
from probe_robot_tow import corridor, guides, sweep

BODY = .30
CLEAR = .10
LINK = .05
SEP = .70
ROUTE_SPACING = 1.30  # Telescoping pair selected by probe_robot_tow.py
BASE = "1de66ae46d26f0e39acf0b61cc0fc3a882965462"


def trailing(points, j, leader):
    """Last centerline point one chord length behind the other body."""
    b = leader
    for a in reversed(points[:j+1]):
        if (a-leader).length >= SEP:
            toward = (a-b).normalized()
            rel = b-leader
            t = -rel.dot(toward)+sqrt(max(0,rel.dot(toward)**2+SEP**2-rel.length_squared))
            return b+t*toward
        b = a
    return None


def case(tree, names, points, dx):
    min_body = (float("inf"),None)
    min_link = (float("inf"),None)
    min_shadow = float("inf")
    count = 0

    def gap(p, radius):
        _,_,i,d = tree.find_nearest(p)
        return d-radius,names[i]

    for j,(a,b) in enumerate(zip(points,points[1:])):
        n = max(1,ceil((b-a).length/dx))
        for k in range(n+(j==len(points)-2)):
            p = a.lerp(b,k/n)
            q = trailing(points,j,p)
            if q is None:
                continue
            count += 1
            min_body = min(min_body,gap(p,BODY+CLEAR),gap(q,BODY+CLEAR),key=lambda row:row[0])
            min_shadow = min(min_shadow,*(SCREEN-SKIN_GUARD-hypot(v.y,v.z)-layout.TA*v.x-BODY-CLEAR
                                          for v in (p,q)))
            # The coupler uses a capsule. Check along the actual chord, and
            # deduct half the sample spacing along that chord.
            m = max(1,ceil(SEP/dx))
            min_link = min(min_link,*(gap(p.lerp(q,(l+.5)/m),LINK+CLEAR+SEP/(2*m))
                                      for l in range(m)),key=lambda row:row[0])
    return dict(poses=count,body_gap_m=min_body[0],body_limiter=min_body[1],
                coupler_gap_m=min_link[0],coupler_limiter=min_link[1],
                shadow_gap_m=min_shadow)


def closest(p,a,b):
    v = b-a
    return (p-a-v*max(0,min(1,(p-a).dot(v)/v.length_squared))).length


def parked(edges, target, az, dx, mesh):
    p, park = point(30,8,az),point(30+dx,8,az)
    # Independent .10 m guards on both craft. This keeps collision
    # clearance separate from the topology model.
    stop = 2*(BODY+CLEAR)
    cuts = {}
    for e in edges:
        vs = list(map(Vector,e["xyz"]))
        cuts[e["id"]] = min(closest(park,a,b) for a,b in zip(vs,vs[1:]))-stop
    removed = [name for name,d in cuts.items() if d<0]
    # At dx=0 this is literally on the target, not a bypassed transfer.
    spur = guarded_clearance([p,park],mesh) if dx else None
    return dict(hold=target,offset_m=dx,park_position=list(park),
                route_gap_m=min(cuts.values()),blocked=removed,
                holds={u:path(edges,("LOCK-A","LOCK-B"),u,failed=removed)
                       for u in ("P","Q")},
                spur_body_gap_m=spur["obstacle_radius_m"]-BODY-CLEAR if spur else None,
                spur_limiter=spur["obstacle"] if spur else None)


def mouth(width=.84,depth=1.2):
    # Axially translating split shutter in a nominal 1.8 m long panel.
    leaves = width/2
    travel = leaves+.02
    return dict(aperture_m=width,diametral_gap_m=width-2*(BODY+CLEAR),
                pocket_end_reserve_m=.9-leaves-travel,
                straight_tandem_depth_required_m=SEP+2*(BODY+CLEAR),
                depth_deficit_m=SEP+2*(BODY+CLEAR)-depth)


def telescoping_spurs(selected, locks, obstacles):
    """Sweep the selected tow pair onto each spur, including the lock guides."""
    scene_parts = [*obstacles, *guides(locks)]
    scene = layout.tree(scene_parts), [n for n,_,faces in scene_parts for _ in faces]
    edges = {e["id"]:e for e in selected["edges"]}
    paths = sorted({tuple(p) for case in selected["single_cases"].values()
                    for p in case.values()})
    rows = []
    for depth, path_ids in product((1.60,2.20),paths):
        points = corridor(edges,path_ids)
        points.append(points[-1]+Vector((depth,0,0)))
        rows.append(dict(path=path_ids,depth_m=depth,
                         clear_to_ring_m=depth-ROUTE_SPACING-2*(BODY+CLEAR),
                         **sweep(points,ROUTE_SPACING,BODY+CLEAR,scene)))
    return rows


def main():
    _,q,parts = build(19.5)
    _,_,_,plumes,_,_,_ = network(q,19.5)
    previous = json.loads((OUT/"robot-routes.json").read_text())
    integration = json.loads((OUT/"exterior-integration.json").read_text())
    selected = previous["selected"]
    locks = integration["opposed_pairs"]["near-axis"]
    winding = [p for zone in LAYOUTS["wrap"] for p in windings(zone)]
    reserve = sleeve("Thin nose reserve",tuple(integration["nose_selected"]["bounds_m"]))
    bodies = [box("Lock "+str(a["az_deg"]),(a["x_m"]-.9,a["x_m"]+.9),
                  (a["inner_r_m"],a["inner_r_m"]+1.2),a["az_deg"],1.2) for a in locks]
    obstacles = [q["nose"],q["keepout"],q["core"],*q["guarded"],*q["fins"],
                 *parts,*winding,reserve,*bodies,*plumes]
    names = [name for name,_,faces in obstacles for _ in faces]
    tree = layout.tree(obstacles)
    edges = selected["edges"]
    e = {p["id"]:list(map(Vector,p["xyz"])) for p in edges}
    rows = {}
    for feed,out,ret in (("feed-A","A-P","Q-A"),("feed-B","B-Q","P-B")):
        for route,arc in ((out,e[out]),(ret,list(reversed(e[ret])))):
            points = e[feed]+arc[1:]
            for dx in (.03,.015):
                rows[f"{feed}/{route}/{dx}"] = case(tree,names,points,dx)
            # At the other end of the arc, also measure the axial
            # park spur transition (both clockwise and counter-clockwise).
            p = arc[-1]
            pocket = p+Vector((1.6,0,0))
            rows[f"{feed}/{route}/park"] = case(tree,names,[*points,pocket],.015)
    parking = [parked(edges,t,az,dx,(tree,names))
               for (t,az),dx in product((("P",90),("Q",270)),(0,.60,.85,1.0,1.60))]
    tandem = [dict(hold=t,lead_offset_m=dx,trail_offset_m=dx-SEP,
                   clear_to_ring_m=dx-SEP-2*(BODY+CLEAR))
              for t,dx in product(("P","Q"),(1.0,1.60))]
    data = dict(base=BASE,scope="maintenance-only fictional exterior fit",
                center_separation_m=SEP,body_radius_m=BODY,guard_each_m=CLEAR,
                coupler_radius_m=LINK,sampled_tows=rows,parking=parking,straight_tandem_parking=tandem,mouth=mouth(),
                telescoping_spurs=telescoping_spurs(selected,locks,obstacles))
    (OUT/"robot-parking.json").write_text(json.dumps(data,indent=2)+"\n")
    for k,v in rows.items():
        print(k,v)
    for r in parking:
        print("PARK",r["hold"],r["offset_m"],r["blocked"],r["spur_body_gap_m"])
    print("MOUTH",data["mouth"])


if __name__ == "__main__":
    main()
