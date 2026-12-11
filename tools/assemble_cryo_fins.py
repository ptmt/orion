"""Assemble the cryo-fin comparison from the Blender plates and ray counts."""
from pathlib import Path
import json,sys
from PIL import Image,ImageDraw,ImageFont
p=Path(sys.argv[1]); evidence=json.loads((p/'cryo-fin-diagnostics.json').read_text())
views=evidence['rolled_view_60000_per_face']
f=sum(q['clear'] for q in views.values())/120000
W,H=1700,1160
im=Image.new('RGBA',(W,H),'#0c141e');d=ImageDraw.Draw(im)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans'
ink='#e7edf4';dim='#aab9ca';cyan='#82cfdf';orange='#f4a16d'
def t(x,y,txt,s=24,c=ink,b=False):
    d.text((x,y),txt,fill=c,font=ImageFont.truetype(font+('-Bold.ttf' if b else '.ttf'),s))
def line(y):d.line(((53,y),(1647,y)),fill='#304052')
def plate(n,x,y,w,h,trim):
    a=Image.open(p/(n+'.png')).convert('RGBA')
    if trim:a=a.crop(a.getbbox())
    a.thumbnail((w,h),Image.Resampling.LANCZOS)
    im.alpha_composite(a,(x+(w-a.width)//2,y+(h-a.height)//2))
t(55,30,'ORION  /  КРИОГЕННЫЙ КОНТУР',18,cyan,True)
t(51,60,'Два места для радиатора катушек',48,ink,True)
line(132)
t(56,153,'01  /  СБОКУ',22,orange,True)
t(869,153,'02  /  СВЕРХУ И СНИЗУ',22,cyan,True)
plate('lateral',45,183,795,383,False)
plate('rolled',859,183,795,383,False)
t(56,566,'Панели пересекают оба сервисных блока D.',23)
t(869,566,'Пересечений с деталями модели не найдено.',23)
t(56,601,'Катушки и их крепления в обоих кадрах одинаковы.',18,dim)
t(869,601,'Но торцы криостатов частично закрывают обзор.',18,dim)
line(645)
t(55,666,'03  /  КОРАБЛЬ ЦЕЛИКОМ',22,cyan,True)
t(56,702,'Голубой: отдельный радиатор криогеники. Медный: горячие кормовые панели.',20,dim)
plate('whole',45,745,1605,330,True)
line(1079)
t(55,1100,f'{f:.1%}'.replace('.',',')+' обзора в холодный космос  ·  3,71 кВт напрямую при 275 К  ·  нагрузка в примере: 4,05 кВт',22,ink,True)
im.convert('RGB').save(p/'Orion-Cryo-Fin-Study.png',optimize=True)
im.convert('RGB').save(p/'Orion-Cryo-Fin-Study.webp',quality=90,method=6)

