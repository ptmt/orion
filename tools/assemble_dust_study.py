"""Compose an explicitly synthetic diagnostic frame and a Blender contact sheet."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import math, random, sys
p=Path(sys.argv[1])
W,H=1440,1074
bg='#0b1017'; fg='#e1e9ed'; muted='#9aadb8'; cyan='#73d7cf'; amber='#ffbc74'; grid='#20333e'
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
mono='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def f(size, file=font): return ImageFont.truetype(file,size)
panelw,panelh=670,377
def label(draw,xy,s,c=fg,sz=18,face=mono): draw.text(xy,s,fill=c,font=f(sz,face))
def corner(d,x,y,c):
    for sx,sy in ((-1,-1),(1,-1),(-1,1),(1,1)):
        a,b=x+sx*29,y+sy*29
        d.line([(a-sx*11,b),(a,b),(a,b-sy*11)],fill=c,width=2)
def monitor():
    im=Image.new('RGB',(panelw,panelh),'#101e27'); d=ImageDraw.Draw(im)
    label(d,(24,19),'NOSE ARRAY / EVENT BUFFER',cyan,15)
    label(d,(469,19),'SYNTHETIC DATA',amber,14)
    d.line((24,47,646,47),fill=grid,width=2)
    d.ellipse((41,75,237,271),outline='#41616b',width=2)
    d.ellipse((65,99,213,247),outline=grid,width=1)
    d.ellipse((89,123,189,223),outline=grid,width=1)
    d.line((139,75,139,271),fill=grid); d.line((41,173,237,173),fill=grid)
    d.arc((46,80,232,266),295,332,fill=amber,width=4)
    d.ellipse((176,122,186,132),fill=amber)
    d.line((182,126,229,102,279,102),fill=amber,width=1)
    label(d,(293,89),'LOCAL DISTURBANCE',amber,18)
    label(d,(293,118),'CANDIDATE IMPACT',fg,16)
    label(d,(293,145),'CAUSE NOT CONFIRMED',muted,13)
    for x in range(295,646,39): d.line((x,179,x,277),fill=grid)
    for y in range(180,278,24): d.line((295,y,645,y),fill=grid)
    rr=random.Random(44); pts=[]
    for j in range(351):
        t=j-145
        v=235+rr.uniform(-1.3,1.3)
        if t>=0: v-=48*math.exp(-t/29)*math.cos(t*.34)
        pts.append((295+j,v))
    d.line((440,180,440,275),fill='#53646f'); d.line(pts,fill=cyan,width=2)
    label(d,(295,282),'RELATIVE TIME    /    NO PHYSICAL UNITS',muted,11)
    d.line((24,317,646,317),fill=grid,width=2)
    label(d,(24,332),'01  TRANSIENT LOGGED',cyan,13)
    label(d,(317,332),'02  COMPARE INSPECTION FRAMES',muted,13)
    return im

im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
label(d,(34,22),'ORION / VISUAL STUDY',cyan,16)
label(d,(33,48),'An impact you can\'t see',fg,48,bold)
label(d,(35,106),'Three beats: a crew view, an instrument signal, and a surface inspection.',muted,20,font)
d.line((34,145,1406,145),fill=grid,width=1)
for name,x,y,title,desc,c in [
    ('eye',34,164,'01   WINDOW','No visible grain or staged flash.',cyan),
    ('sensor',736,164,'02   SENSOR','A transient is logged; the cause is unconfirmed.',amber),
    ('before',34,596,'03A  BEFORE / REFERENCE FRAME','Same camera and grazing light.',cyan),
    ('after',736,596,'03B  AFTER / INSPECTION','Only the panel\'s local surface relief changed.',amber),
]:
    label(d,(x,y),title,c,17)
    img=monitor() if name=='sensor' else ImageOps.fit(Image.open(p/(name+'.png')).convert('RGB'),(panelw,panelh))
    im.paste(img,(x,y+28)); d.rectangle((x,y+28,x+panelw-1,y+28+panelh-1),outline=grid,width=1)
    label(d,(x,y+412),desc,muted,16,font)
label(d,(34,1040),'BLENDER / CYCLES     ·     SYNTHETIC SIGNAL AND MARK     ·     NOT A SHIELD ANALYSIS',muted,13)
im.save(p/'Orion-Dust-Study.webp',quality=90,method=6)
im.save(p/'Orion-Dust-Study.png',optimize=True)
