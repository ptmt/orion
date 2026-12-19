import unittest

if __package__:
    from . import drive_fit as fit, ship_model as model
else:
    import drive_fit as fit
    import ship_model as model


class DriveFit(unittest.TestCase):
    def test_sections(self):
        for q in model.load(model.INPUTS):
            if q["D"] not in (17, 19, 19.5) or q["L"] != 115:
                continue
            bays = fit.reservations(q["guarded_core_gap_m"])
            a, b, mount, engine = bays.values()
            self.assertAlmostEqual(fit.volume(a), fit.volume(b))
            self.assertAlmostEqual(a[3] + 0.15, 1.92 + q["guarded_core_gap_m"])
            self.assertLess(a[1], b[0])
            self.assertEqual(mount[1], engine[0])
            self.assertGreater(mount[0], 110.2)
            self.assertAlmostEqual(fit.volume(engine) + fit.volume(mount), 81.180325, places=5)
        with self.assertRaises(ValueError):
            fit.reservations(0.1)

    def test_exhaust(self):
        self.assertTrue(fit.exhaust(9)["blocked"])
        self.assertTrue(fit.exhaust(9, 3.15)["blocked"])
        self.assertFalse(fit.exhaust(9, 3.35)["blocked"])
        self.assertLess(fit.exhaust(9)["required_open_radius_m"], 3.35)

    def test_probe_and_feedback(self):
        rows = list(fit.comparison())
        self.assertEqual(len(rows), 9)
        for row in rows:
            self.assertTrue(row["solid_disk_hit"])
            self.assertFalse(row["opening_hit"])
            self.assertEqual(row["envelope_contacts"], 0)
            self.assertAlmostEqual(row["storage_t"], 0.005 * row["each_inventory_t"])
            self.assertAlmostEqual(row["source_TW"] * row["efficiency"], row["jet_TW"])
            if row["efficiency"] == 0.4:
                self.assertIn("working_fluid", row["failed"])
            if (row["nose_m"], row["efficiency"]) == (19, 0.5):
                self.assertAlmostEqual(row["fixed_margin_t"], 1.03803, places=5)
                self.assertAlmostEqual(row["braking_three_fins_margin_MW"], 2.392458, places=5)
                self.assertEqual(row["unknowns"], 13)
