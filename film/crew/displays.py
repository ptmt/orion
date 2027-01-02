"""Instrument artwork and 9:16 camera feeds for the new inserts, at master size."""

import math
import random
from PIL import Image, ImageDraw, ImageFont
from timeline import OUT

SIZE = (1920, 800)
INK = "#edf6fb"
ICE = "#8faebf"
GOLD = "#ffbb65"
MINT = "#97efdd"
BLUE = "#27485b"
BACK = "#06111c"


def type_at(d, p, txt, size, color=INK, mono=True, anchor="lm"):
    font = "/System/Library/Fonts/" + (
        "Menlo.ttc" if mono else "Supplemental/DIN Alternate Bold.ttf"
    )
    d.text(p, txt, font=ImageFont.truetype(font, size), fill=color, anchor=anchor)


def panel():
    im = Image.new("RGB", SIZE, BACK)
    d = ImageDraw.Draw(im)
    for x in range(0, 1920, 50):
        for y in range(0, 800, 50):
            d.point((x, y), fill=BLUE)
    return im, d


def transfer():
    im, d = panel()
    type_at(d, (102, 79), "STATION 04    /    CREW TRANSFER", 29)
    type_at(d, (1812, 79), "PRESSURE EQUALIZED", 26, MINT, anchor="rm")
    d.line((100, 127, 1820, 127), BLUE, 2)
    type_at(d, (136, 244), "EARTH SHUTTLE", 26, ICE)
    type_at(d, (655, 244), "STATION 04", 26, ICE)
    type_at(d, (1335, 244), "ORION   /   HABITAT", 26, ICE)
    d.rounded_rectangle((131, 354, 426, 505), 76, fill="#0b2031", outline=ICE, width=3)
    for x in (194, 247, 300):
        d.ellipse((x, 389, x + 26, 415), outline=ICE, width=2)
    d.rectangle((426, 396, 612, 459), outline=ICE, width=3)
    d.rounded_rectangle((612, 302, 852, 575), 26, fill="#112a3a", outline=ICE, width=3)
    for x in (634, 655, 808, 828):
        d.line((x, 310, x, 565), BLUE, 3)
    d.rounded_rectangle((1270, 277, 1780, 611), 83, fill="#0e2431", outline=ICE, width=3)
    for i in range(6):
        x = 1327 + i * 72
        d.line((x, 301, x, 584), BLUE, 2)
        type_at(d, (x + 36, 543), f"D{i+1}", 26, INK if not i else ICE, anchor="mm")
    d.rectangle((1143, 435, 1820, 459), fill="#294252")
    type_at(d, (1143, 500), "SPINE", 20, ICE)
    d.rectangle((852, 321, 1284, 398), fill="#0b2031", outline=ICE, width=3)
    d.line([(239, 454), (724, 454), (724, 360), (1364, 360), (1364, 409)], GOLD, 5)
    for x in (493, 943, 1105):
        y = 454 if x < 600 else 360
        d.polygon([(x, y - 12), (x, y + 12), (x + 18, y)], fill=GOLD)
    d.ellipse((1253, 338, 1297, 382), fill=BACK, outline=GOLD, width=5)
    type_at(d, (1054, 288), "TRANSFER TUBE", 22, INK, anchor="mm")
    type_at(d, (1275, 656), "D1 FORWARD HATCH", 27, GOLD, anchor="mm")
    d.line([(1275, 383), (1240, 413), (1240, 425), (1090, 425), (1090, 656), (1125, 656)], GOLD, 2)
    type_at(
        d, (131, 662), "01    LI YAN      02    ILYA      03    MARA      04    KAI BROOKS", 23, INK
    )
    im.save(OUT / "transferMap.png")


def solar():
    # Simulated aft detector. The single unresolved source blooms across the sensor.
    im = Image.new("RGB", SIZE, (2, 4, 9))
    d = ImageDraw.Draw(im)
    rng = random.Random(437)
    cx, cy = 970, 365
    for r in range(650, 0, -1):
        v = 10 * math.exp(-r / 305) + 32 * math.exp(-r / 64) + 230 * math.exp(-r / 11)
        d.ellipse(
            (cx - r, cy - r, cx + r, cy + r),
            fill=(int(2 + v), int(4 + 0.72 * v), int(9 + 0.44 * v)),
        )
    for i in range(2000):
        x = rng.randrange(1920)
        y = rng.randrange(800)
        l = int(14 + 165 * rng.random() ** 9)
        if math.hypot(x - cx, y - cy) > 70:
            d.point((x, y), (l, l, min(l + 16, 255)))
            if l > 152:
                d.point((x + 1, y), (72, 74, 89))
                d.point((x, y + 1), (72, 74, 89))
    for a in range(6):
        dx, dy = math.cos(a * math.pi / 3 + 0.09), math.sin(a * math.pi / 3 + 0.09)
        for t in range(6, 140):
            v = int(242 * math.exp(-t / 34))
            x, y = round(cx + dx * t), round(cy + dy * t)
            d.point((x, y), tuple(min(255, c + v) for c in im.getpixel((x, y))))
    d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill="#fffde7")
    im.save(OUT / "open.png")
    type_at(d, (76, 73), "ORION    /    AFT 01", 25)
    type_at(d, (1840, 73), "DAY 72    /    126.8 AU FLOWN", 25, ICE, anchor="rm")
    type_at(d, (76, 726), "SOL", 28, GOLD)
    type_at(d, (1840, 726), "EARTH    /    TRANSMISSION QUEUED", 24, MINT, anchor="rm")
    im.save(OUT / "sun.png")


def diary(k, bg, num, day, question):
    im = Image.open(OUT / (bg + ".png")).convert("RGB")
    if k == "sister":
        # The inset actually masks the Sun until Kai switches to the rear camera.
        x = 745
    else:
        x = 92
    view = Image.open(OUT / (k + ".png")).resize((450, 800), Image.Resampling.LANCZOS)
    im.paste(view, (x, 0))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((x, 0, x + 449, 74), fill=(0, 8, 14, 147))
    d.ellipse((x + 23, 31, x + 35, 43), fill="#ff6648")
    type_at(d, (x + 54, 37), f"KAI BROOKS    /    {num}", 22)
    d.rectangle((x, 718, x + 449, 799), fill=(0, 8, 14, 187))
    type_at(d, (x + 24, 759), "TO EARTH   /   " + day, 21, MINT)
    x = 1253 if k == "sister" else 610
    d.rounded_rectangle((x, 510, x + 562, 638), 14, fill=(4, 13, 22, 223))
    type_at(d, (x + 24, 545), "FROM EARTH    /    REPLY", 20, GOLD)
    type_at(d, (x + 24, 594), question, 38, INK, False)
    im.save(OUT / (k + "Feed.png"))


def replay():
    im = Image.open(OUT / "flight.png").convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((68, 54, 623, 124), 9, fill=(0, 10, 19, 182))
    type_at(d, (94, 90), "D1    /    DEPARTURE PLAYBACK", 25)
    im.save(OUT / "replay.png")


if __name__ == "__main__":
    transfer()
    solar()
    replay()
    diary("hello", "tube", "001", "ORBIT", "Where’s the front door?")
    diary("school", "link", "002", "DAY 01", "Our whole school is up!")
    diary("sister", "open", "072", "DAY 72", "Can we get one with the Sun?")
