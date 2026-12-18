"""Export the reviewed Cycles PNGs as quality-98 JPEGs without a second AgX transform."""

from pathlib import Path
import bpy
import sys

root = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 98
scene.render.image_settings.color_mode = "RGB"
shot = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "flyby"
frames = {
    "flyby": (17, 65, 120),
    "flyby2": (19, 115, 232),
    "flyby3": (1, 173, 312, 476, 624),
    "flyby4": (1, 77, 239, 390, 563, 700),
}
for frame in frames[shot]:
    src = root / "renders" / shot / f"still-{frame}.png"
    image = bpy.data.images.load(str(src))
    assert tuple(image.size) == (2400, 1000), src
    image.save_render(
        str(root / "references" / f"{shot.title()}-{frame:03}.jpg"), scene=scene
    )
