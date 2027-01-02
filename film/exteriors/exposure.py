"""Shared release settings for Orion exterior photography."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "renders/exteriors"
FPS = 24
WIDTH, HEIGHT = 1920, 800
SCALE = 2
SAMPLES = 8
ANGLE = 180
SHUTTER = ANGLE / 360
OFFSETS = tuple(((i + 0.5) / SAMPLES - 0.5) * SHUTTER for i in range(SAMPLES))


def configure(scene):
    r = scene.render
    r.fps, r.fps_base = FPS, 1
    r.resolution_x, r.resolution_y = WIDTH * SCALE, HEIGHT * SCALE
    r.resolution_percentage = 100
    r.use_motion_blur = True
    r.motion_blur_shutter = SHUTTER
    r.use_persistent_data = True
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.image_settings.compression = 12
    c = scene.cycles
    r.motion_blur_position = "CENTER"
    c.samples = max(SAMPLES, c.samples)
    c.use_adaptive_sampling = False
    c.use_denoising = True
    c.use_animated_seed = False
