import json
import unittest

import medical_support as med


class MedicalSupport(unittest.TestCase):
    def test_unattended_transfer(self):
        for options, times in [({}, [10, 13, 19, 22]), (dict(entries=1), [10, 19, 28, 37]),
                               (dict(carriers=1), [10, 19, 28, 37])]:
            case = med.rescue("test", **options)
            self.assertEqual(case["crew_operators"], 0)
            self.assertEqual([r["berth_min"] for r in case["patients"]], times)
            self.assertEqual(case["kits_left"], 60)
            for r in case["patients"]:
                self.assertEqual(r["finish_min"], r["berth_min"]+60)
                self.assertIsNone(r["fit_for_duty"])
                self.assertIsNone(r["exposure_mSv"])

    def test_outages_and_stock(self):
        for r in med.rescue("temporary", online_min=2880)["patients"]:
            self.assertEqual(r["finish_min"], 2940)
        for opts in (dict(online_min=None), dict(entries=0), dict(carriers=0)):
            case = med.rescue("failed", **opts)
            self.assertEqual(case["kits_left"], med.KITS)
            for r in case["patients"]:
                self.assertIsNone(r["start_min"])
                self.assertEqual(r["berth_min"] is None, "online_min" not in opts)
        case = med.rescue("shortage", kits=2)
        self.assertEqual(sum(r["finish_min"] is not None for r in case["patients"]), 2)
        self.assertEqual(case["kits_left"], 0)

    def test_temporary_tolerance(self):
        self.assertFalse(med.enhanced(-1))
        self.assertTrue(med.enhanced(1439))
        self.assertFalse(med.enhanced(1440))
        for r in med.rescue("repeat", previous_finish=-1800)["patients"]:
            self.assertEqual(r["finish_min"], 2520)

    def test_incremental_budget(self):
        budget = med.payload()
        base = med.mission.inputs()[0]
        trial = med.mission.inputs(medical=budget)[0]
        self.assertAlmostEqual(trial["hull"]["extra_retained_t"]-
                               base["hull"]["extra_retained_t"], .737)
        for group, key in (("thermal", "other_warm_kW"), ("power", "other_electric_kW")):
            self.assertAlmostEqual(trial[group][key]-base[group][key], 6.9)
        report = json.loads((med.mission.OUT/"medical-support.json").read_text())
        self.assertEqual(report["cases"], med.study()["cases"])
        self.assertEqual(report["payload"], budget)
