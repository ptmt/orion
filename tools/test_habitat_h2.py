import unittest
from math import sqrt

if __package__:
    from . import habitat_budget as budget, habitat_columns as h
else:
    import habitat_budget as budget
    import habitat_columns as h


class Habitat(unittest.TestCase):
    def test_jacket(self):
        self.assertAlmostEqual(budget.JACKET_T, 8.084)
        self.assertAlmostEqual(sum(h.volume(b) for b in h.DOORS), .36)
        p = (30.9, 2.2, 1.55)
        v = (0,0,-1)
        wall = h.chord(p,v,h.OUTER) - h.chord(p,v,h.INNER)
        self.assertAlmostEqual(wall, .1)
        self.assertAlmostEqual(wall, h.chord(p,v,h.DOORS[1]))
        self.assertEqual(h.chord(p,v,h.DOORS[0]), 0)

    def test_sleeve(self):
        p = (30.9, 0, 0)
        self.assertAlmostEqual(h.band_path(p, (0,0,1)), .1)
        self.assertEqual(h.band_path(p, (1,0,0)), 0)
        self.assertAlmostEqual(h.band_path(p, (-.6,.8,0)), .125)
        self.assertAlmostEqual(budget.BAND_T, 73.598091, places=5)

    def test_tanks(self):
        tanks = list(h.tank_capsules())
        self.assertEqual(len(tanks), 24)
        p = (30.9,0,0)
        for tank in tanks:
            self.assertFalse(h.intersects(p,(1,0,0),tank))
            self.assertFalse(h.intersects(p,(-1,0,0),tank))
            for x in (tank[0], sum(tank[:2])/2, tank[1]):
                ray = (x-p[0], tank[2], tank[3])
                length = sqrt(sum(t*t for t in ray))
                self.assertTrue(h.intersects(p,tuple(t/length for t in ray),tank))

    def test_coverage(self):
        results = list(h.compare(1000))
        for row in results[6:] + [results[3]]:
            self.assertEqual(row["water_closed_10cm_pct"], 100)
            self.assertLess(row["water_open_10cm_pct"], 100)
            self.assertEqual(row["water_closed_20cm_pct"], 100)
        self.assertLess(results[3]["aft_tank_hit_pct"], 10)
        self.assertGreater(results[3]["band_10cm_pct"], 75)
        self.assertGreater(results[-4]["water_open_zero_pct"], 20)

    def test_mass_feedback(self):
        rows = {r["case"]: r for r in budget.compare() if r["nose_m"] == 19.5
                and r["cruise_c"] == .5}
        self.assertAlmostEqual(rows["control"]["fixed_margin_t"], 15.846628, places=5)
        self.assertAlmostEqual(rows["control"]["fixed_margin_t"] -
                               rows["fuel_band"]["fixed_margin_t"], .05*budget.BAND_T)
        self.assertAlmostEqual(rows["both_98"]["fixed_margin_t"], 2.019378, places=5)
        self.assertIn("working_fluid", rows["both_94"]["failed"])
        self.assertIn("working_fluid", rows["retained_band"]["failed"])
        self.assertFalse(rows["water_98"]["failed"])
        self.assertAlmostEqual(rows["deep_98"]["retained_liquid_t"], 15.264)
        self.assertIn("working_fluid", rows["deep_98"]["failed"])
        self.assertAlmostEqual(rows["deep_both_98"]["fixed_margin_t"], -5.519622, places=5)

    def test_blender_checks(self):
        base = budget.BAND_DATA.parent
        for path, depth in [(base,.1), (base/"20cm",.2)]:
            layout = h.model.load(path/"layout.json")
            self.assertEqual(tuple(map(tuple, layout["shelter_bounds_m"])), h.OUTER)
            self.assertEqual(layout["water_depth_m"], depth)
            for i, deck in enumerate(layout["decks"]):
                self.assertAlmostEqual(deck["floor_x_m"], 23.3 + i*3)
                self.assertEqual(deck["trunk_centres_open"], [i < 5]*2)
            for route in h.model.load(path/"access.json"):
                self.assertFalse(route["shaft"])
                self.assertTrue(route["d4_closed"])
                self.assertEqual(bool(route["d4_gate_and_plug_removed"]),
                                 route["box_xyz_m"][1] > .9)
