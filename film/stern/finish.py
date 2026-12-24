"""Linear-light composite of the hull, stellar sky and optional false-colour tracks."""

import argparse
import json
from pathlib import Path

import numpy as np
import OpenImageIO as oiio

import ions
from radiator_light import rgb

OUT = ions.ROOT / "renders/stern"


def aberrate(d, beta):
    """Rest-frame unit sightlines to the camera travelling toward -X."""
    gamma = 1 / np.sqrt(1 - beta**2)
    doppler = gamma * (1 - beta * d[:, 0])
    apparent = d.copy()
    apparent[:, 0] = gamma * (d[:, 0] - beta)
    return apparent / doppler[:, None], doppler


def stars(beta):
    rng = np.random.default_rng(103)
    pole = np.array([0.04, 0.35, 0.94])
    pole /= np.linalg.norm(pole)
    n = 185000
    d = rng.normal(size=(n, 3))
    # A synthetic galactic plane with a broken dust lane.
    band = d[22000:]
    band -= (band @ pole)[:, None] * pole
    band /= np.linalg.norm(band, axis=1)[:, None]
    lat = rng.normal(0, 0.105, len(band))
    lon = np.arctan2(band[:, 1], -band[:, 0])
    mid = 0.018 * np.sin(13 * lon) + 0.009 * np.sin(44 * lon)
    band += lat[:, None] * pole
    d /= np.linalg.norm(d, axis=1)[:, None]
    rays, shift = aberrate(d, beta)
    flux = 0.0007 * np.minimum(1500, rng.pareto(1.05, n))
    flux[:22000] *= 3
    flux[22000:] *= 1 - 0.92 * np.exp(-(((lat - mid) / 0.027) ** 2))
    # Integrate Planck spectra using the project's CIE table. Unresolved solid
    # angle contracts by D^-2. Each source starts with a chosen rest-frame Y.
    temp = np.clip(rng.lognormal(np.log(4950), 0.31, n), 2800, 13500)
    lut = np.array([rgb(t) for t in range(1500, 24100, 25)])

    def colour(t):
        return lut[np.rint((t - 1500) / 25).astype(int)]

    y = colour(temp) @ [0.2126, 0.7152, 0.0722]
    energy = colour(temp * shift) * (flux / (y * shift**2))[:, None]
    return rays, energy


def project(p, pose, shape, focal, sky=False):
    h, w = shape
    q = p @ pose[:3, :3].T
    if not sky:
        q += pose[:3, 3]
    z = -q[:, 2]
    x = w / 2 - 0.5 + w * focal * q[:, 0] / np.maximum(z, 1e-6)
    y = h / 2 - 0.5 - w * focal * q[:, 1] / np.maximum(z, 1e-6)
    keep = (z > 0) & (x >= 0) & (x < w - 1) & (y >= 0) & (y < h - 1)
    return x[keep], y[keep], keep


def splat(shape, x, y, light):
    """Distribute light between neighbouring pixels before applying lens blur."""
    out = np.zeros((*shape, light.shape[1]), np.float32)
    i, j = x.astype(int), y.astype(int)
    dx, dy = x - i, y - j
    for u, wx in ((i, 1 - dx), (i + 1, dx)):
        for v, wy in ((j, 1 - dy), (j + 1, dy)):
            np.add.at(out, (v, u), light * (wx * wy)[:, None])
    return out


def soften(image):
    for axis in (0, 1):
        image = 0.56 * image + 0.22 * (
            np.roll(image, 1, axis) + np.roll(image, -1, axis)
        )
    return image


def glow(image, radius):
    # Low-resolution Gaussian scattering. Pad before the FFT to avoid wraparound.
    small = oiio.ImageBufAlgo.resize(
        oiio.ImageBuf(image),
        roi=oiio.ROI(0, image.shape[1] // 6, 0, image.shape[0] // 6, 0, 1, 0, 3),
    ).get_pixels()
    a = np.pad(small, ((20, 20), (20, 20), (0, 0)))
    fy = np.fft.fftfreq(a.shape[0])[:, None]
    fx = np.fft.rfftfreq(a.shape[1])[None, :]
    weight = np.exp(-2 * (np.pi * radius / 6) ** 2 * (fx**2 + fy**2))
    b = np.fft.irfft2(
        np.fft.rfft2(a, axes=(0, 1)) * weight[..., None], s=a.shape[:2], axes=(0, 1)
    )[20:-20, 20:-20]
    return oiio.ImageBufAlgo.resize(
        oiio.ImageBuf(b.astype(np.float32)),
        roi=oiio.ROI(0, image.shape[1], 0, image.shape[0], 0, 1, 0, 3),
    ).get_pixels()


def grade(light, frame):
    h, w = light.shape[:2]
    light = light + 0.22 * glow(light, w / 145) + 0.13 * glow(light, w / 38)
    y, x = np.ogrid[-1 : 1 : h * 1j, -1 : 1 : w * 1j]
    light *= (1 - 0.24 * x * x - 0.11 * y * y)[..., None]
    light = np.maximum(0, light)
    light += np.array([0.0015, 0.0026, 0.005], np.float32)
    # Filmic shoulder and a small amount of grain in display space.
    a = light
    out = (a * (2.51 * a + 0.03) / (a * (2.43 * a + 0.59) + 0.14)) ** (1 / 2.2)
    out += np.random.default_rng(frame).normal(0, 0.003, (h, w, 1))
    return np.clip(out, 0, 1)


def composite(frame, camera, sky, tracks):
    src = oiio.ImageInput.open(str(OUT / f"plates/{frame:04d}.exr"))
    rgba = src.read_image(0, 0, 0, 4)
    depth = src.read_image(1, 0, 0, 1)[..., 0]
    src.close()
    shape = depth.shape
    pose = np.array(camera["poses"][str(frame)])
    focal = camera["focal"]
    rays, energy = sky
    # Match the 0.45-frame shutter on the plate. Approximate the short angular
    # sweep by interpolating between adjacent baked camera matrices.
    poses = camera["poses"]
    before = np.array(poses.get(str(frame - 1), pose))
    after = np.array(poses.get(str(frame + 1), pose))
    field = np.zeros_like(rgba[..., :3])
    for t in (-0.18, -0.09, 0, 0.09, 0.18):
        x, y, mask = project(
            rays, pose + t * (after - before) / 2, shape, focal, sky=True
        )
        field += splat(shape, x, y, energy[mask] / 5)
    field = soften(field)
    base = 39 * rgba[..., :3] + field * (1 - rgba[..., 3:])
    yield "optical", grade(base, frame)
    eye = np.linalg.inv(pose)[:3, 3]
    xyz, intensity = ions.visible(
        tracks, eye, camera["beta"], (frame - 1) / camera["fps"]
    )
    x, y, mask = project(xyz, pose, shape, focal)
    # Cycles perspective depth is measured along the camera axis.
    axial = -(xyz[mask] - eye) @ pose[2, :3]
    clear = axial < depth[np.rint(y).astype(int), np.rint(x).astype(int)]
    weights = (intensity[mask] * clear)[:, None]
    ion = soften(splat(shape, x, y, weights))
    yield "ions", grade(base + ion * np.array([0.072, 0.25, 0.43], np.float32), frame)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", type=int, nargs="+")
    args = parser.parse_args()
    camera = json.loads((OUT / "camera.json").read_text())
    sky = stars(camera["beta"])
    tracks = ions.stream(OUT / "trace", camera["beta"])
    print(f"{len(tracks)} exterior tracks", flush=True)
    for frame in args.frames or range(1, len(camera["poses"]) + 1):
        for name, image in composite(frame, camera, sky, tracks):
            folder = OUT / name
            folder.mkdir(exist_ok=True)
            out = oiio.ImageBuf(image)
            out.set_write_format(oiio.UINT8)
            if not out.write(str(folder / f"{frame:04d}.png")):
                raise RuntimeError(out.geterror())
        print(frame, flush=True)


if __name__ == "__main__":
    main()
