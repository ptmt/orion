import unittest

if __package__:
    from . import water_study as w
else:
    import water_study as w

m = w.mission


class WaterStudy(unittest.TestCase):
    def test_shelter_and_plugs(self):
        p = (30.9, -2.2, 1.55)
        closed, one, both = w.jacket(p, (0, 0, -1))
        self.assertAlmostEqual(closed, 0.2)
        self.assertAlmostEqual(one, 0)
        self.assertAlmostEqual(both, 0)
        self.assertAlmostEqual(w.jacket(p, (-1, 0, 0))[0], 0.2)
        self.assertEqual(w.h.band_path(p, (-1, 0, 0)), 0)

    def test_gaps_and_thickness(self):
        for depth in (8, 10):
            for x in (22, 30, 35):
                path = sum(
                    w.h.band_path((x, 0, 0), (0, 1, 0), s)
                    for s in w.h.water_sections(depth)
                )
                self.assertAlmostEqual(path, depth / 100 if x == 30 else 0)
        fit = m.water_measurements(19.5)
        self.assertEqual(
            {name for _, name in fit["uninterrupted_contacts"]},
            {"Warm pump 0", "Warm pump 1"},
        )
        with self.assertRaises(ValueError):
            m.evaluate(d=19, sleeve_cm=8)
        with self.assertRaises(ValueError):
            m.evaluate(sleeve_cm=12)

    def test_retained_mass_and_timing(self):
        reference = m.evaluate()
        for depth in (8, 10):
            r = m.evaluate(sleeve_cm=depth, retrofit=True, cameras=86)
            self.assertEqual(r["ledger_t"]["shelter"], reference["ledger_t"]["shelter"])
            self.assertAlmostEqual(
                r["ledger_t"]["retained_sleeve"], 1.05 * sum(m.water_masses(depth))
            )
            self.assertEqual(r["working_capacity_m3"], reference["working_capacity_m3"])
            self.assertTrue(m.flight(r, "slot")["stopped"])
            self.assertEqual(m.flight(r, "three fins")["stopped"], depth == 8)
            self.assertEqual(
                m.flight(r, "three fins", fault_fraction=0.45)["first"], "hot"
            )
            self.assertTrue(m.flight(r, "three fins", fault_fraction=0.55)["stopped"])
        with self.assertRaises(ValueError):
            m.flight(reference, fault_fraction=1.1)

    def test_coverage(self):
        data = m.model.load(m.OUT / "water-study.json")
        for name, p in w.h.samples():
            if name not in ("D4", "D4_1_1"):
                continue
            row = w.coverage(p, data["rays_per_location"])
            self.assertEqual(row, data["coverage"][name])
            pct = row["percent"]
            self.assertEqual(pct["closed_20cm"], 100)
            self.assertLess(pct["both_open_20cm"], pct["combined_both_open_20cm"])
            self.assertLess(pct["combined_both_open_20cm"], 100)
