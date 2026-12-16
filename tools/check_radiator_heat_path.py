"""Bound Orion R1 panel face temperatures from the published thermal ledger."""
import json
import math
from pathlib import Path
import sys

ledger_path = Path(sys.argv[1]) if len(sys.argv)>1 else (
    Path(__file__).resolve().parents[1] / "docs/evidence/integration-r1/thermal.json")
ledger = json.loads(ledger_path.read_text())
capacity = ledger["bare_radiator_capacity_MW"]
duty = ledger["nose_forward"]["cases"]["departure"]["heat_MW"]
hot_area = 275.
seam_fraction = .011
sigma = 5.670374419e-8
eps, sky = .90, .8257


def power(root, drop, active):
    tip = root - drop
    # Mean of T^4 over a linear ramp. Polynomial form avoids subtraction.
    mean_t4 = sum(root**i * tip**(4-i) for i in range(5)) / 5
    return capacity * (1-seam_fraction) * active * mean_t4 / 1200**4


def required_root(drop, active):
    lo, hi = drop, 2000.
    assert power(lo, drop, active) < duty < power(hi, drop, active)
    for _ in range(60):
        mid = (lo+hi)/2
        if power(mid, drop, active) < duty:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


assert math.isclose(power(1200, 0, 1)/(1-seam_fraction), capacity)
rows = []
for active in (1., .75):
    for drop in (0, 50, 100):
        root = required_root(drop, active)
        assert math.isclose(power(root, drop, active), duty, abs_tol=1e-10)
        rows.append(dict(active_fraction=active, root_tip_drop_K=drop,
                         root_K=root, tip_K=root-drop))
assert rows[0]["root_K"] < rows[1]["root_K"] < rows[4]["root_K"]
at_1250 = power(1250., 50., 1.)
assert 25.8 < at_1250 < 25.9
# Nominal mid-tile widths vary linearly with x; this is not a solved load map.
widths = [1.60 - .45*(j+.5)/16 for j in range(16)]
tile_mw = [duty/4*w/sum(widths) for w in widths]
assert math.isclose(4*sum(tile_mw), duty)
print(json.dumps(dict(departure_lumped_heat_MW=duty, nominal_hot_area_m2=hot_area,
    visual_seam_fraction=seam_fraction, temperature_sensitivities=rows,
    all_blades_1250_K_root_50_K_drop_MW=at_1250,
    deficit_MW=duty-at_1250,
    illustrative_tile_load_MW=[min(tile_mw), max(tile_mw)],
    cool_emitting_area_m2_per_MW={str(t):1e6/(eps*sky*sigma*t**4) for t in (350,500)},
    reversible_heat_pump_work_MW_per_MW_from_350_K_to_1277_K=1277/350-1), indent=2))
