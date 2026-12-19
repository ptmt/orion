"""Audit the roadmap's three 115 m controls against retained food sensitivities."""

import csv
import sys
from copy import deepcopy
from math import pi

if __package__:
    from . import ship_model as model
else:
    import ship_model as model


def dry_ledger(q):
    """Split the saved mass from check_split_layout.analyze and frame.screen."""
    hull = model.frame.screen(q, "braced-Al10")
    inherited = {
        "r5_t": 112.45,
        "forward_growth_t": 0.2 * pi * ((q["D"] / 2) ** 2 - 25),
        "length_growth_t": 0.6 * (q["L"] - 56),
        "split_allowance_t": 40,
        "installed_tanks_t": 0.05 * q["capacity"],
    }
    # The saved probe retains the base subtotal but omits the original fin area.
    return {
        **inherited,
        "hot_fin_delta_t": q["base_dry_t"] - sum(inherited.values()),
        "spine_t": hull["spine_t"],
        "pickups_t": hull["pickups_t"],
        "aft_disk_t": hull["disk_t"],
    }


def comparison():
    spec = model.load()
    if any(
        spec[group][key] is not None
        for group, keys in model.OPTIONAL.items()
        for key in keys.split()
    ) or spec["hull"]["extra_retained_t"] != 0:
        raise ValueError("use the baseline without incremental charges for this audit")
    for q in model.load(model.INPUTS):
        if q["L"] != 115 or q["D"] not in (17, 19, 19.5):
            continue
        trial = deepcopy(spec)
        trial["hull"].update(nose_diameter_m=q["D"], length_m=q["L"])
        control = model.solve(trial)
        # Alternative kg/person-day references from docs/mass-and-stowage.md.
        for case, rate in [("dry", 0.67), ("packed_low", 1.83), ("packed_high", 2.39)]:
            food = rate * control["person_days"] / 1000
            trial["hull"]["extra_stores_t"] = food
            result = model.solve(trial)
            headroom = control["additional_fixed_t"]
            yield dict(
                nose_m=q["D"],
                **dry_ledger(q),
                reference_dry_t=control["fixed_mass_t"]["reference_dry"],
                headroom_t=headroom,
                food_case=case,
                gross_food_t=food,
                no_credit_headroom_t=result["additional_fixed_t"],
                no_credit_working_margin_m3=result["working_margin_m3"],
                min_existing_food_t=None if headroom < 0 else max(0, food - headroom),
            )


if __name__ == "__main__":
    rows = list(comparison())
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({
            k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()
        })
