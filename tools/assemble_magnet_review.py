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
txt(64,28,'O R I O N  /  ИНЖЕНЕРНАЯ ПРОБА',18,amber,m=True)
txt(61,56,'Катушки и силовая схема',49,b=True)
txt(1735,40,'R0 → КОМПОНОВКА A/B',17,dim,m=True,a='ra')
line((62,122),(1738,122))
title(64,145,'01','Одна пара: две плоские катушки')
title(671,145,'02','Четыре пары за носом: A + B/C/D')
paste('pair-a',61,190,542,398)
paste('mounts',638,178,673,425)
line((1328,152),(1328,578))
txt(1355,169,'МОЩНОСТЬ В КРЕЙСЕ',17,cyan,m=True)
txt(1355,204,'~4 кВт',49,b=True)
txt(1355,269,'пример только для холода',22)
txt(1355,310,'50 Вт на ступени 20 К',20,dim)
txt(1355,341,'× 80 Вт электр. / Вт холода',20,dim)
txt(1355,390,'1 g',47,b=True)
txt(1355,449,'9,81 кН тяги на тонну',21)
txt(1355,480,'массы корабля',20,dim)
txt(1355,522,'Требование, не подтверждение',18,amber)
txt(65,616,'На паре A намотка медного цвета, фланцы и крепления тёмные. В каждой паре две замкнутые плоские обмотки.',21,dim)
txt(65,648,'Фланцы R0 доходят до r ≈ 6,36 м: они выступают из-за обоих экранов ниже. Здесь A/B — только проверка радиаторов.',21,amber)
line((62,694),(1738,694))
title(64,716,'03','Экран и радиаторы: один ракурс, наклон потока 1°')
txt(1735,720,'ШТРИХ = ГРАНИЦА ПРЯМОЙ ТЕНИ  /  НЕ МОДЕЛЬ ПОВРЕЖДЕНИЯ',16,dim,m=True,a='ra')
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
layout('layout-a',41,765,4.1,'A  /  Ø 8,20 м','Край одного крыла выходит из прямой тени')
layout('layout-b',914,765,4.605,'B  /  Ø 9,21 м','Оба крыла в тени; площадь диска +26%')
line((62,1040),(1738,1040))
title(64,1064,'04','При разгоне: тяга идёт от кормы через ферму к носу')
line((1705,1140),(83,1140),amber,3);d.polygon([(69,1140),(90,1129),(90,1151)],fill=amber)
for x,name in [(66,'Нос / крепления щита'),(487,'Жилой отсек / силовые шпангоуты'),(1111,'Продольная ферма'),(1485,'Рама двигателя')]:
    line((x+7,1130),(x+7,1150),amber,2);txt(x,1161,name,19)
txt(66,1224,'Геометрия не рассчитана на прочность. Холодные опоры передают усилия, но не должны стать тепловыми мостами.',19,dim)
im.convert('RGB').save(p/'Orion-Coils-and-Load-Review.png',optimize=True)
im.convert('RGB').save(p/'Orion-Coils-and-Load-Review.webp',quality=89,method=6)

