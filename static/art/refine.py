from pathlib import Path
import random, math
P=Path(__file__).parent
r=random.Random(231)
def save(name,w,h,body):
 (P/(name+'.svg')).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>')
def poly(points,fill,stroke='none',sw=1):return f'<polygon points="{points}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
def ell(x,y,rx,ry,col,op=1):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{col}" opacity="{op}"/>'
def path(d,fill,stroke='none',sw=1):return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def grad(id,a,b):return f'<linearGradient id="{id}" x1="0" y1="0" x2=".35" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'
# Timber cottage with individually shaded shingles on two roof planes.
for name,colors in [('house',('#c58550','#754733')),('lodge',('#7395a1','#3d566d'))]:
 b='<defs>'+grad('wall','#f1d6a1','#b0875d')+grad('side','#c0a17a','#795e49')+grad('roof',*colors)+'</defs>'
 b+=ell(120,221,106,18,'#22342a',.32)+poly('18,168 112,139 223,165 223,212 113,241 18,210','#625e4d')+poly('24,136 113,165 113,226 24,199','url(#wall)')+poly('113,165 216,132 216,198 113,226','url(#side)')
 for i in range(5):
  y=151+i*10;b+=path(f'M25 {y} L112 {y+28} M114 {y+28} L215 {y-4}','none','#775c43',.7)
 for x,y in [(29,139),(105,165),(207,137)]:b+=poly(f'{x},{y} {x+7},{y+2} {x+7},{y+58} {x},{y+55}','#79543b')
 b+=poly('9,139 55,54 126,25 232,134 113,175','url(#roof)','#503e36',2)+poly('9,139 55,54 113,175','#edc28c','#87634b',2)
 # tiles on right slope, interpolated between ridge and eaves
 A=(55,54);B=(126,25);C=(232,134);D=(113,175)
 def pt(u,v):return ((1-v)*((1-u)*A[0]+u*B[0])+v*((1-u)*D[0]+u*C[0]),(1-v)*((1-u)*A[1]+u*B[1])+v*((1-u)*D[1]+u*C[1]))
 for j in range(9):
  for i in range(10):
   u0=i/10;u1=(i+1)/10;v0=j/9;v1=(j+1)/9;pts=[pt(u0,v0),pt(u1,v0),pt(u1,v1),pt(u0,v1)];p=' '.join(f'{x:.2f},{y:.2f}' for x,y in pts);b+=poly(p,colors[0] if r.random()>.25 else colors[1],colors[1],.8);b+=path(f'M{pts[0][0]:.1f} {pts[0][1]+1:.1f} L{pts[1][0]:.1f} {pts[1][1]+1:.1f}','none','#f3c18b',.6)
 b+=path('M9 139 L55 54 L126 25 M113 175 L232 134','none','#e3b889',3)+poly('53,157 79,166 79,216 53,207','#584234','#422e25',2)+path('M58 162 L58 208 M66 165 L66 211 M74 168 L74 214','none','#ac845d',1)+ell(73,191,2,2,'#eed294')
 for x,y in [(136,168),(179,155)]:
  b+=poly(f'{x-3},{y-3} {x+25},{y-12} {x+25},{y+19} {x-3},{y+28}','#513e33','#e1c294',3)+poly(f'{x},{y} {x+22},{y-7} {x+22},{y+16} {x},{y+23}','#eec578')+path(f'M{x+11} {y-3} v23 M{x} {y+12} l22 -7','none','#775437',2)+poly(f'{x-6},{y+25} {x+28},{y+15} {x+28},{y+21} {x-6},{y+31}','#8e6b4c')
 b+=poly('42,212 79,226 100,219 63,205','#9d9178')+poly('42,212 79,226 79,232 42,218','#716857')+poly('154,47 168,42 168,86 154,91 146,86 146,50','#827a70','#554b45',1)+poly('143,49 158,43 174,48 159,54','#c5b59b')
 for k in range(3):b+=path(f'M147 {60+k*9} l7 4 14 -5','none','#504b42',1)
 save(name,240,250,b)
# distinct scenery props
b='<defs>'+grad('leaf','#c3d38a','#426d48')+'</defs>'+ell(64,150,53,13,'#263c2b',.3)+poly('53,151 58,58 72,60 75,150 65,155','#79553b')
for cx,cy,rx,ry in [(38,87,33,39),(88,87,34,39),(63,52,43,43),(38,53,30,33),(88,48,27,30),(63,80,42,41)]:
 b+=ell(cx,cy,rx,ry,'url(#leaf)');
 for i in range(18):
  a=r.random()*6.28;rr=r.random()**.5;b+=ell(round(cx+math.cos(a)*rx*rr*.83,1),round(cy+math.sin(a)*ry*rr*.8,1),r.randrange(2,6),r.randrange(1,4),r.choice(['#dfdfa0','#83aa63','#395f42']),.28)
save('oak',128,164,b)
b='<defs>'+grad('leaf','#91b97c','#315c48')+'</defs>'+ell(64,156,49,11,'#253b2e',.3)+poly('58,155 59,56 70,56 73,154','#806045')
for y,w in [(128,54),(103,48),(79,40),(54,30)]:
 b+=path(f'M{64-w} {y} Q{64-w*.5} {y-11} 64 {y-53} Q{64+w*.5} {y-11} {64+w} {y} Q64 {y+22} {64-w} {y}Z','url(#leaf)','#41664e',.7)
 for i in range(8):
  x=64-w*.7+i*w*.2;b+=path(f'M{x:.1f} {y-3} l5 -7','none','#b1cd84',.9)
save('pine',128,170,b)
# Dungeon pillars and braziers
b='<defs>'+grad('stone','#c4c4a9','#646c64')+'</defs>'+ell(42,104,34,11,'#1d2927',.45)+poly('8,89 42,76 76,89 76,101 42,114 8,101','#727a71')+poly('22,24 42,16 62,24 62,93 42,103 22,93','url(#stone)','#525d58',1)+poly('42,32 62,24 62,93 42,103','#6d796e')+poly('16,20 42,9 68,20 68,31 42,43 16,31','#a7ad9a')+poly('16,20 42,9 68,20 42,31','#d0d0b5')
for y in [48,65,82]:b+=path(f'M22 {y} l20 9 20 -9','none','#535f55',1)
save('pillar',84,120,b)
b=ell(40,91,30,10,'#1a2927',.4)+poly('24,84 40,77 56,84 56,95 40,102 24,95','#72776a')+poly('34,48 46,48 46,86 34,86','#8d7660')+ell(40,44,24,10,'#6d5540')+path('M18 44 Q40 75 62 44Z','#9e774c','#584637',2)+path('M25 44 Q13 26 37 8 Q33 23 45 17 Q63 35 52 44Z','#eb9451')+path('M34 44 Q28 31 41 23 Q52 35 45 44Z','#ffe3a0')
save('brazier',80,108,b)
for name in ['bench','lamp','flowers']:
 b=ell(50,78,43,10,'#344a32',.27)
 if name=='bench':
  b+=poly('14,24 83,24 83,48 14,48','#97653c','#62452f',2)+poly('12,50 82,50 93,64 23,64','#c99b64','#745338',2)+path('M23 64 v15 M80 64 v15 M16 49 v15','none','#69503c',5)+path('M18 34 H80 M18 43 H80 M25 56 H86','none','#edc48a',1.5)
 elif name=='lamp':
  b+=path('M50 25 V78','none','#545d57',6)+ell(50,78,13,5,'#6b7267')+poly('35,13 50,4 65,13 62,35 38,35','#e5c37b','#58645b',3)+path('M50 13 v22 M35 13 H65','none','#657166',2)
 else:
  b+=poly('8,55 92,55 84,82 16,82','#976d46','#674b36',2)
  for i in range(7):
   x=15+i*11;y=37+r.randrange(-9,10);b+=path(f'M{x} 60 Q{x+7} 48 {x} {y}','none','#53744a',2)
   for k in range(5):b+=ell(x+math.cos(k*1.256)*5,y+math.sin(k*1.256)*5,4,4,r.choice(['#df9b8a','#efce86','#c5a9c9']))
   b+=ell(x,y,2,2,'#f0d18a')
  b+=poly('7,55 93,55 91,61 9,61','#c69b67')
 save(name,100,90,b)
