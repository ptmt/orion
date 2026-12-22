"""Regression checks on the measured Blender power layout."""

import json
from pathlib import Path
import unittest

OUT = Path(__file__).resolve().parents[1] / "docs/evidence/mission"


class GeneratorFit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fit = json.loads((OUT / "generator-fit.json").read_text())
        cls.plant = json.loads((OUT / "generator-trade.json").read_text())["cases"][
            "antimatter"
        ]

    def test_separation_and_access(self):
        fit = self.fit
        self.assertFalse(fit["clashes"])
        self.assertEqual(len(fit["interfaces"]["foot_contacts"]), 4)
        angles = fit["bank_azimuth_deg"]
        self.assertEqual(angles["B"] - angles["A"], 180)
        self.assertAlmostEqual(
            fit["module_separation_m"], 2 * fit["module_radius_station_m"]
        )
        self.assertGreater(fit["shadow_margin_m"], 0.08)
        self.assertGreater(fit["service"]["route_margin_m"], 1)
        self.assertEqual(fit["service"]["recorded_rays"], 184)
        self.assertEqual(fit["service"]["blocked_by_new"], 0)

    def test_each_bank_alone(self):
        case = self.fit["selected"]
        for bank in ("A", "B"):
            panels = [p for p in case["panels"] if p["name"].startswith(bank)]
            self.assertEqual(len(panels), 10)
            main, trim = [], []
            for p in panels:
                self.assertEqual(p["hot"], 0)
                self.assertTrue(0.99 < p["out"] <= 1)
                local = "trim" in p["name"]
                T = 320 if local else 400
                flux = 5.670374419e-8 * (T**4 - 200**4) * 0.90 * 0.92 * 0.925 / 1000
                (trim if local else main).append(2 * p["length_m"] * flux * p["out"])
            self.assertEqual(len(main), 8)
            self.assertEqual(len(trim), 2)
            duty = sum(sorted(main)[:-2])
            self.assertAlmostEqual(duty, case["banks"][bank]["six_out_kW"])
            self.assertGreater(duty, self.plant["main_loop_kW"])
            self.assertGreater(min(trim), self.plant["local_losses_kW"])
            self.assertAlmostEqual(
                duty, self.fit["coarse"][bank]["six_out_kW"], delta=0.05
            )
            self.assertLess(
                self.fit["original"]["banks"][bank]["six_out_kW"],
                self.plant["main_loop_kW"],
            )

    def test_other_radiators(self):
        before, after = self.fit["warm_view"]
        self.assertLess(abs(after - before), 0.002)
        before, after = self.fit["hot"]
        self.assertAlmostEqual(
            before["damaged_bank_mw"], after["damaged_bank_mw"], delta=0.01
        )


if __name__ == "__main__":
    unittest.main()
