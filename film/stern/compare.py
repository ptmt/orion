"""Make the Doppler comparison sheet from master.py --compare."""

from PIL import Image, ImageDraw

from monitor import BLUE, BG, DIM, GOLD, OUT, label

sheet = Image.new("RGB", (2448, 1380), BG)
d = ImageDraw.Draw(sheet)
label(d, (54, 66), "Orion    /    Star field", 38)
label(d, (2394, 66), "Same camera and exposure", 25, DIM, True, "rm")
for x, name, desc, c in [
    (54, "rest", "At rest", GOLD),
    (1242, "flight", "0.50 c    /    Aberration and Doppler shift", BLUE),
]:
    label(d, (x, 148), desc, 31, c)
    img = Image.open(OUT / f"{name}.png")
    sheet.paste(img.resize((1152, 480), Image.Resampling.LANCZOS), (x, 190))
label(d, (54, 741), "Detail of the same stars", 31)
label(d, (2394, 741), "Positions held fixed for comparison", 24, DIM, True, "rm")
for x, name, desc, c in [
    (54, "fixed", "Rest spectra", GOLD),
    (1242, "flight", "Observed colour and brightness", BLUE),
]:
    img = Image.open(OUT / f"{name}.png")
    crop = img.crop((437, 110, 1013, 300))
    sheet.paste(crop.resize((1152, 380), Image.Resampling.LANCZOS), (x, 795))
    label(d, (x, 1227), desc, 30, c)
label(
    d,
    (54, 1316),
    "At 0.50 c, light from directly ahead shifts from 700 nm to 404 nm.",
    28,
    DIM,
)
sheet.save(OUT / "doppler.png")
