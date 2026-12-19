"""Orion design balance for a fixed measured split hull. Python standard library."""

import argparse
import csv
import json
import sys
from copy import deepcopy
from math import atanh, expm1, isfinite, sqrt
from pathlib import Path

if __package__:
    from . import check_split_frame as frame
else:
    import check_split_frame as frame

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / "ship_model.json"
INPUTS = ROOT / "docs/evidence/split-frame/inputs.json"
C = 299792458
YEAR = 365.25 * 86400


def load(path=MODEL):
    return json.loads(Path(path).read_text())


# Required numerical inputs stay required even if someone edits the default JSON.
REQUIRED = {
    "mission": "crew stores_years distance_ly cruise_c acceleration_g",
    "hull": "nose_diameter_m length_m trapped_cells extra_retained_t",
    "drive": "exhaust_c jet_efficiency",
    "thermal": "hot_base_MW deposition_ppm_of_jet",
}
OPTIONAL = {
    "hull": "extra_stores_t unallocated_bay_m3",
    "drive": "extra_engine_t_per_MN required_engine_bay_m3",
    "nonmagnetic_cartridges": "extra_storage_kg_per_t_antimatter required_combined_source_bay_m3 standby_electric_kW warm_rejection_kW",
    "radiation_shield_magnets": "extra_system_t cold_load_W electric_W_per_cold_W",
    "thermal": "other_warm_kW warm_capacity_kW extra_cooling_t_per_warm_MW",
    "power": "other_electric_kW continuous_supply_kW extra_supply_t_per_electric_MW",
}


def validate(spec):
    schema = REQUIRED.keys() | OPTIONAL.keys()
    if not isinstance(spec, dict) or spec.keys() != schema:
        raise ValueError("use the ship_model.json sections")
    missing = []
    for group in sorted(schema):
        optional = OPTIONAL.get(group, "").split()
        fields = REQUIRED.get(group, "").split() + optional
        if not isinstance(spec[group], dict) or spec[group].keys() != set(fields):
            raise ValueError(f"unexpected or missing field in {group}")
        for key in fields:
            value = spec[group][key]
            if value is None and key in optional:
                missing.append(f"{group}.{key}")
            elif type(value) not in (int, float) or not isfinite(value) or value < 0:
                raise ValueError(f"expected a nonnegative number for {group}.{key}")
    m, d = spec["mission"], spec["drive"]
    if not (
        0 < m["cruise_c"] < 1
        and 0 < d["exhaust_c"] < 1
        and 0 < d["jet_efficiency"] <= 1
        and m["acceleration_g"] > 0
    ):
        raise ValueError("invalid speed, conversion efficiency or acceleration")
    if m["crew"] != 4 or m["stores_years"] != 15:
        raise ValueError("only the four-person 15-year stores basis is supported")
    if spec["hull"]["trapped_cells"] not in (0, 1, 2):
        raise ValueError("use 0, 1 or 2 trapped cells")
    return missing


def solve(spec, *, measured_sky=None):
    missing = validate(spec)
    m, h, d = spec["mission"], spec["hull"], spec["drive"]
    store = spec["nonmagnetic_cartridges"]
    shield = spec["radiation_shield_magnets"]
    thermal, power = spec["thermal"], spec["power"]
    q = next(
        (
            x
            for x in load(INPUTS)
            if (x["D"], x["L"]) == (h["nose_diameter_m"], h["length_m"])
        ),
        None,
    )
    if q is None:
        raise ValueError("no Blender measurements for this diameter and length")
    hull = frame.screen(q, "braced-Al10")
    a = 9.80665 * m["acceleration_g"]
    b = m["cruise_c"]
    inv_gamma = sqrt(1 - b * b)
    burn_distance = 2 * C / a / YEAR * b * b / (inv_gamma * (1 + inv_gamma))
    coast = m["distance_ly"] - burn_distance
    if coast < -1e-10:
        raise ValueError(f"two burns require {burn_distance:.3f} ly")
    years = 2 * C / a / YEAR * atanh(b) + max(0, coast) * sqrt(1 - b * b) / b

    # Constant coefficient per tonne remaining at cutoff, including trapped fluid.
    beta = d["exhaust_c"]
    gamma = 1 / sqrt(1 - beta**2)
    energy = (gamma * beta) ** 2 / (gamma + 1)
    k = energy / d["jet_efficiency"]
    exponent = atanh(b) * (1 + k) / (gamma * beta)
    burn_growth = expm1(exponent)
    trip_growth = expm1(2 * exponent)
    R = 1 + burn_growth
    w = trip_growth / (1 + k)
    am = w * k / 2
    thrust = R**2 * a / 1000  # MN per cutoff tonne
    jet = thrust * C * energy / (gamma * beta) / 1e6  # TW per cutoff tonne
    trapped = q["capacity"] * h["trapped_cells"] / 24

    # Only the radiation shielding system is assigned a magnetic cold stage.
    cold = shield["cold_load_W"]
    ratio = shield["electric_W_per_cold_W"]
    cooler = None if cold is None or ratio is None else cold * ratio / 1000
    warm_end = None if cooler is None else cooler + cold / 1000
    electric = [cooler, store["standby_electric_kW"], power["other_electric_kW"]]
    warm = [warm_end, store["warm_rejection_kW"], thermal["other_warm_kW"]]

    def known(loads):
        return sum(x for x in loads if x is not None)

    def margin(capacity, loads):
        return None if capacity is None or None in loads else capacity - sum(loads)

    volumes = [d["required_engine_bay_m3"], store["required_combined_source_bay_m3"]]
    fixed = {
        "reference_dry": hull["dry_t"],
        "other": h["extra_retained_t"],
        "stores": h["extra_stores_t"],
        "radiation_magnets": shield["extra_system_t"],
        "auxiliary_power": (
            None
            if power["extra_supply_t_per_electric_MW"] is None
            else known(electric) * power["extra_supply_t_per_electric_MW"] / 1000
        ),
        "warm_cooling": (
            None
            if thermal["extra_cooling_t_per_warm_MW"] is None
            else known(warm) * thermal["extra_cooling_t_per_warm_MW"] / 1000
        ),
    }
    engine_gain = thrust * (d["extra_engine_t_per_MN"] or 0)
    storage_gain = am * (store["extra_storage_kg_per_t_antimatter"] or 0) / 1000
    gain = engine_gain + storage_gain
    base = known(fixed.values()) + trapped
    result = dict(
        nose_m=q["D"],
        length_m=q["L"],
        unpriced_or_unknown=missing,
        onboard_years=years,
        person_days=m["crew"] * 365.25 * m["stores_years"],
        fixed_mass_t=fixed,
        trapped_t=trapped,
        bay_margin_m3=margin(h["unallocated_bay_m3"], volumes),
        engine_gain=engine_gain,
        storage_gain=storage_gain,
        total_gain=gain,
        auxiliary=dict(
            shield_cooler_electric_kW=cooler,
            shield_warm_end_kW=warm_end,
            known_electric_kW=known(electric),
            known_warm_kW=known(warm),
            supply_margin_kW=margin(power["continuous_supply_kW"], electric),
            warm_margin_kW=margin(thermal["warm_capacity_kW"], warm),
        ),
        open_checks=[
            "engine and exhaust fit",
            "nonmagnetic cartridge and partner fit",
            "braking and trim",
            "joint stiffness and shell stability",
            "radiation and crew dose",
            "independent cell isolation",
            "life support and transient heat",
        ],
    )
    if gain >= 1:
        return dict(result, status="no finite mass solution")

    final = base / (1 - gain)
    dry = final - trapped
    hot = thermal["hot_base_MW"]
    ppm = thermal["deposition_ppm_of_jet"]
    sky = q["braced_sky"] if measured_sky is None else measured_sky
    phases = {}
    for name, growth in [
        ("departure", trip_growth),
        ("coast", burn_growth),
        ("brake_onset", burn_growth),
        ("before_cutoff", 0),
    ]:
        fluid = growth * final / (1 + k)
        mass = (1 + growth) * final
        force = mass * a / 1000 if name != "coast" else 0
        tw = force * C * energy / (gamma * beta) / 1e6
        phases[name] = dict(
            mass_t=mass,
            working_t=fluid + trapped,
            antimatter_t=fluid * k / 2,
            partner_t=fluid * k / 2,
            thrust_MN=force,
            jet_TW=tw,
            source_TW=tw / d["jet_efficiency"],
            nonjet_TW=tw * (1 / d["jet_efficiency"] - 1),
            hot_load_MW=hot + ppm * tw,
        )
    # A numerical solution can exceed the installed ship. Never add virtual tanks.
    limits = {
        "working_fluid": (q["capacity"] - trapped) / w,
        "ideal_frame_2x": hull["euler_MN"] / (2 * thrust),
    }
    heat = {}
    for state, capacity, phase in [
        ("departure", sky["all_mw"], "departure"),
        ("braking_bank", sky["bank_mw"], "brake_onset"),
        ("braking_three_fins", sky["damaged_bank_mw"], "brake_onset"),
    ]:
        p = phases[phase]
        heat[state] = dict(
            capacity_MW=capacity,
            margin_MW=capacity - p["hot_load_MW"],
            max_ppm=(capacity - hot) / p["jet_TW"],
        )
        if ppm > 0:
            limits[state] = (capacity - hot) / (
                ppm * (jet if state == "departure" else jet / R)
            )
    ceiling = min(limits.values())
    failures = [key for key, limit in limits.items() if final > limit + 1e-8]
    if q["member_contacts"]:
        failures.append("frame intersections")
    if q["fore_residual_m"] < 0.15:
        failures.append("150 mm forward guard")
    if years > m["stores_years"]:
        failures.append("stores duration")
    for key, capacity, loads in [
        ("warm_rejection", thermal["warm_capacity_kW"], warm),
        ("continuous_power", power["continuous_supply_kW"], electric),
        ("bay_volume", h["unallocated_bay_m3"], volumes),
    ]:
        if capacity is not None and capacity < known(loads):
            failures.append(key)
    if ppm == 0 and any(test["margin_MW"] < 0 for test in heat.values()):
        failures.append("fixed hot load exceeds capacity")
        ceiling = 0
    extra_gain = 1 - base / ceiling - gain if ceiling > 0 else None
    return dict(
        result,
        status="failed screens" if failures else "conditional only",
        failed=failures,
        dry_t=dry,
        cutoff_t=final,
        extra_engine_t=engine_gain * final,
        extra_storage_t=storage_gain * final,
        phases=phases,
        working_capacity_m3=q["capacity"],
        working_margin_m3=q["capacity"] - trapped - w * final,
        ideal_frame_ratio=hull["euler_MN"] / (thrust * final),
        hot=heat,
        cutoff_limits_t=limits,
        additional_fixed_t=ceiling * (1 - gain) - base,
        additional_engine_only_t_per_MN=(
            None if extra_gain is None else extra_gain / thrust
        ),
        additional_storage_only_kg_per_t=(
            None if extra_gain is None else 1000 * extra_gain / am
        ),
    )


def sweep(spec):
    """Compare measured hulls with the same assumptions and fault selection."""
    for q in load(INPUTS):
        trial = deepcopy(spec)
        trial["hull"].update(nose_diameter_m=q["D"], length_m=q["L"])
        result = solve(trial)
        limits = result.get("cutoff_limits_t", {})
        yield dict(
            nose_m=q["D"],
            length_m=q["L"],
            status=result["status"],
            limit=min(limits, key=limits.get) if limits else "feedback",
            fixed_headroom_t=result.get("additional_fixed_t"),
            working_margin_m3=result.get("working_margin_m3"),
            frame_ratio=result.get("ideal_frame_ratio"),
            unknown_inputs=len(result["unpriced_or_unknown"]),
            failed=" | ".join(result.get("failed", [])),
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", type=Path, default=MODEL)
    parser.add_argument(
        "--sweep", action="store_true", help="compare all measured hulls as CSV"
    )
    args = parser.parse_args()
    try:
        spec = load(args.model)
        if args.sweep:
            rows = list(sweep(spec))
            writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        else:
            print(json.dumps(solve(spec), indent=2, allow_nan=False))
    except (ValueError, OverflowError) as err:
        parser.error(str(err))
