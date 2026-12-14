"""Compose the aft adapter render and dimensioned aft-neck cross-section."""
import math
import os
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

out = Path(sys.argv[1])
fonts = Path(os.environ.get("ORION_FONT_DIR", "/usr/share/fonts/truetype/dejavu"))
white, muted, amber, blue, violet = "#ecf2fa", "#b3c2d5", "#ffba62", "#7edfff", "#b69ae8"
im = Image.new("RGB", (1480, 1120), "#0d141e")
d = ImageDraw.Draw(im)

def text(x, y, value, size, color=white, bold=False):
    f = ImageFont.truetype(str(fonts/("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size)
    assert d.textlength(value, font=f) < im.width-x-25, value
    d.text((x,y), value, font=f, fill=color)

text(47, 31, "ORION   /   STRUCTURE STUDY 02", 23, blue, True)
text(45, 70, "Aft transfer and services", 57, white, True)
text(48, 147, "Keep the cabin neck; move the load outward behind it.", 27, muted)

d.rounded_rectangle((36,206,1444,802),radius=22,fill="#151f2c")
d.line((940,232,940,772),fill="#2c3b4d",width=2)
text(62, 227, "01  /  TAPERED TRANSFER", 24, amber, True)
text(966, 227, "02  /  AFT NECK · x = 26.20 m", 22, blue, True)
r = Image.open(out/"aft-transfer.png").convert("RGBA")
assert r.size == (1550,840) and r.getbbox() is not None
r.thumbnail((882,474),Image.Resampling.LANCZOS)
im.paste(r,(48+(882-r.width)//2,273+(474-r.height)//2),r)
text(62, 752, "Nose at left. Amber: load path. Blue: new service envelopes.", 21, muted)

cx,cy,k = 1192, 482, 211
def b(y,z,radius):
    return cx+k*(y-radius),cy-k*(z+radius),cx+k*(y+radius),cy-k*(z-radius)
d.ellipse(b(0,0,.90), outline=white, width=3)
for a in range(0,360,12):
    d.arc(b(0,0,.797),a,a+6,fill=violet,width=3)
for j in range(4):
    a=math.pi*j/2
    d.ellipse(b(.25*math.cos(a),.25*math.sin(a),.055),fill=blue)
    a+=math.pi/4
    d.ellipse(b(.66*math.cos(a),.66*math.sin(a),.13),fill=amber)
text(973, 694, "White: drawn cabin boundary", 21, muted)
text(973, 723, "Purple: old service volume", 21, violet)
text(973, 752, "Blue: replacement route envelopes", 20, blue)

text(48, 842, "110 mm", 39, amber, True)
text(48, 895, "Clevis to drawn shell", 23, muted)
text(512, 842, "225 mm", 39, blue, True)
text(512, 895, "Radial band to service routes", 23, muted)
text(1030, 842, "1.05 m", 39, white, True)
text(1030, 895, "Aft transfer length", 23, muted)
d.line((48,953,1432,953),fill="#2c3b4d",width=2)
text(48, 974, "Nominal envelope check only. No joints, pressure seal, bends or heat loads have been verified.", 22, muted)
text(48, 1031, "LAYOUT HYPOTHESIS   /   EXTERIOR FILM SCENE UNCHANGED", 18, blue, True)
im.save(out/"Orion-Aft-Transfer.webp",quality=89,method=6)
