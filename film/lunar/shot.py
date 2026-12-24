"""Render Orion as an unresolved solar reflection against either local plate."""

import argparse
from math import cos, radians
from subprocess import PIPE, Popen, check_output, run

import numpy as np
from flight import ROOT, Pass

OUT = ROOT / "renders/lunar"
W, H = 1920, 1080
C = 299792.458
FF = ["ffmpeg", "-loglevel", "error", "-y"]
RAW = ["-f", "rawvideo", "-pix_fmt", "rgb24"]


def sky():
    """Sparse fixed reference stars. Leave the terrain and antenna clear."""
    rng = np.random.default_rng(42)
    field = np.zeros((H, W, 3), np.uint8)
    y, x = np.mgrid[-4:5, -4:5]
    for _ in range(260):
        i, j = rng.integers([5, 5], [W - 5, 685])
        if i < 420 and j > 465:
            continue
        r2 = (x + rng.random() - 0.5) ** 2 + (y + rng.random() - 0.5) ** 2
        tint = rng.choice([[0.82, 0.9, 1], [1, 0.93, 0.8], [1, 1, 1]])
        value = min(175, 13 * (rng.pareto(1.35) + 1))
        field[j - 4 : j + 5, i - 4 : i + 5] = (
            value * np.exp(-r2[..., None] / 1.24) * tint
        )
    return field


def expose(frame, flight, t, shutter, plume=False):
    # Evaluate at the time light left the ship. Sample the full shutter interval.
    n = max(4, round(shutter * 420))
    times = t + shutter * ((np.arange(n) + 0.5) / n - 0.5)
    points = []
    for arrival in times:
        a = flight.at(arrival - flight.at(arrival)["range_km"] / C)
        x, y = W * (0.5 + a["x"]) - 0.5, H / 2 - W * a["y"] - 0.5
        flux = (333 / a["range_km"]) ** 2 * cos(radians(a["phase_angle"]))
        points.append((x, y, flux))
    radius = 52
    x0 = max(0, int(points[0][0]) - (145 if plume else radius))
    x1 = min(W, int(points[-1][0]) + radius + 1)
    if x0 >= x1:
        return
    y0 = max(0, int(points[-1][1]) - radius)
    y1 = min(H, int(points[0][1]) + radius + 1)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    light = np.zeros_like(yy)
    # Optical core, close scatter and wide bloom, in linear light.
    for x, y, flux in points:
        r2 = (xx - float(x)) ** 2 + (yy - float(y)) ** 2
        light += float(flux / n) * (
            10 * np.exp(-r2 / 2.1) + 0.14 * np.exp(-r2 / 17) + 0.006 * np.exp(-r2 / 260)
        )
    patch = frame[y0:y1, x0:x1]
    colour = light[..., None] * np.array([0.92, 0.97, 1.0], np.float32)
    if plume:
        # Artistic variant only. Project a steady jet with a 2 km e-folding length.
        ax, ay = float(W * a["jet_x"]), float(-W * a["jet_y"])
        length = (ax * ax + ay * ay) ** 0.5
        glow = np.zeros_like(yy)
        for x, y, flux in points:
            dx, dy = xx - float(x), yy - float(y)
            along = (dx * ax + dy * ay) / length**2
            across = (dy * ax - dx * ay) / length
            sigma = 1.05 + 0.042 * length * np.maximum(along, 0)
            glow += float(flux / n) * np.where(
                along > 0, np.exp(-along / 2 - 0.5 * (across / sigma) ** 2) / sigma, 0.0
            )
        colour += glow[..., None] * np.array([0.18, 0.49, 0.9], np.float32)
    patch[:] = 255 * (1 - (1 - (patch / 255.0) ** 2.2) * np.exp(-colour)) ** (1 / 2.2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    variant = parser.add_mutually_exclusive_group()
    variant.add_argument(
        "--locked", action="store_true", help="60 fps on the Nano Banana still"
    )
    variant.add_argument(
        "--plume", action="store_true", help="Fictional luminous exhaust"
    )
    args = parser.parse_args()
    f = Pass()
    field = sky()
    fps = 60 if args.locked else 24
    count = 660 if args.locked else 241
    name = "Orion-lunar-60" if args.locked else "Orion-lunar"
    if args.plume:
        name += "-plume"
    out = ROOT / "references" / (name + ".mp4")
    start = (f.solve_x(-0.5) + f.solve_x(0.5)) / 2 + 333 / C - count / (2 * fps)
    if args.locked:
        data = check_output(
            FF
            + [
                "-i",
                str(OUT / "nano.png"),
                "-vf",
                "scale=1920:1080:flags=lanczos",
                *RAW,
                "-",
            ]
        )
        still = np.maximum(np.frombuffer(data, np.uint8).reshape(H, W, 3), field)
    else:
        source = Popen(
            FF
            + [
                "-i",
                str(OUT / "kling.mp4"),
                "-an",
                "-vf",
                "scale=1920:1080",
                *RAW,
                "-",
            ],
            stdout=PIPE,
        )
    movie = Popen(
        FF
        + RAW
        + [
            "-s",
            "1920x1080",
            "-r",
            str(fps),
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "13",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(out),
        ],
        stdin=PIPE,
    )
    try:
        for i in range(count):
            if args.locked:
                frame = still.copy()
            else:
                data = source.stdout.read(H * W * 3)
                frame = np.maximum(
                    np.frombuffer(data, np.uint8).reshape(H, W, 3), field
                )
            t = start + (i + 0.5) / fps
            if i == count // 2 and not (args.locked or args.plume):
                for denom in (500, 48, 2):
                    sample = frame.copy()
                    expose(sample, f, t, 1 / denom)
                    run(
                        FF
                        + RAW
                        + [
                            "-s",
                            "1920x1080",
                            "-i",
                            "-",
                            "-frames:v",
                            "1",
                            str(OUT / f"shutter-{denom}.png"),
                        ],
                        input=sample.tobytes(),
                        check=True,
                    )
            expose(frame, f, t, 0.5 / fps, args.plume)
            movie.stdin.write(frame.tobytes())
    finally:
        if not args.locked:
            source.stdout.close()
            source.wait()
        movie.stdin.close()
        if movie.wait():
            raise RuntimeError("Encoder failed")
    print(out)


if __name__ == "__main__":
    main()
