"""Export single-view plates and a contact sheet from the Cycles PNG renders."""
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

p=Path(sys.argv[1])
font_path=Path(os.environ.get('ORION_FONT_DIR','/usr/share/fonts/truetype/dejavu'))
regular, bold = [font_path/f for f in ('DejaVuSans.ttf','DejaVuSans-Bold.ttf')]
for f in (regular,bold):
    if not f.is_file():
        raise SystemExit(f'Caption font missing: {f}. Set ORION_FONT_DIR.')
bg='#0b131e'
board=Image.new('RGB',(1740,1430),bg)
draw=ImageDraw.Draw(board)
ink, soft, accent='#edf4fa','#a8b8ca','#8ed8de'

def label(x,y,t,size,color,b=False):
    f=ImageFont.truetype(str(bold if b else regular),size)
    assert x+draw.textlength(t,font=f)<=1690,t
    draw.text((x,y),t,fill=color,font=f)

def plate(name,x,y,width,height):
    original=Image.open(p/(name+'.png')).convert('RGBA')
    raw=Image.new('RGBA',original.size,bg)
    raw.alpha_composite(original)
    raw.convert('RGB').save(p/(name+'.webp'),quality=92,method=6)
    sub=original.crop(original.getbbox())
    sub.thumbnail((width,height),Image.Resampling.LANCZOS)
    board.paste(sub,(x+(width-sub.width)//2,y+(height-sub.height)//2),sub)

def rule(y):
    draw.line((55,y,1685,y),fill='#304455',width=2)

label(55,30,'ORION  /  EXTERIOR STUDY',21,accent,True)
label(51,64,'One ship, three views',53,ink,True)
label(56,135,'Layout A  /  ~56 m  /  Render candidate, not an engineering freeze',22,soft)
rule(183)
label(56,199,'01  /  FORE QUARTER',22,accent,True)
plate('fore',55,233,1630,515)
rule(761)
label(56,784,'02  /  SIDE ELEVATION',22,accent,True)
plate('side',55,823,1630,169)
rule(1008)
label(56,1028,'03  /  AFT QUARTER',22,accent,True)
plate('aft',55,1056,1630,298)
rule(1371)
label(56,1388,'No plume: propulsion and energy storage are unallocated. Cooling and protection are provisional.',21,soft)
board.save(p/'Orion-Exterior.webp',quality=90,method=6)
