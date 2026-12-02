"""Generate original garden scenery and props. No external assets."""
from pathlib import Path
from io import BytesIO
import random, math
import cairosvg
from PIL import Image
OUT=Path(__file__).resolve().parents[1]/'static/art/v25'
def save(name,w,h,body,scale=2):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">{body}</svg>'
    im=Image.open(BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=w*scale,output_height=h*scale))).convert('RGBA');im.save(OUT/f'v60a3-{name}.webp',quality=92,method=6)
def ellipse(x,y,rx,ry,c,op=1):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" opacity="{op}"/>'
def path(d,c,stroke='none',sw=1):return f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'
def rect(x,y,w,h,c,rx=0):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{c}"/>'
def flower(x,y,color,r=3):return ''.join(ellipse(round(x+math.cos(i*math.tau/5)*r,2),round(y+math.sin(i*math.tau/5)*r,2),r*.8,r*.8,color) for i in range(5))+ellipse(x,y,r*.65,r*.65,'#f7d48e')
for season,(grass,light,dark,leaf,bloom,pale) in {'spring':('#a9bc8c','#cbd4a3','#77956e','#8eaa79','#e8a9b5','#f3d6ce'),'summer':('#9ab77f','#c2d397','#648f68','#72975b','#f1d387','#f5e4a9'),'autumn':('#c9b581','#e3cc96','#a49a68','#c68e5d','#d87960','#f4d4a2'),'winter':('#c8d7cf','#e7ebe1','#96ada8','#a7bcb6','#e7c6cb','#f8f6e9')}.items():
    rng=random.Random(60);a=[f'<defs><linearGradient id="g" x2=".2" y2="1"><stop stop-color="{light}"/><stop offset="1" stop-color="{grass}"/></linearGradient></defs>',rect(0,0,1000,432,'#789a87'),rect(35,24,930,386,'#b2a986',44),rect(48,35,904,365,'url(#g)',35)]
    # unobstructed center and perimeter scenery: fence, distant shrubbery, stone entrance
    for j in range(260):
        x=rng.randrange(60,941);y=rng.randrange(50,392);a.append(ellipse(x,y,rng.randrange(2,10),rng.randrange(1,4),light if j%2 else dark,.16))
    a.append(path('M500 410 C470 364 530 320 500 280 S483 205 500 155 S510 90 500 45','none','#9f9f79',54));a.append(path('M500 410 C470 364 530 320 500 280 S483 205 500 155 S510 90 500 45','none','#e1d4ad',47))
    for j in range(48):
        y=55+j*7;x=500+math.sin(y/30)*8+rng.randrange(-15,16);a.append(ellipse(x,y,rng.randrange(2,5),1,'#b6a587',.5))
    for x in range(75,950,38):
        a.append(rect(x,54,7,37,'#a38162',2));a.append(rect(x-2,52,11,6,'#ead3aa',2))
    a.append(rect(76,65,867,5,'#c8a77d',2));a.append(rect(76,79,867,5,'#c8a77d',2))
    for j in range(53):
        x=65+j*16.8;y=40+rng.randrange(-8,9);a.extend([ellipse(x,y+7,22,15,dark),ellipse(x-5,y-2,17,12,leaf),ellipse(x+7,y-4,11,9,light,.85)])
        for i in range(3):a.append(flower(x+rng.randrange(-12,13),y+rng.randrange(-10,9),bloom if i%2 else pale,2.8))
    for side in (0,1):
        for j in range(13):
            x=72 if not side else 928;y=100+j*21;a.extend([ellipse(x,y,20,15,dark),ellipse(x+(-5 if side else 5),y-4,15,11,leaf)])
            if j%2:a.append(flower(x,y-5,bloom,3))
    for x in (103,897):
        a.append(ellipse(x,383,37,12,dark,.5));a.append(path(f'M{x-4} 380 Q{x-6} 350 {x-1} 319 L{x+5} 319 Q{x+3} 350 {x+5} 380Z','#9c7958'))
        for dx,dy,rx,ry in [(-15,-47,28,29),(10,-54,29,30),(0,-72,26,25),(-23,-67,24,24),(23,-37,24,22)]:a.append(ellipse(x+dx,380+dy,rx,ry,leaf));a.append(ellipse(x+dx-4,380+dy-5,rx*.65,ry*.6,light,.65))
    for x in (390,610):
        for j in range(10):a.append(flower(x+j*7,390+rng.randrange(-5,5),bloom if j%2 else pale,3))
    # Smaller wildflower drifts and garden border texture, outside or flat under walking area.
    for j in range(27):
        x=83+rng.randrange(-12,18) if j%2==0 else 917+rng.randrange(-17,13);y=108+(j//2)*20
        a.append(ellipse(x,y+2,10,4,dark,.34))
        for k in range(3):
            dx=rng.randrange(-8,9);dy=rng.randrange(-4,5);a.append(path(f'M{x+dx} {y+3} q-2 -5 1 -8','none',dark,1.2));a.append(flower(x+dx+1,y-5+dy,pale if k%2 else bloom,2.5))
    for j in range(37):
        x=rng.randrange(140,860);y=rng.randrange(102,389)
        if 450<x<550:continue
        a.append(path(f'M{x} {y} q2 -3 3 -5 M{x} {y} q-3 -2 -4 -4','none',dark,1.1))
        if j%6==0:a.append(flower(x+3,y-5,pale,1.6))
    # Wooden entry arbor visually anchors the path; all these details are outside editable grid.
    a.append(rect(459,47,7,44,'#99785b',2));a.append(rect(534,47,7,44,'#99785b',2));a.append(path('M452 49 Q500 12 548 49','none','#c2a27a',8));a.append(path('M456 48 Q500 17 544 48','none','#ebd4aa',3))
    for j in range(13):
        x=453+j*7.8;y=46-22*math.sin(j*math.pi/12);a.append(ellipse(x,y,8,5,leaf));a.append(flower(x+1,y-3,bloom,3))
    if season=='winter':
        for x in (103,897):
            for dx,dy in [(-18,-49),(11,-61),(0,-77),(21,-40)]:a.append(ellipse(x+dx,380+dy,17,7,'#f8f7ec',.88))
        for j in range(25):
            x=rng.randrange(70,930);y=rng.randrange(95,394);a.append(ellipse(x,y,rng.randrange(4,12),2,'#f7f6ea',.65))
    a.append(rect(465,398,70,10,'#c1a982',4));save('yard-'+season,1000,432,''.join(a))
# sprites use the foot as bottom center, soft shadows and warm outlines
shadow=lambda w,h:ellipse(w/2,h-6,w*.42,5,'#435944',.22)
a=shadow(100,54)+ellipse(50,37,44,14,'#987457')+ellipse(50,30,43,15,'#d6b486')+ellipse(50,29,34,10,'#80634c')+ellipse(50,26,29,7,'#9d7f5b')
for x in range(17,85,11):a+=path(f'M{x} 31 q4 -5 8 0','none','#e5c99e',1.3)
save('bed',100,54,a)
a=shadow(95,34)
for x,y in [(12,18),(35,14),(59,18),(81,13)]:a+=ellipse(x,y+6,13,7,'#9d9d90')+ellipse(x,y+3,12,6,'#e2d6be')
save('path',95,34,a)
a=shadow(104,61)+rect(10,9,7,43,'#9b775c',2)+rect(87,9,7,43,'#9b775c',2)+rect(10,20,84,7,'#cfb38a',2)+rect(10,37,84,7,'#cfb38a',2)
for x in range(20,89,14):a+=rect(x,15,5,33,'#e3c79a',1)+flower(x,46,'#e7a4ae',3)
save('fence',104,61,a)
a=shadow(110,68)+rect(12,21,7,42,'#85664b',2)+rect(91,21,7,42,'#85664b',2)+rect(12,17,86,23,'#a47e5a',5)+rect(17,20,76,6,'#d9bb90',2)+rect(17,30,76,6,'#c8a47b',2)+path('M12 43 L98 43 L104 52 L6 52Z','#d8b68a','#9e7a56',2)+rect(10,50,92,5,'#a57d57',2)
save('bench',110,68,a)
frame=shadow(142,125)+path('M12 114 L29 15 L38 15 L24 114Z','#a5805b','#86664e',2)+path('M118 114 L104 15 L113 15 L131 114Z','#a5805b','#86664e',2)+rect(25,11,92,10,'#d3b080',4)
for x,y in [(28,23),(34,34),(109,23),(104,35),(29,50)]:frame+=ellipse(x,y,8,5,'#77946a')+flower(x+2,y-1,'#f0c4c4',3)
seat=rect(37,18,3,71,'#ddc6a4',1)+rect(102,18,3,71,'#ddc6a4',1)+path('M37 82 L105 82 L114 93 L29 93Z','#dfc6a3','#967151',2)+rect(29,91,85,8,'#a67e55',3)
save('swing',142,125,frame+seat);save('swing-frame',142,125,frame);save('swing-seat',142,125,seat)
a=shadow(46,86)+ellipse(23,78,17,7,'#927552')+rect(20,30,6,48,'#8a6b4e',2)+rect(10,16,26,26,'#a2805e',4)+rect(14,20,18,18,'#ffdda0',3)+path('M7 18 L23 5 L39 18Z','#866b53')+ellipse(23,28,6,7,'#fff0b6')+rect(19,2,8,6,'#9e815e',2)
save('lamp',46,86,a)
a=shadow(62,50)+path('M8 40 Q0 18 15 13 Q19 2 30 9 Q40 1 45 15 Q62 17 53 37 L31 45Z','#eec6b6','#b98d7d',2)
for x in (13,22,31,40,49):a+=path(f'M31 43 Q{x} 25 {x} 14','none','#c99b88',2)
save('shell',62,50,a)
a=shadow(63,49)+ellipse(32,34,27,12,'#9b9f91')+ellipse(28,25,20,14,'#bbc3ae')+ellipse(36,19,12,8,'#dae0cc')+flower(46,34,'#e4b8b0',3)
save('stone',63,49,a)
