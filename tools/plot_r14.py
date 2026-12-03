"""Generate the sampled outer-ring comparison as an SVG from checks.json."""
import json
import math
from pathlib import Path
import sys

def main(inp, out):
    checks=json.loads(inp.read_text())["spaced"]["broad"]
    panels=(("same_baseline","+ / +","#ecb969"),("reversed","− / −","#8cbbff"),
            ("opposed","+ / −","#73d3ba"))
    svg=['''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="370" viewBox="0 0 900 370" role="img">
<title>Orion: точки прицеливания лучей, прошедших в защищаемую зону</title>
<rect width="900" height="370" rx="14" fill="#121922"/>
<g font-family="system-ui,sans-serif" fill="#e2edf6">
<text x="36" y="38" font-size="21" font-weight="600">Поменять полярность ≠ убрать проходы</text>
<text x="36" y="62" font-size="14">Разнесённые сборки · широкая сетка · внешнее кольцо прицеливания 4,5 м</text>''']
    for i,(tag,label,color) in enumerate(panels):
        x,y=150+300*i,203
        by=checks[tag]["cross_by_azimuth"]
        total=sum(by.values())
        svg += [
            f'<text x="{x}" y="106" text-anchor="middle" font-size="19" fill="{color}">{label}</text>',
            f'<circle cx="{x}" cy="{y}" r="62" fill="none" stroke="#435467"/>',
            f'<path d="M{x-62} {y}h124 M{x} {y-62}v124" fill="none" stroke="#344354"/>',
            f'<text x="{x+95}" y="{y+4}" font-size="12" fill="#9fb1c5">+y</text>',
            f'<text x="{x+13}" y="{y-72}" font-size="12" fill="#9fb1c5">+z</text>',
        ]
        for k in range(8):
            a=k*math.pi/4
            xx, yy=x+62*math.cos(a),y-62*math.sin(a)
            n=by.get(f"r4.5-{k}",0)
            d=4+math.sqrt(n)*1.3 if n else 2.6
            svg.append(f'<circle cx="{xx:.2f}" cy="{yy:.2f}" r="{d:.2f}" fill="{color if n else "#536375"}"/>')
            if n:
                tx, ty=x+80*math.cos(a),y-80*math.sin(a)+4
                svg.append(f'<text x="{tx:.2f}" y="{ty:.2f}" text-anchor="middle" fill="{color}" font-size="14">{n}</text>')
        svg.append(f'<text x="{x}" y="315" text-anchor="middle" font-size="15">{total} проходов</text>')
    svg += ['<text x="36" y="347" font-size="12" fill="#9fb1c5">Вид в плоскости прицеливания x=0, не в плоскости корпуса. Числа относятся к тестовым лучам.</text></g></svg>']
    out.write_text("\n".join(svg)+"\n")

if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
