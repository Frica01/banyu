"""Original small food sprites and gentle synthetic domestic sound loops."""
from pathlib import Path
from PIL import Image,ImageDraw
import math, random, wave, struct, subprocess, tempfile
OUT=Path(__file__).resolve().parents[1]/'static/art/v25'
for key in ('fish_stew','herb_salad','garden_stew','wheat_bread','tea','toast','coffee','cookie'):
    im=Image.new('RGBA',(128,96));d=ImageDraw.Draw(im)
    d.ellipse((13,43,115,88),fill=(70,49,39,36))
    d.ellipse((9,30,119,78),fill='#a58d72',outline='#8c755f',width=2);d.ellipse((10,25,118,71),fill='#f4e8d4',outline='#c9b89b',width=3);d.ellipse((23,34,105,63),fill='#d5c4a6')
    if key in ('tea','coffee'):
        for x in (38,86):
            d.ellipse((x+9,28,x+28,49),outline='#c7a79a',width=5);d.rounded_rectangle((x-17,23,x+17,58),radius=10,fill='#ead0cd' if key=='tea' else '#dfc69d',outline='#b88883',width=2);d.ellipse((x-15,18,x+15,34),fill='#f8e7d7',outline='#b88883',width=2);d.ellipse((x-11,21,x+11,31),fill='#bb8d63' if key=='tea' else '#6e4b39')
            d.ellipse((x-2,22,x+3,26),fill='#e9acaf' if key=='tea' else '#e7d3b0')
    elif key=='cookie':
        for x,y in ((35,38),(65,44),(88,33)):
            d.ellipse((x-15,y-11,x+15,y+12),fill='#dfb67d',outline='#ac7950',width=2)
            for dx,dy in ((-6,-3),(5,-5),(2,5)):d.ellipse((x+dx-2,y+dy-2,x+dx+2,y+dy+2),fill='#9a674e')
    elif key in ('wheat_bread','toast'):
        for x,y in ((32,30),(61,36)):
            d.rounded_rectangle((x,y-12,x+33,y+23),radius=9,fill='#c18a4f',outline='#a47345',width=2);d.rounded_rectangle((x+4,y-8,x+29,y+19),radius=7,fill='#f3d59c');d.line((x+12,y,x+22,y+10),fill='#d9ac71',width=3)
        d.ellipse((89,48,100,57),fill='#d7a061')
    else:
        d.ellipse((20,26,108,69),fill='#e6d6ba',outline='#b5a58c',width=3);d.ellipse((25,28,103,61),fill={'fish_stew':'#e1b578','herb_salad':'#8ba873','garden_stew':'#d48b61'}[key]);rng=random.Random(key)
        for i in range(13):
            x,y=rng.randrange(34,94),rng.randrange(35,54);c=rng.choice(['#f4d49b','#92b47c','#e6a27c','#f3e2b8']);d.ellipse((x-5,y-3,x+6,y+4),fill=c)
        if key=='fish_stew':d.ellipse((45,35,75,49),fill='#f3dfc4',outline='#c49f7b');d.polygon([(72,42),(84,34),(84,49)],fill='#e8cdb0');d.ellipse((50,39,53,42),fill='#8e705b')
    im.save(OUT/f'v60a6-{key}.webp',lossless=True)
# Gentle short one-shot sound textures, generated locally; no external recordings.
for key in ('wash','cut','cook','serve','read'):
    rng=random.Random(key);rate=22050;duration=.85;frames=[];low=0
    for i in range(int(rate*duration)):
        t=i/rate;noise=rng.uniform(-1,1);low=.9*low+.1*noise
        env=max(0,min(1,t/.025,(duration-t)/.16));v=0
        if key=='wash':v=.45*low+.06*noise
        elif key=='cut':v=sum(math.exp(-max(0,t-k)*55)*(.34*low+.08*noise) for k in (.04,.25,.46,.65) if t>=k)
        elif key=='cook':v=.16*noise*(.5+.5*math.sin(t*36)**2)+.18*low
        elif key=='serve':v=.13*math.sin(t*math.tau*720)*math.exp(-t*8)+.05*math.sin(t*math.tau*1090)*math.exp(-t*11)
        else:v=.4*low*(math.sin(t*math.pi/duration)**2)+.04*noise
        frames.append(struct.pack('<h',int(max(-1,min(1,v*env))*32767)))
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'sound.wav'
        with wave.open(str(p),'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes(b''.join(frames))
        subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(p),'-c:a','libvorbis','-q:a','3',str(OUT/f'v60a6-{key}.ogg')],check=True)
