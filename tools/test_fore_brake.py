import unittest
from math import cos, radians, sqrt

if __package__:
    from . import ship_model as model
else:
    import ship_model as model


class ForeBrakeTests(unittest.TestCase):
    def setUp(self):
        self.spec = model.load()
        self.q = next(q for q in model.load(model.INPUTS) if q["D"] == 19)
        # Hold sky constant to isolate the propulsion terms.
        self.sky = self.q["braced_sky"]

    def solve(self, g, angle):
        return model.solve(self.spec, fore_brake=model.ForeBrake(g, angle), measured_sky=self.sky)

    def test_distance_and_stores(self):
        with self.assertRaisesRegex(ValueError, "4.496 ly"):
            self.solve(.05, 45)
        self.assertIn("stores duration", self.solve(.055, 45)["failed"])
        result = self.solve(.06, 45)
        self.assertAlmostEqual(result["onboard_years"], 14.837188, places=5)
        legs = result["legs"]
        self.assertAlmostEqual(legs["brake_ly"] / legs["departure_ly"], .10 / .06)
        self.assertAlmostEqual(sum(v for k, v in legs.items() if k.endswith("_ly")), 4.37)

    def test_straight_limit(self):
        disk = model.frame.screen(self.q, "braced-Al10")["disk_t"]
        original = model.solve(self.spec)
        self.spec["hull"]["extra_retained_t"] = disk
        result = self.solve(.10, 0)
        self.assertEqual(original["phases"], result["phases"])
        self.assertEqual(original["hot"], result["hot"])

    def test_projection_and_power(self):
        self.spec["drive"]["extra_engine_t_per_MN"] = 1
        result = self.solve(.06, 45)
        p = result["phases"]
        start, stop = p["departure"], p["brake_onset"]
        self.assertAlmostEqual(stop["total_engine_MN"], stop["thrust_MN"] * sqrt(2))
        self.assertAlmostEqual(result["extra_engine_t"], start["thrust_MN"] + stop["total_engine_MN"])
        self.assertAlmostEqual(stop["mass_t"] / result["cutoff_t"], model.frame.R ** (1 / cos(radians(45))))
        self.assertAlmostEqual(start["mass_t"] / stop["mass_t"], model.frame.R)
        self.assertAlmostEqual(stop["jet_TW"] / start["jet_TW"], stop["total_engine_MN"] / start["thrust_MN"])
        self.assertAlmostEqual(p["coast"]["mass_t"], stop["mass_t"])
        self.assertEqual(p["coast"]["jet_TW"], 0)
        self.assertEqual(p["before_cutoff"]["working_t"], result["trapped_t"])

    def test_smaller_engine_does_not_save_propellant_at_fixed_speed(self):
        slow = self.solve(.06, 35)
        fast = self.solve(.10, 35)
        self.assertEqual(slow["working_margin_m3"], fast["working_margin_m3"])
        self.assertAlmostEqual(slow["phases"]["brake_onset"]["jet_TW"] /
                               fast["phases"]["brake_onset"]["jet_TW"], .6)

    def test_bad_config(self):
        for g, angle in [(0, 45), (.05, 90), (.05, -5)]:
            with self.assertRaises(ValueError):
                model.ForeBrake(g, angle)
        with self.assertRaisesRegex(ValueError, "sky"):
            model.solve(self.spec, fore_brake=model.ForeBrake(.06, 45))
