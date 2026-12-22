"""Orion paired brake loop sensitivity. SI except labeled kW, MW and tonnes."""

import json
from math import expm1, pi

if __package__:
    from . import mission, thermal_crosstalk as thermal
else:
    import mission, thermal_crosstalk as thermal

OUT = mission.OUT
BORE = 0.18
WALL = BORE / 2 + 0.002
RHO = 450
CP = 4200
HOT, COOL = 1500, 1300
BAY = 40.8 - 18.21


def leakage(temp, radius, jacket, shields=40, epsilon=0.05, bridge=0.01):
    """W/m to a 285 K sink. Series of diffuse-gray concentric vacuum gaps."""
    if not 0 < epsilon <= 1 or shields < 0 or not 0 < radius < jacket or bridge < 0:
        raise ValueError("invalid blanket")
    radii = [radius + (jacket - radius) * i / (shields + 1) for i in range(shields + 2)]
    resistance = sum(
        1 / (epsilon * a) + (1 / epsilon - 1) / b for a, b in zip(radii, radii[1:])
    )
    return 2 * pi * mission.SIGMA * (temp**4 - 285**4) / resistance + bridge * (
        temp - 285
    )


def hardware(fit):
    lengths = [x["length_m"] for x in fit["lines"].values()]
    length = sum(lengths)
    # Trial masses per installed metre including the filled spare circuits.
    pipe = pi * (WALL**2 - (BORE / 2) ** 2) * 8200
    fluid = pi * (BORE / 2) ** 2 * RHO
    jacket = 6  # foils, spacers, containment and hangers
    return dict(
        installed_m=length,
        longest_m=max(lengths),
        pipe_t=pipe * length / 1000,
        fluid_t=fluid * length / 1000,
        jacket_t=jacket * length / 1000,
        mass_t=(pipe + fluid + jacket) * length / 1000,
    )


def hydraulic(load_kW, length, delta=HOT - COOL, bore=BORE):
    # Two operating outlets in parallel. Each has one out-and-back circuit.
    flow = load_kW * 1000 / (CP * delta)
    velocity = flow / (2 * RHO * pi * (bore / 2) ** 2)
    loss = (0.018 * 2 * length / bore + 12) * RHO * velocity**2 / 2
    return dict(
        kg_s=flow,
        velocity_m_s=velocity,
        loss_kPa=loss / 1000,
        pump_kW=flow / RHO * loss / 0.70 / 1000,
    )


# CIE 1924 photopic V(lambda) sampled at 10 nm, 380–780 nm.
V = (
    0.000039,
    0.00012,
    0.000396,
    0.00121,
    0.004,
    0.0116,
    0.023,
    0.038,
    0.06,
    0.091,
    0.13902,
    0.20802,
    0.323,
    0.503,
    0.71,
    0.862,
    0.954,
    0.99495,
    0.995,
    0.952,
    0.87,
    0.757,
    0.631,
    0.503,
    0.381,
    0.265,
    0.175,
    0.107,
    0.061,
    0.032,
    0.017,
    0.00821,
    0.004102,
    0.002091,
    0.001047,
    0.00052,
    0.000249,
    0.00012,
    0.00006,
    0.00003,
    0.000015,
)


def luminance(temp, emissivity=0.9):
    """Normal surface luminance in cd/m², gray emitter in darkness."""
    h, c, k = 6.62607015e-34, 299792458, 1.380649e-23
    total = 0
    for i, weight in enumerate(V):
        wavelength = (380 + 10 * i) * 1e-9
        total += (
            weight
            * 2
            * h
            * c
            * c
            / wavelength**5
            / expm1(h * c / (wavelength * k * temp))
        )
    return 683 * emissivity * total * 1e-8


def illumination(ship):
    result = {}
    for fault, key, label in (
        ("none", "departure", "brake"),
        ("bus", "braking_bank", "bank"),
        ("three fins", "braking_three_fins", "damaged"),
    ):
        flight = mission.flight(ship, fault, "brake", fault_fraction=0)
        if not flight["stopped"]:
            raise ValueError(flight["first"])
        for phase in ("departure", "coast", "brake"):
            if phase != "brake" and fault != "none":
                continue
            row = next(x for x in flight["trace"] if x["phase"] == phase)
            cap = ship["hot"][key]["capacity_MW"] * row["wear_factor"]
            peak = row["hot_K"]
            result[phase if fault == "none" else label] = dict(
                capacity_MW=cap,
                load_MW=cap - row["hot_margin_MW"],
                peak_K=peak,
                tip_K=peak * 1250 / 1300,
                peak_cd_m2=luminance(peak),
                wien_um=2897.77 / peak,
            )
    return result


def compare(ship, fit, paths, wrap):
    trace = mission.flight(ship, "three fins", "brake", fault_fraction=0)["trace"]
    brake = [r for r in trace if r["phase"] == "brake"]
    if len(brake) < 2 or ship["failed"]:
        raise ValueError(ship["failed"] or "missing brake")
    base = ship["spec"]["thermal"]["hot_base_MW"] * 1000
    length = hardware(fit)["longest_m"]
    radius = fit["jacket_radius_m"]
    cases = {}
    for name, layers, epsilon, bridge, feed_eps in [
        ("reference", 40, 0.05, 0.01, 0.05),
        ("thin", 10, 0.05, 0.01, 0.05),
        ("aged", 40, 0.15, 0.03, 0.05),
        ("bare_feeds", 40, 0.05, 0.01, 0.8),
        ("bare_return", 0, 0.8, 0.01, 0.05),
    ]:
        # Charge both legs of both active circuits. Spares isolated and cold.
        line = (
            2
            * sum(
                leakage(t, WALL, radius, layers, epsilon, bridge) for t in (HOT, COOL)
            )
            / 1000
        )
        cases[name] = {}
        for stage, row, phase in (
            ("onset", brake[0], "brake_onset"),
            ("cutoff", brake[-1], "before_cutoff"),
        ):
            deposit = ship["energy"][phase]["deposited_MW"] * 1000
            extra = base + row["screen_heat_W"] / 1000
            pump = hydraulic(deposit, length)
            # Assign the entire circuit loss away from the fins. Sweep how
            # much lands on the habitat. Pump electrical losses charged warm.
            loss = line * length
            if loss >= deposit:
                cases[name][stage] = dict(
                    line_loss_kW=loss, invalid="loss exceeds source"
                )
                continue
            r = thermal.balance(
                paths,
                "damaged",
                deposit - loss,
                deposit - loss + extra,
                row["warm_margin_kW"],
                wrap=wrap,
                feed_K=600,
                feed_emissivity=feed_eps,
            )
            warm = r["propulsion"] + line * BAY
            margin = r["margin"] - line * BAY - pump["pump_kW"]
            # Extra series pressure loss the new pumps could afford before
            # reaching the worn emergency bus limit under repair load.
            reserve = (
                ship["services"]["emergency_kW"] * row["wear_factor"]
                - ship["auxiliary"]["known_electric_kW"]
                - pump["pump_kW"]
            )
            cases[name][stage] = dict(
                unused_head_kPa=reserve * 0.70 * RHO / pump["kg_s"],
                line_loss_kW=loss,
                bay_kW=line * BAY,
                feed_kW=r["feed"],
                propulsion_to_habitat_kW=warm,
                fin_kW=r["fin_load"],
                warm_margin_kW=margin,
                all_leak_margin_kW=margin - line * (length - BAY),
                unresolved_kW=r["unresolved"],
                winding_kW=r["winding"],
                pump=pump,
                electric_margin_kW=row["power_margin_kW"] - pump["pump_kW"],
                emergency_margin_kW=reserve,
                narrow_pump_kW=hydraulic(deposit, length, bore=0.16)["pump_kW"],
                half_delta_pump_kW=hydraulic(deposit, length, 100)["pump_kW"],
            )
    return cases


def study():
    fit = mission.model.load(OUT / "hot-return-fit.json")
    paths = mission.model.load(OUT / "thermal-paths.json")
    hardware_data = hardware(fit)
    results = dict(hardware=hardware_data, baseline=illumination(mission.evaluate()))
    for name, wrap in (("base", False), ("wrap", True)):
        cost = (
            mission.model.load(OUT / "magnetic-budget.json")["wrap"]["cost"]
            if wrap
            else None
        )
        ship = mission.evaluate(
            brake_loop_t=hardware_data["mass_t"], habitat_field=cost
        )
        results[name] = dict(
            fluid_margin_m3=ship["working_margin_m3"],
            fins=illumination(ship),
            cases=compare(ship, fit, paths, wrap),
        )
    return results


if __name__ == "__main__":
    (OUT / "hot-return.json").write_text(json.dumps(study(), indent=2) + "\n")
