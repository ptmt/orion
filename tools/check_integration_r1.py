"""Recompute the bounded R1 thermal budget. No actual drive model."""
import json
import math

C = 299_792_458
G = 9.80665
SIGMA = 5.670374419e-8
beta = 0.50
exhaust = 0.50 * C
gamma_e = 1 / math.sqrt(1 - (exhaust / C)**2)
jet_w_per_t = 0.10 * G * 1000 * gamma_e * exhaust / (gamma_e + 1)
mass_ratio = math.exp(2 * C / exhaust * math.atanh(beta))
area = 275.
temperature = 1200.
sky_view = .8257  # Rounded fine-grid value from the prior full-hull study.
capacity = .9 * SIGMA * area * sky_view * temperature**4
radiator_t = .010 * area
retained_t = 100. + radiator_t
allowance = 5e6
loss = .25e-6
cant_factor = 1 / math.cos(math.radians(35))
assert math.isclose(mass_ratio, 9.0)
assert 23.99 < capacity / 1e6 < 24.06

cases = {}
for key, mass, multiplier in (
    ("departure", mass_ratio * retained_t, 1),
    ("end_acceleration", math.sqrt(mass_ratio) * retained_t, 1),
    ("brake_onset", math.sqrt(mass_ratio) * retained_t, cant_factor),
    ("brake_end", retained_t, cant_factor),
):
    jet = jet_w_per_t * mass * multiplier
    required = allowance + loss * jet
    cases[key] = dict(mass_t=mass, ideal_jet_TW=jet/1e12, heat_MW=required/1e6,
                      margin_MW=(capacity-required)/1e6,
                      drive_loss_ceiling_ppm=1e6*(capacity-allowance)/jet)
assert cases["departure"]["margin_MW"] < cases["brake_onset"]["margin_MW"]
jet_start = cases["departure"]["ideal_jet_TW"] * 1e12
print(json.dumps(dict(
    model="Ideal constant exhaust and prior full-hull direct sky fraction. No actual drive, radiator aging or coast heating model.",
    bare_radiator_capacity_MW=capacity/1e6,
    margin_with_5pct_lower_capacity_MW=(.95*capacity-allowance-loss*jet_start)/1e6,
    maximum_capacity_drop_pct=100*(capacity-allowance-loss*jet_start)/capacity,
    max_arrival_nonradiator_mass_t=(capacity-allowance)/(loss*jet_w_per_t*mass_ratio)-radiator_t,
    departure_min_K_at_half_ppm=temperature*((allowance+.5e-6*jet_start)/capacity)**.25,
    cases=cases), indent=2))
