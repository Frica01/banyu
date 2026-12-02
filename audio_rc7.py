"""Original synthesized ambience, no external recordings or music. Seam-softened mono loops."""
import math,random,array,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'static/art/v25';rate=22050;n=rate*12
for key in ('interior','night','cave','park','mountain'):
 rng=random.Random(700+len(key));low=0;slow=0;out=array.array('h')
 for i in range(n):
  t=i/rate;z=rng.uniform(-1,1);low=.91*low+.09*z;slow=.994*slow+.006*z
  if key=='interior':v=.10*low+.02*z
  elif key=='cave':v=.13*slow+.06*low
  elif key=='mountain':v=(.12+.07*math.sin(t*math.tau/6))*low
  else:v=.08*low+.03*slow
  for start in ((1.7,5.4,9.1) if key=='cave' else (1.2,3.7,7.1,10.2)):
   a=t-start
   if key=='cave' and 0<a<.8:v+=.045*math.exp(-a*6)*math.sin(math.tau*(690*a+170*a*a))*min(1,a*120)
   if key in ('night','park') and 0<a<.38:
    env=math.sin(math.pi*a/.38)**2;v+=.018*env*math.sin(math.tau*(2400*a+150*a*a))*(.5+.5*math.sin(math.tau*a*18))
  if key=='interior' and rng.random()<.0018:v+=.09*z
  fade=min(1,i/1600,(n-1-i)/1600);out.append(round(max(-1,min(1,v*fade))*32767))
 subprocess.run(['ffmpeg','-loglevel','error','-y','-f','s16le','-ar',str(rate),'-ac','1','-i','-','-c:a','libvorbis','-q:a','4',str(root/f'ambient7-{key}.ogg')],input=out.tobytes(),check=True)
