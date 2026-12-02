"""Original RC7 miniature backgrounds. Coordinates are visual only; server geometry unchanged."""
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from pathlib import Path
import random, math
from art_rc6 import character
OUT=Path(__file__).resolve().parents[1]/'static/art/v25'
W,H=2000,864
S=2
class Canvas:
 def __init__(self,base,seed=7):
  self.im=Image.new('RGBA',(W,H),base);self.d=ImageDraw.Draw(self.im);self.r=random.Random(seed)
 def b(self,b):return tuple(round(v*S) for v in b)
 def rect(self,b,c,r=0,outline=None,w=1):self.d.rounded_rectangle(self.b(b),radius=r*S,fill=c,outline=outline,width=w*S)
 def ell(self,b,c):self.d.ellipse(self.b(b),fill=c)
 def poly(self,p,c):self.d.polygon([self.b(x) for x in p],fill=c)
 def line(self,p,c,w=1):self.d.line([self.b(x) for x in p],fill=c,width=round(w*S),joint='curve')
 def save(self,key):self.im.save(OUT/f'rc7-{key}.webp',quality=94,method=5)
 def flower(self,x,y):
  self.line([(x,y),(x+2,y-7)],'#648c67',1);self.ell((x-3,y-11,x+5,y-4),self.r.choice(['#f0d49a','#dfa69c','#e4e7c1']));self.ell((x,y-8,x+2,y-6),'#b88c5d')
 def tree(self,x,y,r):
  self.ell((x-r,y-r*.26,x+r,y+r*.23),'#648f77');self.rect((x-4,y-r,x+5,y), '#99775b',3)
  for dx,dy,rr in [(-.48,-.8,.65),(.5,-.85,.7),(0,-1.35,.85),(0,-.65,.64)]:
   cx=x+dx*r;cy=y+dy*r;q=rr*r;self.ell((cx-q,cy-q,cx+q,cy+q),'#5d967e');self.ell((cx-q*.9,cy-q*.95,cx+q*.7,cy+q*.64),'#85ae87');self.ell((cx-q*.7,cy-q*.85,cx+q*.38,cy+q*.2),'#abc397')
# Interior shell, built around existing legal floor x=215..785 y=162..378.
c=Canvas((0,0,0,0));c.ell((150,132,850,424),(33,66,59,150));c.poly([(164,160),(836,160),(860,398),(140,398)],'#695344');c.poly([(164,147),(836,147),(860,388),(140,388)],'#c3a47e')
# wood plank rows clipped to floor silhouette
floor=Image.new('RGBA',(W,H));d=ImageDraw.Draw(floor);r=random.Random(17)
for row,y in enumerate(range(148,389,18)):
 for x in range(120-(row%2)*42,900,84):
  col=r.choice(['#d4b38b','#dcbf97','#c9a77f','#cfaf86','#e2c59e']);d.rectangle(c.b((x,y,x+83,y+17)),fill=col);d.line(c.b((x+2,y+2,x+79,y+2)),fill='#ebcfa6',width=2)
  for j in range(2):
   yy=y+6+j*5;xx=x+r.randrange(8,34);d.line(c.b((xx,yy,xx+27,yy+1)),fill='#bfa27e',width=1)
mask=Image.new('L',(W,H));ImageDraw.Draw(mask).polygon([c.b(p) for p in [(164,148),(836,148),(860,388),(140,388)]],fill=255);floor.putalpha(ImageChops.multiply(floor.getchannel("A"),mask));c.im.alpha_composite(floor);c.d=ImageDraw.Draw(c.im)
c.poly([(162,68),(838,68),(838,150),(162,150)],'#f3e4c7');c.poly([(162,68),(132,96),(132,230),(164,150)],'#c9ae8c');c.poly([(838,68),(868,96),(868,230),(836,150)],'#b99d7e');c.rect((158,66,842,77),'#98775b',4);c.rect((160,139,840,154),'#ab8461',3)
for x in [164,390,610,836]:c.rect((x-5,77,x+5,151),'#a58263',2)
for cx in [300,700]:
 c.rect((cx-58,82,cx+58,135),'#b08d68',7);c.rect((cx-51,88,cx+51,129),'#b4d9d0',4);c.poly([(cx-50,118),(cx-20,99),(cx+2,114),(cx+22,103),(cx+50,117),(cx+50,128),(cx-50,128)],'#85aa8d');c.ell((cx+22,91,cx+36,105),'#f6e6ac');c.line([(cx,88),(cx,129)],'#b08d68',4);c.line([(cx-51,109),(cx+51,109)],'#b08d68',3);c.rect((cx-62,130,cx+62,137),'#cfac80',3)
 for dx in [-1,1]:
  x=cx+dx*51;c.poly([(x-9,80),(x+9,80),(x+13,125),(x-13,125)],'#9db4a2');c.line([(x,84),(x,121)],'#7b9c8b',2)
# framed painting, shelves, wall lights, arch and steps
c.rect((463,83,537,131),'#a77e59',5);c.rect((468,88,532,126),'#e8d3ac',3);c.poly([(470,124),(488,101),(508,118),(522,104),(530,124)],'#87aa8d');c.ell((507,92,518,103),'#f3c880')
for x in (418,582):c.rect((x-7,100,x+7,121),'#977253',4);c.rect((x-4,103,x+4,117),'#f8d994',3)
c.rect((470,384,530,400),'#ad8c67',4);c.rect((479,398,521,406),'#c6a67d',3)
# Soft sunlight, kept below actual furniture and characters.
light=Image.new('RGBA',(W,H));ld=ImageDraw.Draw(light)
for x in (300,700):ld.polygon([c.b(p) for p in [(x-48,151),(x+48,151),(x+110,276),(x+4,276)]],fill=(255,244,200,42))
c.im.alpha_composite(light.filter(ImageFilter.GaussianBlur(13)));c.save('rc2-interior')
# Park and four minigames. Geometry remains aligned to original server positions.
for mode in ('park','kitchen','race','arena','puzzle'):
 c=Canvas('#789e87',seed=71+len(mode));c.rect((49,84,951,403),'#587e72',30);c.rect((65,96,935,390),'#ead8ac',24);c.rect((74,105,926,382),'#a8c397',19)
 for i in range(100):
  x=c.r.randrange(85,915);y=c.r.randrange(112,378);c.ell((x,y,x+4,y+2),c.r.choice(['#c6d4a5','#97b68d','#a5bb88']))
 for x in range(45,956,63):
  c.tree(x,75,c.r.randrange(18,26));c.tree(x,430,c.r.randrange(16,24))
 if mode=='park':
  c.rect((470,111,530,365),'#d2bd91',22);c.rect((115,342,885,371),'#d2bd91',13);c.ell((354,210,646,315),'#8da58b');c.ell((360,204,640,311),'#d5c39b');c.ell((379,218,621,297),'#eddeb8');c.ell((445,237,555,278),'#c4d7b3');c.ell((456,244,544,271),'#b2c9a7')
  for x,y in [(220,194),(750,198),(245,302),(765,302)]:
   c.ell((x-45,y-14,x+45,y+17),'#87a681');c.ell((x-40,y-12,x+40,y+12),'#adc28e')
   for j in range(13):c.flower(x+c.r.randrange(-34,35),y+c.r.randrange(-6,8))
 elif mode=='race':
  c.rect((100,117,900,372),'#cdbd99',32);c.rect((108,125,892,364),'#728b86',28);c.rect((216,176,784,312),'#f0dcb2',25);c.rect((226,186,774,302),'#9fb98d',22)
  for x in range(152,860,45):
   c.line([(x,150),(x+21,150)],'#f4e5c5',2);c.line([(x,338),(x+21,338)],'#f4e5c5',2)
  for y in range(181,322,35):
   for x in (155,845):c.line([(x,y),(x,y+15)],'#f4e5c5',2)
  for j in range(6):
   for i in range(2):c.rect((423+i*6,126+j*7,429+i*6,133+j*7),'#e9e0c6' if (j+i)%2 else '#536e6b')
  for x in (300,700):c.tree(x,260,22)
 else:
  palette={'kitchen':['#e3c9a5','#c5a887'],'arena':['#a5c9be','#93b5ad'],'puzzle':['#c8c5ac','#aeb59c']}[mode]
  c.rect((80,111,920,376),'#8ea799',15)
  for row,y in enumerate(range(120,370,25)):
   for col,x in enumerate(range(89,910,41)):
    c.rect((x,y,min(x+39,910),min(y+23,370)),palette[(row+col)%2],4)
  if mode=='kitchen':
   for x in (185,330,485,650,800):c.rect((x-38,155,x+38,185),'#9b8063',6);c.rect((x-37,151,x+37,176),'#e6d4b2',6)
  if mode=='puzzle':
   for x in (260,740):c.ell((x-43,195,x+43,238),'#8b9a88');c.ell((x-37,198,x+37,233),'#e2d5a8')
   c.ell((457,332,543,373),'#7fa891')
  if mode=='arena':
   for x,y in [(250,184),(500,169),(750,184),(310,317),(690,317),(500,266)]:c.ell((x-23,y-8,x+23,y+8),'#d1e4d4')
 # string of bunting, entirely outside playable y>=122
 c.line([(126,101),(310,113),(500,100),(690,113),(874,101)],'#9c8b6e',1)
 for x in range(145,874,39):
  y=105+5*math.sin(x/65);c.poly([(x,y),(x+17,y),(x+8,y+12)],c.r.choice(['#d9a392','#f0d498','#90b5ad']))
 c.save('party34-'+mode)
# Daily hand-walking poses, preserve RC6 frames 0..18, add 19..22.
for key in ('warden','warden-alt','mystic','mystic-alt'):
 old=Image.open(OUT/f'rc6-daily-{key}.webp').convert('RGBA');sheet=Image.new('RGBA',(1120,1120));sheet.alpha_composite(old)
 for i in range(4):
  n=19+i;sheet.alpha_composite(character(key,i,False,'front','reach'),(n%5*224,n//5*224))
 sheet.save(OUT/f'rc7-daily-{key}.webp',lossless=True,method=5)
