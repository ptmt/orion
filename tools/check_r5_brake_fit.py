import json,math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import check_r1_expansion as e
from mathutils import Vector
houses=[row for row in e.base if row[0].startswith("Brake housing envelope /")]
hull=[row for row in e.base if not row[0].startswith("Brake housing envelope /")]
def test(dx,dr):
  out={}
  for n,v,f in houses:
    az=math.radians(float(n.split("/")[-1].strip().split()[0]))
    delta=Vector((dx,dr*math.cos(az),dr*math.sin(az)))
    vv=[p+delta for p in v]
    t=e.merged([(n,vv,f)])
    hits=[]
    for q,p,ff in hull:
      if max(o.x for o in p)<min(o.x for o in vv) or min(o.x for o in p)>max(o.x for o in vv):continue
      if t.overlap(e.merged([(q,p,ff)])):hits.append(q)
    out[n]={"hits":hits,"bounds":[[min(p[i] for p in vv),max(p[i] for p in vv)] for i in range(3)]}
  return out
d={"current":test(0,0),"radial":test(0,.70),"aft":test(1.50,0)}
Path(sys.argv[sys.argv.index("--")+1]).write_text(json.dumps(d,indent=2)+"\n")
print(d)
