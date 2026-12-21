import json
import unittest

from robot_recovery import OUT, corner, study


class RobotRecovery(unittest.TestCase):
    def test_published_loads(self):
        data = study()
        self.assertEqual(data, json.loads((OUT / "robot-recovery.json").read_text()))
        self.assertEqual(data["spacing_m"], 1.3)
        limit = data["anchor_limit_N"]
        cases = data["cases"]
        self.assertEqual(len(cases), 6)
        self.assertAlmostEqual(min(c["straight_pair_margin_N"] for c in cases), 5.4803)
        for case in cases:
            self.assertLess(case["independent_peak_per_anchor_N"], limit/2)
            self.assertGreater(case["corner"][1]["leader_anchor_N"], limit)
            self.assertGreater(case["corner"][2]["leader_anchor_N"],
                               case["corner"][1]["leader_anchor_N"])

    def test_force_balance_at_midpoint(self):
        for sign in (-1, 1):
            pose = corner(90, sign, 0, 1.3, .65)
            self.assertAlmostEqual(pose["link_N"], sign*90*2**.5)
            self.assertAlmostEqual(pose["follower_rail_N"], -sign*90)
            self.assertAlmostEqual(pose["leader_anchor_N"], 90*5**.5)

    def test_no_axial_leverage_at_vertex(self):
        with self.assertRaises(ValueError):
            corner(90, 1, 0, 1.3, 0)
