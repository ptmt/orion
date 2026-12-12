"""Assemble the Orion review board from the four Blender renders."""
import sys, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
p=Path(sys.argv[1])
W,H=1800,1270
im=Image.new('RGBA',(W,H),'#0c141e'); d=ImageDraw.Draw(im)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans'
mono=font+'Mono.ttf'
amber='#ffb879';ink='#e7edf4'; dim='#aab9ca'; cyan='#89c5d4'; rule='#314253'
def txt(x,y,s,size=22,c=ink,b=False,m=False,a=None):
    f=ImageFont.truetype(mono if m else font+('-Bold.ttf' if b else '.ttf'),size)
    d.text((x,y),s,font=f,fill=c,anchor=a)
def line(a,b,c=rule,w=1):
    d.line([a,b],fill=c,width=w)
def title(x,y,n,s):
    txt(x,y,n,16,amber,m=True);txt(x+45,y-4,s,24,b=True)
def paste(n,x,y,w,h,trim=True):
    a=Image.open(p/(n+'.png')).convert('RGBA')
    if trim:a=a.crop(a.getbbox())
    a.thumbnail((w,h),Image.Resampling.LANCZOS)
    im.alpha_composite(a,(x+(w-a.width)//2,y+(h-a.height)//2))
txt(64,28,'O R I O N  /  ENGINEERING STUDY',18,amber,m=True)
txt(61,56,'Coils and load path',49,b=True)
txt(1735,40,'R0 → LAYOUT A/B',17,dim,m=True,a='ra')
line((62,122),(1738,122))
title(64,145,'01','One pair: two flat coils')
title(671,145,'02','Four pairs behind the nose: A + B/C/D')
paste('pair-a',61,190,542,398)
paste('mounts',638,178,673,425)
line((1328,152),(1328,578))
txt(1355,169,'CRUISE POWER',17,cyan,m=True)
txt(1355,204,'~4 kW',49,b=True)
txt(1355,269,'Cryocooling example only',22)
txt(1355,310,'50 W at the 20 K stage',20,dim)
txt(1355,341,'× 80 W input per W cooling',20,dim)
txt(1355,390,'1 g',47,b=True)
txt(1355,449,'9.81 kN thrust per tonne',21)
txt(1355,480,'of spacecraft mass',20,dim)
txt(1355,522,'Requirement, not verified',18,amber)
txt(65,616,'Pair A shows copper-colored windings and dark flanges and mounts. Each pair has two closed, planar windings.',21,dim)
txt(65,648,'R0 flanges reach r ≈ 6.36 m, outside both screen shadows below. A/B compares radiator coverage only.',21,amber)
line((62,694),(1738,694))
title(64,716,'03','Screen and radiators at 1° flow tilt')
txt(1735,720,'DASHED = DIRECT SHADOW  /  NOT A DAMAGE MODEL',16,dim,m=True,a='ra')
def layout(n,x,y,rad,tag,sub):
    img=Image.open(p/(n+'.png')).convert('RGBA')
    assert img.size==(1800,410)
    s=.467
    img=img.resize((840,191),Image.Resampling.LANCZOS)
    im.alpha_composite(img,(x,y+38))
    dx=840/62
    for side in (-1,1):
        for xi in range(0,55):
            def pos(X):
                return (round(x+(X+3)*dx),round(y+38+191/2-(side*rad+X*math.tan(math.pi/180))*dx))
            line(pos(xi),pos(xi+.57),cyan,2)
    if n=='layout-a':
        # The checked projection has vertices on the exposed side at the aft edge.
        d.ellipse((x+710,y+176,x+726,y+192),outline=amber,width=2)
    txt(x+22,y,tag,24,b=True);txt(x+22,y+223,sub,19,dim)
layout('layout-a',41,765,4.1,'A  /  Ø 8.20 m','One wingtip extends outside the direct shadow')
layout('layout-b',914,765,4.605,'B  /  Ø 9.21 m','Both wings inside the shadow; 26% more disk area')
line((62,1040),(1738,1040))
title(64,1064,'04','Acceleration: thrust travels from aft to the nose through the truss')
line((1705,1140),(83,1140),amber,3);d.polygon([(69,1140),(90,1129),(90,1151)],fill=amber)
for x,name in [(66,'Nose / screen mounts'),(487,'Habitat / structural frames'),(1111,'Longitudinal truss'),(1485,'Engine frame')]:
    line((x+7,1130),(x+7,1150),amber,2);txt(x,1161,name,19)
txt(66,1224,'No strength analysis. Cold mounts must carry loads without becoming thermal bridges.',19,dim)
im.convert('RGB').save(p/'Orion-Coils-and-Load-Review.png',optimize=True)
im.convert('RGB').save(p/'Orion-Coils-and-Load-Review.webp',quality=89,method=6)
