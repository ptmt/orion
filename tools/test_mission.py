import unittest

if __package__:
    from . import mission as m, mission_trials as trials
else:
    import mission as m, mission_trials as trials


class Mission(unittest.TestCase):
    def setUp(self):
        self.r = m.evaluate()

    def test_control_and_explicit_fiction(self):
        for d in m.GEOMETRY:
            r = m.evaluate(d=d, fiction=False)
            self.assertIn("working_fluid", r["failed"])
            self.assertLess(r["total_gain"], 1)
            self.assertFalse(m.flight(r)["stopped"])
        self.assertEqual(self.r["failed"], [])
        self.assertGreater(self.r["frame"]["arm_ratio"], 2)
        self.assertEqual(m.model.load()["drive"]["jet_efficiency"], 0.5)
        self.assertIn("service geometry", m.evaluate(d=17, fiction=True)["failed"])

    def test_geometry_contract(self):
        for d in (19, 19.5):
            g = m.GEOMETRY[d]
            self.assertEqual(g["collisions"] + g["disconnected"], [])
            self.assertGreater(g["residual_m"], 0.15)
            self.assertTrue(0 < g["warm_view"] <= 1)
            r = m.evaluate(d=d, fiction=True)
            self.assertEqual(g["capacity"], r["working_capacity_m3"])
            self.assertEqual(g["sky"]["all_mw"], r["hot"]["departure"]["capacity_MW"])
            for n, targets in g["camera"].items():
                self.assertEqual(len(targets), 44)
                for target in targets.values():
                    self.assertTrue(all(int(i) < int(n) - 4 for i in target["pixels"]))
                    self.assertEqual(target["blind"], sum(target["by_bus"]) == 0)

    def test_burn_and_retention(self):
        for steps in (30, 120):
            a = m.flight(self.r, "slot", steps=steps)
            self.assertTrue(a["stopped"])
            end = a["trace"][-1]
            self.assertEqual(end["beta"], 0)
            self.assertAlmostEqual(end["distance_ly"], 4.37)
            self.assertAlmostEqual(end["year"], self.r["onboard_years"])
            self.assertGreater(end["stranded_t"], 0)
            for x in a["trace"]:
                self.assertAlmostEqual(
                    x["mass_t"],
                    self.r["dry_t"] + x["working_t"] + 2 * x["each_source_t"],
                )
                self.assertAlmostEqual(x["food_t"] + x["waste_t"], self.r["food_t"])
                self.assertGreaterEqual(x["working_t"], x["stranded_t"] - 1e-8)
            self.assertAlmostEqual(end["working_t"], self.r["trapped_t"])

    def test_injection_and_flow_thresholds(self):
        for phase in ("departure", "coast", "brake"):
            for fault in m.FAULTS:
                a = m.flight(self.r, fault, phase)
                self.assertEqual(
                    a["stopped"],
                    fault not in ("both rings", "all power", "ring and stuck valve"),
                )
            self.assertEqual(
                m.flight(m.evaluate(fiction=True, cells=0), "cell", phase)["first"],
                "inaccessible fluid",
            )
        self.assertEqual(m.flight(self.r, "ring", ring_rating=0.003)["first"], "flow")

    def test_flow_paths(self):
        cells = [1.0] * 24
        rate, online, ports = m.feed_limits(cells, {0}, {"B"}, "ring", True, 0.005)
        self.assertEqual((rate, online, ports), (0.005, 11, 11))
        self.assertEqual(
            m.feed_limits(cells, set(), {"A", "B"}, "branch", True, 0.005)[2], 23
        )
        self.assertEqual(
            m.flight(self.r, "ring and stuck valve")["first"], "unisolated leak"
        )

    def test_ledger(self):
        r = self.r
        self.assertEqual(
            r["ledger_t"]["services"], sum(r["installation_kg"].values()) / 1000
        )
        self.assertAlmostEqual(sum(r["ledger_t"].values()), r["fixed_mass_t"]["other"])
        self.assertGreater(r["services"]["bus_margin_Mbps"], 0)
        for row in r["energy"].values():
            self.assertAlmostEqual(
                row["source_TW"],
                row["jet_TW"] + row["escape_TW"] + row["deposited_MW"] * 1e-6,
            )
        self.assertEqual(r["energy"]["shutdown"]["jet_TW"], 0)
        self.assertGreater(r["energy"]["coast"]["auxiliary_MW"], 0)

    def test_converter_and_incident_energy(self):
        rows = m.model.load(m.OUT / "sensitivity.json")
        variants = [x for x in rows if x["parameter"] == "converter"]
        self.assertEqual(len(variants), 8)
        self.assertEqual([x["ppm"] for x in variants if not x["failed"]], [0.12])
        for x in m.flight(self.r)["trace"]:
            self.assertAlmostEqual(
                x["incident_gas_W"] + x["incident_dust_W"],
                x["screen_heat_W"]
                + x["screen_secondaries_W"]
                + x["screen_unassigned_W"],
            )
        source = sum(row["source_J"] for row in self.r["integrated"].values())
        expected = (
            2 * self.r["phases"]["departure"]["antimatter_t"] * 1000 * m.model.C**2
        )
        self.assertAlmostEqual(source / expected, 1)

    def test_sweep(self):
        rows = list(m.sweep())
        self.assertEqual(len(rows), 480)
        s = m.model.load()
        a = m.model.solve(s)
        b = m.model.solve(s, temperature_scale=0.95, area_fraction=0.85)
        self.assertAlmostEqual(
            b["hot"]["departure"]["capacity_MW"],
            a["hot"]["departure"]["capacity_MW"] * 0.85 * 0.95**4,
        )
        with self.assertRaises(ValueError):
            m.model.solve(s, usable_fraction=1.1)

    def test_controls(self):
        for t in trials.contacts():
            self.assertAlmostEqual(
                t["input_MeV"],
                sum(t[k] for k in ("local_MeV", "secondaries_MeV", "remaining_MeV")),
            )
        for t in trials.profiles():
            self.assertEqual(t["reachable"], t["legs"]["coast_ly"] >= 0)
        for t in trials.spacing():
            self.assertGreater(t["equal_disk_aft_W"], t["aft_W"])
        for t in trials.rooms():
            self.assertIsNone(t["crew_recognition"])
            self.assertEqual(
                t["stale"],
                t["mode"] == "live" and t["failure"] in ("freeze", "isolated"),
            )
        for t in trials.exchanges():
            if t["job"] == "rear shield":
                self.assertEqual(t["first"], "no second layer")

    def test_selected_converter(self):
        for options in ({}, dict(speed=0.45, cells=1, cameras=36, robots=11)):
            selected = m.selected(**options)
            self.assertEqual(
                [x for x in m.compare(**options) if x["selected_design"]], [selected]
            )
            self.assertEqual(selected["drive"], "fictional converter")
            self.assertEqual(
                (selected["exhaust_c"], selected["efficiency"], selected["ppm"]),
                (0.85, 0.90, 0.12),
            )
            self.assertFalse(selected["failed"])

    def test_retrofit_coverage(self):
        zones = m.GEOMETRY[19.5]["service_layout"]
        self.assertEqual(sum(len(row["targets"]) for row in zones.values()), 44)
        for row in zones.values():
            self.assertEqual(row["count"], len(row["sensors"]))
            for j, by_bus in enumerate(row["by_bus"]):
                counts = [0, 0]
                for sensor in row["sensors"]:
                    if sensor["pixels"].get(str(j), 0) >= 8:
                        counts[sensor["bus"]] += 1
                self.assertEqual(counts, by_bus)
                self.assertGreaterEqual(min(counts), 2)

    def test_retrofit_price_and_failures(self):
        review = m.service_review()
        self.assertEqual(review, m.model.load(m.OUT / "service-review.json"))
        self.assertLess(review["original_bus_margin_Mbps"], 0)
        self.assertGreater(review["services"]["bus_margin_Mbps"], 0)
        self.assertTrue(review["slot_stop"])
        self.assertGreater(
            review["balance"]["departure_t"], m.selected()["departure_t"]
        )
        cases = {
            (row["stock"], row["blocked"], row["bypass"]): row["missions_with_stranded"]
            for row in review["replacement_trials"]
        }
        self.assertEqual(cases[160, True, False], 100)
        self.assertEqual(cases[160, True, True], 0)
        self.assertGreater(cases[40, False, False], 0)

    def test_dashboard_parity(self):
        self.assertEqual(m.compare(), m.model.load(m.OUT / "comparison.json")[6:])
        with self.assertRaisesRegex(ValueError, "two burns"):
            m.compare(speed=0.9)
