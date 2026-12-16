"""Two-sided first-hit and direct hot-plate checks in Orion Integration R1."""
from collections import Counter
import json
import math
from pathlib import Path
import random
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT = Path(sys.argv[sys.argv.index("--")+1])
S = bpy.context.scene
S.frame_set(1)
LEGACY = "--legacy-abc" in sys.argv
if LEGACY:
    prefixes = tuple(f"{a}{b} /" for a in "ABC" for b in ("", " upper", " lower"))
    for ob in S.objects:
        if ob.name.startswith(prefixes):
            ob.hide_render = False
            ob.hide_set(False)
    bpy.context.view_layer.update()
DG = bpy.context.evaluated_depsgraph_get()
SIGMA = 5.670374419e-8
EMISSIVITY = .90
COLD_K = 275.
HOT_K = 1253.
REFERENCE_W = 4050.
EARTH_COS = math.sqrt(1-(6371/6771)**2)
RECTS = {"wider": (12.,18.2,.75), "longer": (12.,19.3,.65)}


def model():
    v, f, labels, fitting = [], [], [], []
    for ob in S.objects:
        if ob.type not in {"MESH","CURVE","SURFACE","FONT"} or ob.hide_render:
            continue
        if ob.name.startswith("COOL | "):
            continue
        e = ob.evaluated_get(DG)
        mesh = e.to_mesh()
        mesh.calc_loop_triangles()
        points = [e.matrix_world @ q.co for q in mesh.vertices]
        faces = [tuple(t.vertices) for t in mesh.loop_triangles]
        e.to_mesh_clear()
        if not faces:
            continue
        x0, x1 = min(q.x for q in points), max(q.x for q in points)
        if x1 >= 11.8 and x0 <= 19.5:
            fitting.append((ob.name, points, faces))
        i = len(v)
        v.extend(points)
        f.extend(tuple(i+j for j in face) for face in faces)
        labels.extend([ob.name]*len(faces))
    assert len({n for n in labels if " / ceramic tile " in n}) == 64
    return BVHTree.FromPolygons(v, f, all_triangles=True), labels, fitting


TREE, NAMES, FIT = model()


def clip_triangle(seq, lo, hi):
    # Clip each triangle against the six faces of the cold-panel box.
    for k in range(3):
        for lim, sign in ((lo[k], 1), (hi[k], -1)):
            if not seq:
                return False
            new = []
            for a,b in zip(seq,seq[1:]+seq[:1]):
                da,db = sign*(a[k]-lim),sign*(b[k]-lim)
                if da >= 0:
                    new.append(a)
                if (da>=0)!=(db>=0):
                    new.append(a.lerp(b,da/(da-db)))
            seq = new
    return bool(seq)


def cross_box(rect, side, p):
    x0,x1,hw = rect
    low = (x0-p,-hw-p,side*3.165-.035-p)
    high = (x1+p,hw+p,side*3.165+.035+p)
    hits = []
    for name, pts, fs in FIT:
        if any(max(q[k] for q in pts) < low[k] or min(q[k] for q in pts) > high[k]
               for k in range(3)):
            continue
        if any(clip_triangle([pts[j] for j in f],low,high) for f in fs):
            hits.append(name)
    return sorted(hits)


def place(rect, side, inward, u, v):
    x0,x1,hw = rect
    return Vector((x0+(x1-x0)*u,(2*v-1)*hw,side*(3.1299 if inward else 3.2001)))


def opposing_hit(point,d,side,inward):
    if not inward:
        return None
    t = (-side*3.13-point.z)/d.z
    if t<=0:
        return None
    return t


def rays(rect, side, inward, n):
    x0,x1,hw = rect
    rng = random.Random(4013+side)
    counts = Counter()
    earth_sky = 0
    sz = side*(-1 if inward else 1)
    for _ in range(n):
        a,b,u,v = (rng.random() for j in range(4))
        pos = place(rect,side,inward,a,b)
        r, phi = math.sqrt(u),math.tau*v
        d = Vector((r*math.cos(phi),r*math.sin(phi),sz*math.sqrt(1-u)))
        t = opposing_hit(pos,d,side,inward)
        if t is not None:
            bpos = pos + t*d
            if not (x0<=bpos.x<=x1 and abs(bpos.y)<=hw):
                t = None
        _,_,i,_ = TREE.ray_cast(pos,d,t if t is not None else 1000)
        if i is None:
            counts["opposite cold panel" if t is not None else "sky"] += 1
            if not inward and d.y >= EARTH_COS:
                earth_sky += 1
        else:
            name = NAMES[i]
            if " / ceramic tile " in name:
                name = "hot plate"
            elif name.startswith(("H1 /","H2 /","H3 /","H4 /")):
                name = "hot hardware"
            else:
                name = "other hull"
            counts[name] += 1
    assert sum(counts.values())==n
    return dict(first_hits=dict(counts),samples=n,nadir_along_plus_y_sky_hits=earth_sky)


def hot_grid(nx, nr):
    # Target the actual emitting tile faces, not a few random near-threshold hits.
    for j in range(4):
        angle = math.radians(35+90*j)
        cr,sr = math.cos(angle),math.sin(angle)
        normal = Vector((0,-sr,cr))
        for k in range(16):
            x0 = 26.2+25*k/16+(.009 if k else 0)
            x1 = 26.2+25*(k+1)/16-(.009 if k<15 else 0)
            dx = (x1-x0)/nx
            for i in range(nx):
                x = x0+dx*(i+.5)
                dr = (3.50-.45*(x-26.2)/25-1.90)/nr
                for m in range(nr):
                    r = 1.90+dr*(m+.5)
                    yield Vector((x,r*cr,r*sr)),normal,dx*dr


def integrate(rect, side, ng, nx, nr):
    patches = list(hot_grid(nx,nr))
    free, visible, header = 0.,0.,0.
    for i in range(ng):
        for j in range(ng):
            p = place(rect,side,True,(i+.5)/ng,(j+.5)/ng)
            for c,n,a in patches:
                sign = 1 if n.dot(p-c)>0 else -1
                q = c+sign*.023*n
                delta = q-p
                dist = delta.length
                d = delta/dist
                cs, ch = -side*d.z, -sign*n.dot(d)
                if min(cs,ch)<=0:
                    continue
                weight = cs*ch*a/(math.pi*dist**2*ng**2)
                free += weight
                _,_,hit,_ = TREE.ray_cast(p,d,dist-0.00025)
                if hit is None:
                    visible += weight
                elif " / return manifold" in NAMES[hit]:
                    header += weight
    return dict(no_occluders=free,direct_hot_tile=visible,occluded_by_header=header)


def evaluate(rect,n=260_000):
    data = {}
    area = (rect[1]-rect[0])*2*rect[2]
    for side in (-1,1):
        data[str(side)] = dict(
            fit=cross_box(rect,side,0), fit_100mm=cross_box(rect,side,.10),
            outward=rays(rect,side,False,n),inward=rays(rect,side,True,n),
            paired=[integrate(rect,side,*res) for res in ((8,2,3),(12,4,5))])
    open_frac = sum(x["outward"]["first_hits"].get("sky",0)/n for x in data.values())
    earth_frac = sum(x["outward"]["nadir_along_plus_y_sky_hits"]/n for x in data.values())
    direct = area * open_frac * EMISSIVITY * SIGMA * COLD_K**4
    earth = area * earth_frac * EMISSIVITY * 240.
    heat_scale = area * EMISSIVITY**2 * SIGMA * (HOT_K**4-COLD_K**4)
    absorbed = [heat_scale*sum(x["paired"][i]["direct_hot_tile"] for x in data.values()) for i in range(2)]
    free = heat_scale*sum(x["paired"][-1]["no_occluders"] for x in data.values())
    assert all(x["outward"]["first_hits"].get("hot plate",0)==0 for x in data.values())
    assert 0<=earth<direct and 0<=absorbed[-1]<=free
    return dict(side=data,outward_area_m2=2*area,
                drive_off_deepsky_W=direct,drive_off_margin_W=direct-REFERENCE_W,
                hot_face_net_inward_W=absorbed, unobstructed_hot_face_net_W=free,
                hot_face_only_drive_on_margin_W=direct-REFERENCE_W-absorbed[-1],
                illustrative_eclipse_earth_IR_W=earth,
                illustrative_parking_margin_W=direct-REFERENCE_W-earth)


assert S.name.startswith("Orion / Integration R1")
OUT.write_text(json.dumps(dict(model="R1 visible geometry. Two cold boxes replace display plates; evaluate each face at its nominal plane. No temperature model for other hull, reflections, supports, or flight attitude.", legacy_abc_enabled=LEGACY, hot_face_K=HOT_K,cold_face_K=COLD_K, cold_reference_W=REFERENCE_W, data={k:evaluate(r) for k,r in RECTS.items()}),indent=2)+"\n")
