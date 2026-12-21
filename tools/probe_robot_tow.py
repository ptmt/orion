"""Sweep a telescoping recovery pair along the selected Blender corridors."""
from bisect import bisect_right
from itertools import accumulate
import json
from math import ceil
from pathlib import Path
import sys

from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from probe_robot_routes import (OUT, HEAD_RADIUS, SKIN_GUARD, STEP, basis, box,
                                guarded_clearance, layout, lock_views, route_scene,
                                service_heads)


def guides(locks):
    for lock in locks:
        x, az = lock["x_m"], lock["az_deg"]
        face = lock["inner_r_m"] + 1.2
        tangent = basis(az)[1]
        for sign in (-1, 1):
            name, vertices, faces = box(f"Guide {az}/{sign}", (x-.45, x+.45),
                                        (face, face+.55), az, .10)
            yield name, [v + sign*.55*tangent for v in vertices], faces


def corridor(edges, path):
    node = edges[path[0]]["a"]
    points = []
    for key in path:
        edge = edges[key]
        xyz = edge["xyz"]
        if node == edge["b"]:
            xyz = xyz[::-1]
            node = edge["a"]
        elif node == edge["a"]:
            node = edge["b"]
        else:
            raise ValueError(f"Disconnected path at {key}")
        if points and (points[-1]-Vector(xyz[0])).length > 1e-5:
            raise ValueError(f"Gap at {key}")
        points.extend(map(Vector, xyz[1:] if points else xyz))
    return points


def sweep(points, spacing, radius, scene):
    distances = list(accumulate(((b-a).length for a,b in zip(points, points[1:])),
                                initial=0.0))

    def at(s):
        i = min(len(points)-2, bisect_right(distances, s)-1)
        return points[i].lerp(points[i+1], (s-distances[i])/(distances[i+1]-distances[i]))

    # Each endpoint travels at unit speed in path distance. Every convex
    # combination on the connecting chord therefore moves at most half a
    # time step from its sampled position, independent of corner angle.
    travel = distances[-1]-spacing
    n = ceil(travel/STEP)
    step = travel/n
    mesh = shadow = separation = float("inf")
    for i in range(n):
        s = (i+.5)*step
        a, b = at(s), at(s+spacing)
        bound = guarded_clearance([a,b], scene)
        if bound["obstacle_radius_m"] < mesh:
            mesh = bound["obstacle_radius_m"]
            obstacle = bound["obstacle"]
            station = s
        shadow = min(shadow, bound["shadow_radius_m"])
        separation = min(separation, (b-a).length)
    gap = mesh-step/2-radius
    shade = shadow-step/2-radius-SKIN_GUARD
    pair = separation-step-2*radius
    return dict(spacing_m=spacing, mesh_margin_m=gap, shadow_margin_m=shade,
                pair_margin_m=pair, obstacle=obstacle, station_m=station,
                passes=min(gap,shade,pair) >= 0)


def main():
    data = json.loads((OUT/"robot-routes.json").read_text())
    selected = data["selected"]
    report, prev, locks, obstacles, _ = route_scene()
    obstacles.extend(guides(locks))
    heads = data["trial_local_heads"]["heads"]
    views = lock_views(service_heads(report,prev), locks, layout.tree(obstacles), heads)
    # Enclose each spherical local head in a cube for the sweep only.
    for i, head in enumerate(heads):
        x,y,z = head["position"]
        r = HEAD_RADIUS
        name, vertices, faces = box(f"Local head {i}", (x-r,x+r), (y-r,y+r), 0, 2*r)
        obstacles.append((name, [v+Vector((0,0,z)) for v in vertices], faces))
    scene = layout.tree(obstacles), [name for name,_,faces in obstacles for _ in faces]
    edges = {e["id"]:e for e in selected["edges"]}
    paths = sorted({tuple(path) for case in selected["single_cases"].values()
                    for path in case.values()})
    radius = data["assumed_physical_radius_m"] + data["motion_guard_m"]
    rows = [dict(path=path, **sweep(corridor(edges,path), spacing, radius, scene))
            for spacing in (1.0,1.3,1.8) for path in paths]
    result = dict(radius_m=radius, step_m=STEP, lock_views=views, trials=rows)
    (OUT/"robot-tow.json").write_text(json.dumps(result, indent=2)+"\n")


if __name__ == "__main__":
    main()
