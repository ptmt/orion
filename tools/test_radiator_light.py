import unittest

if __package__:
    from . import hot_return, radiator_light as light
else:
    import hot_return
    import radiator_light as light


def brightness(color):
    return sum(a * b for a, b in zip(color, (0.2126, 0.7152, 0.0722))) * light.WHITE


class RadiatorLight(unittest.TestCase):
    def test_comparison(self):
        departure, coast, braking = light.temperatures()
        self.assertLess(coast["peak_cd_m2"], 1e-6)
        self.assertGreater(braking["peak_cd_m2"], departure["peak_cd_m2"])
        self.assertLess(braking["load_MW"], departure["load_MW"])
        self.assertEqual([row[0] for row in light.OBSERVER], list(range(380, 781, 10)))

    def test_photometry_and_ramp(self):
        for phase in light.temperatures():
            peak, tip = phase["peak_K"], phase["tip_K"]
            previous = light.rgb(peak)
            for i in range(1, 17):
                temp = peak + (tip - peak) * i / 16
                current = light.rgb(temp)
                self.assertGreater(brightness(previous), brightness(current))
                self.assertAlmostEqual(
                    brightness(current) / hot_return.luminance(temp), 1, delta=0.0001
                )
                midpoint = temp + (peak - tip) / 32
                interpolated = (brightness(previous) + brightness(current)) / 2
                self.assertAlmostEqual(
                    interpolated / hot_return.luminance(midpoint), 1, delta=0.003
                )
                previous = current
