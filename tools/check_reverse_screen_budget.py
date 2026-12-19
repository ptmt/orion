"""Optimistic mass-only screen for reverse shadow of the forward disk."""

import csv
from copy import deepcopy
from math import atan, degrees, pi, radians, tan
import sys

if __package__:
    from . import ship_model as model
else:
    import ship_model as model


def compare(spec, rows, angle_deg=1.0, radial_allowance_m=0.15,
            disk_charge_t_m2=0.2):
    if angle_deg < 0 or angle_deg >= 90 or radial_allowance_m < 0 or disk_charge_t_m2 <= 0:
        raise ValueError("use a nonnegative angle below 90°, a nonnegative radial allowance and a positive disk charge")
    for row in rows:
        local = deepcopy(spec)
        local["hull"].update(nose_diameter_m=row["D"], length_m=row["L"])
        existing = model.solve(local)
        if "additional_fixed_t" not in existing:
            continue
        d0 = row["aft_disk_diameter_m"]
        need = row["D"] + 2 * (row["L"] * tan(radians(angle_deg)) + radial_allowance_m)
        diameter = max(d0, need)
        area0, area = (pi * (d / 2) ** 2 for d in (d0, diameter))
        extra = (area - area0) * disk_charge_t_m2
        local["hull"]["extra_retained_t"] += extra
        enlarged = model.solve(local)
        headroom = existing["additional_fixed_t"]
        cap_area = area0 + headroom / disk_charge_t_m2
        cap_diameter = 2 * (max(0, cap_area) / pi)**0.5
        max_angle = degrees(atan(
            (cap_diameter / 2 - row["D"] / 2 - radial_allowance_m) / row["L"]
        ))
        yield dict(
            nose_m=row["D"], length_m=row["L"],
            charged_aft_diameter_m=d0, full_shadow_diameter_m=diameter,
            base_fixed_headroom_t=headroom, extra_disk_t=extra,
            remaining_fixed_headroom_t=enlarged["additional_fixed_t"],
            remaining_fluid_m3=enlarged["working_margin_m3"],
            frame_ratio=enlarged["ideal_frame_ratio"],
            max_angle_deg_at_current_disk_charge=(
                max_angle if headroom >= 0 and max_angle >= 0 else None
            ),
            max_combined_disk_charge_t_m2=(
                (area0 * disk_charge_t_m2 + headroom) / area if headroom >= 0 else None
            ),
        )


if __name__ == "__main__":
    rows = list(compare(model.load(), model.load(model.INPUTS)))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
