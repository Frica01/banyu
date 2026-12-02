"""Original local island backgrounds and companion sprite; no external assets."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import random, math
OUT=Path(__file__).resolve().parents[1]/'static/art/v25'
S=2

def pos(x,y):return ((x-100)*S,y*.72*S)
def polygon(d,pts,c):d.polygon([pos(*p) for p in pts],fill=c)
def ellipse(d,x,y,rx,ry,c):d.ellipse((*pos(x-rx,y-ry),*pos(x+rx,y+ry)),fill=c)
def line(d,pts,c,w):d.line([pos(*p) for p in pts],fill=c,width=int(w*S),joint='curve')
for idx,(key,grass,sand) in enumerate([('fern','#678c69','#d4c79c'),('amber','#a18c5c','#e0bc85'),('moon','#627f88','#b9bcc0')]):
    rng=random.Random(330+idx);im=Image.new('RGB',(2000,864));d=ImageDraw.Draw(im)
    for y in range(864):
        a=y/864;d.line((0,y,2000,y),fill=(int(42+16*a),int(96+27*a),int(112+22*a)))
    for _ in range(1200):
        x=rng.uniform(100,1100);y=rng.uniform(0,600);l=rng.uniform(4,20);line(d,[(x,y),(x+l,y-1)],rng.choice(['#518797','#6193a0','#407789']),.7)
    pts=[(145,240),(185,143),(285,111),(410,124),(537,93),(650,115),(760,110),(925,143),(1025,240),(1037,396),(982,523),(848,560),(700,567),(535,553),(400,574),(255,556),(168,490),(139,380)]
    for scale,c in [(1.03,'#91b8ad'),(1,sand),(.94,grass)]:polygon(d,[(600+(x-600)*scale,330+(y-330)*scale) for x,y in pts],c)
    # Subtle local texture stays away from collision objects; paths connect all objectives.
    for _ in range(4200):
        x=rng.uniform(215,985);y=rng.uniform(175,535)
        ellipse(d,x,y,rng.uniform(1,4),rng.uniform(.7,2.5),rng.choice([grass, '#a1a87a' if idx!=2 else '#8b9da0', '#617b61' if idx!=2 else '#526f79']))
    path=[(290,480),(355,415),(465,365),(580,355),(630,280),(820,260)]
    line(d,path,'#776f57',29);line(d,path,sand,23)
    for i in range(140):
        x=rng.uniform(210,985);y=rng.uniform(175,535)
        if min(math.hypot(x-a,y-b) for a,b in path)>65:ellipse(d,x,y,3,2,rng.choice(['#c8bd89','#becba0','#e0d0ad']))
    polygon(d,[(155,468),(285,468),(315,503),(155,516)],'#9f7e55')
    for y in range(475,509,7):line(d,[(155,y),(290,y)],'#755d41',1.2)
    ellipse(d,820,260,58,32,'#726f61');ellipse(d,820,260,50,25,'#a4a394');ellipse(d,820,260,42,20,'#878879')
    for i in range(8):
        a=i*math.tau/8;ellipse(d,820+math.cos(a)*46,260+math.sin(a)*24,4,3,'#d3c9a6')
    im.save(OUT/f'island33-{key}.webp',quality=90,method=6)
# Supersampled fox sprite, stylized original.
im=Image.new('RGBA',(240,200));d=ImageDraw.Draw(im)
d.ellipse((25,166,220,193),fill='#27332a55');d.ellipse((122,73,225,165),fill='#af6744',outline='#714b36',width=3);d.ellipse((173,64,226,118),fill='#f5e1bd');d.ellipse((67,91,165,174),fill='#c67b46',outline='#87563b',width=3);d.ellipse((72,107,128,167),fill='#edd9ad');d.polygon([(27,80),(29,14),(68,60),(104,21),(119,85)],fill='#c87d47',outline='#82543c',width=3);d.polygon([(37,39),(38,69),(60,62)],fill='#ead0b3');d.polygon([(99,40),(111,71),(86,62)],fill='#ead0b3');d.ellipse((25,59,129,132),fill='#d48d54',outline='#8d5b3d',width=3);d.polygon([(33,94),(74,104),(121,92),(76,137)],fill='#f4e0b9');d.ellipse((46,82,56,94),fill='#3c362e');d.ellipse((91,81,101,93),fill='#3c362e');d.ellipse((69,108,82,118),fill='#453a31');d.rounded_rectangle((78,148,100,178),radius=8,fill='#694a38');d.rounded_rectangle((128,148,149,178),radius=8,fill='#694a38');im.save(OUT/'fox33.webp',quality=94,method=6)
