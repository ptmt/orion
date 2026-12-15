"""Orion Departure previs: composite Blender plates and a deterministic aberrated sky."""
import math, random, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np

p=Path(sys.argv[1])
orbit=Path(sys.argv[2])
W,H,FPS=960,540,24
out=p/'Orion-Departure-Animatic.mp4'
fontdir='/usr/share/fonts/truetype/dejavu'
def font(size,bold=False):
    return ImageFont.truetype(f'{fontdir}/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
title=font(42,True);body=font(19);tag=font(17,True);status=font(15)
def read(name,alpha=False):
    x=Image.open(p/name)
    return x.convert('RGBA' if alpha else 'RGB')
earth=read('earth.png')
shield=read('shield.png',True)
fore=read('forward-cabin.png',True)
side=read('port-cabin.png',True)
black=Image.new('RGB',(W,H))
rng=random.Random(77812)
points=[]
def add(mu,psi,b,kind=0):
    t=math.sqrt(max(0,1-mu*mu))
    points.append((mu,t*math.cos(psi),t*math.sin(psi),b,kind))
for _ in range(3100):
    add(2*rng.random()-1,2*math.pi*rng.random(),rng.random()**3)
for _ in range(2350):
    t=2*math.pi*rng.random()
    slim=.15*(rng.random()+rng.random()+rng.random()-1.5)
    mu=.9*math.cos(t)*math.sqrt(1-slim*slim)+.43589*slim
    yy=math.sin(t)*math.sqrt(1-slim*slim)
    zz=-.43589*math.cos(t)*math.sqrt(1-slim*slim)+.9*slim
    rot=.50
    y,z=yy*math.cos(rot)-zz*math.sin(rot), yy*math.sin(rot)+zz*math.cos(rot)
    add(mu,math.atan2(z,y),.16+rng.random()**3*.25,1)
for sign in (-1,1):
    for d,phi,l in ((60,.04,.99),(63,.115,.85),(65,-.07,.71),(69,.15,.87)):
        add(math.cos(math.radians(d)),(0 if sign>0 else math.pi)+phi,l,2)
u,y,z,b,kind=np.array(points).T
def stars(beta):
    img=Image.new('RGB',(W,H),(2,5,12))
    draw=ImageDraw.Draw(img)
    mu=(u+beta)/(1+beta*u)
    transverse=math.sqrt(1-beta*beta)/(1+beta*u)
    keep=mu>0.02
    xx=np.full(mu.shape,-10000.)
    zz=np.full(mu.shape,-10000.)
    f=W/2
    xx[keep]=W/2+f*y[keep]*transverse[keep]/mu[keep]
    zz[keep]=H/2-f*z[keep]*transverse[keep]/mu[keep]
    for i in np.flatnonzero((xx>=0)&(xx<W)&(zz>=0)&(zz<H)):
        x,j=int(xx[i]),int(zz[i])
        val=int(28+215*b[i])
        if kind[i]==1: col=(int(val*.69),int(val*.79),val)
        elif kind[i]==2: col=(int(val*.84),int(val*.91),val)
        else: col=(val,int(val*.94),int(val*.85))
        if b[i]>.66:
            draw.ellipse((x-1,j-1,x+1,j+1),fill=col)
            if kind[i]==2 and b[i]>.9:
                draw.line((x-4,j,x+4,j),fill=col,width=1)
                draw.line((x,j-4,x,j+4),fill=col,width=1)
        else:
            draw.point((x,j),fill=col)
    return img
def layer(base,rgba):
    base.paste(rgba,(0,0),rgba)
    return base
def write(d,xy,msg,f,fill=(227,238,251),anchor=None):
    d.text(xy,msg,font=f,fill=fill,anchor=anchor,stroke_width=1,stroke_fill=(3,7,14))
def bars(img,top=None,lower=None):
    d=ImageDraw.Draw(img)
    d.rectangle((0,0,W,35),fill=(6,12,22))
    d.rectangle((0,493,W,H),fill=(6,12,22))
    if top: write(d,(25,9),top,tag)
    if lower: write(d,(25,506),lower,body)
    return d

decoder=subprocess.Popen(['ffmpeg','-loglevel','error','-i',str(orbit),'-t','5','-vf',f'scale={W}:{H}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
def push(img,g=1.):
    if g<1: img=Image.blend(black,img,max(0,g))
    enc.stdin.write(img.tobytes())
for n in range(5*FPS):
    buf=decoder.stdout.read(W*H*3)
    if len(buf)!=W*H*3: raise RuntimeError(f'short orbital clip at {n}')
    img=Image.frombytes('RGB',(W,H),buf)
    d=bars(img,'ORION   /   DEPARTURE', 'LOW EARTH ORBIT  ·  DEPARTURE BURN PENDING')
    if n<64:
        write(d,(26,52),'DEPARTURE',title)
    push(img,min(1,(n+1)/14))
decoder.stdout.close()
if decoder.wait()!=0: raise RuntimeError('orbital decode failed')
still=stars(0.)
raw=layer(still.copy(),shield)
raw=layer(raw,fore)
for n in range(4*FPS):
    img=raw.copy()
    d=bars(img,'01   /   FORWARD VIEWPORT','DIRECT VIEW  ·  THE NOSE SHIELD BLOCKS THE CENTERLINE')
    push(img)
for n in range(4*FPS):
    u0=n/(4*FPS-1)
    big=earth.resize((W+95,H+53),Image.Resampling.BICUBIC)
    crop=big.crop((int(37+25*u0),int(18-9*u0),int(37+25*u0)+W,int(18-9*u0)+H))
    img=layer(crop,side)
    d=bars(img,'02   /   PORT VIEWPORT','EARTH LIMB  ·  WIDE SIDE VIEW')
    push(img)
for n in range(7*FPS):
    t=n/FPS
    # Deliberate time compression: from 0.10c to 0.50c; then fixed velocity with thrust off.
    run=min(1.,t/4.15)
    velocity=math.tanh(math.atanh(.1)+(math.atanh(.5)-math.atanh(.1))*run)
    img=stars(velocity)
    d=bars(img,'03   /   NOSE OPTICAL FEED    ·    YEARS LATER',
           'TIME COMPRESSED  ·  SAME CAMERA AND FIELD OF VIEW' if t<4.15 else 'COAST  ·  THRUST OFF  ·  THE SKY HOLDS')
    write(d,(W-28,506),f'{velocity:0.2f}c',tag,anchor='ra')
    c=(98,181,199)
    d.line([(30,83),(30,55),(59,55)],fill=c,width=2)
    d.line([(W-30,83),(W-30,55),(W-59,55)],fill=c,width=2)
    d.line([(30,448),(30,476),(59,476)],fill=c,width=2)
    d.line([(W-30,448),(W-30,476),(W-59,476)],fill=c,width=2)
    push(img,1. if t<6.45 else (7.-t)/.55)
enc.stdin.close()
if enc.wait()!=0: raise RuntimeError('encode failed')
