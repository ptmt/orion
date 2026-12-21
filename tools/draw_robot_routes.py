"""Vector review plate for the selected static service-corridor fixture."""
import json
from math import cos, sin, radians
from pathlib import Path

OUT = Path(__file__).resolve().parents[1]/"docs/evidence/mission"
g = json.loads((OUT/"robot-routes.json").read_text())
s = g["selected"]
c = g["trial_local_heads"]
if s is None:
    raise SystemExit("no selected corridor")
e = {r["id"]:r["xyz"] for r in s["edges"]}
out = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-labelledby="title description">
<title id="title">Orion robot service routing</title>
<desc id="description">Axial projection and radial section of two nose-side maintenance locks and the two routes to opposing habitat service handover points. Geometry trial, not installed rails.</desc>
<style>
text{font-family: ui-monospace,Menlo,Consolas,monospace;fill:#dce8f4;font-size:13px}
.head{font-size:30px;font-weight:bold}.label{font-size:15px;font-weight:bold}
.dim{fill:#8a9eb2}.panel{fill:#111d2b;stroke:#2c3e51}.ghost{fill:#263448;stroke:#59768c}
.route{fill:none;stroke:#6be0cf;stroke-width:3}.coil{fill:#eba86d}.lock{fill:#e2af62}
.target{fill:#ecf4ff;stroke:#0b1521;stroke-width:2}.grid{stroke:#3a4f64;stroke-dasharray:4 5}
.cam{fill:#a6beff;stroke:#111d2b;stroke-width:1}
</style>
<rect width="1200" height="630" fill="#0b1521"/>
<rect class="panel" x="30" y="106" width="704" height="442" rx="8"/>
<rect class="panel" x="752" y="106" width="418" height="442" rx="8"/>''']


def text(x,y,value,cls=""):
    out.append(f'<text x="{x}" y="{y}" class="{cls}">{value}</text>')


def stroke_poly(points,cls):
    p = " ".join(f"{x:.2f},{y:.2f}" for x,y in points)
    out.append(f'<polyline points="{p}" class="{cls}"/>')


def dot(x,y,r,cls):
    out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" class="{cls}"/>')


def axial(p):
    x,y,z = p
    return 77+x*15,327-y*14


def section(p):
    x,y,z = p
    return 960+y*17,329-z*17


text(30,53,"ORION / ROBOT SERVICE CORRIDORS","head")
text(32,79,"STATIC FIT TRIAL  ·  19.5 m SCREEN  ·  115 m HULL  ·  NO RAIL OR DOOR MODEL","dim")
text(49,135,"01  AXIAL PROJECTION (X–Y)","label")
text(771,135,f"02  SECTION AT x = {s['x_m']:.0f} m (Y–Z)","label")
for x in (0,10,20,30,40):
    a,_ = axial((x,0,0))
    out.append(f'<line x1="{a}" y1="173" x2="{a}" y2="481" class="grid"/>')
    text(a-6,500,str(x),"dim")
text(700,500,"m","dim")
out.append('<line x1="61" x2="709" y1="327" y2="327" class="grid"/>')
# Project the occupied space, not a fictional opaque shell over the paths.
out.append('<rect class="ghost" x="77" y="190.5" width="4" height="273"/>')
out.append('<path class="ghost" d="M81 309 H350 L384 315 H687 V339 H384 L350 345 H81 Z"/>')
out.append('<path class="ghost" d="M354 304 L384 244 H653 L684 304 V350 L653 410 H384 L354 350 Z"/>')
for label,sign in (("A",1),("B",-1)):
    bx,by=axial((10.9,sign*2.65,0))
    if sign<0:
        by=axial((0,-1.45,0))[1]
    out.append(f'<rect class="lock" x="{bx:.2f}" y="{by:.2f}" width="27" height="16.8" rx="2"/>')
    stroke_poly([axial(p) for p in e["feed-"+label]],"route")
    text(bx-57,by+12,"LOCK "+label)
    y=axial((0,sign*8,0))[1]
    text(337,y+(-10 if sign>0 else 21),"22.93 m to ring")
dot(960,329,6.185*17,"ghost")
for a in range(15,360,30):
    for r in (7.3,8.6):
        dot(*section((30,r*cos(radians(a)),r*sin(radians(a)))),3,"coil")
for k in ("A-P","P-B","B-Q","Q-A"):
    stroke_poly([section(p) for p in e[k]],"route")
for label,pt,tx,ty in (("A",(30,8,0),1108,333),("B",(30,-8,0),806,333),
                       ("P",(30,0,8),952,176),("Q",(30,0,-8),952,489)):
    dot(*section(pt),5,"target")
    text(tx,ty,label,"label")
if c:
    for h in c["heads"]:
        dot(*axial(h["position"]),3,"cam")
text(793,525,"P / Q: handover points, not doors","dim")
text(54,525,"Shutter/capture hardware and rails not represented.","dim")
stroke_poly([(34,581),(59,581)],"route")
text(68,586,"Checked centerline")
dot(299,581,4,"coil")
text(312,586,"Barrel winding")
dot(517,581,4,"cam")
text(530,586,"Trial camera")
text(800,586,"r = 8.00 m  ·  swept diameter = 0.80 m","dim")
out.append("</svg>")
(OUT/"robot-routes.svg").write_text("\n".join(out)+"\n")
