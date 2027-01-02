"""Camera projection of the start transient. No plume in the separation or coast views."""

import bpy
import sys
import numpy as np
import OpenImageIO as oi
from pathlib import Path

out = Path(__file__).resolve().parents[2] / "renders/voyage21"


def project(name, *, source=out, output=out, first=1, last=None, size=None, scene_path=None):
    bpy.ops.wm.open_mainfile(
        filepath=str(scene_path or out / (name + ".blend")), load_ui=False, use_scripts=False
    )
    s = bpy.context.scene
    camera = s.camera
    w, h = size or (s.render.resolution_x, s.render.resolution_y)
    focal = w * camera.data.lens / camera.data.sensor_width
    y, x = np.ogrid[:h, :w]
    x = x.astype("f") + 0.5 - w / 2
    y = h / 2 - y.astype("f") - 0.5
    basis = np.asarray(camera.matrix_world.to_3x3(), "f")
    vx, vy, vz = (a * x + b * y - c * focal for a, b, c in basis)
    cx, cy, cz = camera.location
    distance = np.hypot(cy, cz)
    rad = (cy * vy + cz * vz) / distance
    side = (cy * vz - cz * vy) / distance
    d2 = rad**2 + side**2
    axial = cx - vx * (rad * distance / d2) - 114.7
    transverse = np.abs(side * distance) / np.sqrt(d2)
    folder = output / "graded" / name
    folder.mkdir(exist_ok=True, parents=True)
    for f in range(first, (last or s.frame_end) + 1):
        s.frame_set(f)
        path = source / "frames" / name / f"{f:04d}.png"
        img = oi.ImageBuf(str(path)).get_pixels(oi.UINT8)[:, :, :3].astype("f") / 255
        d = axial - s.objects["Orion | reference frame"].location.x
        z = np.maximum(0, d)
        sigma = 1.28 + 0.042 * z
        annulus = np.exp(
            -0.5 * ((transverse - 2.36 - 0.018 * z) ** 2) / (0.38**2 + (0.022 * z) ** 2)
        )
        intensity = (
            (0.18 * np.exp(-0.5 * (transverse / sigma) ** 2) + 0.17 * annulus)
            * 1.48
            / sigma
        )
        intensity *= 0.5 + 0.5 * np.tanh(d / 0.85)
        if name == "ignite":
            intensity += 0.33 * np.exp(-0.5 * (d * d + transverse**2) / 2.3**2)
            intensity *= min(1, max(0, (f - 24) / 3)) * (
                1 + 0.64 * np.exp(-(((f - 28) / 4) ** 2))
            )
        else:
            # From the forward quarter, mask the inner limb of the aft annulus.
            gain = 0.64 if name == "scout_escort" else 0.12
            intensity *= gain * np.clip((d - 2.3) * 0.25, 0, 1)
        img = np.sqrt(
            img**2 + intensity[..., None] * np.array([0.093, 0.33, 0.72], "f")
        )
        buf = oi.ImageBuf(
            np.ascontiguousarray(np.minimum(255, img * 255 + 0.5).astype("uint8"))
        )
        tmp = folder / path.with_suffix(".part.png").name
        if not buf.write(str(tmp)):
            raise IOError(buf.geterror())
        tmp.replace(folder / path.name)
    print(name, last or s.frame_end, flush=True)


if __name__ == "__main__":
    for name in sys.argv[sys.argv.index("--") + 1 :]:
        project(name)
