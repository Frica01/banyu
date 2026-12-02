from pathlib import Path
import random,math
p=Path('static/art');random.seed(72)
def svg(name,w,h,body,defs=''):
    (p/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><defs>{defs}</defs>{body}</svg>')
def grad(id,a,b):return f'<linearGradient id="{id}" x2="0.2" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
def ellipse(x,y,rx,ry,c,op=1):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" opacity="{op}"/>'
def path(d,c,stroke='none',sw=1):return f'<path d="{d}" fill="{c}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'
# hand-authored sprite layers with consistent upper-left lighting
s=ellipse(100,177,80,16,'#172c26',.27)+path('M23 112 L103 83 178 111 178 158 98 190 23 158Z','#79604a')+path('M23 112 L98 140 98 182 23 155Z','url(#wall)')+path('M98 140 L178 111 178 155 98 182Z','url(#side)')
s+=path('M10 113 L52 44 116 19 190 108 98 144Z','url(#roof)','#503c38',3)+path('M52 44 L116 19 190 108 98 144Z','#a85f47','#5a443a',2)+path('M10 113 L52 44 98 144Z','#e0ae78','#795b46',2)
for i in range(6):
 t=(i+1)/7;x=52+(98-52)*t;y=44+100*t;s+=path(f'M{x} {y} L{116+(190-116)*t} {19+89*t}','none','#714739',1.6)
for i in range(9):
 x=55+i*7.3;y=43-i*2.7;s+=path(f'M{x} {y} L{x+45} {y+78}','none','#d58b64',.8)
s+=path('M144 43 L157 39 157 73 144 79 135 74 135 47Z','#81796b','#534c44',2)+path('M132 45 L147 39 161 44 146 51Z','#c4b5a0')
s+=path('M47 129 L68 137 68 169 47 161Z','#5a4637','#4a3930',2)+path('M50 133 L64 139 64 165 50 159Z','#856448')+ellipse(61,151,1.8,2,'#e6bb69')
for x,y in [(112,140),(145,128)]:
 s+=path(f'M{x} {y} l17 -6 v18 l-17 6Z','#584b3c','#e1bd82',3)+path(f'M{x+2} {y+2} l13 -4 v13 l-13 5Z','#efca80')+path(f'M{x+8} {y-2} v18 M{x} {y+8} l17 -6','none','#8a6a48',1.5)
s+=path('M34 164 L71 177 89 170 54 157Z','#a68a66')+path('M32 169 L71 183 90 175 89 170 71 177 34 164Z','#6d6552')
svg('house',200,200,s,grad('wall','#e0b985','#ad8158')+grad('side','#c59b6f','#876346')+grad('roof','#c37c56','#784336'))
for n,colors in [('oak',('#a7ba68','#597e49','#365b42')),('pine',('#87ad7b','#4d7958','#315441'))]:
 s=ellipse(62,133,48,12,'#223f33',.27)+path('M53 136 L58 68 71 67 75 133 65 138Z','#77563c','#514738',1.5)+path('M60 122 L63 82 67 80 66 127Z','#b38a58')
 if n=='oak':
  for x,y,rx,ry in [(35,76,27,25),(83,76,30,29),(61,48,38,35),(42,44,24,23),(83,41,23,24),(62,20,25,17)]:s+=ellipse(x,y,rx,ry,'url(#leaf)')
  for _ in range(30):
   x=random.randrange(26,98);y=random.randrange(26,83);s+=path(f'M{x} {y} q4 -5 9 -2','none',colors[0],1.4)
 else:
  for y,w in [(94,49),(70,43),(47,35),(26,23)]:s+=path(f'M{62-w} {y} Q42 {y-10} 62 {y-55} Q82 {y-10} {62+w} {y} Q62 {y+22} {62-w} {y}Z','url(#leaf)','#41654b',1)
 svg(n,124,146,s,grad('leaf',colors[0],colors[2]))
s=ellipse(45,49,41,9,'#1d322b',.24)+path('M5 40 L19 13 48 4 76 19 86 40 53 54 22 50Z','#74807a','#4c5c56',1.5)+path('M19 13 L48 4 76 19 53 32 25 28Z','#b5bbb0')+path('M53 32 L76 19 86 40 53 54Z','#586965')+path('M5 40 L25 28 53 32 53 54 22 50Z','#929c8d')+path('M19 13 L25 28 5 40 M53 32 L48 4','none','#e1e0c5',1)
svg('rock',90,60,s)
for i,col in enumerate(['#607f92','#b67a5e','#6f956e','#9273a0']):
 for direction in range(4):
  # four direction, four gait frames; articulated clothes, hair, boots and gear
  for frame in range(4):
   f=[0,3,0,-3][frame];front=direction!=3;side=direction in (1,2);flip=direction==2
   b=ellipse(32,79,20,6,'#20332d',.25)
   b+=path(f'M22 53 L30 53 29 {72+f} 20 {72+f}Z','#34414a','#303b42',1)+path(f'M34 53 L42 53 44 {72-f} 35 {72-f}Z','#465563','#303b42',1)
   b+=ellipse(24,74+f,7,4,'#463c35')+ellipse(40,74-f,7,4,'#463c35')
   b+=path('M20 32 Q31 26 44 32 L46 53 Q33 60 18 53Z','url(#cloth)','#3c4747',1.4)+path('M18 48 L46 48 45 53 19 53Z','#685044')+path('M30 49 H35 V53 H30Z','#d6b174')
   for x,off in [(16,f),(47,-f)]:b+=path(f'M{x} 34 q-5 4 -2 {15+off} l6 2 4 -17Z','url(#cloth)','#465052',1)+ellipse(x+1,51+off,4,5,'#ce9b75')
   b+=ellipse(32,22,15,15,'#d9a77e')+path('M17 23 Q12 8 27 5 Q44 1 48 17 L46 26 40 16 Q30 22 20 16 L20 27Z','#4d3b32','#392e29',1)
   if front:
    if side:b+=ellipse(38,24,1.5,2.2,'#38413f')+path('M38 31 q3 1 5 -1','none','#986b56',1)
    else:b+=ellipse(26,24,1.6,2.2,'#38413f')+ellipse(38,24,1.6,2.2,'#38413f')+path('M29 31 q3 2 6 0','none','#986b56',1)
   else:b+=path('M17 18 Q30 7 47 17 L46 31 Q32 38 18 30Z','#514039')+path('M24 35 Q32 31 40 35 L42 49 Q32 53 22 49Z','#92784e','#5e513d',1.4)
   if flip:b='<g transform="translate(64 0) scale(-1 1)">'+b+'</g>'
   svg(f'hero{i}-{direction}-{frame}',64,86,b,grad('cloth',col,'#394b4c'))
for n,c in [('enemy','#8e806e'),('boss','#a2765b')]:
 s=ellipse(48,75,37,9,'#131e22',.3)+path('M15 66 L11 43 23 26 72 26 85 43 81 66 62 78 33 78Z',c,'#443e3a',3)+path('M18 43 L27 18 48 6 70 18 80 43 48 54Z','#a7a095','#514941',2)+path('M24 38 L42 43 43 51 27 47Z','#403d3a')+path('M54 43 L73 37 70 47 54 51Z','#403d3a')+path('M30 42 L40 45 M56 45 L67 41','none','#ffd18a',3)+path('M36 62 L58 62 54 70 41 70Z','#5c5047')
 svg(n,96,88,s)
