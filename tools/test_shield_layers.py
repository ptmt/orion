import unittest

if __package__:
    from . import mission, shield_layers as study
else:
    import mission, shield_layers as study


class ShieldLayers(unittest.TestCase):
    def test_shelter_replacement(self):
        water = study.shell(study.STACKS["water"], {"WATER": 1})
        self.assertAlmostEqual(water["inside_m3"], 33.12)
        self.assertAlmostEqual(water["shelter_t"], mission.D4_T)
        base = mission.evaluate()
        other = mission.evaluate(shelter_t=mission.D4_T + 1)
        self.assertAlmostEqual(
            other["spec"]["hull"]["extra_retained_t"]
            - base["spec"]["hull"]["extra_retained_t"],
            1,
        )
        for t in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                mission.evaluate(shelter_t=t)

    def test_metal_order(self):
        outer, inner = [
            study.shell(study.STACKS[k], {"Al": 2.7, "WATER": 1})
            for k in ("al_out", "al_in")
        ]
        self.assertEqual(outer["column_g_cm2"], inner["column_g_cm2"])
        self.assertGreater(outer["shelter_t"], inner["shelter_t"])

    def test_source_and_units(self):
        fluence, sample = study.spectrum_sampler()
        self.assertAlmostEqual(fluence / 1e9, 3.3476081165)
        self.assertAlmostEqual(sample(0), 34.26)
        self.assertAlmostEqual(sample(1 - 1e-12), 2500, delta=0.01)
        self.assertLess(sample(0.5), sample(0.95))
        # One incident particle and 1 MeV deposited in a 13.5 kg target
        dose = study.absorb({"MeV": 1, "MeV_se": 0.1}, 1 / 900, 1)
        self.assertAlmostEqual(dose["mGy"] * 13.5 * 1e10, 1.602176634)
        self.assertAlmostEqual(dose["mGy"] / dose["mGy_se"], 10)

    def test_transport_evidence(self):
        data = mission.model.load(mission.OUT / "shield-layers.json")
        self.assertEqual(set(data), set(study.STACKS))
        for name, v in data.items():
            self.assertEqual([tuple(x) for x in v["layers_cm"]], study.STACKS[name])
            for k, value in study.shell(
                study.STACKS[name], v["densities_g_cm3"]
            ).items():
                self.assertAlmostEqual(value, v[k])
            self.assertEqual(
                [(r["particle"], r["energy_MeV"]) for r in v["mono"]["rows"]],
                study.SOURCES,
            )
            self.assertEqual(
                v["solar_tail"]["fluence_cm2"], study.spectrum_sampler()[0]
            )
            for run in (v["mono"], v["solar_tail"]):
                for row in run["rows"]:
                    expected = study.absorb(
                        row,
                        run["fluence_cm2"],
                        v["densities_g_cm3"]["TISSUE_SOFT_ICRP"],
                    )
                    self.assertEqual(expected, row)
                    self.assertGreater(row["mGy"], 0)
                    self.assertLessEqual(row["primary"], 1)
        self.assertTrue(all(r["primary"] == 1 for r in data["bare"]["mono"]["rows"]))
        water = data["water"]["mono"]["rows"][0]
        self.assertEqual(water["primary"], 0)
        self.assertGreater(water["secondary_n"], 0)
