import json
import unittest
from math import sqrt

if __package__:
    from . import cosmic_rays as cr, shield_layers
else:
    import cosmic_rays as cr, shield_layers


class CosmicRays(unittest.TestCase):
    def test_incoming_flux(self):
        for spec in cr.SPECIES.values():
            a, z, m, t = spec
            p = sqrt((m + a * t) ** 2 - m * m)
            for mu in [-1, 0, 0.4, 1]:
                direction, gv, w = cr.boost(spec, mu, 0)
                self.assertAlmostEqual(direction, mu)
                self.assertAlmostEqual(gv, p / z)
                self.assertAlmostEqual(w, 1)
                direction, gv, w = cr.boost(spec, mu)
                self.assertAlmostEqual(
                    (gv * z) ** 2 + m * m, (m + a * t + 0.5 * p * mu) ** 2 / 0.75
                )
            for (x, y, z, dx, dy, dz, k), w in cr.batch(spec, 50):
                self.assertAlmostEqual((x - 29.5) ** 2 + y * y + z * z, 32**2)
                self.assertAlmostEqual(dx * dx + dy * dy + dz * dz, 1)
                self.assertLess((x - 29.5) * dx + y * dy + z * dz, 0)
                self.assertGreater(w * k, 0)

    def test_matched(self):
        same = cr.compare("HEW", "HEW", [1, 2, 3])
        self.assertEqual(same["entry_ratio"], 1)
        self.assertEqual(same["paired_se"], 0)
        self.assertEqual(cr.compare("HEW", "EHW", [1, 2, 3])["entry_ratio"], 2)
        data = json.loads((cr.field.OUT / "cosmic-rays.json").read_text())
        self.assertEqual(set(data), set(cr.SPECIES))
        for v in data.values():
            for case in v["cases"].values():
                self.assertEqual(
                    sum(
                        case[k] for k in ("winding", "habitat", "escaped", "unresolved")
                    ),
                    cr.N,
                )
                self.assertEqual(
                    v["off"]["habitat"]
                    + case["new_crossings"]
                    - case["avoided_crossings"],
                    case["habitat"],
                )

    def test_ions(self):
        data = json.loads((cr.field.OUT / "cosmic-ions.json").read_text())
        self.assertEqual(
            set(data), {"bare", "water", "extra", "tungsten", "poly", "glycerol"}
        )
        for name, v in data.items():
            self.assertEqual(
                [tuple(layer) for layer in v["layers"]], shield_layers.STACKS[name]
            )
            self.assertEqual(
                [(r["particle"], r["energy_MeV"]) for r in v["rows"]],
                [("alpha", 4000), ("Fe56", 56000)],
            )
            for row in v["rows"]:
                self.assertGreater(row["MeV"], row["MeV_se"])
                if name == "bare":
                    self.assertEqual(row["primary"], 1)
