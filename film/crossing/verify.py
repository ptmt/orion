"""Measure the point, wake and cut from decoded frames, without relying on motion keys."""

import numpy as np
from crossing import OUT, H, W, WIDE, WINDOW, path
import sys

sys.path.insert(0, str(OUT.parents[1] / "film"))
from window.check import decoded

MOVIES = OUT.parents[1] / "references"


def test_pass(single):
    name = "single" if single else "lunar"
    movie = MOVIES / f"Orion-{name}-v16.mp4"
    positions = []
    for i, frame in enumerate(decoded(movie, 0, WIDE + WINDOW)):
        # Isolate the brightest compact emitter above the skyline, excluding the rim.
        sky = frame[65:260].astype(float)
        y, x = np.nonzero(sky > 208)
        assert len(x) > 1 and np.ptp(x) < 25, i
        positions.append((x.mean(), 65 + y.mean()))
        u, v = map(round, positions[-1])
        assert (
            frame[v - 3 : v + 4, u - 47 : u - 15].mean()
            > frame[v - 3 : v + 4, u + 15 : u + 47].mean() + 3
        ), i
        assert np.linalg.norm(np.array(positions[-1]) - path(i, single)) < 2, i
    x, y = np.array(positions).T
    assert x[0] < W * 0.12 and x[-1] > W * 0.8 and np.all(np.diff(x) > 2)
    assert np.ptp(y) < 10 and y.max() < 0.34 * H
    assert 2 < x[WIDE] - x[WIDE - 1] < 8
    print(
        name,
        len(x),
        "frames. Horizontal range",
        x.min(),
        x.max(),
        "vertical range",
        y.min(),
        y.max(),
    )


if __name__ == "__main__":
    test_pass(False)
    test_pass(True)
