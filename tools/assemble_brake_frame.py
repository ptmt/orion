"""Combine the two rendered review views with their scope labels."""
from PIL import Image,ImageDraw,ImageFont
import os

w,h=1248,1235
bg=(16,25,36); fg=(238,244,251); muted=(177,196,211)
im=Image.new('RGB',(w,h),bg)
d=ImageDraw.Draw(im)
font_dir=os.environ.get('ORION_FONT_DIR','/usr/share/fonts/truetype/dejavu')
def font(s,b=False):
    return ImageFont.truetype(os.path.join(font_dir,'DejaVuSans'+('-Bold' if b else '')+'.ttf'),s)
def text(x,y,s,size=22,color=fg,bold=False):
    d.text((x,y),s,fill=color,font=font(size,bold))

text(24,18,'ORION / FORE BRAKE LOAD PATH',37,bold=True)
text(24,68,'The straight route crosses the shield reserve. The outboard route reaches the fore rails.',23,muted)
for name,y,title in [('context',111,'A / OUTBOARD ROUTE THROUGH THE EXISTING FOREBODY'),
                     ('cutaway',650,'B / CUTAWAY: STRAIGHT ROUTE CROSSES THE RESERVED SHIELD')]:
    text(24,y,title,22,bold=True)
    im.paste(Image.open(name+'.png').convert('RGB'),(24,y+36))
text(24,1187,'Cyan: route envelope   ·   Amber: shield reserve   ·   Pink: rejected route   ·   Not sized hardware',20,muted)
im.save('Orion-Fore-Brake-Frame.webp',quality=84,method=6)
