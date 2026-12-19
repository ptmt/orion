import unittest

if __package__:
    from . import ship_model as model
else:
    import ship_model as model


class ShipModel(unittest.TestCase):
    def setUp(self):
        self.spec = model.load()

    def test_reference(self):
        r = model.solve(self.spec)
        self.assertAlmostEqual(r["onboard_years"], 13.02, places=2)
        self.assertAlmostEqual(r["additional_fixed_t"], 10.191782, places=5)
        self.assertAlmostEqual(
            r["hot"]["braking_three_fins"]["margin_MW"], 3.154065, places=5
        )
        self.assertEqual(r["status"], "conditional only")
        self.assertIsNone(r["bay_margin_m3"])
        self.assertIsNone(r["auxiliary"]["warm_margin_kW"])
        self.assertIn("radiation_shield_magnets.cold_load_W", r["unpriced_or_unknown"])
        for q in model.load(model.INPUTS):
            self.spec["hull"].update(nose_diameter_m=q["D"], length_m=q["L"])
            old = model.frame.screen(q, "braced-Al10")
            r = model.solve(self.spec)
            self.assertAlmostEqual(r["working_margin_m3"], old["single_m3"])
            self.assertAlmostEqual(
                r["phases"]["departure"]["mass_t"], old["departure_t"]
            )
            self.assertAlmostEqual(
                r["hot"]["braking_bank"]["margin_MW"], old["bank_MW"]
            )

    def test_feedback_and_mass_conservation(self):
        self.spec["drive"]["extra_engine_t_per_MN"] = 1
        self.spec["nonmagnetic_cartridges"]["extra_storage_kg_per_t_antimatter"] = 5
        r = model.solve(self.spec)
        p = r["phases"]["departure"]
        self.assertAlmostEqual(r["working_margin_m3"], 4.605979, places=5)
        self.assertAlmostEqual(
            r["dry_t"],
            r["fixed_mass_t"]["reference_dry"]
            + p["thrust_MN"]
            + 0.005 * p["antimatter_t"],
        )
        for phase in r["phases"].values():
            self.assertAlmostEqual(
                phase["mass_t"],
                r["dry_t"]
                + phase["working_t"]
                + phase["antimatter_t"]
                + phase["partner_t"],
            )
            self.assertAlmostEqual(
                phase["source_TW"], phase["jet_TW"] + phase["nonjet_TW"]
            )
        self.assertEqual(r["phases"]["coast"]["jet_TW"], 0)
        self.assertEqual(
            r["phases"]["coast"]["mass_t"], r["phases"]["brake_onset"]["mass_t"]
        )
        self.assertEqual(r["phases"]["before_cutoff"]["working_t"], r["trapped_t"])

    def test_shield_and_cartridges(self):
        self.spec["radiation_shield_magnets"].update(
            cold_load_W=50, electric_W_per_cold_W=80
        )
        self.spec["nonmagnetic_cartridges"].update(
            standby_electric_kW=2, warm_rejection_kW=3
        )
        self.spec["power"].update(
            continuous_supply_kW=5,
            other_electric_kW=0,
            extra_supply_t_per_electric_MW=10,
        )
        self.spec["thermal"].update(other_warm_kW=0, warm_capacity_kW=7)
        r = model.solve(self.spec)
        a = r["auxiliary"]
        self.assertEqual(a["shield_cooler_electric_kW"], 4)
        self.assertEqual(a["shield_warm_end_kW"], 4.05)
        self.assertEqual(a["supply_margin_kW"], -1)
        self.assertAlmostEqual(a["warm_margin_kW"], -0.05)
        self.assertEqual(r["fixed_mass_t"]["auxiliary_power"], 0.06)
        self.assertIn("continuous_power", r["failed"])
        self.assertIn("warm_rejection", r["failed"])

    def test_limits(self):
        r = model.solve(self.spec)
        self.spec["drive"]["extra_engine_t_per_MN"] = r[
            "additional_engine_only_t_per_MN"
        ]
        self.assertAlmostEqual(model.solve(self.spec)["working_margin_m3"], 0)
        self.spec["drive"]["extra_engine_t_per_MN"] = 0
        self.spec["nonmagnetic_cartridges"]["extra_storage_kg_per_t_antimatter"] = r[
            "additional_storage_only_kg_per_t"
        ]
        self.assertAlmostEqual(model.solve(self.spec)["working_margin_m3"], 0)
        self.spec["drive"]["extra_engine_t_per_MN"] = 200
        self.assertEqual(model.solve(self.spec)["status"], "no finite mass solution")

    def test_faults(self):
        self.spec["hull"]["trapped_cells"] = 2
        self.assertAlmostEqual(
            model.solve(self.spec)["working_margin_m3"], -583.418885, places=5
        )
        self.spec["hull"]["trapped_cells"] = 1
        self.spec["thermal"]["deposition_ppm_of_jet"] = 0.27
        self.assertEqual(model.solve(self.spec)["failed"], ["braking_three_fins"])
        self.spec["thermal"]["deposition_ppm_of_jet"] = 0
        self.spec["thermal"]["hot_base_MW"] = 56
        self.assertIn(
            "fixed hot load exceeds capacity", model.solve(self.spec)["failed"]
        )

    def test_reject_invalid(self):
        for group, key, value in [
            ("mission", "cruise_c", 0.9),
            ("hull", "length_m", 100),
            ("drive", "jet_efficiency", 0),
            ("power", "other_electric_kW", -1),
        ]:
            s = model.load()
            s[group][key] = value
            with self.assertRaises(ValueError):
                model.solve(s)


if __name__ == "__main__":
    unittest.main()
