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
revised = "--" in sys.argv and sys.argv[sys.argv.index("--") + 1 :] == ["flyby2"]
shot = "flyby2" if revised else "flyby"
for frame in ((19, 115, 232) if revised else (17, 65, 120)):
    src = root / "renders" / shot / f"still-{frame}.png"
    image = bpy.data.images.load(str(src))
    assert tuple(image.size) == (2400, 1000), src
    image.save_render(
        str(root / "references" / f"{shot.title()}-{frame:03}.jpg"), scene=scene
    )
