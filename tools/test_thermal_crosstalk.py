import unittest

if __package__:
    from . import thermal_crosstalk as thermal
else:
    import thermal_crosstalk as thermal


class ThermalCrossTalk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths = thermal.mission.model.load(
            thermal.mission.OUT / "thermal-paths.json"
        )
        cls.rows = thermal.study(cls.paths)

    def test_ray_accounting(self):
        for row in self.paths["cases"].values():
            for counts in ("first", "terminal"):
                self.assertEqual(sum(row[counts].values()), row["n"])
            for name in ("panel", "shell", "winding"):
                self.assertEqual(
                    sum(
                        v for key, v in row["via"].items() if key.startswith(name + "_")
                    ),
                    row["terminal"].get(name, 0),
                )
        # Compare the new source sampler against the original direct sky probe.
        sky = thermal.mission.GEOMETRY[19.5]["sky"]["sky"]
        for key, active in (
            ("aft", range(8)),
            ("damaged", self.paths["three_fins_zero_based"]),
        ):
            case = self.paths["cases"][f"base_{key}_local"]
            self.assertAlmostEqual(
                case["first"]["sky"] / case["n"],
                sum(sky[i] for i in active) / len(active),
                delta=0.005,
            )

    def test_source_returns_and_uncertainty(self):
        sample = dict(
            n=100,
            first=dict(other=100),
            terminal=dict(hot=70, shell=3, sky=25, unresolved=2),
        )
        c = thermal.coupling(sample, "hot")
        self.assertAlmostEqual(c["export"], 0.3)
        self.assertAlmostEqual(c["warm"], 0.1)
        self.assertEqual(c["direct"], 0)
        self.assertLess(c["interval"][0], 0.1)
        self.assertGreater(c["interval"][1], 0.1)
        sample["n"] += 1
        with self.assertRaises(ValueError):
            thermal.coupling(sample, "hot")

    def test_balance(self):
        for row in self.rows.values():
            self.assertAlmostEqual(
                row["propulsion"],
                sum(row[k] for k in ("feed", "housing", "conduction", "fins")),
            )
            self.assertAlmostEqual(
                row["headroom"], row["margin"] + row["propulsion"] + row["other_hot"]
            )
            self.assertLessEqual(
                row["direct_IR"] + row["conduction"], row["propulsion"]
            )
        self.assertEqual(self.rows["base_departure"]["feed"], 0)
        self.assertGreater(self.rows["wrap_damaged"]["winding"], 0)

    def test_insulation_redirects_duty(self):
        hot = self.rows["base_damaged_hot"]
        insulated = self.rows["base_damaged_insulated"]
        self.assertLess(hot["margin"], 0)
        self.assertGreater(insulated["margin"], insulated["unresolved"])
        self.assertAlmostEqual(hot["feed"], 16 * insulated["feed"])
        c = thermal.coupling(self.paths["cases"]["base_feed_local"], "feed")
        self.assertAlmostEqual(
            insulated["fin_load"] - hot["fin_load"],
            (hot["feed"] - insulated["feed"]) / c["warm"],
        )

    def test_feed_limit(self):
        r = self.rows["base_damaged"]
        ship = thermal.mission.evaluate()
        deposit = ship["energy"]["brake_onset"]["deposited_MW"] * 1000
        total = r["fin_load"] + r["conduction"]
        for source, key in (
            ("housing", "base_fore_local"),
            ("feed", "base_feed_local"),
        ):
            c = thermal.coupling(self.paths["cases"][key], source)
            total += r[source] * (1 - c["hot"]) / c["warm"]
        limit = thermal.balance(
            self.paths,
            "damaged",
            deposit,
            total,
            r["headroom"],
            feed_K=r["feed_limit_K"],
        )
        self.assertAlmostEqual(limit["margin"], 0)
        self.assertLess(self.rows["base_cutoff"]["feed_limit_K"], r["feed_limit_K"])


if __name__ == "__main__":
    unittest.main()
