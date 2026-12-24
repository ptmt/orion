"""Interaction checks for the standalone 3D editor, run with Python and Playwright."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parents[1] / 'studio.html').as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='chrome', args=['--enable-unsafe-swiftshader','--disable-background-networking'])
    p = browser.new_page(viewport={'width':1280,'height':940})
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.goto(url)
    p.wait_for_function('window.orion !== undefined')
    cut = p.evaluate('orion.cut()')
    assert len(cut) == 22 and cut[-1]['end'] == 1371
    first, last = cut[8]['start'], cut[8]['end'] - 1
    assert p.evaluate('''() => orion.cut().every(s => {
        for(const f of [s.start,s.end-1]) {
            orion.seek(f);
            if(!orion.view().every(Number.isFinite))return false;
        }
        return true;
    })''')
    # A scrub across decks must not change a previously rendered ragdoll pose.
    assert p.evaluate("""() => {
        orion.output(480);
        const image=()=>document.querySelector('#scene').toDataURL();
        for(const f of [119, 181, 237, 313, 411, 634, 880, 1288]) {
            orion.seek(f);
            const first = image();
            orion.seek(1300);
            orion.seek(0);
            orion.seek(f);
            if(image() !== first) return false;
        }
        orion.output(1200);
        return true;
    }""")
    p.click('[data-pane="actorsPane"]')
    p.select_option('#choose', label='Мара')
    p.click('#crew button:visible:text("Подхват")')
    assert p.evaluate('orion.frame()') == first
    p.click('[data-pane="mapPane"]')
    p.check('#top')
    assert p.is_visible('#plan')
    p.click('[data-pane="cameraPane"]')
    p.click('#zoomIn')
    assert p.inner_text('#zoomFit') == '200%'
    p.click('#zoomFit')
    p.click('#cinema')
    assert not p.is_visible('#ruler')
    p.keyboard.press('Escape')
    assert p.is_visible('#ruler')
    p.evaluate(f'orion.seek({first})')
    start = p.evaluate('orion.view()')
    p.click('#key0')
    viewport = p.locator('#scene').bounding_box()
    x,y = viewport['x']+viewport['width']/2,viewport['y']+viewport['height']/2
    p.mouse.move(x,y)
    p.mouse.down()
    p.mouse.move(x+65,y+21,steps=4)
    p.mouse.up()
    p.mouse.wheel(0,-95)
    p.wait_for_timeout(120)
    assert p.get_attribute('#free','aria-pressed') == 'true'
    assert start[:3] != p.evaluate('orion.view()')[:3]
    p.locator('#fov').fill('49')
    p.locator('#bank').fill('8')
    p.click('#key1')
    end = p.evaluate('orion.view()')
    assert end[-2:] == [49,8]
    p.click('#free')
    assert p.evaluate('orion.view()') == start
    p.evaluate(f'orion.seek({last})')
    assert p.evaluate('orion.view()') == end
    p.click('#alt')
    assert p.evaluate('orion.view()') != end
    p.click('#alt')
    assert p.evaluate('orion.view()') == end
    p.click('summary')
    p.click('#save')
    payload = p.input_value('#data')
    assert json.loads(payload)['paths'][8] == [start,end]
    p.click('summary')
    p.click('#clear')
    p.click('summary')
    p.click('#load')
    assert p.evaluate('orion.view()') == end
    p.locator('#data').fill('{"paths":null}')
    p.click('#load')
    assert p.evaluate('orion.view()') == end
    p.click('summary')
    p.click('#play')
    p.wait_for_function(f'orion.frame()>{last+1}')
    p.click('#play')
    assert not errors, errors
    print('22 shots, orbit, framing, keyframes, playback, A/B and import passed')
    browser.close()
