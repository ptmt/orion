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

    def test_constant_thrust_matches_midpoint_integration(self):
        from math import atanh, exp, sinh
        for g, cap in [(.05, .1), (.05, .05), (.05, .25)]:
            brake = model.ForeBrake(g, 20, cap)
            legs = model.trajectory(self.spec, brake)
            y = atanh(.5)
            step = y / 10000
            slope = (1 + model.frame.K) / (model.frame.GAMMA * .65 * cos(radians(20)))
            years = distance = 0
            for i in range(10000):
                u = (i + .5) * step
                dt = step * model.C / model.YEAR / (9.80665 * min(cap, g * exp(slope*u)))
                years += dt
                distance += dt * sinh(y - u)
            self.assertAlmostEqual(legs["brake_years"], years, places=6)
            self.assertAlmostEqual(legs["brake_ly"], distance, places=6)

    def test_measured_cases(self):
        if __package__:
            from . import fore_brake as study
        else:
            import fore_brake as study
        rows = model.load(study.GEOMETRY)
        for geometry in rows:
            self.assertEqual(len(geometry["cases"]), 18)
            for case in geometry["cases"]:
                self.assertEqual(case["clear"], not case["contacts"])
        wide = next(row for row in rows if row["diameter_m"] == 19.5)
        self.assertEqual(study.trial(wide, 45, .05)["failed"], "distance")
        self.assertIn("working_fluid", study.trial(wide, 45, .05, cap=.1)["failed"])
        result = study.trial(wide, 20, .05, cap=.1)
        self.assertEqual(result["failed"], "")
        self.assertAlmostEqual(result["years"], 13.322124, places=5)
        self.assertAlmostEqual(result["fixed_margin_t"], 26.622298, places=5)
        self.assertEqual(result["x_m"], 6)
        self.assertAlmostEqual(result["brake_total_MN"], 4 * result["outlet_kN"] / 1000)
        self.assertEqual(study.trial(wide, 20, .05, .46, trapped=2, cap=.1)["failed"], "")

    def test_pair_loss(self):
        if __package__:
            from . import fore_brake as study
        else:
            import fore_brake as study
        standard, redundant = [
            r for r in study.pair_loss() if r["nose_m"] == 19.5 and r["cruise_c"] == .5
        ]
        self.assertAlmostEqual(standard["overshoot_at_nominal_onset_ly"], 2.116287, places=5)
        self.assertEqual(redundant["overshoot_at_nominal_onset_ly"], 0)
        self.assertGreater(redundant["engine_mount_t"], standard["engine_mount_t"])
        self.assertGreater(redundant["surviving_outlet_kN"], 2 * standard["surviving_outlet_kN"])
        self.assertAlmostEqual(redundant["fixed_margin_t"], 25.653017, places=5)
