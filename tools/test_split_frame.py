"""Numerical regression checks. Run with Python after Blender's --frame-sweep."""

import json
from pathlib import Path
import sys
import unittest
from math import hypot, pi

if __package__:
    from . import check_split_frame as f
else:
    import check_split_frame as f

fixture = Path(__file__).resolve().parents[1] / "docs/evidence/split-frame/inputs.json"
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1].endswith(".json"):
    fixture = Path(sys.argv.pop(1))
rows = json.loads(fixture.read_text())


class Mechanics(unittest.TestCase):
    def test_uniform_pinned_solution(self):
        for length in (115, 130):
            parts = list(f.sections(length, "uniform-Al10"))
            self.assertAlmostEqual(
                f.critical(parts), pi**2 * parts[0][5] / length**2, places=6
            )

    def test_reverse_station_order(self):
        parts = list(f.sections(115, "braced-Al10"))
        self.assertAlmostEqual(f.critical(parts), f.critical(parts[::-1]), places=6)

    def test_ledger(self):
        self.assertAlmostEqual(f.W, 4.371206, places=6)
        for q in rows:
            row = f.screen(q, "braced-Al10")
            self.assertAlmostEqual(
                q["single_trapped_margin_m3"] - row["single_m3"],
                f.W * (row["spine_t"] + row["pickups_t"] + row["disk_t"]),
                delta=0.001,
            )
            for loss in (0, 1, 2):
                phases = list(f.phases(row, loss))
                if loss:
                    self.assertAlmostEqual(
                        phases[0]["working_t"]
                        + row["single_m3" if loss == 1 else "pair_m3"],
                        q["capacity"],
                    )
                for p in phases:
                    self.assertAlmostEqual(
                        p["total_t"], row["dry_t"] + p["working_t"] + p["source_t"]
                    )
                    self.assertAlmostEqual(
                        hypot(p["y_m"], p["z_m"]) * p["axial_MN"], abs(p["torque_MNm"])
                    )
                    if not loss:
                        self.assertEqual(p["torque_MNm"], 0.0)

    def test_geometry_and_margins(self):
        for q in rows:
            r = f.screen(q, "braced-Al10")
            b = f.bounds(r, q)
            self.assertLess(b["uncoupled"], b["half"])
            self.assertLess(b["half"], b["full"])
            self.assertLess(b["three_fin_margin_MW"], r["bank_MW"])
            self.assertLess(r["pair_m3"], 0)
            if q["D"] > 17:
                self.assertGreater(r["guard_mm"], 150)
            self.assertEqual(r["crossed_members"], 12 if q["L"] == 130 else 0)
            self.assertEqual(r["single_m3"] > 0, q["D"] >= 19)
        trial = f.screen(next(q for q in rows if q["D"] == 19), "braced-Al10")
        controls = list(f.connections(trial))
        self.assertAlmostEqual(
            controls[0]["rail3_ratio"], 4 * controls[0]["rail6_ratio"]
        )
        self.assertAlmostEqual(controls[2]["axial_MN"], 10 * controls[0]["axial_MN"])
        self.assertGreater(controls[0]["euler_ratio"], 2)
        self.assertLess(controls[1]["euler_ratio"], 1)
        for c in f.cuts(trial):
            self.assertAlmostEqual(c["aft_push_MN"], -c["aft_pull_MN"])
            self.assertGreaterEqual(c["fore_push_MN"], -1e-10)


if __name__ == "__main__":
    unittest.main()
