"""R5 warm radiator placement, deep-sky outward direct-only screen."""
import json,math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from check_r5_layout import e,cargo_pieces
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index("--")+1:]
data=json.loads(Path(args[1]).read_text())
obs=e.base+cargo_pieces(data["cargo"])+list(e.profiles(8,35,2.0,.55))+[e.shield(5.)]
def boxes(x0,x1,y,z,pad=0):
    for side in (-1,1):
        cy=side*y
        yield (f"cabin warm bank {side}",[Vector((x,yy,zz)) for yy in (cy-.05-pad,cy+.05+pad)
            for x,zz in ((x0-pad,-z-pad),(x1+pad,-z-pad),(x1+pad,z+pad),(x0-pad,z+pad))],e.BOX_FACES)
def run(y):
    x0,x1,z=11.65,18.15,1.43
    pairs=list(boxes(x0,x1,y,z))
    tree=e.merged(obs+pairs)
    out={}
    for pol in boxes(x0,x1,y,z,.05):
        tag,points,faces=pol;t=e.merged([pol]);hits=[]
        for n,v,f in obs:
            if max(p.x for p in v)<x0-.05 or min(p.x for p in v)>x1+.05:continue
            if t.overlap(e.merged([(n,v,f)])):hits.append(n)
        side=int(tag.split()[-1]); sky=0;N=18;K=96
        for i in range(N):
            for j in range(N):
                p=Vector((x0+(x1-x0)*(i+.5)/N,side*(y+.0505),z*(2*(j+.5)/N-1)))
                for k in range(K):
                    mu=math.sqrt((k+.5)/K)
                    a=math.tau*((k*.618033988749895+(i*N+j)*.381966011250105)%1)
                    dr=Vector((mu*math.cos(a),side*math.sqrt(1-mu*mu),mu*math.sin(a)))
                    sky+=tree.ray_cast(p,dr,120)[0] is None
        F=sky/(N*N*K)
        out[tag]=dict(hits=hits,sky_fraction=F,direct_at_285K_W=2*z*(x1-x0)*.9*e.SIGMA*285**4*F,
                    shadow_1deg_m=min(5-math.hypot(p.y,p.z)-p.x*e.TAN for p in points))
    return dict(y_m=y,area_each_m2=2*z*(x1-x0),banks=out)
r=[run(y) for y in (3.20,3.35,3.55)]
Path(args[0]).write_text(json.dumps(r,indent=2)+"\n")
print(r)
