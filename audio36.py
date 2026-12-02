"""Original procedural ambient loops; no third-party recordings."""
import random, math, array, subprocess
from pathlib import Path
RATE=22050; DURATION=12; N=RATE*DURATION; root=Path(__file__).resolve().parents[1]/'static/art/v25'
for kind in ('rain','coast','forest'):
    rng=random.Random(36);lo=0;slow=0;out=[]
    for i in range(N):
        t=i/RATE;noise=rng.uniform(-1,1);lo=.965*lo+.035*noise;slow=.999*slow+.001*noise
        if kind=='rain':v=.12*noise+.25*lo
        elif kind=='coast':v=(.25+.18*math.sin(2*math.pi*t/4))*lo+.14*slow
        else:
            v=.16*lo+.15*slow
            for start in (1.1,4.3,8.5):
                a=t-start
                if 0<a<.27:v+=.025*math.sin(math.pi*a/.27)**2*math.sin(2*math.pi*(1800*a+800*a*a))
        fade=min(1,i/1000,(N-i-1)/1000);out.append(int(max(-1,min(1,v*fade))*32767))
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','s16le','-ar',str(RATE),'-ac','1','-i','-','-c:a','libvorbis','-q:a','3',str(root/f'ambient36-{kind}.ogg')],input=array.array('h',out).tobytes(),check=True)
