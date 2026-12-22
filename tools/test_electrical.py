import io
import unittest

if __package__:
    from . import electrical as e
else:
    import electrical as e


class ElectricalInventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = e.study()

    def test_tour_windows(self):
        self.assertEqual(sum(v[0] for v in e.WINDOWS.values()), 8)
        self.assertAlmostEqual(sum(e.windows("all", 1000).values()), 17.7331)
        self.assertAlmostEqual(sum(e.windows("dark").values()), 0.040)
        self.assertAlmostEqual(e.windows("night", 1000)["D2"], 1.93 * 0.48 * 0.4 + 0.015)
        self.assertGreater(e.windows("all")["D1"], e.windows("all")["D2"])

    def test_reconcile_selected_ship(self):
        # Undo each overlay to recover the original 48-head repair case.
        row = self.rows["Repair"]
        equipment = row["Required with 48 cameras"] * e.DELIVERY
        equipment -= sum(row[k] for k in e.ALLOWANCES)
        equipment -= row["Aft hot loop pumps"] + row["Drive feed and valve controls"]
        equipment -= row["Forward brake coolant pumps"] + row["Habitat magnet controls"]
        equipment -= sum(e.windows("day").values()) + row["Medical and retrieval"]
        original = e.mission.evaluate()["auxiliary"]["known_electric_kW"]
        self.assertAlmostEqual(equipment + 30 + 8 * 0.25, original)

    def test_accounting_and_wear(self):
        for row in self.rows.values():
            total = row["Generator output required"]
            self.assertAlmostEqual(total * e.DELIVERY, row["Equipment total"])
            self.assertAlmostEqual(total - row["Equipment total"], row["Distribution loss"])
            self.assertAlmostEqual(total - row["Required with 48 cameras"], 1.35 / e.DELIVERY)
            self.assertLess(row["Required with allowances -25%"], total)
            self.assertGreater(row["Required with allowances +25%"], total)
        self.assertEqual(self.rows["Coast day"]["Forward brake coolant pumps"], 0)
        self.assertGreater(self.rows["Braking"]["Forward brake coolant pumps"], 5)
        self.assertLess(self.rows["Braking"]["Normal supply after wear"], 60)

    def test_rescue_keeps_essential_systems(self):
        full, shed = self.rows["Overlap"], self.rows["Rescue"]
        for item in ("Medical and retrieval", "Air revitalization and oxygen",
                     "Shield refrigeration", "Forward brake coolant pumps",
                     "Flight computers and navigation"):
            self.assertEqual(full[item], shed[item])
        self.assertLess(full["Normal margin"], 0)
        self.assertGreater(shed["Emergency margin"], 0)
        self.assertLess(shed["Emergency supply after wear"], shed["Required with allowances +25%"])

    def test_saved_inventory(self):
        stream = io.StringIO()
        e.write_csv(self.rows, stream)
        self.assertEqual(stream.getvalue(), e.OUT.read_text())


if __name__ == "__main__":
    unittest.main()
