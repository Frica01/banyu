"""Local original park backgrounds, matching logical map coordinates (x, .72*y)."""
from PIL import Image, ImageDraw
from pathlib import Path
import random
OUT=Path(__file__).resolve().parents[1]/'static/art/v25'
S=2
for mode,base,edge in [('park','#65856e','#334f49'),('kitchen','#ad9673','#6d4b3a'),('race','#63846b','#355448'),('arena','#7197a0','#3a5966'),('puzzle','#827e70','#484b49')]:
    rng=random.Random(34);im=Image.new('RGB',(2000,864),edge);d=ImageDraw.Draw(im)
    def box(x,y,X,Y):return ((x-100)*S,y*.72*S,(X-100)*S,Y*.72*S)
    def rr(x,y,X,Y,c,r=15,outline=None,w=1):d.rounded_rectangle(box(x,y,X,Y),radius=r*S,fill=c,outline=outline,width=w*S)
    def ellipse(x,y,rx,ry,c):d.ellipse(box(x-rx,y-ry,x+rx,y+ry),fill=c)
    rr(175,140,1025,570,'#c4b38b',26);rr(185,150,1015,560,base,22)
    for _ in range(3000):
        x=rng.randint(198,1002);y=rng.randint(165,545);ellipse(x,y,rng.uniform(.5,2.3),rng.uniform(.4,1.5),rng.choice([base,edge,'#b9b5a4']))
    if mode=='race':
        rr(205,155,995,555,'#cfb88c',45);rr(215,165,985,545,'#4c5658',40);rr(300,238,900,459,'#cfb88c',36);rr(311,250,889,447,base,30)
        for x in range(360,850,55):
            rr(x,197,x+27,202,'#ede3bc',1);rr(x,503,x+27,508,'#ede3bc',1)
        for y in range(260,445,45):rr(256,y,261,y+24,'#ede3bc',1);rr(937,y,942,y+24,'#ede3bc',1)
        for i in range(6):
            for j in range(2):rr(455+j*9,170+i*12,464+j*9,182+i*12,'#efe8d1' if (i+j)%2 else '#323e40',0)
    elif mode=='kitchen':
        for y in range(170,550,42):
            for x in range(200,1000,42):rr(x,y,min(x+40,1015),min(y+40,560),'#d0b99a' if (x//42+y//42)%2 else '#bba180',2)
        for x in [285,430,585,750,900]:rr(x-54,183,x+54,234,'#624c3b',6);rr(x-54,174,x+54,218,'#e0c99e',6, '#a2835f')
        rr(536,367,664,408,'#73513b',6);rr(536,354,664,393,'#e4c69b',6)
    elif mode=='arena':
        for y in range(175,540,56):
            for x in range(205,990,56):rr(x,y,min(x+52,1015),min(y+52,560),'#8cb1b5' if (x+y)%3 else '#a0c0c1',8,'#6d969f')
    elif mode=='puzzle':
        for y in range(170,545,56):
            for x in range(205,990,56):rr(x,y,min(x+53,1015),min(y+53,560),'#96907c' if (x+y)%3 else '#a69e88',3,'#6c6a60')
        for x in (360,840):ellipse(x,300,55,42,'#605f58');ellipse(x,300,46,34,'#b4aa88')
        ellipse(600,490,64,45,'#535f52');ellipse(600,490,55,38,'#8d9d75')
    else:
        rr(235,480,965,530,'#d8c5a1',12);rr(570,170,630,530,'#d8c5a1',12);ellipse(600,365,140,100,'#dbc6a0');ellipse(600,365,115,82,'#b7a47e');ellipse(600,365,100,70,'#d3c09a')
        for x,y in [(320,270),(850,275),(345,420),(865,420)]:ellipse(x,y,65,46,'#456b53');ellipse(x,y,54,37,'#9ab17d')
    im.save(OUT/f'party34-{mode}.webp',quality=86,method=5)
