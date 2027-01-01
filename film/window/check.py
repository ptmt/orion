"""Measure the delivered window framing and compare both edits with the source reels."""

import subprocess as sp
import numpy as np
from observe import OUT, W, H, APRON, FIELD, WIDE, WINDOW, CUT, FPS, eye, view, track, oi

MOVIES = OUT.parents[1] / "references"
LUNAR = MOVIES / "Orion-lunar-v14.mp4"


def decoded(path, skip, count):
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-xerror",
        "-i",
        path,
        "-vf",
        "extractplanes=y",
        "-fps_mode",
        "passthrough",
        "-frames:v",
        str(skip + count),
        "-pix_fmt",
        "gray",
        "-f",
        "rawvideo",
        "-",
    ]
    with sp.Popen(cmd, stdout=sp.PIPE) as pipe:
        for i in range(skip + count):
            frame = pipe.stdout.read(W * H)
            assert len(frame) == W * H, i
            if i >= skip:
                yield np.frombuffer(frame, np.uint8).reshape(H, W)
        assert pipe.wait() == 0


def check():
    n = WIDE + WINDOW
    cover = []
    peaks = []
    for i, frame in enumerate(decoded(LUNAR, 0, n)):
        if i < WIDE:
            m = view(*APRON, drop=38)
        else:
            pitch, shift, _ = eye(i - WIDE)
            m = view(pitch, FIELD, shift)
            rim = oi.ImageBuf(str(OUT / f"rim/{i-WIDE+1:04d}.png"))
            cover.append(rim.get_pixels(oi.FLOAT)[:, :, 3].mean())
        pose = track.pose(CUT + (i - n + 0.5) / FPS)
        q = m @ pose["ray"]
        x, y = np.rint(q[:2] / q[2]).astype(int)
        peak = frame[y - 3 : y + 4, x - 3 : x + 4].max()
        assert peak > 230 and frame[y - 26 : y + 26, x - 26 : x + 26].mean() < 65, i
        peaks.append(peak)
    print(
        "Station frames", len(peaks), "minimum peak", min(peaks), "maximum rim coverage", max(cover)
    )
    assert max(cover) < 0.22

    # Compare decoded luminance, with the old 38 frames omitted.
    for source, skip, start, count in [("watch-v14", 132, 0, 586), ("lunar-v13", 38, n, 370)]:
        other = MOVIES / f"Orion-{source}.mp4"
        for i, (a, b) in enumerate(
            zip(
                decoded(LUNAR, start, count),
                decoded(other, skip, count),
                strict=True,
            )
        ):
            assert np.array_equal(a, b), (source, i)
        print(source, count, "frames match")


if __name__ == "__main__":
    check()
