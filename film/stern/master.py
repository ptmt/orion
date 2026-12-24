"""Twenty-second scope master. Project Cycles lighting onto each new view."""

import argparse
import ctypes
from functools import lru_cache
import json
import subprocess
import time

import numpy as np
import OpenImageIO as oiio
from finish import OUT, stars

ROOT = OUT.parents[1]
LONG = OUT / "long"
W, H = 3840, 1600


@lru_cache(maxsize=2)
def plate(frame):
    path = LONG / f"plates/{frame:04d}.exr"
    src = oiio.ImageInput.open(str(path))
    if not src or (src.spec().width, src.spec().height) != (W, H):
        raise ValueError(f"Expected 4K plate at {path}")
    rgba = src.read_image(0, 0, 0, 4)
    depth = src.read_image(1, 0, 0, 1)
    src.close()
    rgba[..., :3] /= np.maximum(rgba[..., 3:], 0.25)
    rgba[..., 3:] = depth
    return rgba


def camera(matrix):
    view = np.array(matrix)
    return np.vstack([view[:3, :3], np.linalg.inv(view)[:3, 3]])


class Renderer:
    def __init__(self):
        info = json.loads((LONG / "camera.json").read_text())
        self.poses = {int(f): camera(m) for f, m in info["poses"].items()}
        self.focal = info["focal"] * W
        self.mesh = np.fromfile(LONG / "triangles.bin", dtype=np.float32).reshape(-1, 3)
        self.sky = np.column_stack(stars(info["beta"])).astype(np.float32)
        lib = ctypes.CDLL(str(LONG / "project.so"))
        arr = np.ctypeslib.ndpointer(np.float32, flags="C_CONTIGUOUS")
        self.draw = lib.draw
        self.draw.argtypes = [
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_float,
            arr,
            arr,
            ctypes.c_int,
            arr,
            arr,
            ctypes.c_float,
            arr,
            ctypes.c_int,
            arr,
        ]
        self.draw.restype = None
        self.grade = lib.finish
        self.grade.argtypes = [
            ctypes.c_int,
            ctypes.c_int,
            arr,
            ctypes.c_uint32,
            np.ctypeslib.ndpointer(np.uint8, flags="C_CONTIGUOUS"),
        ]
        self.grade.restype = None

    def render(self, frame, a, b, sky=None, freeze=False):
        if sky is None:
            sky = self.sky
        after = frame if freeze else min(frame + 1, len(self.poses))
        poses = np.array([self.poses[i] for i in [frame, after, a, b]], np.float32)
        light = np.zeros((H, W, 3), np.float32)
        result = np.empty((H, W, 3), np.uint8)
        self.draw(
            W,
            H,
            self.focal,
            poses,
            self.mesh,
            len(self.mesh),
            plate(a),
            plate(b),
            (frame - a) / (b - a),
            sky,
            len(sky),
            light,
        )
        self.grade(W, H, light, frame, result)
        return result


def still(path, image):
    if not oiio.ImageBuf(image).write(str(path)):
        raise IOError(path)


def comparison(render, step):
    """Same camera and exposure. Isolate the spectral effect with a fixed-position crop."""
    at_rest = np.column_stack(stars(0)).astype(np.float32)
    locked = render.sky.copy()
    locked[:, 3:] = at_rest[:, 3:]
    for label, sky in (("rest", at_rest), ("fixed", locked), ("flight", render.sky)):
        image = render.render(
            1, 1, min(1 + step, len(render.poses)), sky=sky, freeze=True
        )
        still(LONG / f"{label}.png", image)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stills", nargs="+", type=int)
    parser.add_argument("--compare", action="store_true")
    parser.add_argument(
        "--wait", action="store_true", help="Composite while Blender is still rendering"
    )
    parser.add_argument("--step", type=int, default=16)
    args = parser.parse_args()
    if args.step < 1:
        parser.error("--step must be positive")
    render = Renderer()
    if args.compare:
        comparison(render, args.step)
        return
    last = len(render.poses)

    def pair(frame):
        a = 1 + ((min(frame, last - 1) - 1) // args.step) * args.step
        return a, min(last, a + args.step)

    if args.stills:
        for i in args.stills:
            still(LONG / f"view-{i:04d}.png", render.render(i, *pair(i)))
        return
    target = ROOT / "references/Orion-stern-4K.mp4"
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        "24",
        "-i",
        "-",
        "-vf",
        "scale=out_color_matrix=bt709",
        "-pix_fmt",
        "yuv420p",
        "-colorspace",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-threads",
        "4",
        "-crf",
        "15",
        "-movflags",
        "+faststart",
        str(target),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for i in range(1, last + 1):
            a, b = pair(i)
            if args.wait and i == a:
                path = LONG / f"plates/{b:04d}.exr"
                for _ in range(300):
                    if path.exists() and time.time() - path.stat().st_mtime > 2:
                        break
                    time.sleep(1)
            image = render.render(i, a, b)
            encoder.stdin.write(memoryview(image).cast("B"))
            if i % 8 == 0:
                print(i, flush=True)
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("ffmpeg failed")


if __name__ == "__main__":
    main()
