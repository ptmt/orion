"""Shared D1 and D6 wardrobe, glasses and hair for the seated crew."""

from math import sin, cos, pi, tau
from random import Random

from mara import Mara, rings
from stage import paint

black = paint("Seal", (0.009, 0.013, 0.018), 0.25, 0.42)
bronze = paint("Anodised", (0.55, 0.21, 0.057), 0.73, 0.27, 165)


class Observer(Mara):
    def trim(self):
        # Soft stand collar with a rolled edge on the back of each jacket.
        sections = [
            (0.478, 0.093),
            (0.524, 0.087),
            (0.557, 0.083),
            (0.56, 0.079),
            (0.548, 0.071),
            (0.462, 0.072),
        ]
        points = [
            (r * 1.05 * cos(a), r * sin(a) - 0.02, z + 0.007 * sin(a))
            for z, r in sections
            for a in [tau * i / 64 for i in range(64)]
        ]
        self.bind(self.mesh("Collar", points, rings(len(sections), 64), self.dark), "spine01")
        self.line("Tape", [points[128:192] + [points[128]]], self.zip, 0.002, "spine01")

    def style(self, yan):
        colors = [
            (self.orange, (0.238, 0.023, 0.042) if yan else (0.019, 0.067, 0.148)),
            (self.hair, (0.158, 0.032, 0.011) if yan else (0.021, 0.012, 0.008)),
            (self.highlight, (0.37, 0.091, 0.022) if yan else (0.058, 0.032, 0.02)),
        ]
        for mat, color in colors:
            mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
            mat.diffuse_color = (*color, 1)
        for o in self.col.objects:
            if o.name.startswith(("Bun", "Coil", "Comb")):
                o.hide_render = o.hide_viewport = True
        rng = Random(540 if yan else 216)

        def lock(a, t, phase):
            end = (
                (2.71 if yan else 2.32) - (0.48 if yan else 0.25) * cos(a)
                if cos(a) < 0.3
                else 2.08 - 1.11 * cos(a)
            )
            theta = t * end
            a += 0.19 * sin(3 * t) + 0.042 * sin(8 * t + phase)
            frizz = (0.003 if yan else 0.009) * sin(11 * t + phase)
            radius = sin(min(theta, 1.86 if yan else 2.8))
            return (
                (0.094 + frizz) * radius * sin(a),
                -0.042 - (0.117 + frizz) * radius * cos(a),
                0.7
                + (0.106 + frizz) * cos(theta)
                - ((0.039 if yan else 0.009) * t**4 if cos(a) < 0.3 else 0),
            )

        cap = [lock(i * tau / 164, j / 32, 0) for j in range(33) for i in range(164)]
        self.bind(self.mesh("Bob" if yan else "Crop", cap, rings(33, 164), self.hair), "head")
        for mat, n, r in [(self.hair, 640, 0.00089), (self.highlight, 242, 0.00034)]:
            paths = []
            for j in range(n):
                a, phase = tau * rng.random(), tau * rng.random()
                end = rng.uniform(0.93, 1.075)
                path = []
                for i in range(23):
                    u = i / 22
                    x, y, z = lock(a, u * end, phase)
                    path.append((x * 1.035, y * 1.033, z + 0.002, 0.18 + sin(pi * u) ** 0.5))
                paths.append(path)
            self.line("Strands", paths, mat, r)
        if yan:
            for s in (-1, 1):
                rim = [
                    (0.032 * s + 0.027 * cos(a), -0.146 + 0.004 * cos(a) * s, 0.675 + 0.026 * sin(a))
                    for a in [tau * j / 72 for j in range(73)]
                ]
                self.line("Rim", [rim], bronze, 0.00145)
                temple = [
                    (0.059 * s, -0.141, 0.681),
                    (0.073 * s, -0.112, 0.684),
                    (0.081 * s, -0.041, 0.681),
                    (0.079 * s, -0.028, 0.667),
                ]
                self.line("Temple", [temple], black, 0.0048)
                self.line("Inlay", [[(x * 1.052, y, z + 0.001) for x, y, z in temple]], bronze, 0.0011)
            self.line(
                "Bridge",
                [[(-0.007, -0.146, 0.681), (0, -0.148, 0.683), (0.007, -0.146, 0.681)]],
                bronze,
                0.0016,
            )
