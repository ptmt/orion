"""Price a pair-redundant nose brake with two pinned arms per outlet."""
import argparse
import csv
import sys
from itertools import product
from math import ceil, cos, hypot, pi, radians, sin

if __package__:
    from . import ship_model as model
else:
    import ship_model as model

FIT = model.ROOT / "docs/evidence/fore-pickups/fit.json"
ANGLE = radians(20)
FRONT, REAR = 3, 13
OUTER = .19


def node(diameter):
    return 6 + .75 * cos(ANGLE), diameter/2 - .60 - .75 * sin(ANGLE)


def arms(diameter, outlet_kN):
    """Signed tension in each arm. The engine reaction is aft and inward."""
    x, radius = node(diameter)
    height = radius - 1.2
    axial = outlet_kN * cos(ANGLE)
    radial = outlet_kN * sin(ANGLE)
    aft = (-axial + (FRONT - x) * radial / height) / (REAR - FRONT)
    fore = -radial / height - aft
    for anchor, coefficient in [(FRONT, fore), (REAR, aft)]:
        length = hypot(anchor - x, height)
        yield length, length * coefficient


def trial(fit, speed, trapped, wall_mm, feed_kg_m):
    d = fit["diameter_m"]
    inner = OUTER - wall_mm / 1000
    if not 0 < inner < OUTER or feed_kg_m < 0:
        raise ValueError("invalid tube or route mass")
    area = pi * (OUTER**2 - inner**2)
    inertia = pi / 4 * (OUTER**4 - inner**4)
    stock = 4 * sum(length for length, _ in arms(d, 0)) * area * 2.7
    lines = sum(fit["lengths_m"].values()) * feed_kg_m / 1000
    extra = stock * 1.25 + lines
    spec = model.load()
    spec["mission"].update(cruise_c=speed, acceleration_g=.1)
    spec["hull"].update(nose_diameter_m=d, length_m=115, trapped_cells=trapped,
                        extra_retained_t=extra)
    spec["drive"].update(jet_efficiency=.50, extra_engine_t_per_MN=1)
    spec["nonmagnetic_cartridges"].update(extra_storage_kg_per_t_antimatter=5,
                                          standby_electric_kW=2, warm_rejection_kW=3)
    result = model.solve(spec, measured_sky=fit["sky"],
                         fore_brake=model.ForeBrake(.05, 20, .10, full_pair_backup=True))
    onset = result["phases"]["brake_onset"]
    outlet = onset["total_engine_MN"] * 500
    usable = onset["working_t"] - result["trapped_t"]
    cell = result["working_capacity_m3"] / 24
    (_, front), (length, rear) = arms(d, outlet)
    critical = pi**2 * 70e9 * inertia / length**2 / 1000
    ratio = critical / -rear
    failures = result["failed"].copy()
    if fit["collisions"] or fit.get("missing") or fit["shadow_m"] < 0:
        failures.append("route fit")
    if ratio < 2:
        failures.append("rear arm below 2x")
    if "Header A" in fit["lengths_m"]:
        # A failed slot removes one forward and one aft half. Drain healthy
        # aft cells before braking. Both rings access the other eleven fronts.
        route = dict(healthy_front_margin_t=11*cell-usable,
                     fixed_allowance_per_tap_kg=result["additional_fixed_t"]*1000/24)
        if route["healthy_front_margin_t"] < 0:
            failures.append("front capacity")
    else:
        route = dict(four_cell_margin_t=4*cell-usable, two_cell_margin_t=2*cell-usable)
        if usable > 4*cell:
            failures.append("four ports insufficient")
        elif usable > 2*cell:
            failures.append("surviving pair access")
    return dict(nose_m=d, cruise_c=speed, trapped_cells=trapped, wall_mm=wall_mm,
                feed_kg_m=feed_kg_m, arms_t=stock, joints_t=stock*.25, lines_t=lines,
                added_t=extra, outlet_kN=outlet, front_tension_kN=front,
                rear_compression_kN=-rear, rear_stress_MPa=-rear/area/1000,
                pinned_ratio=ratio, working_margin_m3=result["working_margin_m3"],
                fixed_margin_t=result["additional_fixed_t"],
                **{k+"_MW": v["margin_MW"] for k, v in result["hot"].items()},
                brake_fluid_t=usable, minimum_healthy_cells=ceil(usable/cell),
                **route,
                failed=" | ".join(failures))


def comparison(headers=False):
    for fit, (speed, cells), wall, charge in product(
        model.load(FIT.with_name("headers.json") if headers else FIT), [(.50, 1), (.50, 2), (.46, 2)], (4, 6, 8, 10, 12), (5, 15, 30)
    ):
        yield trial(fit, speed, cells, wall, charge)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--headers", action="store_true", help="use two distribution rings")
    rows = list(comparison(parser.parse_args().headers))
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: round(v, 6) if isinstance(v, float) else v for k,v in row.items()})
