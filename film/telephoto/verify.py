"""Check screen direction and angular size against the decoded lunar images."""

import sys
import numpy as np
import OpenImageIO as oi
from lens import ROOT, OUT, W, H, COUNT, LONG, shot, blur

sys.path[:0] = [str(ROOT / "film"), str(ROOT / "film/crossing")]
from crossing import path, WIDE, WINDOW
from window.check import decoded


def surface(movie):
    n = WIDE + WINDOW
    wide, prime = [], []
    for i, frame in enumerate(decoded(movie, 0, n + COUNT)):
        sky = frame[65:395]
        y, x = np.unravel_index(sky.argmax(), sky.shape)
        y += 65
        if i < n:
            assert frame[y, x] > 210 and np.linalg.norm([x, y] - np.array(path(i))) < 2, i
            wide.append((x, y))
            continue
        p = shot(i - n + 1)
        length = np.linalg.norm(p["bow"] - p["engine"])
        tolerance = 3 if LONG else 2
        assert frame[y, x] > 80 and np.linalg.norm([x, y] - p["centre"]) < length / 2 + tolerance, i
        u, v = map(round, p["centre"])
        if LONG:
            stern, bow = round(p["engine"][0]), round(p["bow"][0])
            # Every column of the resolved hull should separate from the sky.
            body = frame[v - 6 : v + 7, stern:bow].max(axis=0)
            assert body.min() > 45 and body[-4:].max() > 65, i
        inner, outer = (45, 85) if LONG else (16, 49)
        left = frame[v - 3 : v + 4, u - outer : u - inner]
        right = frame[v - 3 : v + 4, u + inner : u + outer]
        assert left.mean() > right.mean() + 6, i
        prime.append((x, length, blur(p)))
    x, y = np.array(wide).T
    assert np.all(np.diff(x) > 0) and x[0] < W * 0.12 and x[-1] > W * 0.8
    assert np.ptp(y) < 10 and y.max() < H * 0.34
    print(n, "station frames. Horizontal range", x[0], x[-1], "vertical travel", np.ptp(y))
    x, size, coc = np.array(prime).T
    assert x[-1] - x[0] > 0.45 * W
    scale = 3 if LONG else 1
    assert 5 < size.min() / scale < 5.2 and 18.3 < size.max() / scale < 18.5
    assert 9 < coc[0] < 11 and np.all(coc[22:] < 0.01)
    print(COUNT, "prime frames. Projected length", size.min(), "to", size.max(), "px")


def compare_source(frame, i):
    # Compare with the native PNG before scaling and vignette. Average matching
    # sensor regions to avoid codec noise and differences in sampling grids.
    src = oi.ImageBuf(str(OUT / f"graded/flight/{i:04d}.png"))
    assert (src.spec().width, src.spec().height) == (1200, 500)
    proxy = oi.ImageBufAlgo.resize(src, roi=oi.ROI(0, 120, 0, 50, 0, 1, 0, 3))
    luma = proxy.get_pixels(oi.FLOAT)[:, :, :3] @ [0.299, 0.587, 0.114]
    decoded_luma = frame.reshape(50, 12, 120, 12).mean(axis=(1, 3))
    return np.corrcoef(luma.ravel(), decoded_luma.ravel())[0, 1]


if __name__ == "__main__":
    movies = ROOT / "references"
    surface(movies / ("Orion-surface-v20.mp4" if LONG else "Orion-surface-v18.mp4"))
    if LONG and "--surface" not in sys.argv:
        for label in ("lunar", "tracking"):
            movie = movies / f"Orion-{label}-v20.mp4"
            frames = decoded(movie, WIDE + WINDOW, COUNT)
            reference = decoded(OUT / "reels/prime20.mp4", 0, COUNT)
            assert all(np.array_equal(a, b) for a, b in zip(frames, reference, strict=True))
            print(label, "matches all", COUNT, "prime frames")
    elif "--surface" not in sys.argv:
        # Compare every delivered luma plane with the corresponding camera reel.
        lunar = movies / "Orion-lunar-v18.mp4"
        start = WIDE + WINDOW + COUNT
        source = OUT / "reels/port18.mp4"
        scores = []
        for i, (a, b) in enumerate(
            zip(decoded(lunar, start, 202), decoded(source, 0, 202), strict=True)
        ):
            assert np.array_equal(a, b), i
            scores.append(compare_source(a, i + 1))
        print("All 202 exterior frames match the port reel. Minimum PNG correlation", min(scores))
        assert min(scores) > 0.96
