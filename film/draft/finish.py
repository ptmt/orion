"""Optical inserts, subtitles and the temporary sound mix for the opening."""

from array import array
from functools import cache
from math import atanh, exp, sin, tanh, tau
from random import Random
import wave
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
from cut import MISSION, TARGET, WAKE_DAY, WAKE_SPEED


@cache
def font(size, mono=False):
    for path in (
        ("/System/Library/Fonts/Menlo.ttc", "DejaVuSansMono.ttf")
        if mono
        else ("/System/Library/Fonts/Supplemental/Arial.ttf", "DejaVuSans.ttf")
    ):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    raise RuntimeError("Install DejaVu Sans and DejaVu Sans Mono for Cyrillic captions")


def timecode(t):
    return f"{int(t)//3600:02}:{int(t)//60%60:02}:{int(t)%60:02}"


def caption(path, note, fps):
    shot = path.parent.name
    t = (int(path.stem) - 1) / fps
    image = Image.open(path).convert("RGB")
    w, h = image.size
    if shot == "2d":
        # Restrict halation to the hot panels.
        red, green, _ = image.split()
        mask = ImageChops.subtract(red, green).filter(ImageFilter.GaussianBlur(12))
        image = ImageChops.add(
            image,
            Image.merge(
                "RGB",
                (
                    mask.point(lambda p: p * 0.39),
                    mask.point(lambda p: p * 0.18),
                    mask.point(lambda p: p * 0.06),
                ),
            ),
        )
    d = ImageDraw.Draw(image, "RGBA")
    if shot in ("1a", "1e") and 2.08 <= t < 2.32:
        # Sensor hits, without lighting the room or showing a visible gamma flash.
        rng = Random(int(t * fps))
        for _ in range(1100):
            x, y = rng.randrange(w), rng.randrange(h)
            d.line((x, y, x + rng.randrange(1, 6), y + 1), (255, 254, 228, rng.randrange(50, 235)))

    def tag(text, right=False):
        face = font(15, True)
        x = w - 28 - face.getlength(text) if right else 28
        d.rectangle((x - 9, 17, x + face.getlength(text) + 9, 45), (3, 10, 18, 194))
        d.text((x, 30), text, "#c8f2f1" if right else "#ffd198", face, anchor="lm")

    if shot == "1c":
        # A series of hard time cuts, elapsed time since the event.
        day = (0, 1, 4, 8, 15, 21)[int(t)]
        tag("D4   /   04 ИЗ 04")
        tag(f"+{day:02} СУТ   {timecode(1200+t if not day else 22920+t)}", True)
        if day:
            d.text(
                (w / 2, h - 33),
                "КЛЕТОЧНАЯ ТЕРАПИЯ    /    НАБЛЮДЕНИЕ",
                "#a9f6e8",
                font(15, True),
                anchor="mm",
                stroke_width=2,
                stroke_fill="#0b1823",
            )
    elif shot == "1d" and t > 2:
        tag("01   /   МАРА")
        tag("В СОЗНАНИИ   1/4", True)
    elif shot == "1e":
        tag("D3   /   ЗАПИСЬ")
        tag(f"−21 СУТ   {timecode(26742+t)}", True)
        if t >= 3.5:
            d.rectangle((27, 62, 249, 112), (26, 6, 9, 201))
            d.text((39, 78), "γ   ВНЕШНИЙ ИМПУЛЬС", "#ffae91", font(15, True), anchor="lm")
            d.text((39, 98), "ЗА ЩИТОМ   /   4 ИЗ 4", "#faf1e6", font(14, True), anchor="lm")
    elif shot == "2a":
        tag("D6   /   РЕМОНТНАЯ")
    elif shot == "2b":
        tag(f"{MISSION['acceleration_g']:.2f} g")
    elif shot == "2d" and t > 4:
        tag(f"ОРИОН   /   СУТКИ {WAKE_DAY}")
        tag(f"РАЗГОН   {WAKE_SPEED:.3f} c", True)
    elif shot == "2e":
        u = min(1, max(0, (t - 1.5) / 5))
        tag(f"ОПТИКА 08   /   СУТКИ {round(u*WAKE_DAY):04}")
        tag(f"{tanh(atanh(WAKE_SPEED)*u):.3f} c", True)
        for x in (0.25, 0.5, 0.75):
            d.line((w * x, h / 2 - 5, w * x, h / 2 + 5), "#89b2ac")
            d.line((w * x - 5, h / 2, w * x + 5, h / 2), "#89b2ac")
    elif shot == "3a":
        tag("ЗЕМЛЯ   /   ДО СТАРТА")
    elif shot == "3c":
        tag("ОТБОР   /   ЖЕРЕБЬЁВКА")
        d.rectangle((19, 52, 209, 185), (3, 10, 18, 176))
        # Four separate pools. Each column stops on a different beat.
        for j, name in enumerate(("МАРА", "ИЛЬЯ", "ДЖО", "ЛЕВ")):
            x = 34 + j * 45
            for n in range(14):
                d.rectangle((x, 62 + n * 7, x + 25, 65 + n * 7), (7, 17, 26, 185))
            pick = int(t * 17 + j * 4) % 14 if t < 7 + j * 0.72 else (2, 11, 6, 4)[j]
            d.rectangle((x, 62 + pick * 7, x + 25, 65 + pick * 7), "#ffba6e")
            if t >= 7 + j * 0.72:
                d.text(
                    (x + 12, 171),
                    name,
                    "#e3ffff",
                    font(12, True),
                    anchor="mm",
                    stroke_width=1,
                    stroke_fill="#14212a",
                )
    elif shot == "3d":
        tag("МЕДОСМОТР   /   4 ИЗ 4")
    elif shot == "3e":
        tag(f"ЗЕМЛЯ   →   {TARGET.upper()}")
    elif shot in ("4b", "4c", "4d", "4e", "4f"):
        tag(
            {
                "4b": "D4   /   АРХИВ СТАРТА",
                "4c": "АРХИВ   /   СОПРОВОЖДЕНИЕ",
                "4d": "СВОДКА ОБЕИХ КАМЕР",
                "4e": "АРХИВ   /   ОТЛЁТ",
                "4f": "ПУТЕВОЙ ЖУРНАЛ",
            }[shot]
        )
        if shot == "4d":
            tag("СБЛИЖЕНИЕ" if t < 4 else "ПРОХОД СВОБОДЕН", True)
        if shot == "4f":
            tag(f"СУТКИ {round(36*min(1,t/11)):02}", True)
    elif shot in ("4a", "4g"):
        tag("D4   /   СЕЙЧАС")
    for label, x, y in note["labels"]:
        if 0.13 < y < 0.8 and x < 0.88:
            d.text(
                (x * w + 9, y * h),
                label,
                "#e3eff4",
                font(13, True),
                stroke_width=1,
                stroke_fill="#02080a",
            )
    line = note["text"]
    if shot in ("1a", "1e") and t < 1:
        line = "Ещё?"
    if shot == "2e" and t > 6.7:
        line = "Мар, подвинься. Я тебя на фоне щита сниму."
    if line:
        size = 23
        while font(size).getlength(line) > w - 72:
            size -= 1
        face = font(size)
        half = face.getlength(line) / 2 + 14
        d.rectangle((w / 2 - half, h - 60, w / 2 + half, h - 18), (1, 6, 11, 196))
        d.text((w / 2, h - 40), line, "#fff9ec", face, anchor="mm")
    if note["fade"] < 1:
        image = Image.blend(Image.new("RGB", image.size), image, note["fade"])
    return image


def sound(path, durations):
    """Match the spoon, replay and bedside taps. Keep the exterior silent."""
    rate = 24000
    rng = Random(21)
    mix = array("f", [0]) * round(rate * sum(durations.values()))

    def hit(t, hz, level, decay):
        start = round(t * rate)
        for j in range(min(len(mix) - start, int(6 * rate / decay))):
            phase = tau * hz * j / rate
            mix[start + j] += (
                level
                * exp(-decay * j / rate)
                * (sin(phase) + 0.4 * sin(phase * 2.7) + 0.32 * rng.uniform(-1, 1))
            )

    clock = 0
    low = 0
    for shot, duration in durations.items():
        if shot in ("1a", "1e", "4g"):
            for t in ((3.82, 4.25) if shot == "4g" else (0.60, 1.03)):
                hit(clock + t, 328 if shot == "4g" else 806, 0.21, 14)
                hit(clock + t, 1547, 0.063, 9)
        for t in {
            "1b": (0.38, 2.8),
            "2a": (0.2, 1.57),
            "2b": (0.85, 5.13),
            "4b": (1.5,),
            "4d": (3, 3.31, 3.62),
        }.get(shot, ()):
            hit(clock + t, 141, 0.16, 23)
        if shot == "1c":
            for t in range(6):
                hit(clock + t, 649, 0.065, 18)
        if shot.startswith("3"):
            for n, hz in enumerate((146.83, 220, 293.66, 329.63)):
                hit(clock + duration * n / 4, hz, 0.053, 1.24)
        if shot != "2d":
            for j in range(round(duration * rate)):
                t = j / rate
                if shot == "1a" and t >= 2.1:
                    break
                low += 0.036 * (rng.uniform(-1, 1) - low)
                air = 0.064 * low + 0.014 * sin(tau * 78 * t)
                if shot == "1b":
                    air += 0.042 * sin(tau * (154 * t + 4 * sin(2.6 * t)))
                mix[round(clock * rate) + j] += air * min(1, 6 * t, 4 * (duration - t))
        clock += duration
    with wave.open(str(path), "wb") as stream:
        stream.setparams((1, 2, rate, 0, "NONE", ""))
        stream.writeframes(array("h", (int(32767 * max(-1, min(1, v))) for v in mix)).tobytes())
