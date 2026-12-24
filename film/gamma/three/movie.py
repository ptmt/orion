"""Offline silent film and contact sheet from the standalone studio."""
import argparse
from base64 import b64decode
from pathlib import Path
import subprocess
from playwright.sync_api import sync_playwright

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--sheet', action='store_true')
parser.add_argument('--width',type=int,default=960)
parser.add_argument('--take', type=Path)
args = parser.parse_args()
root = Path(__file__).resolve().parents[3]
output = root / 'renders/gamma'
output.mkdir(exist_ok=True,parents=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader', '--disable-background-networking'])
    page = browser.new_page()
    page.on('pageerror',lambda e: print(e, flush=True))
    page.on('console',lambda msg: print(msg.text, flush=True) if msg.type=='error' else None)
    page.goto((root/'film/gamma/studio.html').as_uri())
    page.wait_for_function('window.orion !== undefined',timeout=15000)
    if args.take:
        page.locator('summary').click()
        page.locator('#data').fill(args.take.read_text())
        page.locator('#load').click()
        assert page.locator('#notice').inner_text() == 'Настройки загружены'
    cut = page.evaluate('orion.cut()')
    page.evaluate('(w)=>orion.output(w)',args.width)
    if args.sheet:
        frames = [s['start']+round((s['length']-1)*f) for s in cut for f in (.18,.72)]
        options = ['-vf','scale=336:140,tile=4x11:padding=3:color=black','-frames:v','1',str(output/'boards.jpg')]
    else:
        frames = range(cut[-1]['end'])
        options = ['-c:v','libx264','-preset','fast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(output/'Orion-gamma-3D.mp4')]
    with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','24','-i','-',*options],stdin=subprocess.PIPE) as pipe:
        for i in frames:
            jpg = page.evaluate("""f=>{
                orion.seek(f);
                return document.getElementById('scene').toDataURL('image/jpeg',.97).split(',')[1]
            }""",i)
            pipe.stdin.write(b64decode(jpg))
            if i%100==0:print('frame',i,flush=True)
        pipe.stdin.close()
        if pipe.wait():
            raise SystemExit('FFmpeg failed')
    browser.close()
