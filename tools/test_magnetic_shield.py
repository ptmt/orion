import json
from pathlib import Path
import math
import shutil
import subprocess
import tempfile
import unittest

if __package__:
    from . import magnetic_shield as shield
else:
    import magnetic_shield as shield


class HabitatShield(unittest.TestCase):
    def test_incident_groups(self):
        for label, ray in shield.rays(16):
            p = ray[:3]
            v = ray[3:]
            self.assertAlmostEqual(math.dist(p, (29.5, 0, 0)), 32)
            self.assertAlmostEqual(math.hypot(*v), 1)
            if label.endswith("bow"):
                self.assertGreaterEqual(v[0], 0.5)
            if label.endswith("stern"):
                self.assertLessEqual(v[0], -0.5)
            if label == "side":
                self.assertLessEqual(abs(v[0]), 0.5)

    def test_fit_and_cost(self):
        with self.assertRaisesRegex(ValueError, "wide_aft"):
            shield.installation("wide")
        result = shield.installation("wrap")
        self.assertAlmostEqual(result["cost"]["installed_t"], 27.35)
        self.assertTrue(result["ideal_stored_GJ"] > 4)
        self.assertEqual(result["ship"]["failed"], [])
        self.assertIsNone(result["failures"]["slot"])
        self.assertEqual(result["auxiliary"]["shield_cooler_electric_kW"], 4)

    def test_trajectories(self):
        data = json.loads((shield.OUT / "magnetic-trace.json").read_text())
        for case in data["traces"].values():
            for rows in case.values():
                for group, row in rows.items():
                    self.assertEqual(
                        sum(
                            row[k]
                            for k in ("habitat", "escaped", "winding", "unresolved")
                        ),
                        data["samples_per_group"],
                    )
                    self.assertEqual(
                        row["habitat"],
                        data["off"][group]["habitat"]
                        + row["new_crossings"]
                        - row["avoided_crossings"],
                    )
        self.assertGreater(
            data["fine"]["axial_stern"]["winding"],
            data["off"]["axial_stern"]["winding"],
        )
        self.assertGreater(
            data["traces"]["barrel"]["proton_0.5c"]["axial_bow"]["habitat"],
            data["off"]["axial_bow"]["habitat"],
        )

    @unittest.skipUnless(shutil.which("c++"), "requires C++17")
    def test_finite_field_and_neutrals(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "trace"
            subprocess.run(
                [
                    "c++",
                    "-O2",
                    "-std=c++17",
                    str(Path(__file__).with_name("trace_habitat.cpp")),
                    "-o",
                    exe,
                ],
                check=True,
            )
            active = shield.LAYOUTS["wrap"]
            wires = list(shield.wires(active))
            points = [(16, 3, 1), (24, 7.8, 0), (43, 2.4, -1), (30.9, 1.84, 3.18)]
            data = "".join(
                " ".join(map(str, row)) + "\n"
                for row in [(len(wires), 0.12), *wires, *points]
            )
            values = subprocess.check_output(
                [exe, "--field"], input=data, text=True
            ).splitlines()
            self.assertEqual(len(values), len(points))
            for p, line in zip(points, values):
                self.assertLess(
                    math.dist(
                        shield.field_at(p, active), list(map(float, line.split()))
                    ),
                    1e-10,
                )
            sample = [(*ray, 0) for _, ray in shield.rays(8)]
            self.assertEqual(
                shield.run(exe, active, sample, 0.06), shield.run(exe, (), sample, 0.06)
            )
