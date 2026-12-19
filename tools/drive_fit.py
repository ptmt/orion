"""Fictional split-hull drive reservations, in metres and metric tonnes."""

from math import pi, radians, tan


def reservations(core_gap):
    outer = 1.92 + core_gap - 0.15
    if outer <= 2.1:
        raise ValueError("no guarded source annulus")
    # x start, x end, inner radius, outer radius
    return {
        "Cartridges": (45.2, 62.7, 2.1, outer),
        "Partner": (63.1, 80.6, 2.1, outer),
        "Mount": (110.4, 110.9, 2.1, 3.25),
        "Engine": (110.9, 114.6, 2.1, 3.25),
    }


def volume(bounds):
    start, end, inner, outer = bounds
    return pi * (outer**2 - inner**2) * (end - start)


def exhaust(disk_radius, aperture=0):
    # A straight annular beam with a trial divergence over the disk thickness.
    spread = (115.22 - 114.6) * tan(radians(5))
    inner, outer = 2.25 - spread, 3.10 + spread
    return dict(
        core_clearance_m=inner - 0.94,
        required_open_radius_m=outer + 0.15,
        blocked=disk_radius > inner and aperture < outer,
    )


def comparison():
    if __package__:
        from . import ship_model as model
    else:
        import ship_model as model

    measurements = model.load(model.ROOT / "docs/evidence/drive-fit/probe.json")
    for row in measurements:
        d = row["diameter_m"]
        hull = next(q for q in model.load(model.INPUTS) if (q["D"], q["L"]) == (d, 115))
        bays = reservations(hull["guarded_core_gap_m"])
        if any(abs(x - y) > 1e-6 for key in bays
               for x, y in zip(bays[key], row["bounds_m"][key])):
            raise ValueError("rerun the Blender drive probe")
        for efficiency in (0.4, 0.5, 0.6):
            spec = model.load()
            spec["hull"].update(nose_diameter_m=d, length_m=115, trapped_cells=1)
            # Arithmetic stress case only. Two equal standby channels.
            spec["drive"].update(jet_efficiency=efficiency, extra_engine_t_per_MN=1)
            spec["nonmagnetic_cartridges"].update(
                extra_storage_kg_per_t_antimatter=5,
                standby_electric_kW=2, warm_rejection_kW=3,
            )
            result = model.solve(spec, measured_sky=row["sky"])
            launch = result["phases"]["departure"]
            source = launch["antimatter_t"]
            yield dict(
                nose_m=d, efficiency=efficiency,
                envelope_contacts=len(row["contacts"]), solid_disk_hit=row["disk_hit"],
                opening_hit=row["open_hit"],
                engine_and_mount_m3=volume(bays["Mount"]) + volume(bays["Engine"]),
                each_source_m3=volume(bays["Cartridges"]),
                each_inventory_t=source, min_payload_t_m3=source / volume(bays["Cartridges"]),
                thrust_MN=launch["thrust_MN"], jet_TW=launch["jet_TW"],
                source_TW=launch["source_TW"], engine_mount_t=result["extra_engine_t"],
                storage_t=result["extra_storage_t"],
                known_electric_kW=result["auxiliary"]["known_electric_kW"],
                known_warm_kW=result["auxiliary"]["known_warm_kW"],
                fixed_margin_t=result["additional_fixed_t"],
                fluid_margin_m3=result["working_margin_m3"],
                **{name + "_margin_MW": h["margin_MW"] for name, h in result["hot"].items()},
                failed=" | ".join(result["failed"] +
                                  (["aperture"] if row["open_hit"] else []) +
                                  (["bay contacts"] if row["contacts"] else [])),
                unknowns=len(result["unpriced_or_unknown"]),
            )


if __name__ == "__main__":
    import csv
    import sys

    rows = list(comparison())
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: round(v, 6) if isinstance(v, float) else v for k, v in row.items()})
