"""Retained water geometry and mass comparisons for the selected Orion mission."""

import json
from itertools import product

if __package__:
    from . import habitat_columns as h, mission
else:
    import habitat_columns as h, mission

INSIDE = h.interior(0.2)
PLUGS = [(a, b, (1.15, 1.35)) for a, b, _ in h.DOORS]


def jacket(p, v):
    """Water path with closed plugs, port A open and both ports open."""
    closed = h.chord(p, v, h.OUTER) - h.chord(p, v, INSIDE)
    one = closed - h.chord(p, v, PLUGS[0])
    return closed, max(0, one), max(0, one - h.chord(p, v, PLUGS[1]))


def coverage(p, rays):
    thin_sections = h.water_sections(8)
    thresholds = (0.1, 0.1, 0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.08, 0.1, 0.2)
    counts = [0] * len(thresholds)
    for v in h.directions(rays):
        closed, one, both = jacket(p, v)
        segmented = sum(h.band_path(p, v, section) for section in h.WATER_SECTIONS)
        thin = sum(h.band_path(p, v, section) for section in thin_sections)
        # Compare actual coincident lines of sight, not sums of coverage percentages.
        lengths = (
            h.band_path(p, v),
            segmented,
            closed,
            one,
            both,
            closed + segmented,
            one + segmented,
            both + segmented,
            thin,
            thin,
            both + thin,
        )
        for k, length in enumerate(lengths):
            if length + 1e-10 >= thresholds[k]:
                counts[k] += 1
    names = (
        "uninterrupted_10cm",
        "segmented_10cm",
        "closed_20cm",
        "one_open_20cm",
        "both_open_20cm",
        "combined_closed_20cm",
        "combined_one_open_20cm",
        "combined_both_open_20cm",
        "thin_8cm",
        "thin_10cm",
        "thin_combined_both_open_20cm",
    )
    return dict(
        percent={k: round(100 * n / rays, 4) for k, n in zip(names, counts)},
        noseward_closed_water_cm=round(100 * jacket(p, (-1, 0, 0))[0], 4),
    )


def balance(water, retrofit):
    options = dict(sleeve_cm=water, retrofit=retrofit)
    if retrofit:
        options["cameras"] = mission.retrofit_count(mission.DESIGN["nose_diameter_m"])
    r = mission.evaluate(**options)
    faults = {}
    for name in ("slot", "ring", "three fins", "bus"):
        faults[name] = {}
        for phase in ("departure", "coast", "brake"):
            run = mission.flight(r, name, phase)
            faults[name][phase] = dict(
                stopped=run["stopped"],
                first=run["first"],
                minimum_hot_margin_MW=min(
                    (x["hot_margin_MW"] for x in run["trace"]), default=None
                ),
                peak_trim_mrad=1000
                * max((x["trim_rad"] for x in run["trace"]), default=0),
            )
    timing = []
    for percent in range(0, 101, 5):
        run = mission.flight(r, "three fins", steps=100, fault_fraction=percent / 100)
        timing.append(
            dict(departure_pct=percent, stopped=run["stopped"], first=run["first"])
        )
    return dict(
        three_fin_timing=timing,
        sleeve_cm=water,
        retrofit=retrofit,
        sleeve_with_packaging_t=r["ledger_t"].get("retained_sleeve", 0),
        shelter_with_packaging_t=r["ledger_t"]["shelter"],
        summary=mission.summary(r),
        faults=faults,
    )


def study(rays=10000):
    if rays < 1:
        raise ValueError("positive ray count required")
    return dict(
        rays_per_location=rays,
        water_per_section_t={str(cm): mission.water_masses(cm) for cm in (8, 10)},
        coverage={name: coverage(p, rays) for name, p in h.samples()},
        balances=[balance(*case) for case in product((0, 8, 10), (False, True))],
    )


if __name__ == "__main__":
    result = study()
    (mission.OUT / "water-study.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    for row in result["balances"]:
        print(
            row["sleeve_cm"],
            row["retrofit"],
            row["summary"]["departure_t"],
            row["faults"]["three fins"]["departure"],
        )
