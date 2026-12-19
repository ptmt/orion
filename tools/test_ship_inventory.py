import unittest

if __package__:
    from . import ship_inventory as inventory
else:
    import ship_inventory as inventory

model = inventory.model


class ShipInventory(unittest.TestCase):
    def test_register_matches_unknowns(self):
        doc = (model.ROOT / "docs/ship-inventory.md").read_text()
        paths = [line.split("`")[1] for line in doc.splitlines() if line.startswith("| `")]
        self.assertCountEqual(paths, model.validate(model.load()))

    def test_dry_ledger(self):
        for q in model.load(model.INPUTS):
            ledger = inventory.dry_ledger(q)
            self.assertAlmostEqual(sum(ledger.values()), model.frame.screen(q, "braced-Al10")["dry_t"])
            self.assertAlmostEqual(ledger["installed_tanks_t"], q["capacity"] * 0.05)
            if (q["D"], q["L"]) == (19, 115):
                self.assertAlmostEqual(ledger["hot_fin_delta_t"], 19.143394, places=5)

    def test_food_thresholds(self):
        rows = list(inventory.comparison())
        self.assertCountEqual(
            [(r["nose_m"], r["food_case"]) for r in rows],
            [(d, c) for d in (17, 19, 19.5) for c in ("dry", "packed_low", "packed_high")],
        )
        for row in rows:
            food = row["gross_food_t"]
            self.assertAlmostEqual(row["no_credit_headroom_t"], row["headroom_t"] - food)
            credit = row["min_existing_food_t"]
            if row["nose_m"] == 17:
                self.assertIsNone(credit)
                self.assertLess(row["headroom_t"], 0)
                continue
            spec = model.load()
            spec["hull"].update(nose_diameter_m=row["nose_m"], extra_stores_t=food - credit)
            self.assertEqual(model.solve(spec)["failed"], [])
            if credit > 0:
                spec["hull"]["extra_stores_t"] += 0.001
                self.assertTrue(model.solve(spec)["failed"])
            if row["nose_m"] == 19.5 and row["food_case"] == "packed_high":
                self.assertAlmostEqual(credit, 28.469707, places=5)


if __name__ == "__main__":
    unittest.main()
