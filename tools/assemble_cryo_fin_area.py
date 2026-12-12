"""Lay out the Cycles renders and computed comparison. No generated imagery."""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

p = Path(sys.argv[1])
j = json.loads((p/'cryo-fin-area.json').read_text())
m = j['modes']
canvas = Image.new('RGBA', (1600, 1150), '#0c141e')
d = ImageDraw.Draw(canvas)
ink, soft, cyan, gold = '#e9eff7', '#a8bbce', '#84d6e6', '#ffbc73'
def label(x, y, value, size=22, color=ink, bold=False):
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf', size)
    assert x+d.textlength(value,font=f) <= 1553, value
    d.text((x,y),value,font=f,fill=color)
def plate(name, x, y, w, h, crop=False):
    a=Image.open(p/(name+'.png')).convert('RGBA')
    if crop:
        a=a.crop(a.getbbox())
    a.thumbnail((w,h),Image.Resampling.LANCZOS)
    canvas.alpha_composite(a,(x+(w-a.width)//2,y+(h-a.height)//2))
def rule(y):
    d.line((48,y,1552,y),fill='#2b4154',width=2)

label(48,31,'ORION  /  CRYOCOOLER RADIATORS',18,cyan,True)
label(45,63,'Wider or longer?',54,ink,True)
label(49,134,'Same coils, same panel temperature (275 K). Amber marks the added area.',23,soft)
rule(182)
for mode,x,title in [('wider',48,'01  /  WIDEN BY 0.20 m'),('longer',815,'02  /  EXTEND AFT BY 1.10 m')]:
    label(x,200,title,23,cyan,True)
    plate(mode,x,231,736,415)
    q=m[mode]
    label(x,649,f"{q['direct_to_space_w']/1000:.2f} kW direct to space",32,ink,True)
    margin=min(g['padded_disc_margin_m']['2'] for g in q['geometry'].values())
    label(x,700,f"{q['area_m2']:.2f} m² active  /  {1000*margin:.0f} mm padded shadow clearance at 2°",19,soft)
rule(746)
label(48,766,'03  /  WIDER PANELS ON THE FULL SHIP',21,cyan,True)
label(48,801,'Nose at left. The two short cryocooler panels are separate from the aft hot radiators.',20,soft)
plate('whole',45,826,1508,246,True)
rule(1080)
label(48,1098,'Original: 3.71 kW  /  Reference load: 4.05 kW  /  Geometry and direct radiation only',22,ink,True)
canvas.convert('RGB').save(p/'Orion-Cryo-Fin-Area.webp',quality=88,method=6)
