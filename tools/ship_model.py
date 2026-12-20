"""Orion design balance for a fixed measured split hull. Python standard library."""

import argparse
import csv
import json
import sys
from copy import deepcopy
from dataclasses import dataclass
from math import atanh, cos, exp, expm1, isfinite, log, radians, sinh, sqrt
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


@dataclass(frozen=True)
class ForeBrake:
    """Independent forward outlets, axial proper deceleration, no aft disk."""

    axial_g: float
    cant_deg: float
    cap_g: float = None  # Hold onset thrust until reaching this acceleration.

    full_pair_backup: bool = False  # Each opposing pair can carry the full brake load.

    def __post_init__(self):
        if not (isfinite(self.axial_g) and self.axial_g > 0 and 0 <= self.cant_deg < 90):
            raise ValueError("invalid braking acceleration or cant")
        if self.cap_g is not None and not (self.axial_g <= self.cap_g < float("inf")):
            raise ValueError("brake cap must be at least the onset acceleration")


def trajectory(spec, fore_brake=None):
    """Integrate ship time and path length in rapidity, with optional thrust cap."""
    m = spec["mission"]
    brake_g = fore_brake.axial_g if fore_brake else m["acceleration_g"]
    b = m["cruise_c"]
    inv_gamma = sqrt(1 - b * b)
    scale = C / YEAR / 9.80665
    distance = scale * b * b / (inv_gamma * (1 + inv_gamma))
    outbound = distance / m["acceleration_g"]
    inbound = distance / brake_g
    y = atanh(b)
    time = scale * y
    brake_time = time / brake_g
    end_g = brake_g
    if fore_brake and fore_brake.cap_g is not None:
        d = spec["drive"]
        beta = d["exhaust_c"]
        gamma = 1 / sqrt(1 - beta**2)
        k = (gamma - 1) / d["jet_efficiency"]
        slope = (1 + k) / (gamma * beta * cos(radians(fore_brake.cant_deg)))
        # u = rapidity already shed. At fixed thrust g(u) = g0 exp(slope*u).
        u = min(y, log(fore_brake.cap_g / brake_g) / slope)
        end_g = brake_g * exp(slope * u)

        def integral(rate):
            return -expm1(-rate * u) / rate if rate else u

        brake_time = scale * (integral(slope) / brake_g + (y - u) / end_g)
        inbound = scale * (
            (exp(y) * integral(slope + 1) - exp(-y) * integral(slope - 1)) / (2 * brake_g)
            + 2 * sinh((y - u) / 2)**2 / end_g
        )
    coast = m["distance_ly"] - outbound - inbound
    return dict(
        departure_ly=outbound,
        brake_ly=inbound,
        coast_ly=coast,
        departure_years=time / m["acceleration_g"],
        brake_years=brake_time,
        cutoff_g=end_g,
        coast_years=max(0, coast) * inv_gamma / b,
    )


def solve(spec, *, measured_sky=None, fore_brake=None, frame_case="braced-Al10",
          area_fraction=1., temperature_scale=1., usable_fraction=1.):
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
    if frame_case not in frame.CASES or not (
        0 < area_fraction <= 1 and 0 < temperature_scale < float("inf")
        and 0 < usable_fraction <= 1
    ):
        raise ValueError("invalid frame, panel or tank sensitivity")
    hull = frame.screen(q, frame_case)
    # Derating leaves installed mass and external guards unchanged.
    capacity_m3 = q["capacity"] * usable_fraction
    a = 9.80665 * m["acceleration_g"]
    b = m["cruise_c"]
    brake_g = fore_brake.axial_g if fore_brake else m["acceleration_g"]
    projection = cos(radians(fore_brake.cant_deg)) if fore_brake else 1
    legs = trajectory(spec, fore_brake)
    if legs["coast_ly"] < -1e-10:
        burn_distance = legs["departure_ly"] + legs["brake_ly"]
        raise ValueError(f"two burns require {burn_distance:.3f} ly")
    years = sum(v for key, v in legs.items() if key.endswith("_years"))
    if fore_brake and measured_sky is None:
        raise ValueError("supply sky measurements without the aft disk")

    # Constant coefficient per tonne remaining at cutoff, including trapped fluid.
    beta = d["exhaust_c"]
    gamma = 1 / sqrt(1 - beta**2)
    energy = (gamma * beta) ** 2 / (gamma + 1)
    k = energy / d["jet_efficiency"]
    exponent = atanh(b) * (1 + k) / (gamma * beta)
    burn_growth = expm1(exponent / projection)
    trip_growth = expm1(exponent + exponent / projection)
    w = trip_growth / (1 + k)
    am = w * k / 2
    thrust = (1 + trip_growth) * a / 1000  # MN per cutoff tonne
    brake_axial = (1 + burn_growth) * 9.80665 * brake_g / 1000
    brake_total = brake_axial / projection
    frame_force = max(thrust, brake_axial)
    installed = thrust
    if fore_brake:
        installed += brake_total * (2 if fore_brake.full_pair_backup else 1)
    tw_per_mn = C * energy / (gamma * beta) / 1e6
    trapped = capacity_m3 * h["trapped_cells"] / 24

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
        "reference_dry": hull["dry_t"] - (hull["disk_t"] if fore_brake else 0),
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
    engine_gain = installed * (d["extra_engine_t_per_MN"] or 0)
    storage_gain = am * (store["extra_storage_kg_per_t_antimatter"] or 0) / 1000
    gain = engine_gain + storage_gain
    base = known(fixed.values()) + trapped
    result = dict(
        nose_m=q["D"],
        length_m=q["L"],
        unpriced_or_unknown=missing,
        onboard_years=years,
        legs=legs,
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
    sky = {key: value * area_fraction * temperature_scale**4
           for key, value in sky.items() if key.endswith("_mw")}
    phases = {}
    for name, growth in [
        ("departure", trip_growth),
        ("coast", burn_growth),
        ("brake_onset", burn_growth),
        ("before_cutoff", 0),
    ]:
        fluid = growth * final / (1 + k)
        mass = (1 + growth) * final
        braking = name in ("brake_onset", "before_cutoff")
        acceleration = brake_g * 9.80665 if braking else a
        if name == "before_cutoff":
            acceleration = legs["cutoff_g"] * 9.80665
        force = mass * acceleration / 1000 if name != "coast" else 0
        total = force / projection if braking else force
        tw = total * tw_per_mn
        phases[name] = dict(
            mass_t=mass,
            working_t=fluid + trapped,
            antimatter_t=fluid * k / 2,
            partner_t=fluid * k / 2,
            thrust_MN=force,
            total_engine_MN=total,
            jet_TW=tw,
            source_TW=tw / d["jet_efficiency"],
            nonjet_TW=tw * (1 / d["jet_efficiency"] - 1),
            hot_load_MW=hot + ppm * tw,
        )
    # A numerical solution can exceed the installed ship. Never add virtual tanks.
    limits = {
        "working_fluid": (capacity_m3 - trapped) / w,
        "ideal_frame_2x": hull["euler_MN"] / (2 * frame_force),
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
                ppm * tw_per_mn * (thrust if state == "departure" else brake_total)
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
        working_capacity_m3=capacity_m3,
        working_margin_m3=capacity_m3 - trapped - w * final,
        ideal_frame_ratio=hull["euler_MN"] / (frame_force * final),
        hot=heat,
        cutoff_limits_t=limits,
        additional_fixed_t=ceiling * (1 - gain) - base,
        additional_engine_only_t_per_MN=(
            None if extra_gain is None else extra_gain / installed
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
