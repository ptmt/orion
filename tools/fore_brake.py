"""Compare dedicated nose brakes on the split hull without turning around."""

import argparse
import csv
import sys
from itertools import chain, product
from math import radians, tan

if __package__:
    from . import ship_model as model
else:
    import ship_model as model

GEOMETRY = model.ROOT / "docs/evidence/fore-drive/geometry.json"


def trial(geometry, cant, brake_g, speed=.5, launch_g=.1, efficiency=.5, trapped=1, cap=None, backup=False):
    """Keep the first clearing station for each angle. All stations share sky."""
    case = next(c for c in geometry["cases"] if c["cant_deg"] == cant and c["clear"])
    spec = model.load()
    m = spec["mission"]
    m.update(cruise_c=speed, acceleration_g=launch_g)
    spec["hull"].update(nose_diameter_m=geometry["diameter_m"], length_m=115,
                        trapped_cells=trapped)
    spec["drive"].update(jet_efficiency=efficiency, extra_engine_t_per_MN=1)
    spec["nonmagnetic_cartridges"].update(extra_storage_kg_per_t_antimatter=5,
                                          standby_electric_kW=2, warm_rejection_kW=3)
    profile = model.ForeBrake(brake_g, cant, cap, backup)
    legs = model.trajectory(spec, profile)
    row = dict(nose_m=geometry["diameter_m"], cruise_c=speed, launch_g=launch_g,
               brake_g=brake_g, cutoff_g=legs["cutoff_g"], cant_deg=cant, x_m=case["x_m"], efficiency=efficiency,
               trapped_cells=trapped, coast_ly=legs["coast_ly"])
    if legs["coast_ly"] < -1e-10:
        return dict(row, failed="distance")
    result = model.solve(spec, measured_sky=geometry["sky"],
                         fore_brake=profile)
    start = result["phases"]["departure"]
    brake = result["phases"]["brake_onset"]
    limits = result["cutoff_limits_t"]
    return dict(
        row, years=result["onboard_years"], brake_years=legs["brake_years"],
        departure_MN=start["thrust_MN"], brake_axial_MN=brake["thrust_MN"],
        brake_total_MN=brake["total_engine_MN"],
        outlet_kN=250 * brake["total_engine_MN"],
        mount_radial_kN=250 * brake["thrust_MN"] * tan(radians(cant)),
        launch_t=start["mass_t"], brake_t=brake["mass_t"],
        each_source_t=start["antimatter_t"], engine_mount_t=result["extra_engine_t"],
        working_margin_m3=result["working_margin_m3"],
        frame_ratio=result["ideal_frame_ratio"],
        fixed_margin_t=result["additional_fixed_t"], limit=min(limits, key=limits.get),
        **{k + "_MW": v["margin_MW"] for k, v in result["hot"].items()},
        failed=" | ".join(result["failed"]),
    )


def comparison(full=False):
    for geometry in model.load(GEOMETRY):
        angles = sorted({c["cant_deg"] for c in geometry["cases"] if c["clear"]})
        if full:
            cases = product(angles, (.05, .055, .06, .065, .07, .075, .08, .1),
                            (.40, .425, .45, .46, .47, .475, .48, .49, .50),
                            (.10, .12, .15), (.4, .5, .6), (0, 1, 2))
        else:
            cases = product(angles, (.05, .06, .07, .08, .1), (.45, .475, .50))
        # Two further onset ratings with a 0.10 g crew acceleration ceiling.
        capped = product(angles, (.04, .05), (.425, .44, .45, .46, .475, .49, .50),
                         (.10,), (.50,), (1, 2), (.10,))
        for args in chain(cases, capped):
            yield trial(geometry, *args)


def pair_loss():
    """Compare the same loaded vehicle at onset with half or full thrust available."""
    for geometry in model.load(GEOMETRY):
        for angle, speed, cells in [(20, .5, 1), (20, .46, 2), (45, .44, 1)]:
            for backup in (False, True):
                nominal = trial(geometry, angle, .05, speed, trapped=cells, cap=.1, backup=backup)
                spec = model.load()
                spec["mission"].update(cruise_c=speed, acceleration_g=.1)
                spec["drive"]["jet_efficiency"] = .5
                onset = .05 if backup else .025
                legs = model.trajectory(spec, model.ForeBrake(onset, angle, .1))
                yield dict(
                    nose_m=geometry["diameter_m"], cruise_c=speed, cant_deg=angle,
                    trapped_cells=cells, full_pair_backup=backup,
                    engine_mount_t=nominal["engine_mount_t"],
                    fixed_margin_t=nominal["fixed_margin_t"],
                    nominal_failed=nominal["failed"],
                    surviving_outlet_kN=nominal["outlet_kN"] * (2 if backup else 1),
                    surviving_radial_kN=nominal["mount_radial_kN"] * (2 if backup else 1),
                    required_braking_ly=legs["brake_ly"],
                    overshoot_at_nominal_onset_ly=nominal["coast_ly"] - legs["coast_ly"],
                    coast_if_known_before_launch_ly=legs["coast_ly"],
                )


def speed_limits():
    """Find the upper mass/heat boundary, then check stores at that speed."""
    for geometry in model.load(GEOMETRY):
        angles = sorted({c["cant_deg"] for c in geometry["cases"] if c["clear"]})
        for angle, cells in product(angles, (1, 2)):
            low, high = .30, .50
            best = None
            for i in range(25):
                speed = high if i == 0 else (low + high) / 2
                row = trial(geometry, angle, .05, speed, trapped=cells, cap=.1)
                if row["failed"] in ("", "stores duration"):
                    best = row
                    low = speed
                    if speed == high:
                        break
                else:
                    high = speed
            if best is not None:
                yield best


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--pairs", action="store_true", help="opposing pair failure at onset")
    options.add_argument("--limits", action="store_true", help="speed boundaries for capped thrust")
    options.add_argument("--full", action="store_true", help="include off-baseline sensitivities")
    args = parser.parse_args()
    if args.pairs:
        rows = pair_loss()
    elif args.limits:
        rows = speed_limits()
    else:
        rows = comparison(args.full)
    first = next(rows)
    writer = csv.DictWriter(sys.stdout, fieldnames=first.keys(), lineterminator="\n")
    writer.writeheader()
    for row in chain([first], rows):
        writer.writerow({k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()})
