"""Regression checks against the saved geometry and the existing mission model."""
import json
import unittest

from exterior_integration import OUT, thermal_case


class ExteriorIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = json.loads((OUT/"exterior-integration.json").read_text())
        cls.b = json.loads((OUT/"exterior-integration-budget.json").read_text())

    def test_geometry_controls_and_candidate(self):
        self.assertEqual(len(self.g["nose"][2]["contacts"]),4)
        self.assertEqual(self.g["nose"][0]["shield_camera_min"],0)
        self.assertEqual(self.g["nose_selected"]["contacts"],[])
        self.assertGreater(self.g["nose_selected"]["shadow_m"],.15)
        c = self.g["cameras"]
        self.assertEqual(len(c["blocked"]),8)
        self.assertEqual(c["selected"]["dx_m"],0)
        self.assertEqual(c["selected"]["az_shift_deg"],7.5)
        for v in c["combined_zone_views"].values():
            self.assertGreaterEqual(min(map(min,v)),2)
        near = self.g["opposed_pairs"]["near-axis"]
        side = self.g["opposed_pairs"]["side"]
        self.assertGreater(near[0]["shadow_m"],side[0]["shadow_m"])
        for a,b in (near,side):
            self.assertEqual(b["az_deg"]-a["az_deg"],180)
            self.assertFalse(a["body"] or a["exit"] or b["body"] or b["exit"])

    def test_thermal_controls_and_failure_boundary(self):
        t = self.g["thermal"]
        control = thermal_case(t["baseline"],None,0,0)
        self.assertAlmostEqual(control["hot"]["braking_three_fins"]["margin_MW"],16.62169,places=4)
        self.assertEqual(t["near-axis"]["sky"],t["baseline"]["sky"])
        self.assertLess(t["near-axis"]["warm_view"],t["baseline"]["warm_view"])
        nominal, cooler, two_fins = self.b["near-axis"][:3]
        self.assertTrue(nominal["slot"]["stops"])
        self.assertTrue(nominal["bank_plus_one_fin"]["departure0.5"]["stops"])
        self.assertFalse(nominal["bank_plus_one_fin"]["departure0"]["stops"])
        self.assertFalse(cooler["bank_plus_one_fin"]["departure0.5"]["stops"])
        self.assertLess(two_fins["hot"]["braking_three_fins"]["margin_MW"],0)
