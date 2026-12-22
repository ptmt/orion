"""Lay out the three unmodified Blender stills with the modeled temperatures."""

from base64 import b64encode
from pathlib import Path

if __package__:
    from .radiator_light import PHASES, temperatures
else:
    from radiator_light import PHASES, temperatures

OUT = Path(__file__).resolve().parents[1] / "docs/evidence/current"


def sheet():
    rows = []
    for i, (name, phase) in enumerate(zip(PHASES, temperatures(), strict=True), 1):
        image = b64encode((OUT / f"Orion-{name.lower()}.png").read_bytes()).decode()
        fins = 4 if i == 3 else 8
        rows.append(f"""
        <section>
        <div><small>0{i} &nbsp; / &nbsp; {fins} ACTIVE FINS</small>
        <h2>{name}</h2>
        <strong>{phase['peak_K']:,.0f} K</strong>
        <p>peak face temperature</p>
        <p class="power">{phase['load_MW']:.2f} MW</p>
        <p>hot loop load</p></div>
        <img src="data:image/png;base64,{image}" alt="Orion during {name.lower()}">
        </section>""")
    return (
        """<!doctype html><meta charset="utf-8"><title>Orion • Radiator emission</title>
    <style>
    *{box-sizing:border-box}
    body{margin:0;background:#030d18;color:#f5f8fc;font-family:Helvetica Neue,Arial,sans-serif}
    header,footer{margin:0 40px;display:flex;align-items:center;justify-content:space-between}
    header{height:104px;font-size:34px;font-weight:600}
    header span,small{font:500 17px Menlo,monospace;letter-spacing:1px;color:#8cdde7}
    section{display:flex;align-items:center;border-top:1px solid #264058}
    div{padding-left:40px;width:300px}
    img{display:block;width:1080px;height:auto}
    h2{margin:14px 0 34px;font-size:42px}
    strong,.power{font-weight:500;font-size:31px;color:#ffaf74}
    section:nth-of-type(2) strong{color:#abbed0}
    p,footer{font-size:19px;color:#afc2d4;margin:4px 0}
    .power{margin-top:24px;color:#e1e9f1;font-size:27px}
    footer{border-top:1px solid #264058;padding:0 40px;height:80px;margin:0}
    </style>
    <header>Orion &nbsp; / &nbsp; Radiator glow<span>FIXED CAMERA &nbsp; · &nbsp; MATCHED EXPOSURE</span></header>"""
        + "".join(rows)
        + """
    <footer>Phase onset with experimental windings and brake loop mass.
    <span>Gray-body emission &nbsp; / &nbsp; visible emissivity 0.90</span></footer>"""
    )


if __name__ == "__main__":
    from playwright.sync_api import sync_playwright

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            channel=None if Path(pw.chromium.executable_path).exists() else "chrome"
        )
        page = browser.new_page(
            viewport={"width": 1380, "height": 800}, device_scale_factor=1.5
        )
        page.set_content(sheet())
        page.screenshot(path=OUT / "Orion-phases.png", full_page=True)
        browser.close()
