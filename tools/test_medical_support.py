import json
import unittest

import medical_support as med


class MedicalSupport(unittest.TestCase):
    def test_unattended_transfer(self):
        for options, times in [({}, [10, 13, 16, 19]), (dict(entries=1), [10, 13, 16, 19]),
                               (dict(carriers=1), [10, 19, 28, 37])]:
            case = med.rescue("test", **options)
            self.assertEqual(case["crew_operators"], 0)
            self.assertEqual([r["berth_min"] for r in case["patients"]], times)
            self.assertEqual(case["kits_left"], 60)
            for r in case["patients"]:
                self.assertEqual(r["finish_min"], r["berth_min"]+60)
                self.assertIsNone(r["fit_for_duty"])
                self.assertIsNone(r["exposure_mSv"])

    def test_single_trunk_schedule(self):
        for count, seal in enumerate([None, 38, 23, 20, 20]):
            case = med.rescue("blocked trunk", carriers=count, entries=1)
            self.assertEqual(case["reseal_min"], seal)
            self.assertEqual(case["meets_target"], count >= 3)
        case = med.rescue("blocked trunk", entries=1)
        self.assertLessEqual(case["reseal_min"], 21)
        self.assertEqual([r["carrier"] for r in case["patients"]], [1, 2, 3, 1])
        free = {i: 1 for i in range(1, 4)}
        aisle = 0
        for row in case["patients"]:
            self.assertGreaterEqual(row["pickup_start_min"], free[row["carrier"]])
            self.assertGreaterEqual(row["transfer_start_min"], row["pickup_start_min"] + 6)
            self.assertGreaterEqual(row["transfer_start_min"], aisle)
            self.assertEqual(row["berth_min"], row["transfer_start_min"] + 3)
            free[row["carrier"]] = aisle = row["berth_min"]
        self.assertEqual(case["reseal_min"], aisle + 1)
        self.assertFalse(med.rescue("blocked", entries=0)["meets_target"])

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
                               base["hull"]["extra_retained_t"], .827)
        for group, key in (("thermal", "other_warm_kW"), ("power", "other_electric_kW")):
            self.assertAlmostEqual(trial[group][key]-base[group][key], 7.65)
        report = json.loads((med.mission.OUT/"medical-support.json").read_text())
        self.assertEqual(report, med.study())
        self.assertGreater(report["ship"]["emergency_margin_kW"], 0)
        self.assertFalse(report["ship"]["failed"])
        self.assertEqual(report["payload"], budget)
