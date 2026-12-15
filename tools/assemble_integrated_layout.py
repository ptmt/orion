"""Compose the Workbench renders and checked numbers as an English review plate."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

p=Path(sys.argv[1])
r=json.loads((p/'results.json').read_text())[1]
i=Image.new('RGB',(1280,790),'#101824')
d=ImageDraw.Draw(i)
def msg(x,y,s,txt,bold=False,fill='#d3e2f1'):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',s)
    d.text((x,y),txt,font=f,fill=fill)
msg(28,20,30,'ORION  /  INTEGRATED LAYOUT R0',True)
msg(29,63,15,'0.10 g powered legs   /   0.50c cruise reference   /   schematic geometry, not a flight-ready spacecraft')
i.paste(Image.open(p/'quarter.png').convert('RGB'),(0,98))
d.rectangle((0,470,1280,517),fill='#192637')
for x,c,t in [(29,'#acc4e0','Nose screen + protected cabin'),(413,'#51b5c5','Drive and brake placeholders'),(816,'#fa9163','Four longitudinal hot-loop panels')]:
    d.ellipse((x,486,x+12,498),fill=c)
    msg(x+22,481,16,t)
aft=Image.open(p/'aft.png').convert('RGB')
aft.thumbnail((325,225),Image.Resampling.LANCZOS)
i.paste(aft,(23,521))
msg(28,748,14,'AFT VIEW  /  END-ON PACKAGING',True)
x=370
msg(x,539,21,'Ø8.2 m screen · nose-forward braking',True)
msg(x,578,17,f'{r["emit_m2"]:.0f} m² emitting surface · {r["sky"]:.1%} direct-sky fraction in proxy geometry')
msg(x,610,17,f'{1000*r["clearance_m"]:.0f} mm bare-panel margin at 1° incidence · shield transport not modeled')
msg(x,642,17,f'{r["net_direct"]["1200"]["direct_mw"]:.1f} MW direct at 1200 K · ~{r["net_direct"]["1200"]["loss_limit_ppm_with_allowance"]:.2f} ppm allowed for drive heat')
msg(x,691,15,'Heat result assumes 100 t before radiators, 10 kg per emitting m², and a 5 MW allowance.')
msg(x,721,15,'Aft shield, real engine, plume, clearances and radiator materials remain open.')
i.save(p/'Orion-Balance-R0.jpg',quality=86,optimize=True)
