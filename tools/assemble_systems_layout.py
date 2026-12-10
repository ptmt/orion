"""Assemble the Russian systems board from the two Blender passes."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont
p=Path(sys.argv[1])
W,H=1800,1110
im=Image.new('RGBA',(W,H),'#0c131d');d=ImageDraw.Draw(im)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans'
mono='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def t(x,y,v,size,c='#e6edf2',bold=False,code=False,anchor=None):
    f=ImageFont.truetype(mono if code else font+('-Bold.ttf' if bold else '.ttf'),size)
    d.text((x,y),v,font=f,fill=c,anchor=anchor)
def line(a,b,c='#334253',w=1):d.line((a,b),fill=c,width=w)
def strip(y,n,label):
    t(66,y,n,16,'#f1ae72',code=True); t(127,y-2,label,21,'#c6d1de')
def overlay(n,box,y):
    lay=Image.open(p/(n+'.png')).convert('RGBA').crop(box)
    im.alpha_composite(lay,(0,y))
t(67,36,'O R I O N  /  КОМПОНОВКА A',19,'#f1ae72',code=True)
t(63,66,'Корабль целиком',55,bold=True)
t(1730,50,'КРЕЙСЕРСКИЙ РЕЖИМ',17,'#a8b7c8',code=True,anchor='ra')
t(1730,78,'56 м  /  экран Ø 8,2 м',21,anchor='ra')
line((66,145),(1734,145))
strip(166,'01','Общий вид: нос слева, кормовой двигательный отсек справа')
overlay('hero',(0,123,1800,569),200)
line((66,656),(1734,656))
strip(678,'02','Вид сверху: радиаторы не выступают из-за экрана при осевом потоке')
# The plan camera spans x=-3 to +59 horizontally, one scene unit = W/62 px.
def px(x):return round((x+3)*W/62)
plan_y=740
overlay('plan',(0,192,1800,459),plan_y)
top=plan_y+(325-192)-4.1*W/62
bottom=plan_y+(325-192)+4.1*W/62
for yy in (top,bottom):
    for x in range(px(.3),px(56),16):
        line((x,round(yy)),(x+7,round(yy)),'#577387')
d.rectangle((66,725,401,751),fill='#0c131d')
t(68,725,'ПОТОК  →  →  →',15,'#96bacc',code=True)
t(1730,725,'ГРАНИЦА ОСЕВОЙ ТЕНИ  ·  НЕ РАДИАЦИОННАЯ ЗАЩИТА',15,'#96bacc',code=True,anchor='ra')
for x,lbl,sub,ax,target in [
    (.38,'Экран','Физический барьер',67,987),
    (6.2,'Катушки A–D','Контуры не рассчитаны',267,966),
    (22,'Защищаемый объём','Сечение x = 22 м',568,961),
    (37,'Радиаторы','2 продольных крыла',1034,980),
    (48,'Энергоблок','Место зарезервировано',1365,914),
    (55,'Двигатель','Условный габарит',1582,933)
]:
    xx=px(x); c='#e6a56c'
    d.ellipse((xx-3,target-3,xx+3,target+3),fill=c);line((xx,target),(xx,1007),c);line((xx,1007),(ax,1007),c)
    t(ax,1015,lbl,20,bold=True);t(ax,1045,sub,15,'#9dacbe')
im.convert('RGB').save(p/'Orion-Systems-Layout.png',optimize=True)
im.convert('RGB').save(p/'Orion-Systems-Layout.webp',quality=90,method=6)

