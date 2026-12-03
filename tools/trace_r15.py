"""Orion R1.5: intermediate loop currents on the matched R1.4 grids."""
import numpy as np
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import trace_r1 as r1
import trace_r14 as r14

PROFILES={"trim_plus":(1.,.5),"upper_only":(1.,0.),
          "trim_minus":(1.,-.5),"matched_same":(.75,.75)}
REFERENCE_FIELD=r1.field


def field(p, wires):
    """Same exact segment expression, with separate component arrays."""
    a,b=wires[:2]
    ux,uy,uz=(p[:,i,None]-a[None,:,i] for i in range(3))
    vx,vy,vz=(p[:,i,None]-b[None,:,i] for i in range(3))
    la=np.sqrt(ux*ux+uy*uy+uz*uz)
    lb=np.sqrt(vx*vx+vy*vy+vz*vz)
    ll=la*lb
    den=ll*(ll+(ux*vx+uy*vy+uz*vz))
    if np.any(den<=0):
        raise ValueError("Singular filament sample; rerun with a smaller step")
    f=(la+lb)/den
    if len(wires)==3:
        f*=wires[2]
    return 1e-7*np.column_stack(tuple(np.sum(f*k,axis=1) for k in
            (uy*vz-uz*vy,uz*vx-ux*vz,ux*vy-uy*vx)))


def parity(w):
    # Near the ship, near the wires without landing on a filament, and
    # upstream. Deterministic reference against the published evaluator.
    r14_test(w)
    rng=np.random.default_rng(42)
    points=np.vstack((rng.uniform([-10,-5,-5],[22,5,5],(128,3)),
                      rng.uniform([-1280,-50,-50],[-80,50,50],(32,3)),
                      w[0]+[.011,.023,.017]))
    for weights in r14.SIGNS.values():
        u=r14.weighted(w,weights)
        np.testing.assert_allclose(field(points,u),REFERENCE_FIELD(points,u),rtol=3e-10,atol=2e-17)


r14_test=r14.field_test
if __name__=="__main__":
    r14.SIGNS.update(PROFILES)
    r1.field=field
    r14.field_test=parity
    r14.main()
