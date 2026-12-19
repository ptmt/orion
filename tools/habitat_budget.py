"""H2 retained mass and water-loss sensitivities for the twin-header branch."""
import csv
from math import pi
import sys

if __package__:
    from . import fore_pickups as pickups, habitat_columns as columns
else:
    import fore_pickups as pickups
    import habitat_columns as columns

model = pickups.model
BAND_DATA = model.ROOT / "docs/evidence/habitat-h2/band.json"
a, b, r, outer = columns.BAND
BAND_T = pi*(outer**2-r**2)*(b-a)
JACKET_T = columns.volume(columns.OUTER) - columns.volume(columns.INNER)


def makeup(recovery, days=4*365.25*15):
    """1 US gallon/person-day at 1 kg/L. No use of jacket as consumable water."""
    return days * 3.785411784 * (1-recovery) / 1000


def compare():
    headers = model.load(pickups.FIT.with_name("headers.json"))
    for band in model.load(BAND_DATA):
        d = band["diameter_m"]
        fit = next(f for f in headers if f["diameter_m"] == d)
        for speed, cells in [(.5,1), (.46,2)]:
            hardware = pickups.trial(fit, speed, cells, 10, 15)["added_t"]
            for name, jacket, sleeve, retained, recovery in [
                ("control", False, False, False, None),
                ("water", True, False, False, None),
                ("retained_band", False, True, True, None),
                ("fuel_band", False, True, False, None),
                ("both", True, True, False, None),
                ("water_98", True, False, False, .98),
                ("both_98", True, True, False, .98),
                ("both_94", True, True, False, .94),
            ]:
                # Proxy tankage charge on the whole filled volume, including mobile fuel.
                liquid = JACKET_T*jacket + BAND_T*retained
                packaging = .05 * (JACKET_T*jacket + BAND_T*sleeve)
                reserve = 0 if recovery is None else makeup(recovery)
                spec = model.load()
                spec["mission"].update(cruise_c=speed, acceleration_g=.1)
                spec["hull"].update(nose_diameter_m=d, length_m=115, trapped_cells=cells,
                                    extra_retained_t=hardware+liquid+packaging+reserve)
                spec["drive"].update(jet_efficiency=.50, extra_engine_t_per_MN=1)
                spec["nonmagnetic_cartridges"].update(extra_storage_kg_per_t_antimatter=5,
                                                      standby_electric_kW=2, warm_rejection_kW=3)
                result = model.solve(spec, measured_sky=band["sky"] if sleeve else fit["sky"],
                                     fore_brake=model.ForeBrake(.05, 20, .10, True))
                fluid = result["phases"]["brake_onset"]["working_t"] - result["trapped_t"]
                failed = list(result["failed"])
                if sleeve and (band["contacts"] or band["forward_margin_m"] < 0):
                    failed.append("band fit")
                yield dict(nose_m=d, cruise_c=speed, trapped_cells=cells, case=name,
                           retained_liquid_t=liquid, container_t=packaging, makeup_t=reserve,
                           relocated_fuel_t=BAND_T if sleeve and not retained else 0,
                           launch_t=result["phases"]["departure"]["mass_t"],
                           brake_fluid_t=fluid, fixed_margin_t=result["additional_fixed_t"],
                           working_margin_m3=result["working_margin_m3"],
                           frame_ratio=result["ideal_frame_ratio"],
                           **{key+"_MW":v["margin_MW"] for key,v in result["hot"].items()},
                           failed=" | ".join(failed))


if __name__ == "__main__":
    rows = list(compare())
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k:round(v,6) if isinstance(v,float) else v for k,v in row.items()})
