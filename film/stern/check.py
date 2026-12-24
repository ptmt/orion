"""Numerical checks for the stern shot. Run after building the trace executable."""

import math
import unittest

import numpy as np

from finish import OUT, aberrate, project, stars
from ions import trace
from telemetry import cutoff


class Stern(unittest.TestCase):
    def test_sky(self):
        directions = np.array([[-1.0, 0, 0], [1.0, 0, 0], [0.0, 1, 0]])
        seen, shift = aberrate(directions, 0.5)
        np.testing.assert_allclose(
            shift, [math.sqrt(3), 1 / math.sqrt(3), 2 / math.sqrt(3)]
        )
        np.testing.assert_allclose(seen[2], [-0.5, math.sqrt(0.75), 0])
        np.testing.assert_allclose(np.linalg.norm(seen, axis=1), 1)
        original, inverse = aberrate(seen, -0.5)
        np.testing.assert_allclose(original, directions, atol=1e-14)
        np.testing.assert_allclose(shift * inverse, 1)

    def test_camera(self):
        pose = np.eye(4)
        pose[0, 3] = 1
        points = np.array([[0.0, 0.0, -10], [0.0, 0.0, 10]])
        x, y, keep = project(points, pose, (60, 100), 1)
        self.assertEqual(list(keep), [True, False])
        self.assertEqual((x[0], y[0]), (59.5, 29.5))
        self.assertEqual(project(points, pose, (60, 100), 1, sky=True)[0][0], 49.5)

    def test_spectral_shift(self):
        beta = cutoff()["beta"]
        self.assertAlmostEqual(beta, 0.5)
        rest, colour = stars(0)
        seen, shifted = stars(beta)
        # Compare the same sources, without changing sky selection or exposure.
        front = rest[:, 0] < -0.95
        self.assertTrue(np.all(seen[front, 0] < rest[front, 0]))
        for sample in (colour, shifted):
            self.assertTrue(np.isfinite(sample).all())

        def blue_fraction(rgb):
            return rgb[front, 2].sum() / rgb[front].sum()

        self.assertGreater(blue_fraction(shifted), blue_fraction(colour))
        self.assertGreater(shifted[front].sum(), colour[front].sum())

    def test_paths(self):
        rays = list(trace(OUT / "trace", 0.5, count=20))
        self.assertEqual(len(rays), 20)
        for code, path in rays:
            self.assertIn(code, "HEWU")
            self.assertGreater(np.linalg.norm(path[0, 2:]), 9.75)
            self.assertAlmostEqual(
                np.linalg.norm(path[0, 1:] - [29.5, 0, 0]), 32, places=6
            )
            self.assertTrue(np.all(np.diff(path[:, 0]) > 0))
            chord = np.linalg.norm(np.diff(path[:, 1:], axis=0), axis=1)
            np.testing.assert_allclose(
                chord, np.diff(path[:, 0]), rtol=0.001, atol=2e-8
            )


if __name__ == "__main__":
    unittest.main()
