"""First-pass Orion route exposure ledger: inputs at the hull, not damage or dose."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import random

C = 299792458.0
YEAR = 365.25 * 86400
LY = C * YEAR
G0 = 9.80665
MP = 1.67262192369e-27
MEV = 1.602176634e-13
A = .5 * G0
D = 4.37 * LY
AREA = math.pi * 4.1**2
PROTON_MEV = MP * C*C / MEV
PEAK_GAMMA = 1+A*D/(2*C*C)
HALF_SHIP = C/A * math.acosh(PEAK_GAMMA)
HALF_FRAME = C/A * math.sqrt(PEAK_GAMMA**2-1)

def path(ship_time):
    """Elapsed onboard seconds to distance, departure-frame seconds and speed."""
    t = min(ship_time, 2*HALF_SHIP-ship_time)
    eta = A*t/C
    x = C*C/A*(math.cosh(eta)-1)
    tf = C/A*math.sinh(eta)
    if ship_time > HALF_SHIP:
        return D-x, 2*HALF_FRAME-tf, math.tanh(eta)
    return x, tf, math.tanh(eta)

def energy_width(x):
    """Integral of gamma minus one with respect to distance, in metres."""
    k = A/(C*C)
    return k*x*x/2 if x <= D/2 else k*D*D/4-k*(D-x)**2/2

def tau_at_x(x):
    x = min(max(x,0),D)
    t = C/A*math.acosh(1+A*min(x,D-x)/(C*C))
    return t if x <= D/2 else 2*HALF_SHIP-t

def draw_events(mean, seed):
    """Synthetic Poisson arrivals at equal projected reference area and density."""
    if mean == 0:
        return []
    rng = random.Random(seed)
    here, events = 0.0, []
    while True:
        here += rng.expovariate(mean)
        if here >= 1:
            return events
        x = D*here
        events.append({"distance_fraction": here, "ship_years":tau_at_x(x)/YEAR,
                       "beta":path(tau_at_x(x))[2]})

def build(density, dust_fraction, period_months, rare_mean, seed):
    n = density * 1e6  # H nuclei per cubic metre, both neutral and ionized
    gas_density = n*MP*1.4  # illustrative helium correction by mass
    dust_density = gas_density*dust_fraction
    t_step=period_months*YEAR/12
    regular=[(i*t_step,"Periodic sample") for i in range(1,math.ceil(2*HALF_SHIP/t_step))
             if i*t_step<2*HALF_SHIP]
    markers=[(0,"Departure"),(tau_at_x(D/4),"First quarter distance"),
             (HALF_SHIP,"Start braking"),(tau_at_x(3*D/4),"Third quarter distance"),
             (2*HALF_SHIP,"End of nominal profile")]
    records=[]
    previous_x=0.0
    for tau,label in sorted(regular+markers):
        x,tf,beta=path(tau)
        ix = energy_width(x)
        dx = x-previous_x
        fraction=ix/energy_width(D) if dust_density else 0.0
        phase="acceleration" if tau<HALF_SHIP else "braking"
        records.append(dict(marker=label,phase=phase,ship_years=tau/YEAR,frame_years=tf/YEAR,
            distance_ly=x/LY,beta=beta,
            incident_H_MeV=A*min(x,D-x)/C**2*PROTON_MEV,
            interval_H_nuclei_m2=n*dx, interval_dust_kg_m2=dust_density*dx,
            interval_gas_incident_J_m2=gas_density*C*C*(ix-energy_width(previous_x)),
            interval_dust_incident_J_m2=dust_density*C*C*(ix-energy_width(previous_x)),
            H_nuclei_m2=n*x,dust_kg_m2=dust_density*x,
            gas_incident_J_m2=gas_density*C*C*ix,dust_incident_J_m2=dust_density*C*C*ix,
            dust_energy_fraction=fraction,
            nose_forward_nose_fraction=fraction,
            illustrative_wear_driver=min(1.0, fraction*(density/.2)*(dust_fraction/.01)),
            flip_case_nose_fraction=min(fraction,.5),
            flip_case_aft_fraction=max(0,fraction-.5)))
        previous_x=x
    def dist_at_energy(e):
        return min(D/2,e/PROTON_MEV*C*C/A)
    bins=[0,10,100,300,600,1200]
    spectrum=[{"lo_MeV":lo,"hi_MeV":hi,
               "H_nuclei_m2":2*n*(dist_at_energy(hi)-dist_at_energy(lo))}
              for lo,hi in zip(bins,bins[1:])]
    assert math.isclose(sum(b["H_nuclei_m2"] for b in spectrum),n*D,rel_tol=1e-12)
    assert math.isclose(records[-1]["dust_energy_fraction"],float(dust_density>0),abs_tol=1e-12)
    assert all(a["distance_ly"]<=b["distance_ly"] and a["dust_incident_J_m2"]<=b["dust_incident_J_m2"]
               for a,b in zip(records,records[1:]))
    assert math.isclose(sum(r["interval_H_nuclei_m2"] for r in records),n*D,rel_tol=1e-12)
    mean_energetic=1-(dist_at_energy(600)*2/D)
    return dict(
        inputs=dict(path_ly=D/LY,proper_acceleration_g=.5,H_density_cm3=density,
            gas_mass_per_H_proton_masses=1.4,dust_to_gas_mass_fraction=dust_fraction,
            ideal_nose_area_m2=AREA,period_ship_months=period_months),
        elapsed_ship_years=2*HALF_SHIP/YEAR,elapsed_departure_years=2*HALF_FRAME/YEAR,
        peak_beta=path(HALF_SHIP)[2],peak_H_MeV=(PEAK_GAMMA-1)*PROTON_MEV,
        peak_incident_gas_W_m2=gas_density*C**3*(PEAK_GAMMA-1)*math.sqrt(PEAK_GAMMA**2-1),
        peak_incident_dust_W_m2=dust_density*C**3*(PEAK_GAMMA-1)*math.sqrt(PEAK_GAMMA**2-1),
        reference_nose_swept_dust_kg=records[-1]["dust_kg_m2"]*AREA,
        central_half_distance_incident_energy_fraction=.75,
        fraction_H_nuclei_ge_600_MeV=max(0,mean_energetic),
        incident_H_spectrum=spectrum,
        rare_grain_sensitivity=dict(scope="Toy encounters, not penetrations or deaths",
            mean_per_reference_disk_per_trip=rare_mean,seed=seed,
            prob_at_least_one_encounter=-math.expm1(-rare_mean),
            example_event_times=draw_events(rare_mean,seed)),
        status=dict(hull_arrival=None,crew_at_departure=10,crew_at_arrival=None,
            crew_survival_probability=None,crew_dose_Gy=None,dose_equivalent_Sv=None,
            GCR_and_stellar_contributions=None),
        snapshots=records)

def fictional_crew(mean:float, hit_probability:float, survivors:int):
    # Shared-event story sensitivity; avoids treating people on one hull
    # as independent Bernoulli trials. Parameters are not estimated from physics.
    p=-math.expm1(-mean*hit_probability)
    return dict(scope="Fiction inputs only; no prediction of dose, hull arrival or casualties",
        chance_event_triggers_story_loss=hit_probability,
        survivors_after_any_trigger=survivors,
        probability_story_loss=p,
        probability_no_story_loss=1-p)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    p.add_argument("--density",type=float,default=.2,help="illustrative H nuclei/cm3")
    p.add_argument("--dust-to-gas",type=float,default=.01)
    p.add_argument("--period-months",type=float,default=3)
    p.add_argument("--rare-mean",type=float,default=1,help="fictional event mean, not inferred")
    p.add_argument("--seed",type=int,default=4)
    p.add_argument("--story-hit-prob",type=float,help="fiction only: loss trigger probability per toy encounter")
    p.add_argument("--story-survivors",type=int,help="fiction only: fixed survivors after at least one trigger (0–9)")
    a=p.parse_args()
    if (a.story_hit_prob is None) != (a.story_survivors is None):
        p.error("the two story options must be provided together")
    if a.story_hit_prob is not None and not (0 <= a.story_hit_prob <= 1 and 0 <= a.story_survivors <= 9):
        p.error("story probability or crew count out of range")
    if not all(map(math.isfinite,(a.density,a.dust_to_gas,a.period_months,a.rare_mean))) or not (
            0 <= a.density and 0 <= a.dust_to_gas <= 1 and .1 <= a.period_months <= 60 and 0 <= a.rare_mean <= 1000):
        p.error("inputs outside supported range")
    report=build(a.density,a.dust_to_gas,a.period_months,a.rare_mean,a.seed)
    report["fictional_crew_scenario"]=(None if a.story_hit_prob is None else
                                      fictional_crew(a.rare_mean,a.story_hit_prob,a.story_survivors))
    a.output.mkdir(parents=True,exist_ok=True)
    (a.output/"flight.json").write_text(json.dumps(report,indent=2)+"\n")
    with (a.output/"flight.csv").open("w",newline="") as f:
        rows=report["snapshots"]
        writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)

if __name__=="__main__":
    main()
