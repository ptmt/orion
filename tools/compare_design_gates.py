"""Orion design-gate sensitivity: mission, ideal exhaust and hot-wing ceiling."""
import json
import math

from simulate_dust_flight import C, D, G0, YEAR, AREA, MP

HOT_AREA = 141.57  # m², both emitting faces in Layout A
HOT_K = 600.0
EMISSIVITY = 0.9
SIGMA = 5.670374419e-8
DUST_RATIO = .01
GAS_DENSITY = .20e6*MP*1.4
TEST_WASTE_TO_JET = .001  # scaling probe, not an engine efficiency


def case(g):
    a = g*G0
    peak_gamma = 1+a*D/(2*C*C)
    eta = math.acosh(peak_gamma)
    force = 1000*a  # N per instantaneous metric tonne
    rad_flux = EMISSIVITY*SIGMA*HOT_K**4
    wing_ceiling = HOT_AREA*rad_flux
    rows = []
    for beta_e in (.10,.50):
        gamma_e = 1/math.sqrt(1-beta_e**2)
        jet_power = force*C*gamma_e*beta_e/(gamma_e+1)
        # One collimated stream carries all discarded mass-energy.
        # With dM=-gamma_e*dm and M*c*deta=gamma_e*dm*beta_e*c,
        # integrate over the absolute rapidity changes for both burns.
        ideal_mass_ratio = math.exp(2*eta/beta_e)
        rows.append(dict(exhaust_beta=beta_e, jet_W_per_t=jet_power,
                         test_heat_W_per_t=jet_power*TEST_WASTE_TO_JET,
                         test_emitting_m2_per_t=jet_power*TEST_WASTE_TO_JET/rad_flux,
                         wing_only_waste_to_jet_at_one_t=wing_ceiling/jet_power,
                         ideal_start_end_mass_ratio=ideal_mass_ratio))
    return dict(g=g, peak_beta=math.tanh(eta), force_N_per_t=force,
        departure_years=2*C/a*math.sinh(eta)/YEAR, onboard_years=2*C/a*eta/YEAR,
        dust_incident_J_m2=GAS_DENSITY*DUST_RATIO*C*C*D*(peak_gamma-1)/2,
        peak_gas_incident_disk_W=GAS_DENSITY*C**3*(peak_gamma-1)*math.sinh(eta)*AREA,
        wing_ceiling_W=wing_ceiling, exhaust_cases=rows)


if __name__ == "__main__":
    print(json.dumps([case(.1),case(.5)],indent=2,allow_nan=False))
