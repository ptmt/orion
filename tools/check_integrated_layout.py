"""Orion: direct-sky and first-order heat budgets for a free-standing layout screen."""
from math import cos, sin, tan, radians, atan, pi, sqrt, hypot
import json

X0, X1, INNER, OUT0, OUT1 = 26.2, 51.2, 1.55, 3.50, 3.05
REAR_X = 58.0
ALPHA, GUARD = radians(1), .10
SIGMA, EPS, AREAL_MASS = 5.670374419e-8, .90, 10.0
# Uniform opaque coaxial occluders, not Blender hull meshes.
CORES = [(10.5, 18.5, 1.1), (18.5, 26.2, 3.0), (26.2, 53.0, 1.4), (53., 57., 1.5)]
BETA = .5
JET_PER_ARRIVAL_T = 9 * 1000 * .1 * 9.80665 * 299792458 * (1-sqrt(1-BETA**2))/BETA
OTHER_MW = 5.0  # an unallocated hot-loop sensitivity, not a component estimate
LOSS_PPM = .25

def outer(x, shift):
    return OUT0 + (OUT1-OUT0)*(x-X0)/(X1-X0)+shift

def cylinder_hit(x, y, z, u, v, w, lo, hi, r):
    # Intersect open forward-ray interval with axial slab and infinite cylinder.
    qa = v*v+w*w
    qb = y*v+z*w
    qc = y*y+z*z-r*r
    if abs(u) < 1e-14:
        if not lo < x < hi:
            return False
        tl, th = 0., float('inf')
    else:
        tl, th = sorted(((lo-x)/u, (hi-x)/u))
    if qa < 1e-14:
        return qc < 0 and th > max(1e-6, tl)
    disc = qb*qb-qa*qc
    if disc < 0:
        return False
    root = sqrt(disc)
    return min(th,(-qb+root)/qa) > max(1e-6,tl,(-qb-root)/qa)

def direct_sky(n, radius, shift, nx, nr, rays, rear):
    # Symmetry: sample a representative blade face. Both sides are identical.
    # Uniform samples in x weighted by local blade width; hemisphere is cosine weighted.
    sides = [(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(1,n)]
    directions = []
    for k in range(rays):
        r = sqrt((k+.5)/rays)
        angle = k*pi*(3-sqrt(5))
        directions.append((r*cos(angle),r*sin(angle),sqrt(1-r*r)))
    escaped = total = 0.
    for i in range(nx):
        x = X0+(X1-X0)*(i+.5)/nx
        width = outer(x,shift)-INNER
        for j in range(nr):
            y = INNER+width*(j+.5)/nr
            for u,v,w in directions:
                total += width
                if u < 0:
                    t=-x/u
                    if hypot(y+t*v,t*w) <= radius:
                        continue
                if rear and u > 0:
                    t=(REAR_X-x)/u
                    if hypot(y+t*v,t*w) <= rear:
                        continue
                if any(cylinder_hit(x,y,0,u,v,w,*core) for core in CORES):
                    continue
                for cs,sn in sides:
                    den = -sn*v+cs*w
                    if abs(den) < 1e-14:
                        continue
                    t = sn*y/den
                    xx = x+t*u
                    if t > 1e-6 and X0 <= xx <= X1 and INNER <= cs*(y+t*v)+sn*t*w <= outer(xx,shift):
                        break
                else:
                    escaped += width
    return escaped/total

def study(n, diameter, shift, flip=False):
    R=diameter/2
    A=n*2*(X1-X0)*((OUT0+OUT1)/2+shift-INNER)
    shadow=R-max(outer(x,shift)+x*tan(ALPHA) for x in (X0,X1))
    # Charge the larger full-coverage disk at diagnostic 20 g/cm², not a shield requirement.
    added_shield=(pi*(R*R-4.1**2))*.2
    rear = max(outer(x,shift)+(REAR_X-x)*tan(ALPHA) for x in (X0,X1))+GUARD if flip else 0.
    added_shield += pi*rear**2*.2
    mass=100+AREAL_MASS*A/1000+added_shield
    f=direct_sky(n,R,shift,20,10,384,rear)
    check=direct_sky(n,R,shift,10,6,192,rear)
    assert abs(f-check)<.015
    assert shadow>=GUARD and mass>100
    rows={}
    for T in (900,1200):
        sky_mw=A*f*EPS*SIGMA*T**4/1e6
        per_ppm_mw=1e-12*JET_PER_ARRIVAL_T*mass
        rows[T]={'direct_mw':sky_mw,'loss_limit_ppm_with_allowance':(sky_mw-OTHER_MW)/per_ppm_mw,
                 'test_margin_mw':sky_mw-OTHER_MW-LOSS_PPM*per_ppm_mw}
    return {'fins':n,'disk_m':diameter,'rear_disk_m':2*rear,'emit_m2':A,'clearance_m':shadow,
            'sky':f,'sky_coarse':check,'added_disk_t':added_shield,'arrival_t':mass,
            'start_thrust_kN':9*mass*.1*9.80665,'brake_start_thrust_kN':3*mass*.1*9.80665,
            'net_direct':rows}

if __name__=='__main__':
    data=[study(2,8.2,0), study(4,8.2,0), study(4,9.39,.595), study(4,8.2,0,flip=True)]
    # Opposite axial incidence exposes this aft radiator: rear core is far too narrow.
    assert OUT1 > CORES[-1][2]
    print(json.dumps(data,indent=2,allow_nan=False))
