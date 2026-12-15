"""Draw the Orion full-fit findings as a vector engineering plate."""
import json, math, sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:3])
d=json.loads(src.read_text())
pick=next(x for x in d['fit_guards'] if x['phi']==35 and x['inner']==1.9)
assert not pick['crossings']['20'] and pick['crossings']['50']
p=next(x for x in d['probes'] if (x['phi'],x['inner'])==(pick['phi'],pick['inner']))
s=26
cx,cy=239,276
def pt(y,z):
    return cx+s*y,cy-s*z
def text(x,y,t,size=18,fill='#dce8f4',w='normal'):
    return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{w}">{t}</text>'
o=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="530" viewBox="0 0 1040 530" font-family="DejaVu Sans, sans-serif" role="img" aria-labelledby="title">','<title id="title">Orion full hull fit: radiator and brake clear, coil flange envelope unresolved</title>','<rect width="1040" height="530" fill="#111b29"/>']
o += [text(28,44,'ORION  /  FULL-HULL FIT CHECK',27,w='bold'),
      text(28,73,f'{d["evaluated_objects"]} evaluated Blender objects · combined packaging screen, not a flight-ready design',16),
      '<rect x="28" y="103" width="420" height="373" rx="8" fill="#192637"/>',
      f'<circle cx="{cx}" cy="{cy}" r="{4.1*s}" fill="#28405b" stroke="#adcae6" stroke-width="2"/>',
      f'<circle cx="{cx}" cy="{cy}" r="2" fill="#b5cbe2"/>']
for f in d['flanges']:
    points=' '.join(f'{x:.2f},{y:.2f}' for x,y in (pt(y,z) for y,z in f['hull']))
    o.append(f'<polygon points="{points}" fill="#b579d2" fill-opacity="0.13" stroke="#d4ace7" stroke-width="1.25"/>')
for j in range(4):
    a=math.radians(p['phi']+j*90)
    def xy(r): return pt(r*math.cos(a),r*math.sin(a))
    a1,a2=xy(p['inner']),xy(3.50)
    o.append(f'<path d="M{a1[0]:.2f} {a1[1]:.2f}L{a2[0]:.2f} {a2[1]:.2f}" stroke="#ff9d67" stroke-width="5"/>')
for row in p['front']:
    a=math.radians(row['azimuth_deg'])
    x,y=pt(3.7*math.cos(a),3.7*math.sin(a))
    o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" fill="#79d9e8" stroke="#102231" stroke-width="2"/>')
o += [text(47,450,'Axial overlay at different stations',16),
      text(478,129,'RADIATORS  /  20 mm ENVELOPE CHECK',19,'#ffb48c','bold'),
      text(478,163,f'{p["area"]:.0f} m² · {p["sky"][-1]:.1%} direct sky'),
      text(478,193,f'{p["direct_MW"]:.1f} MW direct at 1200 K'),
      text(478,223,f'{p["drive_ppm"]:.3f} ppm allowed for drive heat'),
      text(478,273,'BRAKE  /  GEOMETRY ONLY',19,'#9de9f4','bold'),
      text(478,307,'Four housing and guarded plume proxies clear.'),
      text(478,353,'MAGNETS  /  OUTSIDE THE SHADOW',19,'#d4ace7','bold'),
      text(478,386,'Legacy flanges reach 6.36 m from the axis.'),
      text(478,416,'The nominal nose disk radius is 4.10 m.'),
      text(28,506,'Projection is not a clearance map or a shield-transport result.',17),'</svg>']
dst.write_text('\n'.join(o)+'\n')
