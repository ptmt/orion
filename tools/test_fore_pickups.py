import unittest
from math import cos, sin

if __package__:
    from . import fore_pickups as study
else:
    import fore_pickups as study


class Pickups(unittest.TestCase):
    def setUp(self):
        self.fits = study.model.load(study.FIT)
        self.wide = next(f for f in self.fits if f["diameter_m"] == 19.5)

    def test_equilibrium(self):
        for d in (17, 19, 19.5):
            x, r = study.node(d)
            axial, radial = 500*cos(study.ANGLE), -500*sin(study.ANGLE)
            for anchor, (length, tension) in zip((3, 13), study.arms(d, 500)):
                axial += tension * (anchor-x) / length
                radial += tension * (1.2-r) / length
            self.assertAlmostEqual(axial, 0)
            self.assertAlmostEqual(radial, 0)

    def test_geometry(self):
        for fit in self.fits:
            self.assertEqual(len(fit["intended"]), 84)
            self.assertEqual(len(fit["lengths_m"]), 8)
            self.assertEqual(len(fit["collisions"]), 16 if fit["diameter_m"] == 17 else 0)
            self.assertGreater(fit["shadow_m"], 0)

    def test_feedback_and_access(self):
        row = study.trial(self.wide, .5, 1, 10, 15)
        self.assertAlmostEqual(row["fixed_margin_t"], 18.07403, places=5)
        self.assertEqual(row["minimum_healthy_cells"], 6)
        self.assertLess(row["four_cell_margin_t"], 0)
        self.assertAlmostEqual(row["pinned_ratio"], 2.697221, places=5)
        thin = study.trial(self.wide, .5, 1, 6, 15)
        self.assertIn("rear arm below 2x", thin["failed"])
        self.assertLess(thin["outlet_kN"], row["outlet_kN"])
        self.assertIn("working_fluid", study.trial(self.wide, .5, 2, 10, 15)["failed"])
        self.assertEqual(study.trial(self.wide, .46, 2, 10, 15)["minimum_healthy_cells"], 7)

    def test_headers(self):
        for fit in study.model.load(study.FIT.with_name("headers.json")):
            self.assertFalse(fit["missing"])
            self.assertEqual(len(fit["lengths_m"]), 34)
            self.assertEqual(bool(fit["collisions"]), fit["diameter_m"] == 17)
            self.assertEqual(fit["shadow_m"] < 0, fit["diameter_m"] == 17)
            if fit["diameter_m"] == 19.5:
                r = study.trial(fit, .5, 1, 10, 15)
                self.assertEqual(r["failed"], "")
                self.assertAlmostEqual(r["fixed_margin_t"], 15.846628, places=5)
                self.assertGreater(r["healthy_front_margin_t"], 0)
                self.assertIn("working_fluid", study.trial(fit, .5, 2, 10, 15)["failed"])
                self.assertEqual(study.trial(fit, .46, 2, 10, 15)["failed"], "")
