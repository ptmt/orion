"""24-second machinery-only cut of berth 06B. Use the existing local takes and sound stems."""
import argparse

from cut import MEDIA, FPS, ffmpeg

# Shot, take, first frame, exclusive last frame. Only the right side of 04 is used.
SHOTS = [(1, 1, 7, 119), (2, 1, 12, 116), (4, 2, 81, 174), (5, 1, 9, 148), (6, 2, 7, 135)]
MOVIE = MEDIA / "Orion-berth-automatic.mp4"
AUDIO = MEDIA / "automatic.wav"


def mix():
    # Keep both musical swells and cut the six seconds around the helmet close-up.
    pin = sum(b - a for _, _, a, b in SHOTS[:3]) - SHOTS[3][2]
    impact = round(1000 * (pin + 91) / FPS)
    led = round(1000 * (pin + 98) / FPS)
    filters = [
        "[0:a]asplit[opening][end]",
        "[opening]atrim=end=10.4[intro]",
        "[end]atrim=start=16,asetpts=PTS-STARTPTS[tail]",
        "[intro][tail]acrossfade=d=0.4,volume=3dB,afade=t=out:st=23:d=1[music]",
        f"[1:a]volume=2dB,lowpass=f=4500,adelay={impact-1810}:all=1[lock]",
        "aevalsrc='0.17*sin(2*PI*(51*t+0.9*(1-exp(-30*t))))*exp(-6*t)':s=48000:d=1,"
        f"afade=t=in:d=0.01,adelay={impact}:all=1[body]",
        "sine=f=1047:d=0.18:r=48000,volume=-13dB,afade=t=in:d=0.01,"
        f"afade=t=out:st=0.035:d=0.145,adelay={led}:all=1[tone]",
        "[music][lock][body][tone]amix=inputs=4:duration=first:normalize=0,"
        "alimiter=limit=0.82:level=false:latency=true[out]",
    ]
    ffmpeg("-i", MEDIA / "score.wav", "-i", MEDIA / "lock.wav",
           "-filter_complex", ";".join(filters), "-map", "[out]", "-c:a", "pcm_s24le", AUDIO)


def bow_glint():
    # Follow the flare on the truss, in source pixels from frame 7 of take 2.
    # Limit the adjustment to the peak of the glint. Feather it in space and time.
    weight = ("exp(-((X-134-2.65*N)^2+(Y-105-0.60*N)^2)/1750)"
              "*clip((N-32)/23,0,1)*clip((115-N)/21,0,1)")
    return ("split[ship][detail];[detail]crop=576:240:320:180,"
            f"geq=lum='16+(lum(X,Y)-16)*(1-0.84*{weight})':cb='cb(X,Y)':cr='cr(X,Y)'"
            "[tamed];[ship][tamed]overlay=x=320:y=180,")


def assemble(sun=None, reuse_audio=False):
    assert sum(b - a for _, _, a, b in SHOTS) == 24 * FPS
    if not reuse_audio:
        mix()
    movie = MOVIE
    inputs, filters = [], []
    for i, (shot, take, start, end) in enumerate(SHOTS):
        if shot == 6 and sun:
            folder = MEDIA.parent / "sun"
            source = "Orion-sun.mp4" if sun == "cycles" else f"Orion-sun-{sun}.mp4"
            movie = folder / f"Orion-assembly-{sun}.mp4"
            inputs.extend(["-i", folder / source])
            # Use the same time range for all renders. The previous flare correction
            # and colour curve only apply to the original closing shot.
            filters.append(f"[{i}:v]trim=start_frame={start}:end_frame={end},setpts=PTS-STARTPTS,"
                           f"scale=1920:800:force_original_aspect_ratio=increase:flags=lanczos:out_color_matrix=bt709,"
                           f"crop=1920:800,setsar=1,format=yuv420p[v{i}]")
            continue
        inputs.extend(["-i", MEDIA / f"{shot:02}/take{take}.mp4"])
        prep = {4: "crop=1440:600:790:274,", 6: bow_glint()}.get(shot, "")
        if shot == 5:
            grade = ("eq=saturation=0.63,curves=r='0/0 0.21/0.078 0.46/0.31 0.75/0.69 1/0.98':"
                     "g='0/0 0.21/0.082 0.46/0.32 0.75/0.72 1/1':"
                     "b='0/0 0.21/0.084 0.46/0.33 0.75/0.75 1/1'")
        else:
            grade = ("eq=saturation=0.81,curves=r='0/0 0.22/0.147 0.55/0.485 0.86/0.842 1/0.99':"
                     "g='0/0 0.22/0.15 0.55/0.50 0.86/0.86 1/1':"
                     "b='0/0 0.22/0.155 0.55/0.515 0.86/0.89 1/1'")
        filters.append(f"[{i}:v]trim=start_frame={start}:end_frame={end},setpts=PTS-STARTPTS,"
                       f"{prep}scale=1920:800:flags=lanczos:in_color_matrix=bt709,setsar=1,"
                       f"{grade},scale=out_color_matrix=bt709,format=yuv420p[v{i}]")
    chain = "".join(f"[v{i}]" for i in range(len(SHOTS)))
    filters.append(chain + f"concat=n={len(SHOTS)}:v=1:a=0,settb=1/24,setpts=N,"
                   "fade=in:n=10,fade=out:s=554:n=21[v]")
    ffmpeg(*inputs, "-i", AUDIO, "-filter_complex", ";".join(filters),
           "-map", "[v]", "-map", f"{len(SHOTS)}:a", "-c:v", "libx264", "-crf", "16",
           "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k",
           "-movflags", "+faststart", "-metadata", "title=Орион · Автоматическая сборка", movie)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sun", choices=("cycles", "h3", "kling45", "kling45-pair"),
                        help="alternate ending with the single Sun setup")
    parser.add_argument("--reuse-audio", action="store_true", help="use the existing automatic.wav mix")
    args = parser.parse_args()
    assemble(args.sun, args.reuse_audio)
