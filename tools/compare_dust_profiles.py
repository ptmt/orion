"""Uniform-medium Orion exposure by flight phase; no interaction or damage model."""
from __future__ import annotations

import json
import math

from simulate_dust_flight import C, D, G0, LY, MP, PROTON_MEV, YEAR

N_H = 0.20e6
DUST = N_H * MP * 1.4 * 0.01
# Half-open intervals [lo, hi); None is an explicit overflow.
EDGES = (0, 10, 100, 300, 600, 1200, 1250, None)
CASES = (
    ("nominal", 0.50, 0.50, 0.90),
    ("planned_reduced_brake", 0.50, 0.25, 0.90),
    ("capped_0p60g", 0.60, 0.60, 0.90),
    ("capped_1p00g", 1.00, 1.00, 0.90),
)


def close(x, y):
    return math.isclose(x, y, rel_tol=1e-12, abs_tol=1e-9)


def spectrum(length, e_peak, is_coast):
    result = []
    for lo, hi in zip(EDGES, EDGES[1:]):
        if is_coast:
            fraction = float(e_peak >= lo and (hi is None or e_peak < hi))
        else:
            top = e_peak if hi is None else min(hi, e_peak)
            fraction = max(0, top - lo) / e_peak
        result.append(dict(lo_MeV=lo, hi_MeV=hi, H_nuclei_m2=N_H*length*fraction))
    assert close(sum(b["H_nuclei_m2"] for b in result), N_H*length)
    return result


def compare(name, a_g, b_g, cap):
    a, b = a_g*G0, b_g*G0
    harmonic = 1/a + 1/b
    cap_gamma = 1/math.sqrt(1-cap**2)
    peak = min(cap_gamma, 1+D/(C*C*harmonic))
    eta = math.acosh(peak)
    beta = math.tanh(eta)
    length_a, length_b = [C*C*(peak-1)/v for v in (a, b)]
    coast = max(0.0, D-length_a-length_b) if peak == cap_gamma else 0.0
    e_peak = (peak-1)*PROTON_MEV
    phases = []
    x, tau, frame, dust = 0.0, 0.0, 0.0, 0.0
    snapshots = [dict(marker="departure", ship_years=0.0, frame_years=0.0,
                      distance_ly=0.0, beta=0.0, dust_incident_J_m2=0.0,
                      H_nuclei_m2=0.0, dust_incident_W_m2=0.0)]
    k = 1  # 3 onboard months per increment
    for kind, length, acc in (
        ("acceleration", length_a, a), ("coast", coast, 0.0), ("braking", length_b, -b)
    ):
        if not length:
            continue
        initial_eta = 0.0 if kind == "acceleration" else eta
        dt = C*eta/abs(acc) if acc else length/(C*math.sinh(eta))

        def sample(t, marker):
            here = max(0.0, initial_eta + acc*t/C)
            if acc:
                dx = C*C/acc*(math.cosh(here)-math.cosh(initial_eta))
                df = C/acc*(math.sinh(here)-math.sinh(initial_eta))
                de = DUST*C*C*dx*(math.cosh(here)+math.cosh(initial_eta)-2)/2
            else:
                dx, df = C*math.sinh(eta)*t, peak*t
                de = DUST*C*C*dx*(peak-1)
            return dict(marker=marker, ship_years=(tau+t)/YEAR,
                        frame_years=(frame+df)/YEAR, distance_ly=(x+dx)/LY,
                        beta=math.tanh(here), dust_incident_J_m2=dust+de,
                        H_nuclei_m2=N_H*(x+dx),
                        dust_incident_W_m2=DUST*C**3*(math.cosh(here)-1)*math.sinh(here))

        while k*YEAR/4 < tau+dt-1e-6:
            snapshots.append(sample(k*YEAR/4-tau, "quarterly"))
            k += 1
        end = sample(dt, "end_"+kind)
        if abs(k*YEAR/4-tau-dt) < 1e-6:
            k += 1
        snapshots.append(end)
        phase_dust = DUST*C*C*(peak-1)*length*(1.0 if not acc else 0.5)
        assert close(end["dust_incident_J_m2"]-dust, phase_dust)
        phases.append(dict(phase=kind, distance_ly=length/LY,
                           dust_incident_J_m2=phase_dust,
                           H_nuclei_m2=N_H*length,
                           H_spectrum=spectrum(length, e_peak, not acc)))
        x += length
        tau += dt
        frame = end["frame_years"]*YEAR
        dust += phase_dust
    assert close(x, D)
    assert close(sum(p["H_nuclei_m2"] for p in phases), N_H*D)
    assert close(snapshots[-1]["dust_incident_J_m2"], dust)
    assert close(snapshots[-1]["beta"], 0)
    assert all(v["distance_ly"] >= u["distance_ly"] and
               v["dust_incident_J_m2"] >= u["dust_incident_J_m2"]
               for u, v in zip(snapshots, snapshots[1:]))
    brake_dust = phases[-1]["dust_incident_J_m2"]
    return dict(name=name, acceleration_g=a_g, braking_g=b_g, speed_cap_c=cap,
                peak_beta=beta, peak_H_MeV=e_peak, dust_incident_J_m2=dust,
                peak_incident_dust_W_m2=DUST*C**3*(peak-1)*math.sinh(eta),
                reference_dust_kg_m2=DUST*D,
                phase_ledgers=phases, snapshots=snapshots,
                aft_dust_if_flip_at_brake_J_m2=brake_dust,
                aft_dust_if_flip_before_coast_J_m2=dust-phases[0]["dust_incident_J_m2"])


if __name__ == "__main__":
    print(json.dumps(dict(H_density_cm3=N_H/1e6, dust_to_gas_fraction=.01,
                          dust_is_incident_only=True, profiles=[compare(*c) for c in CASES]),
                     indent=2, allow_nan=False))
