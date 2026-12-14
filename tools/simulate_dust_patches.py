"""Equal-column patch sensitivity for the Orion dust-flight ledger."""
import argparse
import csv
import json
import math
from pathlib import Path
import simulate_dust_flight as f

PROFILES = {
    "uniform": ((0,1,.20),),
    "before_braking": ((0,.30,.15),(.30,.50,.40),(.50,1,.15)),
    "after_braking": ((0,.50,.15),(.50,.70,.40),(.70,1,.15)),
}
BINS=(0,10,100,300,600,1200)

def integrate(profile,start,stop,energy=False):
    """Integral of H/cm3 over distance (or over energy-width)."""
    total=0.0
    for a,b,n in profile:
        lo,hi=max(a,start)*f.D,min(b,stop)*f.D
        if lo<hi:
            total+=n*(f.energy_width(hi)-f.energy_width(lo) if energy else hi-lo)
    return total

def field_bin(profile,start,stop,lo,hi):
    def front(E):
        return min(.5,E/f.PROTON_MEV*f.C**2/f.A/f.D)
    a,b=front(lo),front(hi)
    return 1e6*sum(integrate(profile,max(start,x),min(stop,y)) for x,y in ((a,b),(1-b,1-a)))

def incident(profile,start,stop):
    energy=f.C*f.C*1e6*f.MP*1.4*integrate(profile,start,stop,True)
    h=1e6*integrate(profile,start,stop)
    return dict(H_nuclei_m2=h,dust_kg_m2=h*f.MP*1.4*.01,
        gas_incident_J_m2=energy,dust_incident_J_m2=energy*.01,
        incoming_H_bins=[dict(lo_MeV=a,hi_MeV=b,H_nuclei_m2=field_bin(profile,start,stop,a,b))
                         for a,b in zip(BINS,BINS[1:])])

def sample(name,profile):
    duration=2*f.HALF_SHIP
    t={0.0,duration,f.HALF_SHIP}
    t.update(i*f.YEAR/4 for i in range(1,math.ceil(duration/(f.YEAR/4))))
    boundaries=sorted({b for a,b,n in profile if 0<b<1})
    t.update(f.tau_at_x(b*f.D) for b in boundaries)
    rows=[]
    for tau in sorted(t):
        x=f.path(tau)[0]/f.D
        fore=incident(profile,0,min(x,.5))
        aft=incident(profile,.5,max(x,.5))
        axial=incident(profile,0,x)
        rows.append(dict(profile=name,ship_years=tau/f.YEAR,distance_fraction=x,
                    patch_boundary=any(math.isclose(x,b,abs_tol=1e-12) for b in boundaries),
                    brake_start=tau==f.HALF_SHIP,
                    flip_fore_dust_J_m2=fore["dust_incident_J_m2"],
                    flip_aft_dust_J_m2=aft["dust_incident_J_m2"],
                    nose_forward_fore_dust_J_m2=axial["dust_incident_J_m2"],
                    nose_forward_aft_dust_J_m2=0))
    whole=incident(profile,0,1)
    fore=incident(profile,0,.5)
    aft=incident(profile,.5,1)
    for r in (whole,fore,aft):
        assert math.isclose(sum(b["H_nuclei_m2"] for b in r["incoming_H_bins"]),r["H_nuclei_m2"],rel_tol=1e-12)
    assert math.isclose(fore["dust_incident_J_m2"]+aft["dust_incident_J_m2"],whole["dust_incident_J_m2"],rel_tol=1e-12)
    return dict(profile=name,density_intervals=profile,whole=whole,
                flip=dict(fore=fore,aft=aft),
                nose_forward=dict(fore=whole,aft=incident(profile,1,1)),
                aft_dust_energy_share=aft["dust_incident_J_m2"]/whole["dust_incident_J_m2"],
                aft_H_above_600_MeV_share=aft["incoming_H_bins"][-1]["H_nuclei_m2"]/
                     whole["incoming_H_bins"][-1]["H_nuclei_m2"],snapshots=rows)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    p=parser.parse_args().output
    p.mkdir(parents=True,exist_ok=True)
    data={name:sample(name,profile) for name,profile in PROFILES.items()}
    uniform,early,late=(data[k] for k in PROFILES)
    baseline=f.build(.2,.01,3,1,4)["snapshots"][-1]
    assert math.isclose(uniform["whole"]["dust_incident_J_m2"],baseline["dust_incident_J_m2"])
    assert math.isclose(uniform["aft_dust_energy_share"],.5)
    assert math.isclose(early["aft_dust_energy_share"]+late["aft_dust_energy_share"],1)
    for r in data.values():
        assert math.isclose(r["whole"]["dust_kg_m2"],uniform["whole"]["dust_kg_m2"])
        assert math.isclose(r["nose_forward"]["aft"]["dust_incident_J_m2"],0)
    assert math.isclose(early["whole"]["dust_incident_J_m2"],late["whole"]["dust_incident_J_m2"])
    (p/"patches.json").write_text(json.dumps(data,indent=2)+"\n")
    with (p/"patches.csv").open("w",newline="") as out:
        rows=[row for r in data.values() for row in r["snapshots"]]
        w=csv.DictWriter(out,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)

if __name__=="__main__":
    main()
