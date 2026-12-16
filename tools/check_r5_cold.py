"""Two-sided first-hit and direct hot-plate checks in Orion Integration R1."""
from collections import Counter
import json
import math
from pathlib import Path
import random
import sys

import bpy
import json as _json
sys.path.insert(0,str(Path(__file__).parent))
from check_r5_layout import cargo_pieces
REFERENCE = Path(sys.argv[sys.argv.index("--")+2])
CARGO = cargo_pieces(_json.loads(REFERENCE.read_text())["cargo"])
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
HOT_K = 1200.
REFERENCE_W = 4050.
EARTH_COS = math.sqrt(1-(6371/6771)**2)
RECTS = {"wider": (12.,18.2,.75)}


X0,X1=26.2,51.2
BOX_FACES=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def cone(p,q,r0,r1,n=48):
    d=(q-p).normalized()
    u=d.cross(Vector((0,0,1))).normalized()
    v=d.cross(u)
    rings=[c+r*(math.cos(k*math.tau/n)*u+math.sin(k*math.tau/n)*v)
           for c,r in ((p,r0),(q,r1)) for k in range(n)]
    faces=[(k,(k+1)%n,(k+1)%n+n,k+n) for k in range(n)]
    return rings,faces+[tuple(reversed(range(n))),tuple(range(n,2*n))]

def rz(x,r,a,h=0):
    return Vector((x,r*math.cos(a)-h*math.sin(a),r*math.sin(a)+h*math.cos(a)))

def profiles(count,phi,inner,wide,grow=0):
    for j in range(count):
        a=math.radians(phi+360*j/count)
        v=[rz(x,r,a,h) for h in (-.023-grow,.023+grow)
           for x,r in ((X0-grow,inner-grow),(X1+grow,inner-grow),
                       (X1+grow,3.05+wide+grow),(X0-grow,3.50+wide+grow))]
        yield (f'plate {j+1}',v,BOX_FACES)
        for name,(r0,r1),rad in [('outer edge',(3.50+wide,3.05+wide),.035),
                                  ('inner header',(inner,inner),.055)]:
            v,f=cone(rz(X0-grow,r0,a),rz(X1+grow,r1,a),rad+grow,rad+grow,24)
            yield (f'{name} {j+1}',v,f)


def model():
    v, f, labels, fitting = [], [], [], []
    for ob in S.objects:
        if ob.type not in {"MESH","CURVE","SURFACE","FONT"} or ob.hide_render:
            continue
        if ob.name.startswith(("COOL | ","H1 /","H2 /","H3 /","H4 /")):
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
    for name, points, faces in profiles(8,35,2.0,.55):
        k=len(v)
        v.extend(points)
        f.extend(tuple(k+j for j in q) for q in faces)
        labels.extend([name]*len(faces))
    for side in (-1,1):
        cy=side*3.20
        points=[Vector((x,y,z)) for y in (cy-.05,cy+.05)
                for x,z in ((11.65,-1.43),(18.15,-1.43),(18.15,1.43),(11.65,1.43))]
        k=len(v);v.extend(points);f.extend(tuple(k+j for j in q) for q in BOX_FACES)
        labels.extend(["warm cabin panel proxy"]*len(BOX_FACES))
    for name, points, faces in CARGO:
        k=len(v);v.extend(points);f.extend(tuple(k+j for j in q) for q in faces);labels.extend([name]*len(faces))
    a=len(v)
    v.extend(Vector((0,5.0*math.cos(j*math.tau/192),5.0*math.sin(j*math.tau/192))) for j in range(192))
    f.append(tuple(range(a,a+192)))
    labels.append("10 m screen proxy")
    return BVHTree.FromPolygons(v, f, all_triangles=False), labels, fitting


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
            if name.startswith("plate "):
                name = "hot plate"
            elif name.startswith(("outer edge ","inner header ")):
                name = "hot hardware"
            else:
                name = "other hull"
            counts[name] += 1
    assert sum(counts.values())==n
    return dict(first_hits=dict(counts),samples=n,nadir_along_plus_y_sky_hits=earth_sky)


def hot_grid(nx, nr):
    # Target the actual emitting tile faces, not a few random near-threshold hits.
    for j in range(8):
        angle = math.radians(35+45*j)
        cr,sr = math.cos(angle),math.sin(angle)
        normal = Vector((0,-sr,cr))
        for k in range(16):
            x0 = 26.2+25*k/16+(.009 if k else 0)
            x1 = 26.2+25*(k+1)/16-(.009 if k<15 else 0)
            dx = (x1-x0)/nx
            for i in range(nx):
                x = x0+dx*(i+.5)
                dr = (4.05-.45*(x-26.2)/25-2.0)/nr
                for m in range(nr):
                    r = 2.0+dr*(m+.5)
                    yield Vector((x,r*cr,r*sr)),normal,dx*dr


def integrate(rect, side, ng, nx, nr, inward=True):
    patches = list(hot_grid(nx,nr))
    free, visible, header = 0.,0.,0.
    for i in range(ng):
        for j in range(ng):
            p = place(rect,side,inward,(i+.5)/ng,(j+.5)/ng)
            for c,n,a in patches:
                sign = 1 if n.dot(p-c)>0 else -1
                q = c+sign*.023*n
                delta = q-p
                dist = delta.length
                d = delta/dist
                cs, ch = (-1 if inward else 1)*side*d.z, -sign*n.dot(d)
                if min(cs,ch)<=0:
                    continue
                weight = cs*ch*a/(math.pi*dist**2*ng**2)
                free += weight
                _,_,hit,_ = TREE.ray_cast(p,d,dist-0.00025)
                if hit is None:
                    visible += weight
                elif NAMES[hit].startswith("inner header "):
                    header += weight
    return dict(no_occluders=free,direct_hot_tile=visible,occluded_by_header=header)


def evaluate(rect,n=260_000):
    data = {}
    area = (rect[1]-rect[0])*2*rect[2]
    for side in (-1,1):
        data[str(side)] = dict(
            fit=cross_box(rect,side,0), fit_100mm=cross_box(rect,side,.10),
            outward=rays(rect,side,False,n),inward=rays(rect,side,True,n),
            paired=[integrate(rect,side,*res) for res in ((8,2,3),(12,4,5))],
            paired_out=[integrate(rect,side,*res,inward=False) for res in ((8,2,3),(12,4,5))])
    open_frac = sum(x["outward"]["first_hits"].get("sky",0)/n for x in data.values())
    earth_frac = sum(x["outward"]["nadir_along_plus_y_sky_hits"]/n for x in data.values())
    direct = area * open_frac * EMISSIVITY * SIGMA * COLD_K**4
    earth = area * earth_frac * EMISSIVITY * 240.
    heat_scale = area * EMISSIVITY**2 * SIGMA * (HOT_K**4-COLD_K**4)
    absorbed = [heat_scale*sum(x["paired"][i]["direct_hot_tile"] for x in data.values()) for i in range(2)]
    absorbed_out = [heat_scale*sum(x['paired_out'][i]['direct_hot_tile'] for x in data.values()) for i in range(2)]
    free = heat_scale*sum(x["paired"][-1]["no_occluders"] for x in data.values())
    assert 0<=earth<direct and 0<=absorbed[-1]<=free
    return dict(side=data,outward_area_m2=2*area,
                drive_off_deepsky_W=direct,drive_off_margin_W=direct-REFERENCE_W,
                hot_face_net_inward_W=absorbed, hot_face_net_outward_W=absorbed_out, unobstructed_hot_face_net_W=free,
                hot_face_only_drive_on_margin_W=direct-REFERENCE_W-absorbed[-1]-absorbed_out[-1],
                illustrative_eclipse_earth_IR_W=earth,
                illustrative_parking_margin_W=direct-REFERENCE_W-earth)


assert S.name.startswith("Orion / Integration R1")
OUT.write_text(json.dumps(dict(model="R1 with eight continuous hot blade occluders and Ø10.0 m screen plus R5 cargo proxies. 1200 K uniform tile target is an upper control for assigned broad-face emission. No temperatures for headers, supports or other hull; no Sun, albedo or reflections.", legacy_abc_enabled=LEGACY, hot_face_K=HOT_K,cold_face_K=COLD_K, cold_reference_W=REFERENCE_W, data={k:evaluate(r) for k,r in RECTS.items()}),indent=2)+"\n")
