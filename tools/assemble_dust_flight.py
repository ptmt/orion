"""Build the English Orion dust-flight plate from the ledger and Cycles stills."""
import json
import os
from pathlib import Path
import sys
from PIL import Image,ImageDraw,ImageFont

p=Path(sys.argv[1])
d=json.loads((p/"flight.json").read_text())
rows=d["snapshots"]
fontdir=Path(os.environ.get("ORION_FONT_DIR","/usr/share/fonts/truetype/dejavu"))
white,muted,blue,amber="#edf3fb","#b8c5d8","#81dcf2","#ffb962"
im=Image.new("RGB",(1500,1090),"#0d141e")
draw=ImageDraw.Draw(im)
def text(x,y,label,sz=22,col=white,bold=False):
    f=ImageFont.truetype(str(fontdir/("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")),sz)
    assert draw.textlength(label,font=f)<1500-x-25,label
    draw.text((x,y),label,font=f,fill=col)

text(39,30,"ORION  /  DUST FLIGHT STUDY 01",22,blue,True)
text(37,65,"The flight through the dust",52,white,True)
text(40,128,"4.37 light-years  ·  0.50 g  ·  Nominal nose-forward exposure",24,muted)
for i,(stem,title,sub) in enumerate((
    ("departure","01  /  Departure","0.00 yr onboard  ·  0%"),
    ("braking","02  /  Start braking",f'{d["elapsed_ship_years"]/2:.2f} yr onboard  ·  50%'),
    ("nominal-end","03  /  If Orion arrives",f'{d["elapsed_ship_years"]:.2f} yr onboard  ·  100%'),
)):
    x=39+i*479
    draw.rounded_rectangle((x,184,x+461,619),radius=18,fill="#182231")
    text(x+17,200,title,25,white,True)
    text(x+17,236,sub,20,amber)
    a=Image.open(p/(stem+".png")).convert("RGBA")
    a.thumbnail((434,335),Image.Resampling.LANCZOS)
    im.paste(a,(x+(461-a.width)//2,273),a)
text(40,635,"Same Blender geometry and lighting. Surface marks are illustrative, not simulated craters.",22,muted)

x0,x1,y0,y1=84,904,705,973
def x(t): return x0+(x1-x0)*t/d["elapsed_ship_years"]
def y(f): return y1-(y1-y0)*f
marks={r["marker"]:r for r in rows}
xq1=x(marks["First quarter distance"]["ship_years"])
xq3=x(marks["Third quarter distance"]["ship_years"])
draw.rectangle((xq1,y0,xq3,y1),fill="#252739")
for k, lab in ((0,"0"),(.5,"0.5"),(1,"1.0")):
    yp=y(k)
    draw.line((x0,yp,x1,yp),fill="#344258",width=2)
    text(40,yp-11,lab,17,muted)
for f in (0,1,2,3,4,5):
    xp=x(f)
    draw.line((xp,y1,xp,y1+8),fill="#77859a",width=2)
    text(xp-5,y1+13,str(f),18,muted)
draw.line([(x(r["ship_years"]),y(r["beta"])) for r in rows],fill=blue,width=4)
draw.line([(x(r["ship_years"]),y(r["dust_energy_fraction"])) for r in rows],fill=amber,width=5)
xm=x(d["elapsed_ship_years"]/2)
draw.line((xm,y0,xm,y1),fill="#7a8297",width=1)
text(348,1017,"Elapsed onboard years",21,muted)
text(938,704,"Blue  /  Speed as a fraction of c",20,blue,True)
text(938,740,"Amber  /  Accumulated incident energy",20,amber,True)
text(938,793,"75% over the middle half of the route.",21,white,True)
text(938,843,"At brake onset: about 1.06 GeV per H nucleus.",20,muted)
text(938,878,"Incident particles are not dose inside the cabin.",20,muted)
text(938,927,"ARRIVAL AND CREW SURVIVAL: UNKNOWN",19,blue,True)
text(39,1053,"Uniform-density reference case. Shaded band: central half by distance. No dust or radiation safety claim.",18,muted)
im.save(p/"Orion-Dust-Flight.webp",quality=90,method=6)
