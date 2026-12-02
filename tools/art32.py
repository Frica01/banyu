"""Original local town and sea backdrops. World coords map to fixed projection."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import random, math
OUT=Path(__file__).resolve().parents[1]/'static/art/v25'
random.seed(32)
S=2; W,H=1000,432
def pos(x,y):return ((x-100)*S,y*.72*S)
def poly(d,points,fill):d.polygon([pos(*p) for p in points],fill=fill)
def el(d,x,y,rx,ry,fill):
    a,b=pos(x-rx,y-ry);c,e=pos(x+rx,y+ry);d.ellipse((a,b,c,e),fill=fill)
def line(d,pts,fill,width):d.line([pos(*p) for p in pts],fill=fill,width=int(width*S),joint='curve')
def save(img,name):img.save(OUT/(name+'.webp'),quality=92,method=6)
def water():
    im=Image.new('RGB',(W*S,H*S),'#386c74');d=ImageDraw.Draw(im)
    for y in range(H*S):
        a=y/(H*S);d.line((0,y,W*S,y),fill=(int(56+10*a),int(112+25*a),int(121+20*a)))
    for _ in range(800):
        x=random.randrange(100,1100);y=random.randrange(600);l=random.randrange(4,38);line(d,[(x,y),(x+l*.5,y-2),(x+l,y)],random.choice(['#5a8d94','#4f858c','#66979a']),.8)
    return im,d
im,d=water()
# shoreline with layered sand, rock, grass, irregular edge
outline=[(155,158),(240,106),(415,120),(550,95),(720,111),(900,130),(994,180),(1020,300),(1020,385),(970,430),(930,520),(780,555),(500,570),(270,570),(180,530),(150,410),(150,250)]
poly(d,outline,'#b5c1a0');poly(d,[(600+(x-600)*.98,335+(y-335)*.95) for x,y in outline],'#d7c49b');poly(d,[(600+(x-600)*.94,335+(y-335)*.91) for x,y in outline],'#79966c')
# main cobbled square
poly(d,[(210,175),(980,175),(980,355),(750,380),(700,535),(315,535),(210,500)],'#b7a98b')
for y in range(185,535,17):
    for x in range(218+(y//17%2)*15,980,30):
        if y>365 and (x<315 or x>700):continue
        c=random.choice(['#b3a58c','#bfb197','#c7b89a','#ac9f86']);a,b=pos(x,y);u,v=pos(x+28,y+15);d.rounded_rectangle((a,b,u,v),radius=3*S,fill=c,outline='#9e927a',width=S)
# farm rectangles, wooden boundary and side lanes
for x,y in [(x,y) for y in (400,470) for x in (420,540,660)]:
    poly(d,[(x-47,y-29),(x+47,y-29),(x+47,y+26),(x-47,y+26)],'#83603d');poly(d,[(x-41,y-24),(x+41,y-24),(x+41,y+21),(x-41,y+21)],'#5f4b35')
    for i in range(-15,22,12):line(d,[(x-37,y+i),(x+37,y+i)],'#9d7950',1)
# docks
poly(d,[(802,428),(954,428),(987,486),(812,510)],'#624e3b');poly(d,[(808,423),(950,423),(981,480),(816,502)],'#b48e63')
for y in range(429,493,10):line(d,[(815,y),(min(977,950+(y-423)*.5),y)],'#795b42',1.5)
# trees/flowers near boundary, away from collision areas (flat decorations)
for _ in range(210):
    x=random.randrange(175,1000);y=random.randrange(140,550)
    if x<210 or y<170 or (x>735 and 370<y<420):
        el(d,x,y,random.randint(2,7),random.randint(2,5),random.choice(['#68895e','#99ad78','#8aa66c','#d6c88d']))
save(im,'town32')
im,d=water()
for x,y,r in [(540,265,90),(830,340,72)]:
    el(d,x,y,r+18,r+18,'#9bbeb3');el(d,x,y,r+6,r+6,'#d7c49b');el(d,x,y,r-10,r-10,'#809969')
    for _ in range(40):
        a=random.random()*math.tau;rr=random.random()*(r-17);el(d,x+math.cos(a)*rr,y+math.sin(a)*rr,random.randint(3,8),random.randint(3,8),'#66855d')
poly(d,[(150,445),(265,445),(285,485),(150,505)],'#a68961')
for y in range(450,500,10):line(d,[(150,y),(265,y)],'#73593c',1.5)
save(im,'sea32')
# boat sprite: transparent, fixed projection
im=Image.new('RGBA',(320,210));d=ImageDraw.Draw(im)
d.ellipse((25,160,295,195),fill='#1b393e70');d.polygon([(22,95),(260,95),(300,120),(250,183),(65,183),(15,140)],fill='#6a4931',outline='#443e32',width=4);d.polygon([(22,95),(260,95),(284,120),(242,164),(68,164),(34,135)],fill='#c7a475',outline='#6a4931',width=3)
for y in range(111,160,13):d.line((55,y,250,y),fill='#92714c',width=3)
d.rounded_rectangle((72,121,243,137),radius=3,fill='#87613e');d.line((151,12,151,145),fill='#6b4d36',width=8);d.polygon([(158,15),(158,103),(247,103)],fill='#efe3c4',outline='#a8987a',width=3);d.line((158,15,247,103),fill='#d0c09b',width=3);save(im,'boat32')

# Floating treasure chest, distinct from indoor furniture.
im=Image.new('RGBA',(220,160));d=ImageDraw.Draw(im);d.ellipse((17,120,203,155),fill='#20494d70');d.rounded_rectangle((36,45,184,127),radius=12,fill='#805d3c',outline='#4e4132',width=4);d.rounded_rectangle((34,29,186,78),radius=19,fill='#b38a54',outline='#705031',width=4);d.line((36,76,184,76),fill='#5b4530',width=5)
for x in (53,156):d.rounded_rectangle((x,31,x+12,125),radius=3,fill='#d1b47a',outline='#8a704a',width=2)
d.rounded_rectangle((98,68,122,94),radius=4,fill='#e7c77f',outline='#856640',width=3);d.ellipse((107,76,113,83),fill='#655038');save(im,'cache32')

# Distinct ripe crop silhouettes.
for key in ('herb','tomato','wheat'):
    im=Image.new('RGBA',(120,130));d=ImageDraw.Draw(im);d.ellipse((22,105,98,126),fill='#332d2460')
    for x,top in ((38,32),(60,12),(82,36)):
        d.line((60,112,x,top),fill='#49714a',width=6)
        if key=='wheat':
            for i in range(4):
                y=top+i*10;d.ellipse((x-12,y,x+3,y+13),fill='#dbbc68',outline='#a78347',width=1);d.ellipse((x-3,y+2,x+12,y+15),fill='#f0d58a',outline='#b79450',width=1)
        else:
            for i in range(3):
                y=top+18*i;d.ellipse((x-18,y,x+3,y+11),fill='#7caa61',outline='#4c7645',width=1);d.ellipse((x-2,y+4,x+19,y+15),fill='#639452',outline='#4c7645',width=1)
            if key=='tomato':
                for xx,yy in [(x-8,top+29),(x+10,top+43)]:
                    d.ellipse((xx-9,yy-9,xx+9,yy+9),fill='#ca5d46',outline='#96452f',width=2);d.ellipse((xx-5,yy-5,xx,yy-2),fill='#ef9b75')
    save(im,'crop32-'+key)
