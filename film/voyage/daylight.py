"""Reproject the analytic lunar plume into the two tracking cameras in moon.blend."""

from pathlib import Path
import bpy
import numpy as np
import OpenImageIO as oi

ROOT = Path(__file__).resolve().parents[2] / "renders"
scene = bpy.context.scene


def expose(view, n, source="voyage", output="voyage2", camera_name=None, folder="frames", ship_x=0.0):
    path = Path(folder) / view / f"{n:04d}.png"
    src = oi.ImageBuf(str(ROOT / source / path)).get_pixels(oi.UINT8)[:, :, :3]
    height, width = src.shape[:2]
    scene.frame_set(n)
    camera = bpy.data.objects[camera_name or view]
    focal = width * camera.data.lens / camera.data.sensor_width
    # In a basis around the X axis, the two transverse coordinates of the
    # observer are (R,0). Find the closest approach to that axis on every ray.
    px, py, pz = camera.matrix_world.translation
    px -= ship_x
    R = np.hypot(py, pz)
    matrix = np.asarray(camera.matrix_world.to_3x3(), dtype=np.float32)
    y, x = np.ogrid[:height, :width]
    x = x.astype("f") + 0.5 - width / 2
    y = height / 2 - 0.5 - y.astype("f")
    vx, vy, vz = (a * x + b * y - c * focal for a, b, c in matrix)
    radial = (py * vy + pz * vz) / R
    side = (py * vz - pz * vy) / R
    r2 = radial**2 + side**2
    axial = px - vx * (radial * R / r2)
    transverse = np.abs(R * side) / np.sqrt(r2)
    # The cruise rig boosts the panels for a dark sky. Keep only a dim
    # silhouette of the orange component in daylight, preserving neutral metal.
    rgb = src.astype("f") / 255
    red, green, blue = rgb.transpose(2, 0, 1)
    hot = np.clip((red - blue - 0.025) * 6, 0, 1) * np.clip((axial - 76) / 6, 0, 1)
    rgb = rgb * (1 - hot[..., None]) + hot[..., None] * (
        green[..., None] * np.array([0.35, 0.31, 0.32], "f")
    )
    # Same annulus, expansion and axial fall-off as lunar/follow.py.
    dist = axial - 114.7
    z = np.maximum(dist, 0)
    sigma = 1.28 + 0.042 * z
    gain = 1.48 / sigma * np.exp(-z / 2000)
    t2 = (transverse / sigma) ** 2
    ring = np.exp(-0.5 * (transverse - 2.36 - 0.018 * z) ** 2 / (0.38**2 + (0.022 * z) ** 2))
    cone = gain * (0.37 * np.exp(-0.5 * t2) + 0.19 * ring + 0.035 * np.exp(-0.105 * t2))
    light = (0.5 + 0.5 * np.tanh(dist / 0.85)) * cone
    spot = np.exp(-0.5 * (dist**2 + transverse**2) / 1.65**2)
    rgb = (
        rgb**2
        + light[..., None] * np.array([0.095, 0.36, 0.78], "f")
        + spot[..., None] * np.array([0.32, 0.68, 1.1], "f")
    )
    dest = ROOT / output / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    pixels = np.ascontiguousarray(np.minimum(255, 255 * np.sqrt(rgb)).astype("uint8"))
    if not oi.ImageBuf(pixels).write(str(dest)):
        raise IOError(dest)


if __name__ == "__main__":
    version = Path(bpy.data.filepath).parent.name
    if Path(bpy.data.filepath).stem == "flight" and version in ("voyage17", "voyage18"):
        for frame in range(scene.frame_start, scene.frame_end + 1):
            scene.frame_set(frame)
            expose("flight", frame, version, f"{version}/graded", scene.camera.name,
                   folder="", ship_x=scene.objects["Forward geometric screen"].matrix_world.translation.x)
    elif Path(bpy.data.filepath).stem == "flight" and Path(bpy.data.filepath).parent.name == "voyage13":
        for frame in range(scene.frame_start, scene.frame_end + 1):
            expose("flight", frame, "voyage13", "voyage13/graded", "Highlands", folder="")
    elif Path(bpy.data.filepath).stem == "orbit" and Path(bpy.data.filepath).parent.name == "voyage8":
        for frame in range(scene.frame_start, scene.frame_end + 1):
            expose("orbit", frame, "voyage8", "voyage8/graded", "Night limb", folder="")
    elif Path(bpy.data.filepath).stem == "pass":
        version = Path(bpy.data.filepath).parent.name
        for frame in range(28, 112):
            expose("pass", frame, version, f"{version}/graded", "pass_stand")
    else:
        for name, first in [("limb", 11), ("nadir", 69)]:
            for frame in range(first, first + 66):
                expose(name, frame)
