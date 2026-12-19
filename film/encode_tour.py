"""Encode the Blender frames with deck chapters, labels and synthetic room tone."""
from array import array
from functools import lru_cache
import json
from math import exp, pi, sin
from pathlib import Path
from random import Random
import subprocess
import sys
import wave
from PIL import Image, ImageDraw, ImageFont

out = Path(sys.argv[1])
movie = Path(sys.argv[2])
timeline = json.loads((out/'timeline.json').read_text())
fps = timeline['fps']
stops = timeline['segments']
frames = stops[-1]['end']
assert not timeline['contacts'] and timeline['min_clearance_m'] > .10
assert [s['deck'] for s in stops] == list(range(6,0,-1))
assert all(a['end']+1==b['start'] for a,b in zip(stops,stops[1:]))
duration = frames/fps
rate = 24000
rng = Random(19)


def sound():
    # Air handling, distant machinery and two damped contacts per climbing step.
    samples = array('f')
    low = high = 0.
    for i in range(round(duration*rate)):
        t = i/rate
        noise = rng.uniform(-1,1)
        low += .027*(noise-low)
        high += .32*(noise-high)
        samples.append(.046*low + .007*high + .005*sin(2*pi*73*t+.4*sin(1.7*t))
                       + .0025*sin(2*pi*147.2*t))
    for segment in stops[:-1]:
        t = (segment['start']-1+segment['room_frames'])/fps
        for step in range(10):
            # Invert the smoothstep in the camera lift, at the center of each step.
            lo,hi = 0.,1.
            for _ in range(20):
                f = (lo+hi)/2
                if f*f*(3-2*f) < (step+.5)/10:
                    lo = f
                else:
                    hi = f
            onset = t + 6*(.14+.72*f)
            for offset,amp in [(0,.072),(.105,.019)]:
                base = round((onset+offset)*rate)
                tone = rng.uniform(112,142)
                for j in range(rate//3):
                    dt = j/rate
                    samples[base+j] += amp*min(1,dt*320)*(
                        exp(-dt*25)*sin(2*pi*tone*dt)+
                        .21*exp(-dt*16)*sin(2*pi*(630+tone)*dt)+
                        .66*exp(-dt*56)*rng.uniform(-1,1))
    with wave.open(str(out/'sound.wav'),'wb') as stream:
        stream.setparams((1,2,rate,0,'NONE',''))
        stream.writeframes(array('h',(int(v*32767*min(1,i/rate,(len(samples)-i)/rate))
                                       for i,v in enumerate(samples))).tobytes())


def font(size,bold=False):
    for path in ['/System/Library/Fonts/Supplemental/Arial'+(' Bold' if bold else '')+'.ttf',
                 'DejaVuSans'+('-Bold' if bold else '')+'.ttf']:
        try:
            return ImageFont.truetype(path,size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


@lru_cache(None)
def label(deck,title,climbing):
    accent = '#ffb46e' if climbing else '#7ee5d2'
    f = font(22,True)
    w = round(f.getlength(title))+126
    tag = Image.new('RGBA',(w,70))
    pen = ImageDraw.Draw(tag)
    pen.rounded_rectangle((0,0,w-1,69),9,(8,20,30,228))
    pen.text((17,33),f'D{deck}',font=font(30,True),fill=accent,anchor='lm')
    pen.line((76,15,76,54),fill='#48606a',width=2)
    pen.text((94,28),title,fill='#f5fbff',font=f,anchor='lm')
    for j in range(6):
        x = 95+j*24
        pen.rectangle((x,51,x+19,54),fill=accent if j==6-deck else '#41535f')
    return tag


def encode():
    metadata = [';FFMETADATA1','title=Orion  /  Habitat ascent']
    for s in stops:
        metadata.extend(['[CHAPTER]',f'TIMEBASE=1/{fps}',f"START={s['start']-1}",
                         f"END={s['end']}",f"title=D{s['deck']}  {s['name']}"])
    (out/'chapters.txt').write_text('\n'.join(metadata)+'\n')
    movie.parent.mkdir(parents=True,exist_ok=True)
    cmd = ['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24',
           '-video_size','1280x720','-framerate',str(fps),'-i','-','-i',str(out/'sound.wav'),
           '-i',str(out/'chapters.txt'),'-map','0:v','-map','1:a','-map_metadata','2',
           '-map_chapters','2','-vf',f'fade=in:d=0.45,fade=out:st={duration-.75}:d=0.75,scale=out_color_matrix=bt709,format=yuv420p',
           '-c:v','libx264','-preset','medium','-crf','19','-colorspace','bt709',
           '-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','96k',
           '-movflags','+faststart',str(movie)]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as process:
        for s in stops:
            for n in range(s['start'],s['end']+1):
                frame = Image.open(out/f'frames/{n:04}.jpg').convert('RGB')
                assert frame.size == (1280,720)
                i = n-s['start']
                climbing = i>=s['room_frames']
                deck = s['deck']
                title = f'Climbing to D{deck-1}' if climbing else s['name']
                tag = label(deck,title,climbing)
                phase = i-s['room_frames'] if climbing else i
                remaining = (s['end']-n if climbing else s['room_frames']-i)
                opacity = min(1,(phase+1)/7,(remaining+1)/7)
                mask = tag.getchannel('A').point(lambda value:value*opacity)
                frame.paste(tag,(36,618),mask)
                process.stdin.write(frame.tobytes())
        process.stdin.close()
        if process.wait():
            raise SystemExit('FFmpeg failed')
    result = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
                         '-show_chapters','-of','json',str(movie)]))
    assert int(result['streams'][0]['nb_frames']) == frames
    assert len(result['chapters']) == 6


if __name__ == '__main__':
    sound()
    encode()
