"""Integrated engineering screens. No inferred technology in ship_model.json."""

import argparse
import json
from itertools import product
from math import isfinite, tanh, pi, sqrt, cos, sin, atanh, cosh

if __package__:
    from . import ship_model as model, fore_pickups, drive_fit, habitat_budget
else:
    import ship_model as model, fore_pickups, drive_fit, habitat_budget

OUT = model.ROOT / "docs/evidence/mission"
DESIGN = model.load(model.ROOT / "mission_design.json")
if DESIGN["drive"] != "fictional converter":
    raise ValueError("mission_design.json must identify the fictional converter")
HULLS = model.load(model.INPUTS)
GEOMETRY = {q["diameter"]: q for q in model.load(OUT / "geometry.json")}
HEADERS = {
    q["diameter_m"]: q for q in model.load(fore_pickups.FIT.with_name("headers.json"))
}
SIGMA = 5.670374419e-8
DAYS = 4 * 365.25 * 15


# Trial increments above the inherited ledger, no credit against unspecified allowances.
def installation(cameras, robots, retrofit=False):
    return dict(
        panels=8 * 35,
        science=4 * 25,
        service=(cameras - 4) * 6,
        processors=120,
        wiring=180,
        robots=robots * 90,
        docks=robots * 20,
        transfer_lock=350,
        rails=460,
        spares=(160 if retrofit else 40) * 6,
        **(
            dict(masts=(cameras - 4) * 4, dual_bus_upgrade=80, bypass_rail=460)
            if retrofit
            else {}
        ),
    )


def water_measurements(d):
    fit = model.load(OUT / "water-fit.json")
    if (
        d != fit["diameter_m"]
        or tuple(map(tuple, fit["sections_m"])) != habitat_budget.columns.WATER_SECTIONS
    ):
        raise ValueError("no matching Blender water sleeve measurement")
    if fit["contacts"]:
        raise ValueError("water sleeve intersects hardware")
    return fit


def water_masses(depth_cm):
    # Water density proxy 1 t/m³, excluded from the working-fluid supply.
    return [
        pi * (b - a) * (outer**2 - inner**2)
        for a, b, inner, outer in habitat_budget.columns.water_sections(depth_cm)
    ]


D4_T = 15.264 * 1.05


def inputs(
    d=DESIGN["nose_diameter_m"],
    cells=DESIGN["trapped_cells"],
    fiction=True,
    speed=0.5,
    accel=0.1,
    cameras=48,
    robots=14,
    retrofit=False,
    sleeve_cm=0,
    habitat_field=None,
    shelter_t=D4_T,
    medical=None,
    brake_loop_t=0,
):
    if not isfinite(brake_loop_t) or brake_loop_t < 0:
        raise ValueError("invalid brake coolant loop mass")
    if not isfinite(shelter_t) or shelter_t <= 0:
        raise ValueError("invalid shelter mass")
    if d not in GEOMETRY or robots not in (8, 11, 14):
        raise ValueError("unsupported installation")
    if retrofit:
        if cameras != retrofit_count(d):
            raise ValueError("camera count differs from Blender placement")
    elif cameras not in (24, 36, 48):
        raise ValueError("unsupported installation")
    spec = model.load()
    spec["mission"].update(cruise_c=speed, acceleration_g=accel)
    q = next(x for x in HULLS if x["D"] == d)
    probe = GEOMETRY[d]
    if abs(probe["capacity"] - q["capacity"]) > 1e-5:
        raise ValueError("stale geometry")
    bays = drive_fit.reservations(q["guarded_core_gap_m"])
    engine = sum(drive_fit.volume(bays[k]) for k in ("Mount", "Engine"))
    source = 2 * drive_fit.volume(bays["Partner"])
    stock = fore_pickups.trial(HEADERS[d], 0.5, 1, 18, 15)
    kg = installation(cameras, robots, retrofit)
    ledger = dict(
        arms_and_headers=stock["added_t"],
        shell=2 * pi * 6 * 22 * 0.006 * 2.7,
        decks=6 * pi * 5.9**2 * 0.012,
        equipment=6 * 1.5,
        life_support=6,
        spares=3,
        loop_fill=2,
        shelter=shelter_t,
        services=sum(kg.values()) / 1000,
        feed_and_saddles=12 * 1.2,
        source_lines=4 * 0.7,
        valves=24 * 0.015,
        hot_loop=8 * 0.35,
        backup_power=6,
    )
    if brake_loop_t:
        ledger["brake_loop"] = brake_loop_t
    if habitat_field:
        if sleeve_cm or retrofit:
            raise ValueError(
                "combined sleeve, service retrofit and coil geometry has not been measured"
            )
        if d != habitat_field["diameter_m"]:
            raise ValueError("no winding fit on this hull")
        ledger["additional_windings"] = habitat_field["installed_t"]
        probe = {**probe, "warm_view": habitat_field["warm_view"]}
    if sleeve_cm:
        fit = water_measurements(d)
        probe = {**probe, "warm_view": fit["warm_view"]}
        ledger["retained_sleeve"] = 1.05 * sum(water_masses(sleeve_cm))
    if medical:
        ledger["medical"] = medical["installed_kg"] / 1000
    food = DAYS * 1.83 / 1000
    spec["hull"].update(
        nose_diameter_m=d,
        trapped_cells=cells,
        extra_retained_t=sum(ledger.values()),
        extra_stores_t=food + habitat_budget.makeup(0.98),
        unallocated_bay_m3=engine + source,
    )
    spec["drive"].update(extra_engine_t_per_MN=1, required_engine_bay_m3=engine)
    spec["nonmagnetic_cartridges"].update(
        extra_storage_kg_per_t_antimatter=5, standby_electric_kW=2, warm_rejection_kW=3
    )
    spec["radiation_shield_magnets"].update(
        extra_system_t=16, cold_load_W=50, electric_W_per_cold_W=80
    )
    # Worst sustained repair load, including simultaneous charging.
    electric = 30 + 8 * 0.25 + 4 * 0.12 + (cameras - 4) * 0.025 + robots * 0.12 + 4
    if habitat_field:
        electric += habitat_field["control_kW"]
    if retrofit:
        electric += 0.4
    if medical:
        electric += medical["peak_kW"]
    warm = probe["warm_view"] * 2 * pi * 7 * 15 * 0.8 * 0.9 * SIGMA * 285**4 / 1000
    spec["thermal"].update(
        other_warm_kW=electric + 2,
        warm_capacity_kW=warm,
        extra_cooling_t_per_warm_MW=70,
    )
    spec["power"].update(
        continuous_supply_kW=60,
        other_electric_kW=electric,
        extra_supply_t_per_electric_MW=50,
    )
    if fiction:
        spec["drive"].update(
            exhaust_c=DESIGN["exhaust_c"], jet_efficiency=DESIGN["jet_efficiency"]
        )
        spec["thermal"]["deposition_ppm_of_jet"] = DESIGN["deposition_ppm_of_jet"]
    return spec, ledger, kg, food


def structure(r):
    # Springs in series with the axial rails, one connection at either end.
    f = model.frame
    parts = list(f.sections(115, "braced-Al10"))
    plain = list(f.sections(115, "stepped-Al10"))
    a, b, m, A, Z, EI, EA = parts[1]
    rail = 70e9 * f.RAIL_A / (b - a)
    coupling = 1 / (1 + 2 * rail / 2e8 + rail / 1e8)
    effective = plain[1][5] + coupling * (EI - plain[1][5])
    parts[1] = (a, b, m, A, Z, effective, EA)
    pcr = f.critical(parts)
    loads = {}
    for phase in ("departure", "brake_onset"):
        p = r["phases"][phase]
        force = p["thrust_MN"] * 1e6
        moment = force * (0.005 * 115 / 4 + f.ARM * r["trapped_t"] / p["mass_t"])
        stress = max(force / s[3] + moment / s[4] for s in parts) / 1e6
        loads[phase] = dict(
            buckling_ratio=pcr / force,
            stress_MPa=stress,
            lateral_Hz=pi
            / 2
            * sqrt(min(s[5] for s in parts) / (p["mass_t"] * 1000 * 115**3)),
        )
    outlet = r["phases"]["brake_onset"]["total_engine_MN"] * 500
    _, (length, compression) = fore_pickups.arms(r["nose_m"], outlet)
    arm_ratio = (
        pi**3 * 70e9 * (0.19**4 - 0.172**4) / 4 / length**2 / (-compression * 1000)
    )
    stress_range = sum(x["stress_MPa"] for x in loads.values())
    return dict(
        loads=loads,
        arm_ratio=arm_ratio,
        coupling=coupling,
        expansion_m=23e-6 * 115 * 80,
        fatigue_fraction=1e5 / 1e6 * (stress_range / 160) ** 3,
    )


def energy(r, spec):
    out = {}
    for phase, p in {**r["phases"], "shutdown": r["phases"]["coast"]}.items():
        deposited = p["jet_TW"] * spec["thermal"]["deposition_ppm_of_jet"] * 1e-6
        escape = max(0, p["nonjet_TW"] - deposited)
        out[phase] = dict(
            source_TW=p["source_TW"],
            jet_TW=p["jet_TW"],
            escape_TW=escape,
            deposited_MW=deposited * 1e6,
            residual_TW=p["nonjet_TW"] - deposited - escape,
            auxiliary_MW=spec["thermal"]["hot_base_MW"]
            + r["auxiliary"]["known_warm_kW"] / 1000,
        )
    return out


def integrated_energy(r, spec):
    # Constant proper acceleration gives exponential mass (and power) in ship time.
    totals = {}
    points = r["phases"]
    for leg, start, end in [
        ("departure", "departure", "coast"),
        ("coast", "coast", "coast"),
        ("brake", "brake_onset", "before_cutoff"),
        ("shutdown", "before_cutoff", "before_cutoff"),
    ]:
        seconds = r["legs"].get(leg + "_years", 0) * model.YEAR
        consumed = 2 * (points[start]["antimatter_t"] - points[end]["antimatter_t"])
        source = consumed * 1000 * model.C**2
        jet = source * spec["drive"]["jet_efficiency"]
        deposit = jet * spec["thermal"]["deposition_ppm_of_jet"] * 1e-6
        escape = max(0, source - jet - deposit)
        thermal = seconds * (
            spec["thermal"]["hot_base_MW"] * 1e6
            + r["auxiliary"]["known_warm_kW"] * 1000
        )
        totals[leg] = dict(
            source_J=source,
            jet_J=jet,
            escaped_J=escape,
            deposit_J=deposit,
            residual_J=source - jet - deposit - escape,
            hotel_heat_J=thermal,
        )
    return totals


def services(r, options):
    cameras = options.get("cameras", 48)
    robots = options.get("robots", 14)
    # Each separate bus must carry all encoded traffic, including robot telemetry.
    peak = 4 * 200 + (cameras - 4) * 25 + robots * 20
    idle = 8 * 0.005 + 4 * 0.12 + (cameras - 4) * 0.025 + robots * 0.12
    if options.get("retrofit"):
        idle += 0.4
    repair = idle + 8 * (0.25 - 0.005) + 4
    # Fictional independent generator. Charge 15 years at full continuous output.
    source_MW = r["spec"]["thermal"]["hot_base_MW"] + 0.060
    energy = source_MW * 1e6 * 15 * model.YEAR
    return dict(
        peak_Mbps=peak,
        bus_margin_Mbps=(5000 if options.get("retrofit") else 2500) - peak,
        standby_kW=idle,
        repair_kW=repair,
        peak_waste_kW=repair,
        feedthrough_pairs=2,
        bore_area_m2=4 * pi * 0.012**2,
        plant_energy_J=energy,
        minimum_mass_equivalent_kg=energy / model.C**2,
        reserve_t=6,
        cold_capacity_W=65,
        emergency_kW=55,
    )


def evaluate(*, drive_override=None, fiction=True, **options):
    spec, ledger, kg, food = inputs(fiction=fiction, **options)
    if drive_override is not None:
        exhaust, efficiency, ppm = drive_override
        spec["drive"].update(exhaust_c=exhaust, jet_efficiency=efficiency)
        spec["thermal"]["deposition_ppm_of_jet"] = ppm
    h = spec["hull"]
    d = h["nose_diameter_m"]
    g = GEOMETRY[d]
    if options.get("sleeve_cm"):
        g = {**g, "sky": water_measurements(d)["sky"]}
    if options.get("habitat_field"):
        g = {**g, "sky": options["habitat_field"]["sky"]}
    brake = model.ForeBrake(
        spec["mission"]["acceleration_g"], 20, full_pair_backup=True
    )
    r = model.solve(spec, measured_sky=g["sky"], fore_brake=brake)
    if "phases" not in r:
        return r
    # Fictional packaged density of 1 t/m³ on each side, equal dedicated bays.
    spec["nonmagnetic_cartridges"]["required_combined_source_bay_m3"] = (
        2 * r["phases"]["departure"]["antimatter_t"]
    )
    r = model.solve(spec, measured_sky=g["sky"], fore_brake=brake)
    if options.get("habitat_field"):
        r["winding_moment_t_m"] = options["habitat_field"]["additional_moment_t_m"]
    frame = structure(r)
    failed = r["failed"].copy()
    fit = HEADERS[d]
    if (
        fit["collisions"]
        or fit["missing"]
        or fit["shadow_m"] < 0
        or g["collisions"]
        or g["disconnected"]
        or g["residual_m"] < 0.15
    ):
        failed.append("service geometry")
    if min(x["buckling_ratio"] for x in frame["loads"].values()) < 2:
        failed.append("joint buckling")
    if frame["arm_ratio"] < 2:
        failed.append("fore arm")
    if frame["fatigue_fraction"] >= 1:
        failed.append("fatigue")
    for phase, row in energy(r, spec).items():
        if abs(row["residual_TW"]) > 1e-8:
            failed.append("energy " + phase)
    r["spec"] = spec
    bus = services(r, options)
    if bus["bus_margin_Mbps"] < 0:
        failed.append("bandwidth")
    r.update(
        services=bus,
        ledger_t=ledger,
        installation_kg=kg,
        food_t=food,
        frame=frame,
        energy=energy(r, spec),
        integrated=integrated_energy(r, spec),
        failed=failed,
        status="failed screens" if failed else "conditional only",
        assumptions=(
            "converter sensitivity"
            if drive_override is not None
            else DESIGN["drive"] if fiction else "reference drive"
        ),
        open_evidence=[
            "crew response",
            "radiation transport",
            "material endurance",
            "installed hardware ratings",
            "physical isolation",
            "coast generator",
        ],
    )
    return r


def sweep():
    for q, case, area, temp, tank in product(
        HULLS, model.frame.CASES, (1, 0.85), (1, 0.95), (1, 0.95)
    ):
        s = model.load()
        s["hull"].update(nose_diameter_m=q["D"], length_m=q["L"])
        r = model.solve(
            s,
            frame_case=case,
            area_fraction=area,
            temperature_scale=temp,
            usable_fraction=tank,
        )
        yield dict(
            d=q["D"],
            length=q["L"],
            tank_length=50 if q["L"] == 130 else 40,
            frame=case,
            area=area,
            temp=temp,
            tank=tank,
            first=next(iter(r["failed"]), None),
            fixed_t=r["additional_fixed_t"],
            fluid_m3=r["working_margin_m3"],
            frame_margin=r["ideal_frame_ratio"] - 2,
            **{k + "_MW": v["margin_MW"] for k, v in r["hot"].items()},
        )


FAULTS = (
    "none",
    "branch",
    "cell",
    "slot",
    "ring",
    "pair",
    "three fins",
    "bus",
    "ring and stuck valve",
    "both rings",
    "all power",
)


def feed_limits(cells, lost, rings, active, braking, rating):
    """Equal draw from accessible cells. One-way taps split evenly among live rings."""
    if not braking:
        slots = {i % 12 for i, v in enumerate(cells) if v > 1e-8 and i not in lost}
        return 0.001 * len(slots), len(slots), len(slots)
    outlets = [
        rings - ({"A"} if active == "branch" and i == 0 else set())
        for i in range(12)
        if i not in lost and cells[i] > 1e-8
    ]
    if not outlets or not all(outlets):
        return 0, 0, 0
    peak = max(
        sum(1 / len(ports) for ports in outlets if ring in ports) for ring in rings
    )
    # Limit by the most loaded pump and by the busiest individual tap.
    per_cell = min(0.0005 * min(map(len, outlets)), rating / peak)
    return per_cell * len(outlets), len(outlets), sum(map(len, outlets))


def flight(
    r,
    fault="none",
    inject="departure",
    steps=60,
    ring_rating=0.005,
    *,
    fault_fraction=0.5,
):
    """Fixed launch manifest. Faults never resize the ship or replenish inventory."""
    if fault not in FAULTS or inject not in ("departure", "coast", "brake"):
        raise ValueError("unknown fault or phase")
    if not 0 <= fault_fraction <= 1:
        raise ValueError("invalid phase fraction")
    if steps < 2 or ring_rating <= 0:
        raise ValueError("invalid integration steps or ring rating")
    if r["failed"]:
        return dict(first=r["failed"][0], stopped=False, trace=[])
    spec = r["spec"]
    mission = spec["mission"]
    speed = mission["cruise_c"]
    y = atanh(speed)
    legs = r["legs"]
    p = r["phases"]
    initial = p["departure"]
    cap = r["working_capacity_m3"] / 24
    # Pack fronts first up to the brake demand plus all contingency fluid.
    front = max(initial["working_t"] - 12 * cap, min(12 * cap, p["coast"]["working_t"]))
    cells = [front / 12] * 12 + [(initial["working_t"] - front) / 12] * 12
    lost = set()
    active = "none"
    time = 0
    trace = []
    axis = next(q["cell_axis_m"] for q in HULLS if q["D"] == r["nose_m"])
    sleeve_moment = 0
    if "retained_sleeve" in r["ledger_t"]:
        sections = habitat_budget.columns.WATER_SECTIONS
        center = sum((b - a) * (a + b) / 2 for a, b, _, _ in sections) / sum(
            b - a for a, b, _, _ in sections
        )
        sleeve_moment = r["ledger_t"]["retained_sleeve"] * (center - 50)
    previous = initial["working_t"]
    base_heat = spec["thermal"]["hot_base_MW"]
    plant = r["services"]
    for phase, start, end in [
        ("departure", initial, p["coast"]),
        ("coast", p["coast"], p["coast"]),
        ("brake", p["brake_onset"], p["before_cutoff"]),
        ("shutdown", p["before_cutoff"], p["before_cutoff"]),
    ]:
        duration = legs.get(phase + "_years", 0)
        for i in range(steps + 1 if duration else 1):
            t = i / steps
            if phase == inject and i == round(steps * fault_fraction):
                active = fault
                lost = {"cell": {0}, "slot": {0, 12}}.get(active, set())
                if active == "ring and stuck valve":
                    # No isolation credit when a tap remains open into a leaking ring.
                    return dict(
                        first="unisolated leak",
                        year=time + t * duration,
                        stopped=False,
                        trace=trace,
                    )
            mass = start["mass_t"] * (end["mass_t"] / start["mass_t"]) ** t
            fraction = (mass - r["cutoff_t"]) / (initial["mass_t"] - r["cutoff_t"])
            target = r["trapped_t"] + fraction * (initial["working_t"] - r["trapped_t"])
            need = previous - target
            braking = phase == "brake"
            rings = set("AB")
            if active in ("ring", "pair", "bus"):
                rings.remove("A")
            if active == "both rings":
                rings.clear()
            flow_limit, online, taps = feed_limits(
                cells, lost, rings, active, braking, ring_rating
            )
            for group in ([range(12)] if braking else [range(12, 24), range(12)]):
                available = [
                    j
                    for j in group
                    if j not in lost
                    and (
                        not braking
                        or rings - ({"A"} if j == 0 and active == "branch" else set())
                    )
                ]
                total = sum(cells[j] for j in available)
                amount = min(total, max(0, need))
                if total:
                    for j in available:
                        cells[j] *= 1 - amount / total
                need -= amount
            if need > 1e-6:
                return dict(
                    first="inaccessible fluid",
                    year=time + t * duration,
                    stopped=False,
                    trace=trace,
                )
            previous = target
            year = time + t * duration
            source = fraction * initial["antimatter_t"]
            waste = r["food_t"] * year / 15
            x = (
                r["dry_t"] * 50
                + (r["ledger_t"]["shelter"] - D4_T) * (30.9 - 50)
                + sleeve_moment
                + r.get("winding_moment_t_m", 0)
                + waste * (37 - 28)
                + source * (53.95 + 71.85)
                + 51 * sum(cells[:12])
                + 71.2 * sum(cells[12:])
            ) / mass
            offset = (
                abs(
                    sum(
                        v * complex(cos(j * pi / 6), sin(j * pi / 6))
                        for j, v in enumerate(cells)
                    )
                )
                * axis
                / mass
            )
            trim = offset / (x - 6 if braking else 114.6 - x)
            beta = tanh(
                y
                * (
                    t
                    if phase == "departure"
                    else 1 - t if braking else 0 if phase == "shutdown" else 1
                )
            )
            distance = legs["departure_ly"] * (cosh(atanh(beta)) - 1) / (cosh(y) - 1)
            if phase == "coast":
                distance += t * legs["coast_ly"]
            if braking or phase == "shutdown":
                distance = mission["distance_ly"] - distance
            hot_key = (
                "braking_three_fins"
                if active == "three fins"
                else "braking_bank" if active == "bus" else "departure"
            )
            wear = 1 - 0.005 * year
            hot = r["hot"][hot_key]["capacity_MW"] * wear
            # Forward gas and dust sensitivity. Incoming energy is independent of the drive.
            gamma = 1 / sqrt(1 - beta**2)
            gas = (
                2e5
                * 1.4
                * 1.67262e-27
                * gamma
                * beta
                * model.C**3
                * (gamma - 1)
                * pi
                * (r["nose_m"] / 2) ** 2
            )
            incident = gas * 1.01
            local = 0.3 * incident
            secondaries = 0.1 * incident
            load = (
                base_heat
                if phase in ("coast", "shutdown")
                else base_heat
                + (start["hot_load_MW"] - base_heat) * mass / start["mass_t"]
            )
            load += local / 1e6
            aux = r["auxiliary"]
            warm = spec["thermal"]["warm_capacity_kW"] * wear
            supply = (
                0
                if active == "all power"
                else (
                    plant["emergency_kW"]
                    if active == "bus"
                    else spec["power"]["continuous_supply_kW"]
                )
            ) * wear
            jet = (
                0
                if phase in ("coast", "shutdown")
                else start["jet_TW"] * mass / start["mass_t"]
            )
            flow = (
                jet
                * 1e12
                / (model.C**2 * (1 / sqrt(1 - spec["drive"]["exhaust_c"] ** 2) - 1))
            )
            # Water proxy, Darcy friction head plus adverse acceleration and fittings.
            velocity = flow / (1000 * pi * 0.005**2)
            # Laminar 1 mPa s proxy, with the whole stream in one 10 mm bore.
            pressure = (
                32 * 0.001 * 100 * velocity / 0.01**2
                + 20 * 1000 * velocity**2 / 2
                + 1000 * mission["acceleration_g"] * 9.80665 * 100
            )
            pressure_margin = 200000 - pressure if jet else 200000
            row = dict(
                phase=phase,
                year=year,
                distance_ly=distance,
                beta=beta,
                mass_t=mass,
                working_t=sum(cells),
                stranded_t=sum(cells[j] for j in lost),
                each_source_t=source,
                food_t=r["food_t"] - waste,
                waste_t=waste,
                cg_x_m=x,
                cg_radial_m=offset,
                trim_rad=trim,
                hot_K=1300 * (load / hot) ** 0.25,
                warm_K=285 * (aux["known_warm_kW"] / warm) ** 0.25,
                flow_kg_s=flow,
                active_paths=online,
                open_ports=taps,
                pump_margin_Pa=pressure_margin,
                wear_factor=wear,
                flow_margin_kg_s=flow_limit - flow,
                incident_gas_W=gas,
                incident_dust_W=0.01 * gas,
                screen_heat_W=local,
                screen_secondaries_W=secondaries,
                screen_unassigned_W=incident - local - secondaries,
                hot_margin_MW=hot - load,
                warm_margin_kW=warm - aux["known_warm_kW"],
                cold_margin_W=plant["cold_capacity_W"] * wear
                - spec["radiation_shield_magnets"]["cold_load_W"],
                power_margin_kW=supply - aux["known_electric_kW"],
            )
            trace.append(row)
            for name, margin in [
                ("power", row["power_margin_kW"]),
                ("cold", row["cold_margin_W"]),
                ("warm", warm - aux["known_warm_kW"]),
                ("hot", hot - load),
                ("flow", flow_limit - flow),
                ("pump head", pressure_margin),
                ("trim", 0.025 - trim),
            ]:
                if margin < -1e-8:
                    return dict(first=name, year=year, stopped=False, trace=trace)
        time += duration
    return dict(first=None, stopped=True, trace=trace)


def summary(r):
    return dict(
        selected_design=r["nose_m"] == DESIGN["nose_diameter_m"]
        and r["assumptions"] == DESIGN["drive"],
        diameter=r["nose_m"],
        drive=r["assumptions"],
        exhaust_c=r["spec"]["drive"]["exhaust_c"],
        efficiency=r["spec"]["drive"]["jet_efficiency"],
        ppm=r["spec"]["thermal"]["deposition_ppm_of_jet"],
        cells=r["spec"]["hull"]["trapped_cells"],
        departure_t=r["phases"]["departure"]["mass_t"],
        thrust_MN=r["phases"]["departure"]["thrust_MN"],
        years=r["onboard_years"],
        fluid_m3=r["working_margin_m3"],
        bay_m3=r["bay_margin_m3"],
        fixed_t=r["additional_fixed_t"],
        arm_ratio=r["frame"]["arm_ratio"],
        failed=r["failed"],
        **{k + "_MW": v["margin_MW"] for k, v in r["hot"].items()},
    )


def mission_report(r, cameras):
    if __package__:
        from .crew_radiation import budget
    else:
        from crew_radiation import budget
    rows = GEOMETRY[r["nose_m"]]["camera"][str(cameras)]
    return dict(
        **summary(r),
        unknowns=r["open_evidence"],
        radiation_status="unverified",
        zero_prior_mean_limit_mSv_day=budget(r["onboard_years"])[
            "mean_rate_must_be_below_mSv_day"
        ],
        blind=sum(x["blind"] for x in rows.values()),
        bus_losses=sum(x["second_lost_after_bus"] for x in rows.values()),
        faults={f: flight(r, f)["first"] for f in FAULTS},
    )


def compare(speed=0.5, accel=0.1, cells=DESIGN["trapped_cells"], cameras=48, robots=14):
    return [
        mission_report(
            evaluate(
                d=d,
                fiction=fiction,
                speed=speed,
                accel=accel,
                cells=cells,
                cameras=cameras,
                robots=robots,
            ),
            cameras,
        )
        for d, fiction in product(GEOMETRY, (False, True))
    ]


def retrofit_count(d):
    zones = GEOMETRY[d]["service_layout"]
    if not zones or not all(zones.values()):
        raise ValueError("no service layout for this hull")
    return 4 + sum(row["count"] for row in zones.values())


def service_review():
    if __package__:
        from .mission_trials import replacement_trials
    else:
        from mission_trials import replacement_trials
    d = DESIGN["nose_diameter_m"]
    zones = GEOMETRY[d]["service_layout"]
    cameras = retrofit_count(d)
    r = evaluate(cameras=cameras, retrofit=True)
    return dict(
        cameras=cameras,
        science=4,
        coverage={
            k: dict(
                heads=v["count"], min_views_after_bus_loss=min(map(min, v["by_bus"]))
            )
            for k, v in zones.items()
        },
        original_bus_margin_Mbps=2500 - r["services"]["peak_Mbps"],
        services=r["services"],
        installation_kg=r["installation_kg"],
        balance=summary(r),
        slot_stop=flight(r, "slot")["stopped"],
        replacement_trials=list(replacement_trials(cameras)),
    )


def selected(**options):
    return mission_report(evaluate(**options), options.get("cameras", 48))


def write():
    if __package__:
        from .crew_radiation import audit
        from .mission_trials import trials
    else:
        from crew_radiation import audit
        from mission_trials import trials
    import csv

    rows = list(sweep())
    with (OUT / "sweep.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    r = evaluate()
    trace = flight(r, "slot")["trace"]
    faults = []
    for cells in (0, 1, 2):
        test = evaluate(cells=cells)
        for f, phase in product(FAULTS, ("departure", "coast", "brake")):
            a = flight(test, f, phase)
            a.pop("trace")
            faults.append(dict(cells=cells, fault=f, inject=phase, **a))
    for rate in (0.003, 0.005):
        test = flight(r, "ring", ring_rating=rate)
        faults.append(
            dict(
                cells=2,
                fault="ring",
                inject="departure",
                rating_kg_s=rate,
                stopped=test["stopped"],
                first=test["first"],
            )
        )
    sensitivity = []
    for exhaust, efficiency, ppm in product((0.65, 0.85), (0.5, 0.9), (0.25, 0.12)):
        variant = evaluate(drive_override=(exhaust, efficiency, ppm))
        row = summary(variant)
        row.pop("drive")
        sensitivity.append(dict(parameter="converter", **row))
    for key, vals in [("speed", [0.45, 0.5, 0.55, 0.9]), ("accel", [0.08, 0.1, 0.15])]:
        for v in vals:
            try:
                row = summary(evaluate(**{key: v}))
            except ValueError as err:
                row = dict(error=str(err))
            sensitivity.append(dict(parameter=key, value=v, **row))
    for name, value in [
        ("comparison", compare(cells=1) + compare()),
        ("candidate", r),
        ("crew-radiation", audit(r)),
        ("service-review", service_review()),
        ("slot-flight", trace),
        ("failures", faults),
        ("sensitivity", sensitivity),
        ("trials", trials(trace)),
    ]:
        (OUT / (name + ".json")).write_text(
            json.dumps(value, indent=2, allow_nan=False) + "\n"
        )


def serve(port):
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from urllib.parse import urlsplit, parse_qs

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            url = urlsplit(self.path)
            content = "application/json"
            if url.path == "/":
                body = (model.ROOT / "tools/mission.html").read_bytes()
                content = "text/html; charset=utf-8"
            elif url.path == "/compare":
                try:
                    types = dict(
                        speed=float, accel=float, cameras=int, cells=int, robots=int
                    )
                    args = {k: types[k](v[0]) for k, v in parse_qs(url.query).items()}
                    body = json.dumps(compare(**args), allow_nan=False).encode()
                except (KeyError, ValueError, OverflowError) as err:
                    body = json.dumps(dict(error=str(err))).encode()
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", content)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    print(f"http://127.0.0.1:{port}", flush=True)
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument(
        "--compare",
        action="store_true",
        help="Include all hulls and the reference drive",
    )
    mode.add_argument("--serve", type=int, metavar="PORT")
    parser.add_argument("--speed", type=float, default=0.5)
    parser.add_argument("--accel", type=float, default=0.1)
    parser.add_argument("--cells", type=int, default=DESIGN["trapped_cells"])
    parser.add_argument("--cameras", type=int, default=48)
    parser.add_argument("--robots", type=int, default=14)
    args = vars(parser.parse_args())
    write_files = args.pop("write")
    port = args.pop("serve")
    report = compare if args.pop("compare") else selected
    try:
        if write_files:
            write()
        elif port is not None:
            serve(port)
        else:
            print(json.dumps(report(**args), indent=2, allow_nan=False))
    except (ValueError, OverflowError) as err:
        parser.error(str(err))
