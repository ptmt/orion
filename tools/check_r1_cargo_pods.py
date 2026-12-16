"""R1 fixed-length cargo wedge screen. Geometry and storage volume only."""
import bisect
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT = Path(sys.argv[sys.argv.index("--") + 1])
RINGS = [(18.5, 1.06), (19.02, 2.10), (19.65, 2.78), (20.30, 3.00),
         (24.32, 3.00), (24.93, 2.78), (25.70, 1.35), (26.20, 0.90)]
XS = [x for x, _ in RINGS]
LO, HI = 18.65, 26.05
TAN = math.tan(math.radians(1))
SHIELD = 4.30
GEO_MARGIN = .10
PAD = .05
PACK = .80

def profile(x):
    i = max(0, min(len(RINGS)-2, bisect.bisect_right(XS, x)-1))
    a, r = RINGS[i]
    b, t = RINGS[i+1]
    return r + (t-r)*(x-a)/(b-a)

def outside(x):
    return SHIELD - GEO_MARGIN - x*TAN

def stations(a,b):
    return [a, *(x for x in XS if a < x < b), b]

def seg_volume(a,b,width,gap):
    def shell(x, y, f):
        r, s = f(x), f(y)
        return (y-x)*(r*r+r*s+s*s)/3
    return .5*math.radians(width)*sum(
        shell(x,y,outside)-shell(x,y,lambda q: profile(q)+gap)
        for x,y in zip(stations(a,b),stations(a,b)[1:]))

def piece(a,b,az,width,gap,pad):
    xs = stations(a-pad,b+pad)
    lo, hi = math.radians(az-width/2), math.radians(az+width/2)
    guard_ang = math.asin(pad/max(1e-3,min(profile(x)+gap-pad for x in xs)))
    lo -= guard_ang
    hi += guard_ang
    n = 48
    size = 2*(n+1)
    vv, ff = [], []
    for x in xs:
        for r in (profile(x)+gap-pad, outside(x)+pad):
            for i in range(n+1):
                theta = lo+(hi-lo)*i/n
                vv.append(Vector((x,r*math.cos(theta),r*math.sin(theta))))
    for j in range(len(xs)-1):
        p, q = j*size,(j+1)*size
        for k in (0,n+1):
            for i in range(n):
                u=p+k+i
                ff.append((u,u+1,u+size+1,u+size))
        for i in (0,n):
            ff.append((p+i,p+i+n+1,q+i+n+1,q+i))
    for p in (0,(len(xs)-1)*size):
        for i in range(n):
            ff.append((p+i,p+i+1,p+i+n+2,p+i+n+1))
    return BVHTree.FromPolygons(vv,ff), (xs[0],xs[-1],lo,hi)

def geometry():
    S = bpy.context.scene
    assert S.name.startswith("Orion / Integration R1")
    S.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    rows=[]
    for ob in S.objects:
        if ob.hide_render or ob.type not in {"MESH","CURVE","SURFACE","FONT"}:
            continue
        ev=ob.evaluated_get(dg)
        me=ev.to_mesh()
        if not me:
            continue
        me.calc_loop_triangles()
        p=[ev.matrix_world @ q.co for q in me.vertices]
        f=[tuple(q.vertices) for q in me.loop_triangles]
        ev.to_mesh_clear()
        if not p or not f:
            continue
        a,b=min(q.x for q in p),max(q.x for q in p)
        if a <= HI+PAD and b >= LO-PAD:
            rows.append((ob.name,a,b,p,BVHTree.FromPolygons(p,f,all_triangles=True)))
    return rows

def angular_inside(theta,lo,hi):
    return (theta-lo) % math.tau <= hi-lo

def collisions(tree,ext,rows,gap,pad):
    a,b,lo,hi=ext
    found=[]
    for name,l,h,points,body in rows:
        if l > b or h < a:
            continue
        if tree.overlap(body):
            found.append(name)
            continue
        if any(a <= x <= b and profile(x)+gap-pad <= math.hypot(y,z) <= outside(x)+pad
               and angular_inside(math.atan2(z,y),lo,hi) for x,y,z in points):
            found.append(name)
    return found

def candidate(rows,gap,width,phase,pad):
    # Explicit longitudinal seams: clear cells are independently counted.
    ns=30
    edges=[LO+(HI-LO)*j/ns for j in range(ns+1)]
    data=[]
    for i in range(4):
        az=45+90*i+phase
        pod=[]
        for a,b in zip(edges,edges[1:]):
            tree,ext=piece(a,b,az,width,gap,pad)
            vent=collisions(tree,ext,rows,gap,pad)
            pod.append(dict(x0=a,x1=b,volume=seg_volume(a,b,width,gap),hits=vent))
        data.append(dict(az_deg=az,segments=pod))
    clear=sum(x["volume"] for p in data for x in p["segments"] if not x["hits"])
    return dict(gap_m=gap,width_deg=width,phase_deg=phase,pad_m=pad,clear_gross_m3=clear,
                clear_effective_m3=clear*PACK,analytic_gross_m3=4*seg_volume(LO,HI,width,gap),pods=data)

def stepped(rows,width=60,phase=5):
    edges=[LO+(HI-LO)*j/30 for j in range(31)]
    data=[]
    for i in range(4):
        az=45+90*i+phase
        pod=[]
        for a,b in zip(edges,edges[1:]):
            failed=[]
            for j in range(28):
                g=round(.15+j*.05,2)
                if any(profile(x)+g+PAD>=outside(x) for x in stations(a-PAD,b+PAD)):
                    break
                tree,ext=piece(a,b,az,width,g,PAD)
                hits=collisions(tree,ext,rows,g,PAD)
                if not hits:
                    pod.append(dict(x0=a,x1=b,volume=seg_volume(a,b,width,g),gap_m=g,hits=[]))
                    break
                failed=hits
            else:
                g=None
            if len(pod)==0 or pod[-1]["x0"]!=a:
                pod.append(dict(x0=a,x1=b,volume=0.,gap_m=None,hits=failed))
        data.append(dict(az_deg=az,segments=pod))
    clear=sum(x["volume"] for p in data for x in p["segments"])
    return dict(width_deg=width,phase_deg=phase,pad_m=PAD,clear_gross_m3=clear,
                clear_effective_m3=clear*PACK,pods=data)

if __name__ == "__main__":
    rows=geometry()
    full=candidate(rows,.15,60,0,0.)
    cases=[candidate(rows,g,w,p,PAD) for g in (.15,.25,.35,.45) for w in (45,60) for p in (-5,0,5)]
    best=max(cases,key=lambda d:d["clear_effective_m3"])
    summary=[{k:v for k,v in c.items() if k!="pods"} for c in cases]
    data=dict(tested_render_visible_objects=len(rows),packing_factor=PACK,nominal=full,best=best,summary=summary,stepped=stepped(rows),
              no_claim="Surface/vertex clash screen only. Not a complete interference, usable cargo access, structure, thermal, impact or shielding test. Clearance is a cylindrical coordinate envelope, not a Euclidean distance solution.")
    OUT.write_text(json.dumps(data,indent=2)+"\n")
    print("pod result",full["clear_effective_m3"],{k:v for k,v in best.items() if k!="pods"})
