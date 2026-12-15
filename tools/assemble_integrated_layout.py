"""Compose native 2x Workbench renders and readable English labels in lossless PNG."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

p=Path(sys.argv[1])
r=json.loads((p/'results.json').read_text())[1]
S=2
i=Image.new('RGB',(1280*S,792*S),'#101824')
d=ImageDraw.Draw(i)
def msg(x,y,s,txt,bold=False,fill='#dce8f4'):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',s*S)
    d.text((x*S,y*S),txt,font=f,fill=fill)
def region(x1,y1,x2,y2):
    return tuple(S*t for t in (x1,y1,x2,y2))
msg(28,16,34,'ORION  /  INTEGRATED LAYOUT R0',True)
msg(28,63,19,'0.10 g powered legs   /   0.50c cruise reference   /   engineering blockout')
quarter=Image.open(p/'quarter.png').convert('RGB')
assert quarter.size==(1280*S,370*S),'Re-render the quarter view at native 2x'
i.paste(quarter,(0,98*S))
d.rectangle(region(0,470,1280,519),fill='#192637')
for x,c,t in [(29,'#acc4e0','Shield and cabin'),(413,'#51b5c5','Drive and brake envelopes'),(816,'#fa9163','Four longitudinal radiators')]:
    d.ellipse(region(x,487,x+14,501),fill=c)
    msg(x+23,479,21,t)
aft=Image.open(p/'aft.png').convert('RGB')
assert aft.size==(380*S,320*S),'Re-render the aft view at native 2x'
aft.thumbnail((325*S,220*S),Image.Resampling.LANCZOS)
i.paste(aft,(23*S,524*S))
msg(25,751,18,'AFT VIEW',True)
x=332
msg(x,539,26,'Ø8.2 m screen · nose-forward braking',True)
msg(x,582,21,f'{r["emit_m2"]:.0f} m² emitting surface · {r["sky"]:.1%} direct sky')
msg(x,617,21,f'{1000*r["clearance_m"]:.0f} mm bare-panel margin at 1° incidence')
msg(x,652,21,f'{r["net_direct"]["1200"]["direct_mw"]:.1f} MW direct at 1200 K · {r["net_direct"]["1200"]["loss_limit_ppm_with_allowance"]:.2f} ppm drive heat limit')
msg(x,704,19,'Test: 100 t before radiators, 10 kg/m², and a 5 MW allowance.')
msg(x,738,19,'Engine, plume and shield performance are not validated.')
i.save(p/'Orion-Balance-R0.png',optimize=True)
