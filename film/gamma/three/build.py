"""Compile the shared Gamma editor, local set and 3D staging into one offline page."""
from pathlib import Path
import base64
import json
import subprocess

src = Path(__file__).resolve().parent
root = src.parents[2]
build = root / 'renders/gamma/build'
app = root / '.air/apps/orion-gamma'
base = (app / 'page.html').read_text()
# Share playhead, map and take management with the 2D editor.
scripts = base.split('<script>')[-1]
def section(start,end):
    return scripts[scripts.index(start):scripts.index(end)]
shared = section('function title(', 'function camera(')
shared += section('let active=', 'function ruler(')
shared += section('function timecode(', 'function draw(')
shared += section('function seek(', 'function editors(')
shared += section('function refresh(', 'refresh();requestAnimationFrame(tick)')
shared = shared.replace("scene.onclick=toggle", "toggle").replace("d.cams[current().index]=e.target.selectedIndex;", "setFree(false);d.cams[current().index]=e.target.selectedIndex;")
shared = shared.replace("function use(version){", "function use(version){setFree(false);")
shared = shared.replace("function refresh(){","function refresh(){setFree(false);")
def read(name):
    return (src/name).read_text()
gravity = json.loads((root/'ship_model.json').read_text())['mission']['acceleration_g'] * 9.80665
model = f'const gravity={gravity};' + read('model.js')
motion = (build/'motion.json').read_text()
if abs(json.loads(motion)['gravity'] - gravity) > 1e-6:
    raise ValueError('Rebake motion with ragdoll.py after changing gravity')
model += '\nconst motion=' + motion + ';'
markup = read('studio.html')
code = '\n'.join([read('imports.js'), model, shared, read('editor.js'), read('set.js'), read('actors.js'), read('shots.js'), read('camera.js')])
(build / 'studio.js').write_text(code)
subprocess.run([build/'node_modules/.bin/esbuild',build/'studio.js','--bundle','--minify','--format=iife',
                '--legal-comments=inline','--outfile='+str(build/'studio.min.js')],check=True)
license_text = (build/'node_modules/three/LICENSE').read_text()
data = base64.b64encode((build/'ascent.bin').read_bytes()).decode()
page = markup + '<!-- Three.js\n'+license_text+' -->\n<script id="ship" type="application/octet-stream">'+data+'</script>\n<script>'
page += (build/'studio.min.js').read_text() + '</script></body></html>\n'
(app/'studio.html').write_text(page)
print(len(page.encode()), 'bytes')
