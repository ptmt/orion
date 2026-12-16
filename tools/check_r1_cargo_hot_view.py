"""Hot-bank sky-view sensitivity for hypothetical aft cargo pockets."""
import importlib.util
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector

args=sys.argv[sys.argv.index("--")+1:]
out=Path(args[0])
exp_path=Path(args[1]) if len(args)>1 else Path(__file__).with_name("check_r1_expansion.py")
spec=importlib.util.spec_from_file_location("orion_expansion",exp_path)
e=importlib.util.module_from_spec(spec);spec.loader.exec_module(e)
shoulders_path=Path(args[2]) if len(args)>2 else None

def wedge(name,a,b,center,width,r1,r2):
    vs,fs=[],[]
    n=24
    for x in (a,b):
        for r in (r1(x) if callable(r1) else r1,r2(x) if callable(r2) else r2):
            for i in range(n+1):
                q=math.radians(center-width/2+width*i/n)
                vs.append(Vector((x,r*math.cos(q),r*math.sin(q))))
    z=2*(n+1)
    for k in (0,n+1):
        for i in range(n):fs.append((k+i,k+i+1,k+i+z+1,k+i+z))
    for i in (0,n):fs.append((i,i+n+1,z+i+n+1,z+i))
    for j in (0,z):
        for i in range(n):fs.append((j+i,j+i+1,j+i+n+2,j+i+n+1))
    return name,vs,fs

hot=list(e.profiles(8,35,2.0,.2))
factor=590*.989*.90*e.SIGMA*1200**4/1e6/8
t=1150/1200
gradient=sum(t**i for i in range(5))/5
unit_jet=92.84412332065541e12/102.75
demand=5+(e.power(590,[[.5]]*8,4.3)["required_MW"]-5)/(3*math.cos(math.radians(35)))
def metrics(label,objects):
    sectors=e.sky(hot+objects,8,35,2.0,.2,4.3,12,96)
    blades=[sum(a)*factor*gradient for a in sectors]
    ba,bb=sum(blades[0::2]),sum(blades[1::2])
    return dict(case=label,bank_A_MW=ba,bank_B_MW=bb,derated_weaker_MW=.95*min(ba,bb),
                brake_required_MW=demand,margin_MW=.95*min(ba,bb)-demand)
res=[metrics("no cargo",[])]
for phase in (57.5,102.5):
    for length in (3.2,10.3):
        objects=[wedge(f"aft pocket {i}",29,29+length,phase+90*i,25,2.20,3.30) for i in range(4)]
        m=metrics(f"aft phase {phase}, length {length}",objects)
        m["effective_m3"]=.8*4*math.radians(25)/2*(3.3**2-2.2**2)*length
        m["minimum_1deg_shadow_m"]=min(4.3-math.hypot(p.y,p.z)-p.x*e.TAN for _,vs,_ in objects for p in vs)
        m["nominal_surface_hits"]=e.overlap(objects)
        res.append(m)
if shoulders_path:
    ss=json.loads(shoulders_path.read_text())["stepped"]
    cfile=Path(__file__).with_name("check_r1_cargo_pods.py")
    c_spec=importlib.util.spec_from_file_location("orion_cargo",cfile)
    c=importlib.util.module_from_spec(c_spec);c_spec.loader.exec_module(c)
    mid=[]
    for pod in ss["pods"]:
        for s in pod["segments"]:
            if s["gap_m"] is None:continue
            for a,b in zip(c.stations(s["x0"],s["x1"]),c.stations(s["x0"],s["x1"])[1:]):
                mid.append(wedge("cropped shoulder store",a,b,pod["az_deg"],ss["width_deg"],
                            lambda x: c.profile(x)+s["gap_m"],c.outside))
    res.append(metrics("stepped midship cargo only",mid))
    for length in (3.2,10.3):
        objects=[wedge(f"aft pocket {i}",29,29+length,102.5+90*i,25,2.2,3.3) for i in range(4)]
        res.append(metrics(f"midship plus aft {length}",mid+objects))
out.write_text(json.dumps(res,indent=2)+"\n")
print(res)
