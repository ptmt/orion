"""Regression checks for the exported Blender measurements."""
import json
from pathlib import Path
import unittest

EVIDENCE = Path(__file__).resolve().parents[1] / "docs/evidence/deck-briefs"


class DeckDetails(unittest.TestCase):
    def test_room_thresholds(self):
        rows = json.loads((EVIDENCE/"thresholds.json").read_text())
        paths = {(row["deck"],row["y_m"]):row["gate_and_plug_removed"] for row in rows}
        for sign in (-1,1):
            self.assertTrue(paths[2,sign*2.2][0].startswith("Sliding screen"))
            self.assertFalse(paths[2,sign*2.4])
            self.assertFalse(paths[3,sign*2.2])
            self.assertFalse(paths[4,sign*2.2])

    def test_equipment_transfer(self):
        rows = json.loads((EVIDENCE/"access.json").read_text())
        self.assertCountEqual([(r["y_m"],r["box_xyz_m"][1]) for r in rows],
                              [(y,w) for y in (-2.2,2.2) for w in (.8,.95)])
        for row in rows:
            self.assertFalse(row["shaft"])
            self.assertTrue(any(hit.startswith("Closed plug") for hit in row["d4_closed"]))
            opened = row["d4_gate_and_plug_removed"]
            if row["box_xyz_m"][1] == .8:
                self.assertFalse(opened)
            else:
                self.assertIn("Jacket wall",opened)

    def test_rescue_entries_and_berths(self):
        data = json.loads((EVIDENCE/"rescue.json").read_text())
        self.assertEqual(len(data["drives"]), 4)
        self.assertTrue(all(not drive["hits"] for drive in data["drives"]))
        self.assertEqual({row["side"] for row in data["entries"]}, {-1, 1})
        for row in data["entries"]:
            self.assertFalse(row["motion_hits"])
            for part in ("Closed plug", "Gate proxy"):
                self.assertTrue(any(hit.startswith(part) for hit in row["closed_hits"]))
        self.assertCountEqual(
            [(r["source"], r["target"], r["height_m"]) for r in data["transfers"]],
            [(s, t, h) for s in (-1, 1) for t in (-1, 1) for h in (1.075, 2.235)],
        )
        for row in data["transfers"]:
            self.assertFalse(row["hits"], row)

    def test_cabin_changeover(self):
        design = json.loads((EVIDENCE.parents[2]/"mission_design.json").read_text())["interior"]
        self.assertEqual((design["departure_down"], design["coast_down"],
                          design["braking_down"]), ("+X", None, "-X"))
        data = json.loads((EVIDENCE/"d2-changeover.json").read_text())
        self.assertEqual(data["frames"], 240)
        self.assertFalse(data["robot_hits"])
        self.assertEqual([r["module"] for r in data["modules"]], ["Restrained bunk", "Desk"])
        for row in data["modules"]:
            self.assertEqual(row["hits"], {"lift": [], "turn": [], "lower": []})
            self.assertLess(row["max_tip_error_m"], .00001)
            self.assertGreater(row["front_margin_m"], .034)
            start, end = row["initial_m"][2], row["final_m"][2]
            self.assertAlmostEqual(start[0], 0, places=5)
            self.assertAlmostEqual(end[1], design["clear_height_m"], places=5)
            self.assertAlmostEqual(start[1], end[1]-end[0], places=5)
