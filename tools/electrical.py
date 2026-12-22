"""Orion electrical load study. Run from the repository root to refresh the CSV."""

import csv
import sys

if __package__:
    from . import hot_return, medical_support, mission
else:
    import hot_return, medical_support, mission

# Tour glazing from film/shots/habitat_fit.py. Counts lit during a work shift.
# Deck: installed, width (m), height (m), lit by day.
WINDOWS = {
    "D1": (1, 5.54, 1.43, 1),
    "D2": (4, 1.93, 0.48, 1),
    "D3": (1, 3.75, 0.91, 1),
    "D5": (2, 1.32, 1.02, 0),
}
PANEL_W_M2 = 309 / (1.2249 * 0.6962)  # LG 55EF5K typical, external area proxy
DELIVERY = 0.95
OUT = mission.OUT / "electrical.csv"


def windows(mode, watts_m2=PANEL_W_M2):
    """Power at panel inputs, including 5 W per blanked window."""
    result = {}
    for deck, (count, width, height, day) in WINDOWS.items():
        lit = {"day": day, "night": int(deck == "D2"), "all": count, "dark": 0}[mode]
        dim = 0.4 if mode == "night" else 1
        result[deck] = (lit * width * height * watts_m2 * dim + (count - lit) * 5) / 1000
    return result


# Trial kW replacing the unresolved 30 kW in mission.inputs. Work and sleep
# values are shift averages. The last column is a proposed rescue configuration.
#                                              Work   Sleep  Rescue
ALLOWANCES = {
    "Air revitalization and oxygen":            (5.0,   5.0,   5.0),
    "Water recovery and sanitation":            (3.0,   3.0,   3.0),
    "Ventilation and humidity":                 (3.0,   3.0,   3.0),
    "Warm circulation":                         (1.0,   1.0,   1.0),
    "Flight computers and navigation":          (2.0,   2.0,   2.0),
    "Communications and data links":            (1.5,   0.5,   1.5),
    "Science processing and crew computing":    (2.0,   0.5,   0.0),
    "Lighting and independent alarms":          (1.2,   0.3,   0.6),
    "Cold food storage":                        (0.8,   0.8,   0.8),
    "Cooking and hot water":                    (1.5,   0.0,   0.0),
    "Exercise and workshop tools":              (1.0,   0.0,   0.0),
    "Task displays and wired terminals":        (0.5,   0.1,   0.1),
}
# Label, phase at entry, window mode, external repair, peak medical, shedding.
CASES = (
    ("Departure", "departure", "day", False, False, False),
    ("Coast day", "coast", "day", False, False, False),
    ("Coast night", "coast", "night", False, False, False),
    ("Changeover", "coast", "day", False, False, False),
    ("Braking", "brake", "day", False, False, False),
    ("Repair", "brake", "day", True, False, False),
    ("Overlap", "brake", "all", True, True, False),
    ("Rescue", "brake", "dark", False, True, True),
)


def study():
    medical = medical_support.payload()
    wrap = mission.model.load(mission.OUT / "magnetic-budget.json")["wrap"]["cost"]
    pipes = hot_return.hardware(mission.model.load(mission.OUT / "hot-return-fit.json"))
    ship = mission.evaluate(
        habitat_field=wrap, brake_loop_t=pipes["mass_t"], medical=medical
    )
    flight = mission.flight(ship)
    if not flight["stopped"]:
        raise ValueError(flight["first"])
    spec = ship["spec"]
    pumps = hot_return.hydraulic(
        ship["energy"]["brake_onset"]["deposited_MW"] * 1000, pipes["longest_m"]
    )
    # Keep the existing service charges except the flat 8-panel allowance.
    # The 86-head retrofit is an electrical overlay on the 48-head pump trial.
    service = mission.services(ship, dict(cameras=86, retrofit=True))
    results = {}
    for label, phase, mode, repair, peak, shed in CASES:
        row = next(r for r in flight["trace"] if r["phase"] == phase)
        column = 2 if shed else int(mode == "night")
        trial = {name: values[column] for name, values in ALLOWANCES.items()}
        trial["Aft hot loop pumps"] = 1.0 if phase == "coast" else 3.0
        trial["Drive feed and valve controls"] = 0.5 if phase == "coast" else 2.0
        trial["Furniture robot"] = 1.0 if label == "Changeover" else 0.0
        panels = windows(mode)
        loads = dict(trial)
        loads.update({f"{deck} virtual windows": kw for deck, kw in panels.items()})
        loads.update({
            "Four science cameras": 4 * 0.12,
            "82 service cameras": 82 * 0.025,
            "14 exterior robots": 14 * 0.12,
            "Retrofit network": 0.4,
            "Repair and charging increment": (
                service["repair_kW"] - service["standby_kW"] - 8 * (0.25 - 0.005)
                if repair else 0.0
            ),
            "Cartridge standby": spec["nonmagnetic_cartridges"]["standby_electric_kW"],
            "Shield refrigeration": ship["auxiliary"]["shield_cooler_electric_kW"],
            "Habitat magnet controls": wrap["control_kW"],
            "Medical and retrieval": medical["peak_kW" if peak else "standby_kW"],
            "Forward brake coolant pumps": pumps["pump_kW"] if phase == "brake" else 0.0,
        })
        delivered = sum(loads.values())
        required = delivered / DELIVERY
        normal = spec["power"]["continuous_supply_kW"] * row["wear_factor"]
        emergency = service["emergency_kW"] * row["wear_factor"]
        # Vary just the newly assigned equipment loads, holding screens and
        # existing subsystem budgets fixed. Totals below are at the source.
        swing = sum(trial.values()) * 0.25 / DELIVERY
        results[label] = {
            **loads,
            "Equipment total": delivered,
            "Distribution loss": required - delivered,
            "Generator output required": required,
            "Normal supply after wear": normal,
            "Emergency supply after wear": emergency,
            "Normal margin": normal - required,
            "Emergency margin": emergency - required,
            "Required with allowances -25%": required - swing,
            "Required with allowances +25%": required + swing,
            "Required with windows at 200 W per m2": (
                delivered - sum(panels.values()) + sum(windows(mode, 200).values())
            ) / DELIVERY,
            "Required with 48 cameras": required - (
                service["standby_kW"] - ship["services"]["standby_kW"]
            ) / DELIVERY,
        }
    return results


def write_csv(rows, stream):
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["Electrical power (kW)", *rows])
    for key in next(iter(rows.values())):
        writer.writerow([key, *(f"{row[key]:.3f}" for row in rows.values())])


if __name__ == "__main__":
    results = study()
    with OUT.open("w", newline="") as output:
        write_csv(results, output)
    write_csv(results, sys.stdout)
