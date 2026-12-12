"""Build the English R0 board from the two renders produced by build_r0.py."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

p = Path(sys.argv[1])
out = Path(sys.argv[2]) if len(sys.argv) > 2 else p / 'Orion-Shield-R0.png'
W, H = 1500, 1470
bg, panel, rule = '#0e1723', '#121e2d', '#2d4154'
ink, dim, orange = '#eaf2fa', '#a8bbce', '#ffad6e'
im = Image.new('RGBA', (W, H), bg)
d = ImageDraw.Draw(im)
font_dir = Path('/usr/share/fonts/truetype/dejavu')

def label(x, y, value, size, color=ink, bold=False):
    filename = 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    d.text((x, y), value, font=ImageFont.truetype(str(font_dir / filename), size), fill=color)

def place(filename, x, y, width, height):
    layer = Image.open(p / filename).convert('RGBA')
    layer.thumbnail((width, height), Image.Resampling.LANCZOS)
    x += (width - layer.width) // 2
    y += (height - layer.height) // 2
    im.alpha_composite(layer, (x, y))
    return lambda u, v: (round(x + u * layer.width), round(y + v * layer.height))

label(60, 32, 'ORION / R0', 23, orange, True)
label(55, 66, 'Forward shielding module', 53, bold=True)
label(60, 134, 'Layout study at 0.9c  ·  Not validated for flight', 25, dim)
d.rectangle((53, 190, 1447, 875), fill=panel, outline=rule, width=2)
label(72, 210, '01  /  ASSEMBLY', 23, dim, True)
a = place('assembly.png', 60, 221, 1380, 618)
for (u, v), tag, color in zip(
        ((.348,.37),(.43,.314),(.52,.265),(.61,.211)),
        ('A','B','C','D'), ('#ffad6e','#75d2e8','#8bd7c5','#c1b2ef')):
    x,y = a(u,v)
    d.line((x,y-61,x,y),fill=color,width=2)
    d.ellipse((x-4,y-4,x+4,y+4), fill=color)
    d.rounded_rectangle((x-15,y-91,x+15,y-61),radius=6,fill=bg,outline=color)
    label(x-7,y-88,tag,19,color,True)
x,y = a(.177,.676)
d.line(((x,y),(x,y+100),(85,783)),fill=dim,width=2)
d.ellipse((x-4,y-4,x+4,y+4),fill=dim)
label(78,789,'Sacrificial nose',22,dim,True)
x,y = a(.82,.124)
d.line(((x,y),(x+50,y-10),(1357,y-10)),fill=dim,width=2)
d.ellipse((x-4,y-4,x+4,y+4),fill=dim)
label(1098,y-48,'Protected envelope',22,dim,True)
label(74,834,'A: primary  ·  B/C/D: three backup candidates  ·  Colors identify channels, not glow.',21,dim)
d.rectangle((53, 900, 1447, 1268), fill=panel, outline=rule, width=2)
b = place('side.png', 60, 929, 1380, 310)
label(72, 915, '02  /  LONGITUDINAL VIEW', 23, dim, True)
x0,_ = b(.232,.5)
x1,_ = b(.927,.5)
mid=(x0+x1)//2
y=1244
d.line((x0,y,x1,y),fill=dim,width=2)
for x in (x0,x1): d.line((x,y-9,x,y+9),fill=dim,width=2)
d.rectangle((mid-46,y-17,mid+46,y+15),fill=panel)
label(mid-29,y-15,'22 m',22,dim,True)
for x,head,body,color in [
        (72,'Ø 8.2 m','Screen; Ø 6 m protected envelope',orange),
        (548,'A + 3','Coil pairs with separate services',ink),
        (1084,'D ≈ 30% of A','On-axis field integral to the nose',ink)]:
    label(x,1290,head,32,color,True)
    label(x,1331,body,21,dim)
d.line((60,1390,1440,1390),fill=rule,width=2)
label(60,1412,'R0 GEOMETRY ONLY  /  Off-axis field, impacts, heat, and redundancy have not been verified.',19,dim)
im.convert('RGB').save(out,optimize=True)
