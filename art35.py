"""Generate two original local scenic backgrounds; world coordinates match navigation.py."""
from PIL import Image, ImageDraw
from pathlib import Path
import random, math
out=Path(__file__).resolve().parents[1]/'static/art/v25'
for idx,kind in enumerate(('forest','mountain')):
    im=Image.new('RGB',(2000,864));d=ImageDraw.Draw(im);rng=random.Random(350+idx)
    def pt(x,y):return ((x-100)*2,y*1.44)
    def line(points,c,w):d.line([pt(*p) for p in points],fill=c,width=int(w*2),joint='curve')
    def oval(x,y,rx,ry,c):d.ellipse((*pt(x-rx,y-ry),*pt(x+rx,y+ry)),fill=c)
    for y in range(864):
        a=y/864; base=(62,93,66) if not idx else (79,87,88);d.line((0,y,2000,y),fill=tuple(int(c+20*a) for c in base))
    d.rounded_rectangle((*pt(175,145),*pt(1025,570)),radius=100,fill='#76936a' if not idx else '#9a9e8b',outline='#c0b68e',width=7)
    for i in range(6500):
        x=rng.uniform(195,1005);y=rng.uniform(170,545);oval(x,y,rng.uniform(1,5),rng.uniform(.5,2.3),rng.choice(('#6e8b62','#8ca477','#607e59') if not idx else ('#878e7e','#a6a895','#b2ae98')))
    path=[(245,505),(345,445),(485,365),(600,300),(750,300),(875,265),(940,265)]
    line(path,'#6b6b51',52);line(path,'#c2b08a' if not idx else '#c4bdab',42);line(path,'#d4c29c' if not idx else '#d2cabc',31)
    for i in range(150):
        x=rng.uniform(200,1000);y=rng.uniform(175,540)
        if min(math.hypot(x-a,y-b) for a,b in path)<80:continue
        if not idx:
            oval(x,y,3,2,rng.choice(('#e2ce8b','#cbd99f','#d7b6b4')))
        else:oval(x,y,5,3,rng.choice(('#727d77','#aeb7af','#d6d4bd')))
    for x,y in ((245,505),(940,265),(600,300)):
        oval(x,y,33,24,'#8d856b');oval(x,y,29,21,'#dad0aa');oval(x,y,24,17,'#b9af8d')
    im.save(out/f'world35-{kind}.webp',quality=88,method=6)
