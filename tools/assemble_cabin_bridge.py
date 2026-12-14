"""Assemble the English cabin-bridge review plate from two Cycles renders."""
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

out = Path(sys.argv[1])
font_dir = Path(os.environ.get("ORION_FONT_DIR", "/usr/share/fonts/truetype/dejavu"))
bg, panel, white, muted = "#0c121c", "#151e2b", "#edf3fa", "#b2c2d5"
gold, cyan = "#ffb858", "#66d9ee"
im = Image.new("RGB", (1320, 1700), bg)
d = ImageDraw.Draw(im)

def t(x, y, text, size, color=white, bold=False):
    f = ImageFont.truetype(str(font_dir / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)
    assert d.textlength(text, font=f) <= 1320-x-35, text
    d.text((x, y), text, font=f, fill=color)

t(48, 34, "ORION   /   STRUCTURE STUDY 01", 21, cyan, True)
t(48, 70, "Across the cabin gap", 56, white, True)
t(49, 146, "Nose at left. Purple dashes mark the existing service envelope at the aft neck.", 24, muted)
for top, stem, name, subtitle, tint in [
    (198, "a-inboard", "A   /   Inboard bridge",
     "Four axial members and end adapters. The bridge occupies the service corridor.", gold),
    (826, "b-ring-pickups", "B   /   Add a lateral pickup",
     "The same bridge, plus ties to a candidate receiving ring at x = 23.95 m.", cyan),
]:
    d.rounded_rectangle((38, top, 1282, top+610), radius=20, fill=panel)
    t(64, top+18, name, 32, tint, True)
    source = Image.open(out / (stem+".png")).convert("RGBA")
    if source.size != (1400, 760):
        raise ValueError(f"{stem}: unexpected size {source.size}")
    cut = source.crop((25, 30, 1375, 741))
    cut.thumbnail((1160, 492), Image.Resampling.LANCZOS)
    im.paste(cut, ((1320-cut.width)//2, top+66), cut)
    t(64, top+564, subtitle, 22, muted)

t(48, 1472, "ILLUSTRATIVE 0.5 g   /   100 t THROUGH THE CUT", 20, cyan, True)
t(48, 1510, "Centered, clear span: 407 kg of tube stock.", 29)
t(48, 1553, "With 250 mm diagonal offset: 733 kg for the same unbraced layout.", 27)
t(48, 1600, "Ring support, adapter mass, cabin clearance and braking loads are unverified.", 21, muted)
t(48, 1640, "CONCEPT GEOMETRY ONLY   /   NO FLIGHT OR STRUCTURAL VALIDATION", 18, muted, True)
im.save(out / "Orion-Cabin-Bridge.webp", quality=89, method=6)
