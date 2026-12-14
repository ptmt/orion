"""Draw an engineering plate from the Blender shadow-review samples."""
import json
from pathlib import Path
import sys
from xml.sax.saxutils import escape

d=Path(sys.argv[1])
rows=json.loads((d/"shadow-review.json").read_text())
assert len(rows)==4
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1360" height="1120" viewBox="0 0 1360 1120">']
def rect(x,y,w,h,fill,rx=0):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>')
def t(x,y,label,dim=22,color="#e9f1fb",weight=400):
    svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans,sans-serif" font-size="{dim}" font-weight="{weight}" fill="{color}">{escape(label)}</text>')
def pct(h):
    return sum(h)/2*100
rect(0,0,1360,1120,"#0e1520")
t(42,49,"ORION  /  PROTECTION STUDY",21,"#75d9ea",700)
t(40,108,"Hot wings behind the nose disk",51,weight=700)
t(42,150,"End-on projections at equal 1° tilt. Different directions give different clearances.",24,"#b8c5d5")
for i,row in enumerate(rows):
    x=40+650*(i%2); y=178+399*(i//2)
    rect(x,y,630,381,"#172131",18)
    t(x+20,y+38,row["name"],29,weight=700)
    t(x+609-124,y+38,f'Ø{2*row["radius"]:.2f} m',22,"#bac8db")
    for j,key in enumerate(("Across wings","Through plate normals¹")):
        v=row["dirs"][j]
        cx=x+164+298*j; cy=y+183; k=21
        svg.append(f'<circle cx="{cx}" cy="{cy}" r="{k*row["radius"]:.1f}" fill="#101823" stroke="#90a5bc" stroke-width="2"/>')
        for category,c,fill in (("flanges","#b49ae8","#483a67"),("hot","#ffbc65","#995d25")):
            for hull in v[category]:
                p=' '.join(f'{cx+k*a:.1f},{cy-k*b:.1f}' for a,b in hull)
                svg.append(f'<polygon points="{p}" fill="{fill}" fill-opacity=".72" stroke="{c}" stroke-width="1.5"/>')
        t(x+57+295*j,y+76,key,19,"#bdc9d8")
        c="#8fe0c3" if v["margin"]>=0 else "#ffc382"
        t(cx-49,y+306,f'{v["margin"]:+.3f} m',22,c,700)
    t(x+29,y+346,f'Worst azimuth {row["worst"]:+.3f} m  ·  Direct sky {pct(row["sky_check"]):.1f}%',22)
t(42,1008,"Amber: hot-wing envelopes   ·   Violet: R0 flanges, separate from the hot-wing margins",22,"#bdc9d8")
t(42,1050,"¹ Fixed Z direction, normal to the original flat plates. Direct sky is not net cooling.",21,"#bdc9d8")
t(42,1087,"IDEAL DISK GEOMETRY ONLY   /   NO DUST OR ION TRANSPORT",19,"#75d9ea",700)
svg.append("</svg>")
(d/"Orion-Shadow-Review.svg").write_text("\n".join(svg)+"\n")
