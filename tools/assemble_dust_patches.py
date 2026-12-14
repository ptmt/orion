"""Make an equal-scale fore/aft chart from the exact patch ledger."""
import json
from pathlib import Path
import sys
from xml.sax.saxutils import escape

p=Path(sys.argv[1])
data=json.loads((p/"patches.json").read_text())
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="830" viewBox="0 0 1280 830">']
def rect(x,y,w,h,fill,rx=0):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>')
def text(x,y,label,size=23,fill="#eaf1f8",weight=400):
    svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,sans-serif" font-size="{size}" fill="{fill}" font-weight="{weight}">{escape(label)}</text>')
rect(0,0,1280,830,"#0e1520")
blue,amber,muted="#81dcf2","#ffb962","#b5c5d8"
text(47,45,"ORION  /  DUST FLIGHT STUDY 02",20,blue,700)
text(45,105,"Same dust column, different end",53,weight=700)
text(47,146,"Incoming dust energy on an equal reference area; ideal midpoint flip.",24,muted)
text(47,198,"Cyan: nose during acceleration",21,blue,700)
text(599,198,"Amber: aft during braking",21,amber,700)
x0,k=48,95.0
for i,(key,title) in enumerate((
        ("uniform","Uniform reference"),
        ("before_braking","Dense patch just before braking"),
        ("after_braking","Dense patch just after braking"))):
    row=data[key]
    y=259+i*140
    text(x0,y,title,26,weight=700)
    fore=row["flip"]["fore"]["dust_incident_J_m2"]/1e9
    aft=row["flip"]["aft"]["dust_incident_J_m2"]/1e9
    rect(x0,y+18,k*fore,40,blue)
    rect(x0+k*fore,y+18,k*aft,40,amber)
    text(x0+10,y+45,f'{fore:.2f} GJ/m²',20,"#0f1822",700)
    text(x0+k*fore+10,y+45,f'{aft:.2f} GJ/m²',20,"#0f1822",700)
    text(x0,y+87,f'{row["aft_dust_energy_share"]:.1%} of incident dust energy assigned aft',21,muted)
y=690
for tick in range(0,13,2):
    x=x0+k*tick
    rect(x,y,1,7,"#7f92ab")
    text(x-2,y+32,str(tick),18,muted)
text(47,y+62,"Total incoming dust energy (GJ/m²)",20,muted)
text(47,800,"SYNTHETIC CLOUDS  /  NO DEPOSITION, SHIELD LOSS OR CREW DOSE ESTIMATE",19,blue,700)
svg.append("</svg>")
(p/"Orion-Aft-Exposure.svg").write_text("\n".join(svg)+"\n")
