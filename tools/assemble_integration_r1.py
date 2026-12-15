"""Publish the transparent Cycles passes on a dark neutral background."""
import sys
from pathlib import Path
from PIL import Image

root = Path(sys.argv[1])
output = Path(sys.argv[2]) if len(sys.argv)>2 else root / "publish"
output.mkdir(parents=True, exist_ok=True)
for view in ("Fore", "Aft"):
    name = f"Orion-R1-{view}"
    with Image.open(root / (name + ".png")) as src:
        art = src.convert("RGBA")
    assert art.size == (2560, 1120)
    x0,y0,x1,y1=art.getchannel("A").getbbox()
    assert x0>70 and y0>65 and x1<2490 and y1<1055, (x0,y0,x1,y1)
    bg = Image.new("RGBA", art.size, (14,19,25,255))
    rgb = Image.alpha_composite(bg,art).convert("RGB")
    rgb.save(output / (name + ".webp"), "WEBP", quality=94, method=6)
    rgb.save(output / (name + ".png"), "PNG", optimize=True)
    rgb.thumbnail((1280,560))
    rgb.save(output / (name + "-review.jpg"), quality=95)
