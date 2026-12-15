"""Couple phase mass and heat for two ideal R1 exhaust geometries."""
import json
import math

C = 299_792_458
G = 9.80665
SIGMA = 5.670374419e-8
CRUISE_BETA = .50
EXHAUST_BETA = .50  # Physical exhaust speed in the instantaneous ship frame.
AREA_M2 = 275.
HOT_K = 1200.
# Rounded direct sky fraction from the previous full-hull fit, not a new ray trace.
SKY_VIEW = .8257
CAPACITY_PER_AREA = .9 * SIGMA * SKY_VIEW * HOT_K**4
CAPACITY = CAPACITY_PER_AREA * AREA_M2
RADIATOR_T_PER_M2 = .010
ARRIVAL_NONRADIATOR_T = 100.
ARRIVAL_T = ARRIVAL_NONRADIATOR_T + AREA_M2 * RADIATOR_T_PER_M2
ALLOWANCE = 5e6
LOSS = .25e-6
ETA = math.atanh(CRUISE_BETA)
JET_GAMMA = 1 / math.sqrt(1 - EXHAUST_BETA**2)
JET_PER_T = .1 * G * 1000 * C * EXHAUST_BETA * JET_GAMMA / (JET_GAMMA+1)


def evaluate(cant_deg):
    axial_factor = math.cos(math.radians(cant_deg))
    axial_brake_beta = EXHAUST_BETA * axial_factor
    accel_ratio = math.exp(ETA / EXHAUST_BETA)
    brake_ratio = math.exp(ETA / axial_brake_beta)
    ratio = accel_ratio * brake_ratio
    coast_t = ARRIVAL_T * brake_ratio
    cases = {}
    for key, mass, jet_w_t in (
        ("departure", ARRIVAL_T * ratio, JET_PER_T),
        ("end_acceleration", coast_t, JET_PER_T),
        ("brake_onset", coast_t, JET_PER_T/axial_factor),
        ("brake_end", ARRIVAL_T, JET_PER_T/axial_factor),
    ):
        jet = jet_w_t * mass
        heat = ALLOWANCE + LOSS * jet
        cases[key] = dict(mass_t=mass, ideal_jet_TW=jet/1e12, heat_MW=heat/1e6,
                          margin_MW=(CAPACITY-heat)/1e6,
                          drive_loss_ceiling_ppm=1e6*(CAPACITY-ALLOWANCE)/jet)
    kg_effect = LOSS * JET_PER_T * ratio
    # In the area sensitivity only, added radiator mass is carried from departure.
    net_capacity_per_area = CAPACITY_PER_AREA - kg_effect * RADIATOR_T_PER_M2
    end_eta = EXHAUST_BETA * math.log(cases["departure"]["mass_t"]/coast_t)
    end_eta -= axial_brake_beta * math.log(coast_t/ARRIVAL_T)
    return dict(cant_deg=cant_deg, axial_brake_exhaust_beta=axial_brake_beta,
                accel_mass_ratio=accel_ratio, brake_mass_ratio=brake_ratio,
                departure_arrival_mass_ratio=ratio, arrival_rapidity=end_eta,
                max_arrival_nonradiator_mass_t=(CAPACITY-ALLOWANCE)/kg_effect
                    - RADIATOR_T_PER_M2*AREA_M2,
                min_area_m2_fixed_sky_at_1200_K=((ALLOWANCE+kg_effect*ARRIVAL_NONRADIATOR_T)
                    / net_capacity_per_area) if net_capacity_per_area > 0 else None,
                min_K_at_nominal_area=HOT_K*(cases["departure"]["heat_MW"]*1e6/CAPACITY)**.25,
                cases=cases)


def report():
    straight, canted = evaluate(0), evaluate(35)
    assert math.isclose(straight["departure_arrival_mass_ratio"], 9.)
    assert math.isclose(straight["cases"]["departure"]["heat_MW"], 23.2120225607)
    assert math.isclose(canted["brake_mass_ratio"], 3.82347, rel_tol=2e-6)
    assert math.isclose(canted["cases"]["brake_end"]["heat_MW"], 7.4703082613)
    for branch in (straight, canted):
        rows = branch["cases"]
        assert abs(branch["arrival_rapidity"]) < 1e-12
        assert rows["end_acceleration"]["mass_t"] == rows["brake_onset"]["mass_t"]
        assert min(rows, key=lambda x: rows[x]["margin_MW"]) == "departure"
    assert straight["cases"]["departure"]["margin_MW"] > 0
    assert canted["cases"]["departure"]["margin_MW"] < 0

    # Independent momentum check using almost-continuous equal log-mass steps.
    # Each finite step's rapidity tends to its axial exhaust beta times dm / m.
    for branch in (straight, canted):
        eta = 0.
        for sign, part, axial_beta in (
            (1, "accel_mass_ratio", EXHAUST_BETA),
            (-1, "brake_mass_ratio", branch["axial_brake_exhaust_beta"]),
        ):
            steps = 20_000
            discarded_fraction = -math.expm1(-math.log(branch[part])/steps)
            phase_eta = steps * math.atanh(axial_beta * discarded_fraction / (1-discarded_fraction))
            assert abs(phase_eta-ETA) < 3e-5
            eta += sign*phase_eta
        assert abs(eta) < 3e-5

    return dict(model="Ideal 0.50c physical exhaust; projected momentum and mass tracked per phase. No actual drive or installed radiator model.",
                bare_radiator_capacity_MW=CAPACITY/1e6,
                straight_control=straight, nose_forward=canted,
                beta_at_9x_mass_ratio_with_full_35deg_stop=math.tanh(
                    math.log(9)/(1/EXHAUST_BETA+1/canted["axial_brake_exhaust_beta"])))


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
