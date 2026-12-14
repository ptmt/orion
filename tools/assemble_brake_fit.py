from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
w,h=1656,1072
bg=(16,24,34); fg=(235,242,246); muted=(161,185,200)
im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
font=lambda s,b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',s)
d.text((24,16),'ORION / NOSE-FORWARD BRAKING',fill=fg,font=font(35,1))
d.text((24,64),'Same forebody, two outlet placements · Blender mock-up',fill=muted,font=font(24))
for col,(key,title,desc) in enumerate([
    ('face','A / Exposed nose outlets','Straight out · no geometric shadow at the apertures'),
    ('rim','B / Tucked rim pair','2.25 m behind the datum · sampled apertures in shadow')]):
    x=24+col*816
    d.text((x,112),title,fill=fg,font=font(29,1))
    d.text((x,153),desc,fill=muted,font=font(21))
    for j,key2 in enumerate(['side','quarter']):
        y=193+j*416
        plate=Image.open(f'{key}-{key2}.png').convert('RGB').resize((792,396),Image.Resampling.LANCZOS)
        im.paste(plate,(x,y))
        d.text((x+12,y+10),'SIDE' if j==0 else 'FORE QUARTER',fill=fg,font=font(17,1),stroke_width=1,stroke_fill=bg)
d.text((24,1028),'Blue: housing proxy     Amber: geometric exhaust envelope     Mounts, heat and flow not modeled',fill=muted,font=font(21))
im.save('Orion-Braking-Fit.webp',quality=84,method=6)
im.resize((993,643)).save('review.png')
