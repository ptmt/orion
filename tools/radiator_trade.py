"""Sensitivity of the selected mission to radiator temperatures and heat leakage."""

import json
from pathlib import Path

if __package__:
    from . import mission
else:
    import mission


def main():
    path = Path(__file__).resolve().parents[1] / "docs/evidence/mission/candidate.json"
    ship = json.loads(path.read_text())
    flight = mission.flight(ship, "three fins", "brake", fault_fraction=0)
    if not flight["stopped"]:
        raise ValueError(flight["first"])
    warm = ship["auxiliary"]["known_warm_kW"]
    for phase, key in [("departure", "departure"), ("brake", "braking_three_fins")]:
        rows = [r for r in flight["trace"] if r["phase"] == phase]
        row = max(rows, key=lambda r: r["hot_K"])
        capacity = ship["hot"][key]["capacity_MW"] * row["wear_factor"]
        load = capacity - row["hot_margin_MW"]
        print(f"{phase} year {row['year']:.3f}: {load:.3f} MW / {capacity:.3f} MW")
        print(f"Warm area fraction at 285 K: {warm / (warm + row['warm_margin_kW']):.2%}")
        print(f"Warm headroom / hot load: {row['warm_margin_kW'] / (1000 * load):.4%}")
        # Scale the entire 1300–1250 K profile, preserving relative sky weights.
        for factor in (1, 0.9):
            minimum = 1300 * (load / (capacity * factor)) ** 0.25
            print(f"Extra capacity factor {factor}: minimum peak {minimum:.1f} K")
            for peak in (1300, 1250, 1200, 1150):
                margin = capacity * factor * (peak / 1300) ** 4 - load
                print(f"  {peak} K: {margin:+.2f} MW")


if __name__ == "__main__":
    main()
