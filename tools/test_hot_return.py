from math import dist, pi
import unittest
from xml.etree import ElementTree

if __package__:
    from . import hot_return as h
else:
    import hot_return as h


class HotReturn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fit = h.mission.model.load(h.OUT / "hot-return-fit.json")
        cls.result = h.study()

    def test_connections_and_mass(self):
        self.assertFalse(self.fit["clashes"])
        self.assertGreater(self.fit["bore_clearance_m"], 0)
        self.assertEqual(len(self.fit["lines"]), 8)
        for line in self.fit["lines"].values():
            self.assertFalse(line["missing"])
            points = line["points"]
            self.assertAlmostEqual(
                line["length_m"],
                sum(dist(a, b) for a, b in zip(points, points[1:])),
                delta=0.0001,
            )
        mass = self.result["hardware"]
        self.assertAlmostEqual(
            mass["mass_t"], mass["pipe_t"] + mass["fluid_t"] + mass["jacket_t"]
        )
        self.assertGreater(
            self.result["base"]["fins"]["departure"]["load_MW"],
            self.result["baseline"]["departure"]["load_MW"],
        )
        with self.assertRaises(ValueError):
            h.mission.evaluate(brake_loop_t=-1)

    def test_black_cylinder_and_shields(self):
        ideal = h.leakage(1500, 0.092, 0.14, 0, 1, 0)
        self.assertAlmostEqual(
            ideal, 2 * pi * 0.092 * h.mission.SIGMA * (1500**4 - 285**4)
        )
        self.assertEqual(h.leakage(285, 0.092, 0.14), 0)
        self.assertLess(h.leakage(1500, 0.092, 0.14), h.leakage(1500, 0.092, 0.14, 10))

    def test_pump_and_insulation(self):
        for name in ("base", "wrap"):
            cases = self.result[name]["cases"]
            r = cases["reference"]["onset"]
            self.assertAlmostEqual(r["half_delta_pump_kW"], 8 * r["pump"]["pump_kW"])
            self.assertGreater(r["all_leak_margin_kW"], r["unresolved_kW"])
            self.assertLess(cases["bare_feeds"]["onset"]["warm_margin_kW"], 0)
            self.assertLess(cases["thin"]["onset"]["all_leak_margin_kW"], 0)
            self.assertAlmostEqual(
                r["warm_margin_kW"] - r["all_leak_margin_kW"],
                r["line_loss_kW"] - r["bay_kW"],
            )
            self.assertAlmostEqual(
                r["line_loss_kW"] + r["fin_kW"],
                cases["thin"]["onset"]["line_loss_kW"]
                + cases["thin"]["onset"]["fin_kW"],
            )
            self.assertGreater(r["emergency_margin_kW"], 0)
            self.assertLess(
                r["emergency_margin_kW"] + r["pump"]["pump_kW"], r["narrow_pump_kW"]
            )

    def test_glow_and_outputs(self):
        fins = self.result["base"]["fins"]
        self.assertAlmostEqual(fins["brake"]["load_MW"], fins["damaged"]["load_MW"])
        self.assertLess(fins["coast"]["peak_cd_m2"], 0.001)
        self.assertGreater(fins["damaged"]["peak_cd_m2"], 100)
        for row in fins.values():
            self.assertAlmostEqual(
                (row["peak_K"] / 1300) ** 4, row["load_MW"] / row["capacity_MW"]
            )
        for name in ("thermal-route", "thermal-glow"):
            self.assertIsNotNone(ElementTree.parse(h.OUT / (name + ".svg")).getroot())


if __name__ == "__main__":
    unittest.main()
