import json
from pathlib import Path
import unittest


class RobotParking(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        p = Path(__file__).resolve().parents[1]/"docs/evidence/mission/robot-parking.json"
        cls.g = json.loads(p.read_text())

    def test_tandem_passes_trial_turns_and_spurs(self):
        rows = self.g["sampled_tows"]
        self.assertEqual(len(rows),12)
        self.assertTrue(all(r["body_gap_m"]>.12 and r["coupler_gap_m"]>.35
                            and r["shadow_gap_m"]>.60 for r in rows.values()))
        for k,r in rows.items():
            if k.endswith("/0.03"):
                finer = rows[k.removesuffix("/0.03")+"/0.015"]
                self.assertAlmostEqual(r["body_gap_m"],finer["body_gap_m"],places=3)

    def test_off_ring_geometry_and_single_unit_bay(self):
        rows = self.g["parking"]
        for target in ("P","Q"):
            on, near, single, _, tandem = [r for r in rows if r["hold"]==target]
            self.assertEqual(len(on["blocked"]),2)
            self.assertIsNone(on["holds"][target])
            self.assertEqual(len(near["blocked"]),2)
            self.assertEqual(single["blocked"],[])
            self.assertEqual(tandem["blocked"],[])
            self.assertGreater(tandem["spur_body_gap_m"],.5)
            offsets = [r for r in self.g["straight_tandem_parking"] if r["hold"]==target]
            self.assertLess(offsets[0]["clear_to_ring_m"],0)
            self.assertAlmostEqual(offsets[1]["clear_to_ring_m"],.10)
        mouth = self.g["mouth"]
        self.assertAlmostEqual(mouth["diametral_gap_m"],.04)
        self.assertAlmostEqual(mouth["depth_deficit_m"],.30)

    def test_selected_tow_pair_needs_deeper_spur(self):
        rows = self.g["telescoping_spurs"]
        self.assertEqual(len(rows),8)
        for r in rows:
            self.assertEqual(r["spacing_m"],1.3)
            self.assertTrue(r["passes"])
            self.assertAlmostEqual(r["clear_to_ring_m"],-.50 if r["depth_m"]==1.6 else .10)
