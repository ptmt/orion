"""Whole-hull R5 geometric, store and radiator control; provisional, not hardware."""
import importlib.util
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector

def load(stem):
    p=Path(__file__).with_name(stem+'.py')
    spec=importlib.util.spec_from_file_location(stem,p)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
e=load("check_r1_expansion")
c=load("check_r1_cargo_pods");c.SHIELD=5.0
def pod_geom(row,a,b,az):
    n=48; vs=[]; fs=[]
    q=math.radians(az-30)
    for x in (a,b):
        for r in (c.profile(x)+row["gap_m"],c.outside(x)):
            vs.extend(e.rz(x,r,q+math.radians(60)*i/n) for i in range(n+1))
    stride=2*(n+1)
    for k in (0,n+1):
        for i in range(n):
            j=k+i;fs.append((j,j+1,j+stride+1,j+stride))
    for j in (0,n):fs.append((j,j+n+1,j+n+1+stride,j+stride))
    for k in (0,stride):
        for i in range(n):
            j=k+i;fs.append((j,j+1,j+n+2,j+n+1))
    return "R5 cargo cell",vs,fs
def cargo_pieces(cargo):
    cells=[]
    for pod in cargo["pods"]:
        for row in pod["segments"]:
            if row["gap_m"] is None:continue
            ee=c.stations(row["x0"],row["x1"])
            for a,b in zip(ee,ee[1:]):cells.append(pod_geom(row,a,b,pod["az_deg"]))
    return cells

def brake(center,x):
    margin=1e9
    for a in map(math.radians,(30,120,210,300)):
        p=e.rz(x,center,a);d=Vector((-math.cos(math.radians(35)),0,0))+e.rz(0,math.sin(math.radians(35)),a)
        v,_=e.cone(p,p+5*d,.25,.25+5*math.tan(math.radians(10)),384)
        for si in range(41):
            xs=-.20+si*.01
            for k in range(384):
                p0,p1=v[k],v[k+384]
                u=(xs-p0.x)/(p1.x-p0.x)
                if 0<=u<=1:
                    b=p0.lerp(p1,u);margin=min(margin,math.hypot(b.y,b.z)-5.)
    return margin
def installed_proxies():
    out=[]
    for n,v,f in e.base:
        if n.startswith("Brake housing envelope /"):
            az=math.radians(float(n.split("/")[-1].strip().split()[0]))
            v=[p+Vector((0,.7*math.cos(az),.7*math.sin(az))) for p in v]
        out.append((n,v,f))
    for side in (-1,1):
        cy=side*3.20
        v=[Vector((x,y,z)) for y in (cy-.05,cy+.05)
           for x,z in ((11.65,-1.43),(18.15,-1.43),(18.15,1.43),(11.65,1.43))]
        out.append(("R5 cabin warm bank proxy",v,e.BOX_FACES))
    return out

def thermal(blades,wide,area,geom):
    view=e.sky(blades+geom,8,35,2.0,wide,5.0,12,96)
    p=e.power(area,view,5.)
    r=1150/1200
    f=sum(r**i for i in range(5))/5
    dep=p["required_MW"];req=5+(dep-5)/(3*math.cos(math.radians(35)))
    factor=area*.989*.90*e.SIGMA*1200**4/1e6/8*f
    sums=[sum(q)*factor for q in view]
    ba,bb=sum(sums[0::2]),sum(sums[1::2])
    return dict(departure_MW=dep,brake_MW=req,rejection_MW=ba+bb,one_sector_out_MW=ba+bb-max(max(a) for a in view)*factor,
                bank_A_MW=ba,bank_B_MW=bb,per_blade_MW=sums,
                bank_plus_adjacent_margin_MW=.95*min(min(ba-sums[i] for i in (0,2,4,6)),min(bb-sums[i] for i in (1,3,5,7)))-req,
                bank_margin_MW=.95*min(ba,bb)-req)
if __name__ == '__main__':
    cargo=c.stepped(c.geometry())
    cells=cargo_pieces(cargo)
    e.base=installed_proxies()
    result=[]
    for grow in (.20,.45,.55,.70,.90):
        ble=list(e.profiles(8,35,2.0,grow))
        area=400*(3.275+grow-2.)
        col=e.overlap(list(e.profiles(8,35,2.0,grow,.05)))
        margins={str(deg):5-max(math.hypot(p.y,p.z)+p.x*math.tan(math.radians(deg)) for n,v,f in ble for p in v) for deg in (1,1.15,2)}
        row=dict(area_m2=area,root_m=2.,fore_outer_m=3.50+grow,aft_outer_m=3.05+grow,
                 margin=margins,guarded_visible_hits=col,with_cargo=thermal(ble,grow,area,cells))
        if grow==.20:row["no_cargo"]=thermal(ble,grow,area,[])
        result.append(row)
        print(row,flush=True)
    d=dict(cargo=cargo,brake_old_m=brake(3.70,2.25),brake_outboard_m=brake(4.40,2.25),brake_aft_m=brake(3.70,3.75),cases=result)
    Path(sys.argv[sys.argv.index("--")+1]).write_text(json.dumps(d,indent=2)+"\n")
