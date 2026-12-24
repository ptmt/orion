"""Render three synchronised video textures on the moving Blender console."""

import ctypes
import json
import subprocess
import sys

import numpy as np
import OpenImageIO as oiio

from master import LONG, ROOT, camera, still

W, H = 2400, 1000
FW, FH = 1664, 936
FEEDS = [
    LONG / "guidance.mp4",
    ROOT / "references/Orion-flight-display.mp4",
    LONG / "systems.mp4",
]


def render(single):
    info = json.loads((LONG / "panel.json").read_text())
    poses = np.array([camera(info["base"]), camera(info["poses"][0])], np.float32)
    panels = np.array(info["panels"], np.float32)
    # Convert the edges to the dual basis for the renderer's UV dot products.
    axes = panels[:, 1:]
    axes -= panels[:, :1]
    axes /= (axes * axes).sum(axis=2, keepdims=True)
    mesh = np.fromfile(LONG / "console.bin", np.float32).reshape(-1, 3)
    plate = oiio.ImageBuf(str(LONG / "console.png")).get_pixels(oiio.UINT8)
    plate = np.ascontiguousarray(plate[:, :, :3])
    output = np.empty((H, W, 3), np.uint8)
    draw = ctypes.CDLL(str(LONG / "project.so")).bridge
    integer = ctypes.c_int
    floats = np.ctypeslib.ndpointer(np.float32, flags="C_CONTIGUOUS")
    rgb = np.ctypeslib.ndpointer(np.uint8, flags="C_CONTIGUOUS")
    draw.argtypes = [
        integer,
        integer,
        ctypes.c_float,
        floats,
        floats,
        integer,
        floats,
        rgb,
        integer,
        integer,
        rgb,
        integer,
        integer,
        rgb,
    ]
    draw.restype = None

    frames = [336] if single else range(len(info["poses"]))
    cmd = ["ffmpeg", "-v", "error", "-filter_complex_threads", "3"]
    for path in FEEDS:
        if single:
            cmd += ["-ss", "14"]
        cmd += ["-threads", "2", "-i", str(path)]
    cmd += [
        "-filter_complex",
        f"[0:v][1:v][2:v]vstack=inputs=3:shortest=1,scale={FW}:{FH*3}:in_color_matrix=bt709:flags=lanczos",
        "-frames:v",
        str(len(frames)),
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as decoder:
        for i in frames:
            poses[1] = camera(info["poses"][i])
            feeds = np.frombuffer(decoder.stdout.read(3 * FW * FH * 3), np.uint8)
            if feeds.size != 3 * FW * FH * 3:
                raise RuntimeError(f"Missing display data at frame {i+1}")
            draw(
                W,
                H,
                info["focal"],
                poses,
                mesh,
                len(mesh),
                panels,
                plate,
                plate.shape[1],
                plate.shape[0],
                feeds,
                FW,
                FH,
                output,
            )
            yield output
        if decoder.wait():
            raise RuntimeError("Display decode failed")


def main():
    if "--still" in sys.argv:
        for image in render(True):
            still(LONG / "insert.png", image)
        return
    args = [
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
        "-c:v",
        "libx264",
        "-threads",
        "3",
        "-crf",
        "15",
        "-preset",
        "veryfast",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(ROOT / "references/Orion-console.mp4"),
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for i, image in enumerate(render(False)):
            encoder.stdin.write(memoryview(image).cast("B"))
            if i % 48 == 0:
                print(i, flush=True)
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Console encode failed")


if __name__ == "__main__":
    main()
