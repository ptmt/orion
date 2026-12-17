"""Non-flight capsule envelopes on the R5 assembled screen; Blender headless.

blender -b Orion-Integration-R1.blend -t 2 -P check_r5_reserve_pods.py -- output.json
"""
import json
import math
from pathlib import Path
import sys
import hashlib

sys.path.insert(0,str(Path(__file__).parent))
import check_r5_layout as r
e=r.e
X0,X1=26.2,51.2
AXIS_R=3.0031503378376296
FILL=.90
AREA=730.
NAMES=("control","full nominal","full with radial allowance","two opposite","four short/fore","four short/aft","four medium/fore","four medium/aft")

def capsule(name,a,b,rr,az,guard=0.):
    """X-axis convex capsule; guard inflates shell but leaves sphere centres."""
    n=48; half=12; ang=math.radians(az)
    center=e.rz(0,AXIS_R,ang)
    rr0=rr; rr+=guard
    vs=[center+e.rz(a-guard,0,0)]
    points=[(a+rr0, -math.pi/2+j*math.pi/(2*half)) for j in range(1,half+1)]
    points += [(b-rr0,j*math.pi/(2*half)) for j in range(half)]
    for x,phi in points:
        vs.extend(center+e.rz(x+rr*math.sin(phi),rr*math.cos(phi),i*math.tau/n) for i in range(n))
    vs.append(center+e.rz(b+guard,0,0))
    rings=len(points); fs=[]
    for i in range(n):
        j=(i+1)%n; fs.append((0,1+j,1+i))
        fs.append((len(vs)-1,1+(rings-1)*n+i,1+(rings-1)*n+j))
    for k in range(rings-1):
        for i in range(n):
            j=(i+1)%n; l=1+k*n; fs.append((l+i,l+j,l+j+n,l+i+n))
    return (name,vs,fs)

def bounds(row):
    return [(min(v[k] for v in row[1]),max(v[k] for v in row[1])) for k in range(3)]

def detailed_hits(pods,obs):
    obs=[(o,bounds(o),e.merged([o])) for o in obs if bounds(o)[0][1]>=X0-.2 and bounds(o)[0][0]<=X1+.2]
    result={}
    for p in pods:
        t=e.merged([p]); b=bounds(p)
        result[p[0]]=[o[0] for o,z,v in obs if all(lo<=bhi and blo<=hi for (lo,hi),(blo,bhi) in zip(z,b)) and t.overlap(v)]
    return result

def model():
    g=1/math.sqrt(1-.65**2); k=(g-1)/.50; ang=math.cos(math.radians(35))
    u=g*.65/(1+k); ar=math.atanh(.50); mb=112.45*math.exp(ar/(u*ang)); md=mb*math.exp(ar/u)
    per=(g-1)/(g*.65)*.980665*299792458*1e3/1e12
    return dict(departure_jet_TW=md*per,brake_jet_TW=mb*per/ang,brake_working_m3=(mb-112.45)/(1+k),
                brake_working_added_m3_per_retained_t=(mb/112.45-1)/(1+k))
def power(view):
    scale=AREA*.989*.90*e.SIGMA*1200**4/1e6/8*sum((1150/1200)**i for i in range(5))/5
    banks=[sum(sum(q)*scale for q in view[i::2]) for i in (0,1)]
    return dict(blade_direct_view_pct=[100*sum(q) for q in view],banks_MW=banks, all_MW=sum(banks), weak_bank_guarded_MW=.95*min(banks))

def main():
    m=model()
    cargo=r.cargo_pieces(r.c.stepped(r.c.geometry()))
    e.base=r.installed_proxies()
    blades=list(e.profiles(8,35,2.0,.55))
    cases=[(26.2,51.2,0.,[]),(26.2,51.2,1.00315,[0,1,2,3]),
           (26.25,51.15,.953,[0,1,2,3]),(26.25,51.15,.953,[0,2]),
           (26.25,41.25,.953,[0,1,2,3]),(36.15,51.15,.953,[0,1,2,3]),
           (26.25,46.25,.953,[0,1,2,3]),(31.15,51.15,.953,[0,1,2,3])]
    report={}
    for name,(a,b,rad,indices) in zip(NAMES,cases):
        def pods(guard):
            return [capsule(f"P{i+1}",a,b,rad,57.5+90*i,guard) for i in indices]
        p=pods(0.)
        cap=FILL*math.pi*rad**2*(b-a-2*rad/3) if p else 0
        remaining=(len(p)-1)*cap if p else 0
        trapped=m["brake_working_m3"]+cap*m["brake_working_added_m3_per_retained_t"]
        row=dict(x_m=[a,b],radius_m=rad,pod_count=len(p), fill=FILL,capacity_m3=cap*len(p),lost_available_m3=remaining,
                 isolated_required_m3=trapped, lost_margin_m3=remaining-m["brake_working_m3"], isolated_margin_m3=remaining-trapped)
        for label,guard in [('bare',0.),('guard50mm',.05)]:
            q=pods(guard)
            row[label]=dict(mesh_hits=detailed_hits(q,e.base+cargo+blades),
                            shadow_clearance_at_1deg_m=min((5-max(math.hypot(v.y,v.z)+v.x*e.TAN for v in o[1]) for o in q),default=None))
        # Two densities of deterministic samples. Pods remain opaque even when empty.
        for key,ng,nd in [('coarse',8,48),('fine',12,96)]:
            v=e.sky(blades+cargo+p,8,35,2.0,.55,5.0,ng,nd)
            metrics=power(v)
            metrics.update(departure_margin_at_illustrative_jet_ledger_MW=metrics['all_MW']-5-.25*m["departure_jet_TW"],
                     brake_one_bank_margin_at_illustrative_jet_ledger_MW=metrics['weak_bank_guarded_MW']-5-.25*m["brake_jet_TW"])
            row[key]=metrics
        report[name]=row
        print(name,round(cap*len(p),2),row['guard50mm'],row['fine'],flush=True)
    source=Path(e.bpy.data.filepath).read_bytes()
    blob=hashlib.sha1(b'blob '+str(len(source)).encode()+b'\0'+source).hexdigest()
    Path(sys.argv[sys.argv.index('--')+1]).write_text(json.dumps(dict(scene=e.S.name,source_git_blob=blob,model=m,cases=report),indent=2)+'\n')

if __name__=='__main__':
    main()
