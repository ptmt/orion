import json
import unittest

if __package__:
    from . import crew_exposure as exposure
else:
    import crew_exposure as exposure


class CrewExposure(unittest.TestCase):
    def setUp(self):
        self.report = exposure.study()
        self.cases = {case["case"]: case["crew"] for case in self.report["cases"]}

    def test_evidence_and_rescue_order(self):
        path = exposure.mission.OUT / "crew-exposure.json"
        self.assertEqual(self.report, json.loads(path.read_text()))
        for name, doses in [("available", [100, 106, 112, 118]),
                            ("one trunk", [100, 106, 112, 118]),
                            ("one trunk and one carrier lost", [103, 109, 121, 127]),
                            ("closed plugs", [240]*4)]:
            self.assertEqual([r["burst_mSv"] for r in self.cases[name]], doses)
        for crew in self.cases.values():
            for r in crew:
                self.assertEqual(r["outside_min"] + r["open_D4_min"] + r["sealed_D4_min"], 60)
        self.assertEqual([r["career_margin_mSv"] > 0 for r in self.cases["available"]],
                         [True]*4)

    def test_single_trunk_sealing_exposure(self):
        last = self.cases["one trunk"][-1]
        self.assertEqual((last["outside_min"], last["open_D4_min"], last["sealed_D4_min"]),
                         (19, 1, 40))
        self.assertAlmostEqual(last["career_margin_mSv"], 6.44, places=2)
        self.assertLess(self.cases["one trunk and one carrier lost"][-1]["career_margin_mSv"], 0)

    def test_therapy_does_not_change_dose(self):
        key = "enhanced_at_minutes_if_successful"
        for name, probes in [("available", [[75, 720]]*2 + [[720]]*2),
                             ("48 h outage", [[3000]]*4),
                             ("last two kits", [[75, 720]]*2 + [[], []]),
                             ("permanent loss", [[]]*4)]:
            self.assertEqual([r[key] for r in self.cases[name]], probes)
            self.assertEqual([r["burst_mSv"] for r in self.cases[name]], [100, 106, 112, 118])

    def test_burst_ends_during_transfer(self):
        inputs = self.report["assumptions"]
        inputs.update(duration_min=12, prior_mSv=[0, 5, 0, 0], background_mSv_day=0)
        case = exposure.medical_support.rescue("early")
        rows = exposure.burst(case, 1, **inputs)["crew"]
        self.assertEqual([r["burst_mSv"] for r in rows], [44, 48, 48, 48])
        self.assertEqual([r["career_margin_mSv"] for r in rows], [556, 547, 552, 552])
        for invalid in [dict(prior_mSv=[0]), dict(open_mSv_min=-1), dict(duration_min=0)]:
            with self.assertRaises(ValueError):
                exposure.burst(case, 1, **{**inputs, **invalid})
