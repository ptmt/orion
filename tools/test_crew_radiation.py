import unittest

if __package__:
    from . import crew_radiation as radiation, mission
else:
    import crew_radiation as radiation, mission


class CrewRadiation(unittest.TestCase):
    def test_strict_individual_budget(self):
        self.assertAlmostEqual(
            radiation.budget(1, 100, 200)["mean_rate_must_be_below_mSv_day"],
            300 / 365.25,
        )
        self.assertFalse(radiation.budget(13, 350, 250)["headroom"])
        for bad in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                radiation.budget(bad)
        with self.assertRaises(ValueError):
            radiation.budget(10, -1)

    def test_selected_evidence(self):
        a = radiation.audit(mission.evaluate())
        self.assertEqual(a, mission.model.load(mission.OUT / "crew-radiation.json"))
        self.assertEqual(a["status"], "unverified")
        self.assertIsNone(a["mission_effective_dose_mSv"])
        self.assertAlmostEqual(a["cruise_stationary_proton_MeV"], 145.15, places=2)
        self.assertAlmostEqual(a["mission_days"], 4755.612, places=3)
        self.assertAlmostEqual(
            a["mission_days"] * mission.selected()["zero_prior_mean_limit_mSv_day"], 600
        )
        self.assertTrue(
            a["constant_rate_sensitivities_mSv_day"]["0.5"][
                "exceeds_or_equals_career_limit"
            ]
        )
        cots = [v for k, v in a["geometry"].items() if k.startswith("cot_")]
        self.assertEqual(len(cots), 4)
        for cot in cots:
            paths = cot["short_path_pct"]
            self.assertEqual(paths["closed"]["150"], 0)
            self.assertGreater(paths["both_open"]["150"], 0)
            self.assertGreater(paths["closed"]["200"], 40)
            self.assertLess(paths["closed"]["200"], 60)
            for key in paths["closed"]:
                self.assertLessEqual(paths["closed"][key], paths["both_open"][key])
