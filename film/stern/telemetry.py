"""Last powered mission sample and the particle layer for the bridge display."""

import json
from math import pi, dist
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import hot_return
import mission
import magnetic_shield


def cutoff():
    budget = mission.model.load(hot_return.OUT / "magnetic-budget.json")["wrap"]
    loop = hot_return.hardware(
        mission.model.load(hot_return.OUT / "hot-return-fit.json")
    )
    ship = mission.evaluate(brake_loop_t=loop["mass_t"], habitat_field=budget["cost"])
    rows = mission.flight(ship, "none", "brake", fault_fraction=0)["trace"]
    return next(row for row in reversed(rows) if row["phase"] == "departure")


def main():
    import ions
    import numpy as np

    out = ROOT / "renders/stern"
    sample = cutoff()
    # Single face, steady equilibrium. Independent of magnet refrigeration.
    area = pi * (mission.DESIGN["nose_diameter_m"] / 2) ** 2
    sample["screen_estimate_K"] = (
        sample["screen_heat_W"] / (area * mission.SIGMA * 0.9)
    ) ** 0.25
    sample["field_T"] = dist(
        (0, 0, 0),
        magnetic_shield.field_at((24, 7.8, 0), magnetic_shield.LAYOUTS["wrap"]),
    )
    paths = []
    for xyz, s, _, phase in ions.stream(out / "trace", sample["beta"]):
        if abs(xyz[0, 2]) > 4:
            continue
        # A thin slice near the drawing plane, extended upstream for the display.
        x0, y0 = xyz[0, :2]
        path = np.stack(
            (
                np.interp(np.arange(0, 120, 0.25), s, xyz[:, 0]),
                np.interp(np.arange(0, 120, 0.25), s, xyz[:, 1]),
            ),
            axis=1,
        )
        approach = np.array([(x0 + i * 0.25, y0) for i in range(-160, 0)])
        paths.append([phase, np.concatenate((approach, path)).round(3).tolist()])
    print(len(paths), sample)
    (out / "long/telemetry.json").write_text(
        json.dumps(dict(sample=sample, ions=paths))
    )


if __name__ == "__main__":
    main()
