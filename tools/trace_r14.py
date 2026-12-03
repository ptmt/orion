"""Orion R1.4: reverse a pair or drive its two loops oppositely.

R0 and compact geometry are unchanged. Each energized pair is evaluated
alone. Only the signs of the two filament currents change.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
import trace_r1 as r1
import compare_r12 as r12
import scan_r13 as r13

SIGNS={"same":(1.,1.),"reversed":(-1.,-1.),"opposed":(1.,-1.)}
HEADER={"broad":"pair beta species MAturn ray outcome object x_m y_m z_m",
        "local":"pair beta species MAturn heading_y_deg heading_z_deg rho_m phi_deg stratum outcome object x_m y_m z_m"}


def weighted(w, signs):
    a,b=w
    z=a[:,2]
    assert len(z)%2==0 and set(np.sign(z))=={-1,1}
    m=len(z)//2
    assert (z[:m]>0).all() and (z[m:]<0).all()
    assert np.allclose(a[:m,:2], a[m:,:2], atol=1e-6)
    assert np.allclose(a[:m,2],-a[m:,2],atol=1e-6)
    return a,b,np.where(z>0,signs[0],signs[1])


def field_test(w):
    a,b=w
    w1,w2=(a[a[:,2]>0],b[a[:,2]>0]),(a[a[:,2]<0],b[a[:,2]<0])
    x=np.array([[-32,3.8,1.],[0,2.4,-1.],[9,0,0],[22,0,0]],float)
    bp,bm=r1.field(x,w1),r1.field(x,w2)
    for s, signs in SIGNS.items():
        np.testing.assert_allclose(r1.field(x,weighted(w,signs)),signs[0]*bp+signs[1]*bm,
                                   rtol=1e-12,atol=1e-17)
    assert np.max(np.abs(r1.field(x,weighted(w,SIGNS["opposed"]))[2:,1:]))<1e-17


def trace(pair,w,bvh,labels,group,args,budget):
    ids, cases = zip(*group)
    out=r1.trace(pair,w,bvh,labels,args.step,args.start,sample=cases,
                 initialize=r12.initial_conditions,upstream=r12.UPSTREAM,after_origin=budget)
    return [(*k,*r[5:]) for k,r in zip(ids,out)]


def batches(pair,args,local,subset):
    if args.grid=="broad":
        for h in HEADINGS:
            batch = [((pair,*c[:4]), c) for c in r12.sample(h) if c[1]!="H0" and c[1]!="He0"]
            if subset is not None:
                batch=[(k,c) for k,c in batch if tuple(map(str,k)) in subset]
            if batch:
                yield batch,240
    else:
        batch=[]
        for k in sorted(local):
            p,be,sp,ma,hy,hz,rho,phi=k
            if p!=pair or sp=="He0":
                continue
            h=f"{hy:g},{hz:g}"
            r12.HEADINGS[h]=(hy,hz)
            th=math.radians(phi)
            c=(be,sp,ma,f"{h}:{rho:g},{phi:g}",rho*math.cos(th),rho*math.sin(th))
            row=(*k,local[k])
            if subset is None or tuple(map(str,k)) in subset:
                batch.append((row,c))
        for i in range(0,len(batch),192):
            yield batch[i:i+192],480


HEADINGS=tuple(r12.HEADINGS)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--layout",choices=("spaced","compact"),required=True)
    parser.add_argument("--variant",choices=SIGNS,required=True)
    parser.add_argument("--grid",choices=HEADER,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--evidence",type=Path,default=Path("docs/evidence/r12/checks.json"))
    parser.add_argument("--subset",type=Path)
    parser.add_argument("--step",type=float,default=.25)
    parser.add_argument("--start",type=float,default=-320.)
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    if not (0 < args.step <= .25 and args.start<r12.UPSTREAM):
        parser.error("Use step in (0,.25] and start upstream of −120 m")
    r12.self_test()
    local=r13.cases_from(json.loads(args.evidence.read_text())) if args.grid=="local" else {}
    subset=None if args.subset is None else {tuple(x) for x in json.loads(args.subset.read_text())}
    wires,bvh,labels=r12.geometry(args.layout)
    with args.output.open("w",newline="") as s:
        writer=csv.writer(s,lineterminator="\n")
        writer.writerow(HEADER[args.grid].split())
        for pair in "ABCD":
            field_test(wires[pair])
            w=weighted(wires[pair],SIGNS[args.variant])
            for group,budget in batches(pair,args,local,subset):
                writer.writerows(trace(pair,w,bvh,labels,group,args,budget))
                s.flush()
            print(pair,flush=True)


if __name__=="__main__":
    main()
