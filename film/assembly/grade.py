"""Film finish for stills: halation, lens softness, muted colour, vignette and grain.

blender -b --python-exit-code 1 -P film/assembly/grade.py -- IN.png OUT.png
Two folders grade a whole sequence, with new grain on every frame.
"""

import sys
from pathlib import Path

import bpy
import numpy as np


def blur(a, r):
    """Gaussian blur through the FFT, with mirrored edges."""
    n = int(3 * r) + 2
    flat = a.ndim == 2
    a = np.pad(a[..., None] if flat else a, ((n, n), (n, n), (0, 0)), "reflect")
    fy = np.fft.fftfreq(a.shape[0])[:, None, None]
    fx = np.fft.rfftfreq(a.shape[1])[None, :, None]
    f = np.fft.rfft2(a, axes=(0, 1)) * np.exp(-2 * (np.pi * r) ** 2 * (fx**2 + fy**2))
    out = np.fft.irfft2(f, a.shape[:2], axes=(0, 1))[n:-n, n:-n]
    return out[..., 0] if flat else out


def grade(source, target, seed):
    picture = bpy.data.images.load(source)
    picture.colorspace_settings.name = "Non-Color"
    w, h = picture.size
    image = np.array(picture.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3]
    h, w, _ = image.shape
    light = image**2.2
    hot = np.clip(light - 0.55, 0, None)
    light = 0.35 * light + 0.65 * blur(light, w / 2600)
    light += blur(hot, w / 260) * np.array([0.5, 0.22, 0.1]) + blur(hot, w / 45) * np.array([0.22, 0.2, 0.2])
    luma = light @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    light = luma[..., None] + (light - luma[..., None]) * 0.72
    # Warm highlights, cool shadows.
    k = np.clip(luma * 1.6, 0, 1)[..., None]
    light *= (1 - k) * np.array([0.9, 1.0, 1.12]) + k * np.array([1.06, 1.0, 0.91])
    y, x = np.mgrid[-1:1 : h * 1j, -1:1 : w * 1j]
    light *= (1 - 0.3 * np.clip(x**2 * 0.75 + y**2 * 0.35, 0, 1) ** 1.5)[..., None]
    out = np.clip(light, 0, None) ** (1 / 2.2)
    out = out * out * (3 - 2 * np.clip(out, 0, 1)) * 0.45 + out * 0.55
    grain = np.random.default_rng(seed).normal(0, 1, (h, w)).astype(np.float32)
    grain = blur(grain, 0.7)
    out += (grain * 0.024 * (1 - 0.6 * np.clip(out.mean(-1), 0, 1)))[..., None]
    result = bpy.data.images.new("Graded", w, h)
    result.colorspace_settings.name = "Non-Color"
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = np.clip(out, 0, 1)[::-1]
    result.pixels = rgba.ravel()
    result.filepath_raw, result.file_format = target, "PNG"
    result.save()
    bpy.data.images.remove(picture)
    bpy.data.images.remove(result)


args = sys.argv[sys.argv.index("--") + 1 :]
source, target = Path(args[0]), Path(args[1])
if source.is_dir():
    # Optional share of the work: "1 4" takes every fourth frame starting from the second.
    part, parts = (int(v) for v in args[2:4] or (0, 1))
    target.mkdir(parents=True, exist_ok=True)
    for path in sorted(source.glob("[0-9]*.png"))[part::parts]:
        grade(str(path), str(target / path.name), int(path.stem))
else:
    grade(str(source), str(target), 5)
