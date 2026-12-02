"""Generate original, offline decorative sprites and a fixed-perspective cottage interior."""
from pathlib import Path
from io import BytesIO
import random
import cairosvg
from PIL import Image
out=Path(__file__).resolve().parents[1]/'static/art/v25'
def write(name,w,h,body):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs><linearGradient id="wall" x2="0" y2="1"><stop stop-color="#e2c8a0"/><stop offset="1" stop-color="#a9855d"/></linearGradient><linearGradient id="wood" x2="0.3" y2="1"><stop stop-color="#c69a65"/><stop offset="1" stop-color="#765338"/></linearGradient><linearGradient id="cloth" x2="0.1" y2="1"><stop stop-color="#9eb4a2"/><stop offset="1" stop-color="#47685d"/></linearGradient><radialGradient id="glow"><stop stop-color="#ffdf8a" stop-opacity=".6"/><stop offset="1" stop-color="#ffcf71" stop-opacity="0"/></radialGradient></defs>{body}</svg>'
    import re
    svg=re.sub(r'(fill|stroke)="(#[0-9a-fA-F]{6})([0-9a-fA-F]{2})"',lambda m:f'{m[1]}="{m[2]}" {m[1]}-opacity="{int(m[3],16)/255:.3f}"',svg)
    im=Image.open(BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_width=w*2,output_height=h*2))).convert('RGBA');im.save(out/(name+'.webp'),lossless=True)
def rect(x,y,w,h,c,stroke='none',r=0):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{stroke}"/>'
def path(d,c,stroke='none',sw=1):return f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
def ellipse(x,y,rx,ry,c):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}"/>'
random.seed(31)
b=ellipse(500,295,365,128,'#192b2980')
b+=path('M190 70 L810 70 L810 160 L190 160 Z','url(#wall)','#76583f',3)+path('M190 70 L135 112 L135 229 L190 160 Z','#a6855f','#74573d',2)+path('M810 70 L865 112 L865 229 L810 160 Z','#82684e','#624c3b',2)
b+=path('M190 160 L810 160 L840 384 L160 384 Z','#aa8055','#5c4436',5)
# plank floor with clipped patterned boards
b+='<clipPath id="floor"><path d="M190 160 L810 160 L840 384 L160 384 Z"/></clipPath><g clip-path="url(#floor)">'
for row in range(14):
    y=160+row*17
    for col in range(-1,9):
        x=155+col*90+(row%2)*45; color=random.choice(['#b58a5b','#ad8052','#bc9463','#a47b50','#b88d60'])
        b+=rect(x,y,89,16,color,'#805e3e',1)
        for j in range(2):
            off=random.randrange(4,25); yy=y+random.randrange(3,14); b+=path(f'M{x+off} {yy} q25 -2 55 0','none','#79583c55',.6)
b+='</g>'
b+=path('M190 152 H810 V166 H190 Z','#6c4d36')+path('M160 384 H840 V396 H160Z','#654a36')
for x in (190,395,605,810):b+=rect(x-5,68,10,93,'#6d4c34','#523b2b',2)
b+=rect(190,70,620,10,'#78543a')
for x in (253,670):
    b+=rect(x-4,91,88,62,'#6c4e37','#513f30',3)+rect(x,95,80,54,'#8eb6b0','#d5b384',2)
    b+=path(f'M{x} 128 q20 -12 39 -4 t41 -10 V149 H{x} Z','#718e6c')+rect(x+37,95,5,54,'#886449')+rect(x,120,80,4,'#886449')
    b+=path(f'M{x-10} 91 h18 l-6 61 h-12Z','#8b6657')+path(f'M{x+72} 91 h18 v61 h-12Z','#8b6657')
# hearth nook and kitchen counters at back, outside player movement
b+=rect(444,92,112,65,'#78634f','#5b4938',3)+rect(458,111,84,46,'#504539','#b8a07c',12)+rect(437,90,126,10,'url(#wood)','#6d4d36',2)
b+=ellipse(500,143,34,19,'url(#glow)')+path('M487 151 q-8 -12 5 -24 q-2 13 8 8 q9 -22 15 -14 q-2 11 7 17 q4 10 -7 13Z','#f4ad63')
for x in (715,748,781): b+=rect(x,148,31,19,'#76553c','#49392e',2)+rect(x-2,143,35,8,'#a8a08a','#665c4a',2)
b+=ellipse(754,145,12,4,'#373d38')+ellipse(788,145,7,4,'#95a4a1')
# doorway on front sill, separate from furniture grid
b+=path('M470 378 H530 L543 396 H457Z','#d2b083','#6d4f38',2)+path('M472 384 H528 M466 391 H534','none','#8c704f',1)
write('cottage-interior31',1000,432,b)
# Individual sprites with shadows and coherent material palette
for key in ('rug','sofa','plant','bed','table','lamp','hearth','bookshelf','cat','wagon'):
    b=ellipse(90,140,58,12,'#171c1960')
    if key=='rug':
        b=path('M20 98 L138 98 L166 135 L46 135Z','#985e50','#583c35',2)+path('M35 104 L130 104 L151 129 L54 129Z','#c9ab78','#e5c895',2)+path('M62 116 L92 106 L122 116 L92 126Z','#627e70','#8c5a4a',2)
    if key=='sofa':
        b+=rect(29,47,122,65,'url(#cloth)','#344c43',12)+rect(34,82,112,42,'#739181','#344c43',8)+rect(20,81,22,48,'#577a6e','#344c43',7)+rect(138,81,22,48,'#577a6e','#344c43',7)+rect(42,88,47,27,'#9bb2a0','#567666',5)+rect(91,88,45,27,'#9bb2a0','#567666',5)+rect(33,126,10,13,'#79553c',r=2)+rect(137,126,10,13,'#79553c',r=2)
    if key=='plant':
        b+=path('M65 97 H115 L108 137 H72 Z','#b57a55','#7b503c',2)+ellipse(90,97,26,6,'#674a36')
        for x,y in [(61,55),(75,42),(110,46),(123,67),(99,22),(54,81)]:b+=path(f'M90 100 Q90 70 {x} {y}','none','#4b664c',3)+ellipse(x,y,16,9,'#779567')+ellipse(x-3,y-3,9,5,'#9fba7b')
    if key=='bed':
        b+=rect(38,33,104,98,'url(#wood)','#503b2f',7)+rect(45,51,90,72,'#eee0bf','#ad936e',7)+rect(54,57,72,25,'#f5e8d1','#cbbba0',6)+rect(45,87,90,39,'#72938d','#526c66',4)+path('M50 96 H130 M50 116 H130','none','#c4c5a0',2)+rect(42,127,12,12,'#644631')+rect(126,127,12,12,'#644631')
    if key=='table':
        b+=path('M49 88 V136 H61 V88 M119 88 V136 H131 V88','#795138','#503a2d',2)+ellipse(90,85,60,29,'#79543a')+ellipse(90,78,60,29,'url(#wood)')+ellipse(90,76,37,17,'#b99e75')+ellipse(78,73,12,6,'#e9d5ab')+ellipse(106,83,12,6,'#e9d5ab')
    if key=='lamp':
        b+=ellipse(90,135,25,7,'#6b553d')+rect(86,56,8,78,'#967449','#5e4937')+ellipse(90,49,53,49,'url(#glow)')+path('M69 30 H111 L127 66 H53Z','#edc782','#a78655',2)+path('M79 31 L71 65 M100 31 L110 65','none','#c7a36b',1)
    if key=='hearth':
        b+=rect(35,28,110,104,'#8b8270','#534f43',4)+rect(25,23,130,12,'url(#wood)','#6a4a34',3)+rect(57,59,66,68,'#433f34','#c6b498',15)+ellipse(90,104,52,38,'url(#glow)')+path('M72 121 Q58 103 76 85 Q72 104 88 100 Q106 69 112 95 Q130 112 111 123Z','#e99c5b')+rect(31,130,118,10,'#a79b86')
    if key=='bookshelf':
        b+=rect(32,18,116,116,'url(#wood)','#4d392e',4)
        for y in (25,62,99):
            b+=rect(40,y,100,28,'#593e2e')
            for x in range(45,133,14):b+=rect(x,y+3,11,23,random.choice(['#8b9d85','#9e6254','#d0ae79','#6b8290']),'#40372c',1)
            b+=rect(38,y+27,104,5,'#ad8054')
    if key=='cat':
        b=ellipse(91,132,49,11,'#191e1a60')+path('M111 115 Q152 109 146 82','none','#b8784b',12)+ellipse(92,105,43,29,'#c48b58')+ellipse(67,89,27,27,'#d8a474')+path('M43 75 L43 50 L64 68 M77 67 L91 50 L91 79','#c18b5a','#926244',2)+ellipse(61,92,14,10,'#f0d4ac')+ellipse(52,85,3,4,'#453d30')+ellipse(77,85,3,4,'#453d30')+ellipse(65,93,3,2,'#805b49')
    if key=='wagon':
        b=ellipse(90,130,70,15,'#1b241c55')+ellipse(34,120,19,23,'#594835')+ellipse(143,120,19,23,'#594835')+ellipse(34,120,11,14,'#b89766')+ellipse(143,120,11,14,'#b89766')+path('M28 69 L152 69 L146 118 L34 118Z','url(#wood)','#5e4433',3)+path('M30 83 H150 M33 101 H147','none','#6a4c36',2)+rect(39,58,102,22,'#7d6247','#4d3f30',4)
    write('life-'+key,180,150,b)
