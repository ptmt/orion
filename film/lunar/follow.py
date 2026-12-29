"""Tracked flyover. Rotate the wide camera, then switch to the co-located telescope."""

import argparse
import time
from math import cos, sin, tan, radians
from subprocess import Popen, PIPE
import numpy as np
import OpenImageIO as oi

from zenith import Track, W, H, FPS, START, CUT, COUNT, TOTAL, OUT, ease

FF = ["ffmpeg", "-v", "error", "-y"]
RAW = ["-f", "rawvideo", "-pix_fmt", "rgb24"]
A = oi.ImageBufAlgo


def focal(deg):
    return W / (2 * tan(radians(deg) / 2))


def projection(track, pitch, bank, field):
    p, b = radians(pitch), radians(bank)
    f = focal(field)
    aim = -track.along * cos(p) + track.up * sin(p)
    up = track.along * sin(p) + track.up * cos(p)
    x = -track.cross * cos(b) + up * sin(b)
    y = -track.cross * sin(b) - up * cos(b)
    return np.stack((f * x + W / 2 * aim, f * y + H / 2 * aim, aim))


def starfield(track):
    rng = np.random.default_rng(59)
    u, v = rng.uniform(-1, 1, (2, 850))
    rays = (
        -track.along
        + u[:, None] * 0.52 * (-track.cross)
        + (0.58 + v[:, None] * 0.54) * track.up
    )
    light = np.minimum(176, 19 * rng.random(len(rays)) ** (-0.59))
    return rays, light


def mars(frame, matrix):
    # Staged direction relative to the lunar orbital plane, fixed during the pan.
    lon, lat = radians(13), radians(5.5)
    ray = np.array([-cos(lon) * cos(lat), sin(lon) * cos(lat), sin(lat)])
    q = matrix @ ray
    x, y = q[:2] / q[2]
    r = 26
    i, j = round(x), round(y)
    left, right = max(0, i - r), min(W, i + r)
    top, bottom = max(0, j - r), min(H, j + r)
    if top >= bottom or left >= right:
        return
    yy, xx = np.mgrid[top:bottom, left:right]
    r2 = (xx - x) ** 2 + (yy - y) ** 2
    # Subpixel disk, warm point-spread core and faint lens scatter.
    level = (
        2.2 * np.exp(-r2 / 3.2) + 0.052 * np.exp(-r2 / 25) + 0.0023 * np.exp(-r2 / 155)
    )
    light = level[..., None] * np.array([1.0, 0.42, 0.19])
    area = frame[top:bottom, left:right]
    area[:] = 255 * (1 - (1 - (area / 255.0) ** 2.2) * np.exp(-light)) ** (1 / 2.2)


def finder(track, a, t):
    # Let the target rise while the operator finds it, then catch up in two pans.
    elapsed = t - START
    u = ease((t - START + 0.1) / 6.7)
    field = 44.5 - 11.5 * u
    tilt = a["angle"] - 8.5 * (1 - ease((elapsed - 1.6) / 4.3))
    tilt += np.interp(
        elapsed,
        [0, 1.3, 2, 3.8, 4.7, 5.8, 6.6, 7.7],
        [0, -1.2, -1.4, 0.4, -0.9, 1.1, -0.8, -1.4],
    )
    tilt += 0.09 * sin(5 * t) + 0.035 * sin(11 * t)
    matrix = projection(track, tilt, 15 * ease((t + 8.3) / 2.3), field)
    offset = ease((elapsed - 1.1) / 3.6) * (
        86 * sin(1.48 * elapsed) + 15 * sin(3 * elapsed)
    )
    matrix[0] += offset * matrix[2]
    return matrix, tilt


def wide(track, a, t, source, stars):
    # Reproject the existing wide plate by the rotation of the entrance pupil.
    matrix, tilt = finder(track, a, t)
    if tilt < 20:
        initial = projection(track, 5.75, 0, 45)
        homography = matrix @ np.linalg.inv(initial)
        plate = oi.ImageBuf(source)
        base = A.warp(plate, homography.T.flatten().tolist(), filtername="triangle")
        if base.has_error:
            raise RuntimeError(base.geterror())
        frame = base.get_pixels(oi.UINT8)
    else:
        frame = np.zeros((H, W, 3), np.uint8)
    rays, light = stars
    q = rays @ matrix.T
    x, y = (q[:, :2] / q[:, 2:]).T
    # Sparse fixed stars to show the tracking rate. Keep the foreground clear.
    keep = (x > 5) & (x < W - 6) & (y > 5) & (y < H - 6)
    if tilt < 20:
        static = rays @ initial.T
        sx, sy = (static[:, :2] / static[:, 2:]).T
        keep &= (sy < 683) & ((sx > 425) | (sy < 468))
    dy, dx = np.mgrid[-4:5, -4:5].astype(np.float32)
    for i in np.flatnonzero(keep):
        j, k = int(x[i]), int(y[i])
        r2 = (dx - float(x[i] - j)) ** 2 + (dy - float(y[i] - k)) ** 2
        value = float(light[i]) * np.exp(-r2 / 1.76)
        region = frame[k - 4 : k + 5, j - 4 : j + 5]
        np.maximum(region, value[..., None], out=region, casting="unsafe")
    mars(frame, matrix)
    q = matrix @ a["ray"]
    x, y = q[:2] / q[2]
    nozzle = matrix @ a["body"][0]
    vec = (nozzle[:2] - nozzle[2] * np.array([x, y])) / (q[2] * a["d"])
    length = np.linalg.norm(vec)
    r = min(135, round(y) - 1)
    j, k = round(x), round(y)
    yy, xx = np.mgrid[-r:r, -r:r].astype(np.float32)
    xx += j - x
    yy += k - y
    along = (xx * float(vec[0]) + yy * float(vec[1])) / float(length**2)
    across = (yy * float(vec[0]) - xx * float(vec[1])) / float(length)
    spread = 1.02 + 0.042 * float(length) * np.maximum(0, along)
    plume = (
        np.exp(-np.maximum(0, along) / 2 - 0.5 * (across / spread) ** 2)
        / spread
        * (along > 0)
    )
    r2 = xx**2 + yy**2
    point = 10 * np.exp(-r2 / 2.1) + 0.14 * np.exp(-r2 / 17) + 0.006 * np.exp(-r2 / 260)
    rgb = point[..., None] * np.array([0.92, 0.97, 1], np.float32) + plume[
        ..., None
    ] * np.array([0.18, 0.49, 0.9], np.float32)
    patch = frame[k - r : k + r, j - r : j + r]
    patch[:] = 255 * (
        1 - (1 - (patch / 255.0) ** 2.2) * np.exp(-rgb * float((315 / a["d"]) ** 2))
    ) ** (1 / 2.2)
    return frame


def encode(name, fps=FPS):
    return Popen(
        FF
        + RAW
        + [
            "-s",
            f"{W}x{H}",
            "-r",
            str(fps),
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-crf",
            "13",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(name),
        ],
        stdin=PIPE,
    )


def save(file, frame):
    if not oi.ImageBuf(np.ascontiguousarray(frame)).write(str(OUT / file)):
        raise IOError(file)


def opening(track, extension=False):
    count = 27 if extension else TOTAL - COUNT
    filename = "wide-tail.mp4" if extension else "opening.mp4"
    stars = starfield(track)
    with Popen(
        FF
        + [
            "-i",
            str(OUT.parent / "kling.mp4"),
            "-frames:v",
            str(count),
            "-an",
            *RAW,
            "-",
        ],
        stdout=PIPE,
    ) as src, encode(OUT / filename) as mov:
        for i in range(count):
            t = (CUT if extension else START) + (i + 0.5) / FPS
            a = track.pose(t)
            raw = src.stdout.read(W * H * 3)
            frame = wide(
                track, a, t, np.frombuffer(raw, np.uint8).reshape(H, W, 3), stars
            )
            if not extension and i in (0, 60, 95, 120, 155):
                save(f"wide-{i}.png", frame)
            mov.stdin.write(frame.tobytes())
        mov.stdin.close()
        if src.wait() or mov.wait():
            raise RuntimeError("Wide pass failed")


def resize(arr, w, h):
    return A.resize(
        oi.ImageBuf(np.ascontiguousarray(arr)),
        roi=oi.ROI(0, w, 0, h, 0, 1, 0, arr.shape[-1]),
    ).get_pixels()


def scatter(src, n):
    # A short soft shoulder around bright features without a veil across the blacks.
    h, w = src.shape[:2]
    buf = oi.ImageBuf(resize(src, w // n, h // n))
    return resize(A.convolve(buf, A.make_kernel("gaussian", 7, 7)).get_pixels(), w, h)


def framecentre(t):
    # Small changes in lead, then follow the receding stern to the right.
    u = ease((t + 6) / 3)
    x = 960 + u * (8 + 84 * ease((t + 2) / 6) + 10 * sin(1.7 * t)) + 2 * sin(12 * t)
    y = 540 + u * (28 * cos(0.95 * t) - 25) + 1.2 * sin(16 * t)
    return round(x), round(y)


def telescope(track, i, daylight=False, reference=False, *, field_factor=1, reflection=None):
    t = CUT + (i - 0.5) / FPS
    a = track.pose(t, reference=reference)
    path = OUT / ("daylight" if daylight else "hull") / f"{i:04d}.exr"
    plate = oi.ImageBuf(str(path)).get_pixels()
    if plate is None or plate.shape != (800, 1088, 4):
        raise ValueError(f"Incomplete plate {path}")
    a["zoom"] *= field_factor
    if a["zoom"] > 1:
        plate = resize(plate, round(1088 / a["zoom"]), round(800 / a["zoom"]))
    cx, cy = framecentre(t)
    h, w = plate.shape[:2]
    x, y = cx - w // 2, cy - h // 2
    # In the tracking telescope practically all background stars wash out.
    # Work in linear light on the region containing the ship and expanding jet.
    axis = a["cam"] @ a["body"][0]
    axis[1] *= -1
    k = np.linalg.norm(axis[:2])
    ux, uy = map(float, axis[:2] / k)
    scale = float(a["px"] * a["zoom"])
    top = max(0, y - 54)
    end = min(W, x + w + 54)
    yy, xx = np.ogrid[top - cy : H - cy, -cx : end - cx]
    dx = (xx.astype(np.float32) + 0.5) * scale
    dy = (yy.astype(np.float32) + 0.5) * scale
    # Distance along the aft axis from the outlet, in metres.
    dist = (dx * ux + dy * uy) / float(k) - 57.2
    transverse = dy * ux - dx * uy
    z = np.maximum(dist, 0)
    width = 1.28 + 0.042 * z
    sigma2 = width**2 + (0.71 * scale) ** 2
    gain = 1.48 / np.sqrt(sigma2) * np.exp(-z / 2000)
    r2 = transverse**2 / sigma2
    # A thin annular stream from the outlet expands into a softer cone.
    core = gain * np.exp(-0.5 * r2)
    limb = np.exp(
        -0.5
        * (np.abs(transverse) - 2.36 - 0.018 * z) ** 2
        / (0.38**2 + (0.022 * z) ** 2 + (0.76 * scale) ** 2)
    )
    jet = 0.37 * core + 0.19 * limb * gain
    haze = 0.035 * gain * np.exp(-0.105 * r2)
    edge = 0.5 + 0.5 * np.tanh(
        dist * float(k) / (0.65 * scale + 0.8 + 1.6 * abs(float(axis[2])))
    )
    light = (edge * jet)[..., None] * np.array([0.095, 0.36, 0.78], np.float32)
    light += (edge * haze)[..., None] * np.array([0.12, 0.32, 0.80], np.float32)
    spot = np.exp(
        -0.5 * ((dist * float(k)) ** 2 + transverse**2) / (1.65**2 + scale**2)
    )
    light += spot[..., None] * np.array([0.32, 0.68, 1.1], np.float32)
    # The far end of the jet is behind the vehicle during approach.
    win = light[y - top : y - top + h, x : x + w]
    win *= 1 - np.clip(plate[..., 3:], 0, 1) * (
        1 - ease((float(axis[2]) - 0.15) / 0.55)
    )
    hull = np.maximum(plate[..., :3], 0) * np.array([0.69, 0.75, 0.80], np.float32)
    hull[..., 0] -= 0.65 * np.maximum(0, hull[..., 0] - 1.8 * hull[..., 1])
    win += hull
    if reflection is not None:
        reflection(win, plate[..., 3], a, i, scale)
    # Filmic shoulder and lens scatter. Compress the thermal red for the film cut.
    light += 0.11 * scatter(light, 7) + 0.07 * scatter(light, 30)
    colour = light * (2.51 * light + 0.03) / (light * (2.43 * light + 0.59) + 0.14)
    frame = np.zeros((H, W, 3), np.uint8)
    frame[top:, :end] = np.clip(
        255 * np.maximum(colour, 0) ** (1 / 2.2), 0, 255
    ).astype(np.uint8)
    return frame


def close(track, wait=False, daylight=False):
    folder = OUT / ("daylight" if daylight else "hull")
    filename = "telescope-daylight.mp4" if daylight else "telescope.mp4"
    with encode(OUT / filename) as mov:
        for i in range(1, COUNT + 1):
            if wait:
                # Blender opens EXRs before finishing, so follow one frame behind.
                deadline = time.monotonic() + 120
                while not (folder / f"{min(COUNT,i+1):04d}.exr").exists():
                    if time.monotonic() > deadline:
                        raise TimeoutError(f"Missing Cycles plate after {i}")
                    time.sleep(0.5)
                if i >= COUNT - 1:
                    time.sleep(2)
            frame = telescope(track, i, daylight)
            mov.stdin.write(frame.tobytes())
            if i % 24 == 0:
                print("Composited", i, flush=True)
        mov.stdin.close()
        if mov.wait():
            raise RuntimeError("Telescope pass failed")


def samples(track):
    for i in (1, 88, 145, 250):
        save(f"scope-{i}.png", telescope(track, i))
        if i != 1:
            save(f"sun-{i}.png", telescope(track, i, True, reference=True))


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "mode", choices=("wide", "close", "samples", "follow", "refs", "extend")
    )
    p.add_argument("--daylight", action="store_true")
    args = p.parse_args()
    if args.mode == "refs":
        track = Track()
        for i in (1, 49, 88, 145, 250):
            save(f"sun-{i}.png", telescope(track, i, True, reference=True))
        return
    {
        "wide": opening,
        "extend": lambda tr: opening(tr, extension=True),
        "close": lambda tr: close(tr, daylight=args.daylight),
        "samples": samples,
        "follow": lambda tr: close(tr, True, args.daylight),
    }[args.mode](Track())


if __name__ == "__main__":
    main()
