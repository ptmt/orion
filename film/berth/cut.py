"""Rebuild the 30 second orbital assembly edit from local takes. No network access."""
import argparse
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
MEDIA = ROOT / "renders/berth"
MOVIE = ROOT / "references/Orion-berth.mp4"
FPS = 24
# Take, first source frame (zero based), exclusive cut on the timeline, lift, saturation
EDIT = [
    (1,  7, 128,  0.000, 0.97),
    (1, 12, 232, -0.010, 0.98),
    (2,  9, 333,  0.000, 1.00),
    (2, 24, 450, -0.005, 1.03),
    (1,  6, 592,  0.003, 1.00),
    (2,  7, 720,  0.004, 0.95),
]


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *args], check=True)


def mix():
    # The first metal transient is at 1.81 s in lock.wav. Pin seats at 91, LED at 98.
    def cue(frame):
        return round((EDIT[3][2] - EDIT[4][1] + frame) * 1000 / FPS)

    contact = cue(91)
    green = cue(98)
    graph = [
        "[0:a]volume=3dB,afade=t=out:st=29:d=1[music]",
        "[1:a]highpass=f=110,lowpass=f=6600,volume=23dB,afade=t=in:d=2.3,"
        "afade=t=out:st=9.9:d=2,adelay=7250:all=1[air]",
        f"[2:a]volume=2dB,lowpass=f=5300,adelay={contact-1810}:all=1[lock]",
        # Low vibration conducted through the frame, followed by two short intercom tones.
        "aevalsrc='0.17*sin(2*PI*(51*t+0.9*(1-exp(-30*t))))*exp(-6*t)':s=48000:d=1,"
        f"afade=t=in:d=0.01,adelay={contact}:all=1[body]",
    ]
    for name, hz, delay in [("low", 698, green), ("high", 1047, green + 140)]:
        graph.append(f"sine=f={hz}:d=0.135:r=48000,volume=-12dB,afade=t=in:d=0.009,"
                     f"afade=t=out:st=0.035:d=0.1,adelay={delay}:all=1[{name}]")
    graph.append("[music][air][lock][body][low][high]amix=inputs=6:duration=first:normalize=0,"
                 "alimiter=limit=0.82:level=false:latency=true,atrim=end=30[out]")
    ffmpeg("-i", MEDIA / "score.wav", "-i", MEDIA / "helmet.wav", "-i", MEDIA / "lock.wav",
           "-filter_complex", ";".join(graph), "-map", "[out]", "-c:a", "pcm_s24le", MEDIA / "mix.wav")


def assemble(kling=False):
    movie = MEDIA / "Orion-berth-kling45.mp4" if kling else MOVIE
    movie.parent.mkdir(parents=True, exist_ok=True)
    mix()
    inputs, filters = [], []
    start = 0
    for i, (take, first, end, lift, saturation) in enumerate(EDIT):
        clip = MEDIA / f"{i+1:02}/take{take}.mp4"
        if kling and i == 2:
            clip = MEDIA / "03/kling45.mp4"
        stream = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams", "-of", "json", clip,
        ]))["streams"][0]
        stop = first + end - start
        if stream["r_frame_rate"] != "24/1" or int(stream["nb_frames"]) < stop:
            raise ValueError(f"{clip} needs at least {stop} frames at 24 fps")
        inputs.extend(["-i", clip])
        filters.append(
            f"[{i}:v]trim=start_frame={first}:end_frame={stop},setpts=PTS-STARTPTS,"
            "scale=2208:920:force_original_aspect_ratio=increase:flags=lanczos,crop=2208:920,setsar=1,"
            f"eq=brightness={lift}:saturation={saturation}[v{i}]")
        start = end
    assert start == FPS * 30
    chain = "".join(f"[v{i}]" for i in range(len(EDIT)))
    filters.append(chain + f"concat=n={len(EDIT)}:v=1:a=0,settb=1/24,setpts=N,"
                   "lutyuv=y='clip(18+(val-16)*0.98,16,235)',"
                   "noise=c0s=2:c0f=t+u:c0_seed=601,fade=in:n=12,fade=out:s=698:n=21[v]")
    ffmpeg(*inputs, "-i", MEDIA / "mix.wav", "-filter_complex", ";".join(filters),
           "-map", "[v]", "-map", f"{len(EDIT)}:a", "-c:v", "libx264", "-crf", "15",
           "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
           "-color_trc", "bt709", "-r", str(FPS), "-c:a", "aac", "-b:a", "256k",
           "-movflags", "+faststart", "-metadata", "title=Орион · Бак 06B", movie)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kling", action="store_true", help="use Kling 4.5 for shot 03 in a separate cut")
    assemble(kling=parser.parse_args().kling)
