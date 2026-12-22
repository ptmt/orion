import json
import unittest
from xml.etree import ElementTree

if __package__:
    from . import generator_trade as g
else:
    import generator_trade as g


class GeneratorTrade(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = g.study()
        cls.cases = cls.data["cases"]

    def test_equal_output_and_heat(self):
        self.assertAlmostEqual(self.data["full_output_GWh"], 13.149)
        for plant in self.cases.values():
            self.assertEqual(plant["net_kW"], 100)
            self.assertAlmostEqual(plant["source_kW"], 100 + plant["waste_kW"])
            self.assertAlmostEqual(plant["waste_kW"], plant["main_loop_kW"] + plant["local_losses_kW"])
            if "coast_shunt_kW" in plant:
                self.assertAlmostEqual(plant["coast_plant_plus_shunt_kW"]
                                       + self.data["coast_mean_kW"], plant["source_kW"])

    def test_fuel_is_consumption_only(self):
        pair = self.cases["antimatter"]["fuel_consumed"]
        self.assertEqual(pair["antimatter_g"], pair["ordinary_matter_g"])
        self.assertAlmostEqual(pair["antimatter_g"], 0.438907, places=6)
        dual = self.cases["fission_dual"]
        self.assertAlmostEqual(dual["fuel_consumed"]["u235_equivalent_fissioned_kg"],
                               3.19809, places=5)
        self.assertIsNone(dual["loaded_fuel_inventory_kg"])
        self.assertIsNone(dual["extra_crew_shield_kg"])

    def test_loop_is_replaced_once(self):
        for name in ("fission_dual", "fission_one_running"):
            plant = self.cases[name]
            self.assertEqual(plant["subtotal_kg"] - plant["radiator"]["mass_kg"],
                             4115 - 854)
        self.assertEqual(self.cases["antimatter"]["subtotal_kg"], 3356)

    def test_panel_area_and_damage(self):
        for plant in [*self.cases.values(), *self.data["antimatter_efficiency_sweep"]]:
            for loop in [plant["radiator"], *plant["alternatives"]]:
                self.assertAlmostEqual(loop["total_emitting_m2"], 2 * 8 * 2 * loop["length_m"])
                self.assertGreaterEqual(loop["remaining_capacity_kW"], plant["main_loop_kW"])
            cold, hot, blocked, intact = plant["alternatives"]
            length = plant["radiator"]["length_m"]
            self.assertTrue(hot["length_m"] < length < cold["length_m"])
            self.assertTrue(intact["length_m"] < length < blocked["length_m"])
        with self.assertRaises(ValueError):
            g.radiator(100, lost=8)

    def test_saved_outputs(self):
        base = g.mission.OUT
        self.assertEqual(json.loads((base / "generator-trade.json").read_text()), self.data)
        ElementTree.parse(base / "generator-trade.svg")


if __name__ == "__main__":
    unittest.main()
