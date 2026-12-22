"""Incremental IR and solid conduction loads on the habitat, in kW."""

import json
from math import pi, sqrt

if __package__:
    from . import mission, fore_pickups
else:
    import mission, fore_pickups


def coupling(row, source):
    """Estimate fractions per net kW exported. Keep unfinished paths explicit."""
    end = row["terminal"]
    n = row["n"]
    if sum(end.values()) != n or sum(row["first"].values()) != n:
        raise ValueError("unbalanced ray counts")
    net = n - end.get(source, 0)
    warm = end.get("panel", 0) + end.get("shell", 0)
    # Wilson interval conditional on leaving the source. Same convention for
    # zero hits. Systematic uncertainty in the thermal model is separate.
    p = warm / net
    z = 1.96
    center = (warm + z * z / 2) / (net + z * z)
    half = z * sqrt(warm * (1 - p) + z * z / 4) / (net + z * z)
    return dict(
        export=net / n,
        warm=p,
        interval=[max(0, center - half), center + half],
        direct=sum(row["first"].get(k, 0) for k in ("panel", "shell")) / net,
        panel=end.get("panel", 0) / net,
        winding=end.get("winding", 0) / net,
        unresolved=end.get("unresolved", 0) / net,
        hot=0 if source == "hot" else end.get("hot", 0) / net,
    )


def emitted(area, temperature, emissivity):
    """Increment relative to the same emitting surface held at 285 K."""
    return mission.SIGMA * area * emissivity * (temperature**4 - 285**4) / 1000


def conductance(k):
    # W/K. Aft stepped spine from the nearest hot station to the bay.
    # Treat both struts of both operating outlets as ending at 285 K.
    _, _, _, area, *_ = list(mission.model.frame.sections(115, "stepped-Al10"))[2]
    arms = fore_pickups.arms(19.5, 0)
    tube = pi * (fore_pickups.OUTER**2 - (fore_pickups.OUTER - 0.018) ** 2)
    return k * area / (81.15 - 40.8), 2 * k * tube * sum(
        1 / length for length, _ in arms
    )


def balance(
    paths,
    phase,
    deposit,
    total,
    headroom,
    *,
    wrap=False,
    mixed=False,
    housing_K=800,
    feed_K=400,
    feed_emissivity=0.8,
    conductivity=150,
):
    """Hold deposited power fixed as heat is diverted between paths."""
    if mixed and wrap:
        raise ValueError("no mixed-cell measurement with wrap")
    if phase not in ("departure", "brake", "damaged"):
        raise ValueError(phase)
    prefix = "wrap" if wrap else "base"
    source = "damaged" if phase == "damaged" else "aft"
    method = "mixed" if mixed else "local"
    rows = paths["cases"]
    aft = coupling(rows[f"{prefix}_{source}_{method}"], "hot")
    spine, arms = conductance(conductivity)
    # Deliberately use the 1300 K design limit at the aft boundary.
    solid = spine * (1300 - 285) / 1000
    inputs = []
    if phase != "departure":
        solid += arms * (housing_K - 285) / 1000
        inputs = [
            ("housing", f"{prefix}_fore_local", housing_K),
            ("feed", "base_feed_local", feed_K),
        ]
    result = dict(conduction=solid, housing=0.0, feed=0.0)
    remaining = deposit - solid
    winding = unresolved = panel = direct = 0.0
    for name, key, temp in inputs:
        c = coupling(rows[key], name)
        emissivity = feed_emissivity if name == "feed" else 0.8
        net = emitted(paths[name + "_area_m2"], temp, emissivity) * c["export"]
        remaining -= net * (1 - c["hot"])
        result[name] = net * c["warm"]
        panel += net * c["panel"]
        direct += net * c["direct"]
        winding += net * c["winding"]
        unresolved += net * c["unresolved"]
    if remaining < 0 or deposit > total:
        raise ValueError("inconsistent heat allocation")
    result["fins"] = remaining * aft["warm"]
    propulsion = sum(result.values())
    other = (total - deposit) * aft["warm"]
    fin_load = remaining + total - deposit
    winding += fin_load * aft["winding"]
    unresolved += fin_load * aft["unresolved"]
    return dict(
        **result,
        propulsion=propulsion,
        direct_IR=direct + remaining * aft["direct"],
        panel_IR=panel + remaining * aft["panel"],
        other_hot=other,
        fin_load=fin_load,
        winding=winding,
        unresolved=unresolved,
        headroom=headroom,
        margin=headroom - propulsion - other,
    )


def study(paths):
    rows = {}
    for wrap in (False, True):
        cost = (
            mission.model.load(mission.OUT / "magnetic-budget.json")["wrap"]["cost"]
            if wrap
            else None
        )
        ship = mission.evaluate(habitat_field=cost)
        flight = mission.flight(ship, "three fins", "brake", fault_fraction=0)
        if not flight["stopped"]:
            raise ValueError(flight["first"])
        for stage, phase, energy in (
            ("departure", "departure", "departure"),
            ("brake", "brake", "brake_onset"),
            ("damaged", "damaged", "brake_onset"),
            ("cutoff", "damaged", "before_cutoff"),
        ):
            start = "departure" if phase == "departure" else "brake"
            points = [x for x in flight["trace"] if x["phase"] == start]
            point = points[-1] if stage == "cutoff" else points[0]
            deposit = 1000 * ship["energy"][energy]["deposited_MW"]
            total = (
                deposit
                + 1000 * ship["spec"]["thermal"]["hot_base_MW"]
                + point["screen_heat_W"] / 1000
            )
            args = (paths, phase, deposit, total, point["warm_margin_kW"])
            key = ("wrap_" if wrap else "base_") + stage
            rows[key] = balance(*args, wrap=wrap)
            if not wrap:
                rows[key + "_mixed"] = balance(*args, mixed=True)
            if phase == "damaged":
                for tag, options in [
                    ("cool", dict(feed_K=320)),
                    ("hot", dict(feed_K=600)),
                    ("insulated", dict(feed_K=600, feed_emissivity=0.05)),
                    ("hot_housing", dict(housing_K=1200)),
                    ("breaks", dict(conductivity=15)),
                ]:
                    rows[key + "_" + tag] = balance(*args, wrap=wrap, **options)
                # With the housing held fixed, the feed contribution and its
                # displaced fin duty are both linear in T^4 - 285^4.
                zero = balance(*args, wrap=wrap, feed_K=285)["margin"]
                slope = (zero - rows[key]["margin"]) / (400**4 - 285**4)
                rows[key]["feed_limit_K"] = (285**4 + zero / slope) ** 0.25
    return rows


if __name__ == "__main__":
    data = mission.model.load(mission.OUT / "thermal-paths.json")
    results = study(data)
    for name, row in results.items():
        print(name, {k: round(v, 3) for k, v in row.items()})
    (mission.OUT / "thermal-crosstalk.json").write_text(
        json.dumps(results, indent=2) + "\n"
    )
