import json
from math import cos, pi, sin
from pathlib import Path
import unittest

EVIDENCE = Path(__file__).resolve().parents[1]/"docs/evidence/mission"


class RobotRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = json.loads((EVIDENCE/"robot-routes.json").read_text())

    def test_static_route_geometry_and_single_blockages(self):
        chosen = self.g["selected"]
        self.assertEqual(len(self.g["cases"]),63)
        self.assertEqual(sum(r["single_fault_pass"] for r in self.g["cases"]),24)
        self.assertEqual((chosen["x_m"],chosen["r_m"]),(30,8))
        edges = {e["id"]:e for e in chosen["edges"]}
        self.assertAlmostEqual(min(e["obstacle_radius_m"] for e in edges.values()),.504659,places=5)
        for k,r in chosen["single_cases"].items():
            self.assertEqual(set(r),{"P","Q"})
            for path in r.values():
                self.assertTrue(path)
                self.assertNotIn(k.removesuffix(" blocked"),path)
                if k.startswith("lock "):
                    self.assertNotIn("feed-"+k.split()[1],path)
                self.assertTrue(all(edges[x]["obstacle_radius_m"]>.4 for x in path))

    def test_lock_view_control(self):
        self.assertEqual(len(self.g["new_lock_views"]),2)
        for lock in self.g["new_lock_views"]:
            self.assertEqual(lock["by_bus"],[[],[]])
        c = self.g["trial_local_heads"]
        self.assertEqual(len(c["heads"]),8)
        self.assertGreater(min(h["corridor_gap_m"] for h in c["heads"]),.76)
        for lock in c["coverage"]:
            self.assertEqual(list(map(len,lock["by_bus"])),[2,2])
            self.assertGreater(min(h["pixels"] for b in lock["by_bus"] for h in b),75)

    def test_tow_bends_and_guides(self):
        tow = json.loads((EVIDENCE/"robot-tow.json").read_text())
        paths = {tuple(p) for case in self.g["selected"]["single_cases"].values()
                 for p in case.values()}
        self.assertEqual(len(paths), 4)
        self.assertEqual(len(tow["lock_views"]), 2)
        for lock in tow["lock_views"]:
            self.assertEqual(list(map(len, lock["by_bus"])), [2, 2])
        for spacing in (1.0, 1.3, 1.8):
            rows = [r for r in tow["trials"] if r["spacing_m"] == spacing]
            self.assertEqual({tuple(r["path"]) for r in rows}, paths)
            # At the midpoint of a square turn the chord is spacing/sqrt(2).
            exact = spacing / 2**.5 - 2*tow["radius_m"]
            # At the other turn, ring chords span at most this angle.
            # Project them onto the bisector of their directions before
            # combining with the perpendicular axial leg.
            chord = 2*self.g["selected"]["r_m"]*sin(pi/240)
            span = spacing/chord * pi/120
            lower = spacing*cos(span/2)/2**.5 - 2*tow["radius_m"]
            for row in rows:
                self.assertLessEqual(row["pair_margin_m"], exact)
                self.assertGreaterEqual(row["pair_margin_m"], lower-tow["step_m"])
                self.assertGreater(row["mesh_margin_m"], .056)
                self.assertGreater(row["shadow_margin_m"], .61)
                self.assertEqual(row["passes"], spacing > 1)
