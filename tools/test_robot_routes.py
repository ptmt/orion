import json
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
