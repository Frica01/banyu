"""Original painted miniature terrain and creature sprites; deterministic, no external assets.
Projection is identical to engine.js; decorative marks are not collision geometry.
Run from any directory: python tools/art_rc5.py (Pillow + NumPy)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
import random, math, sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from exploration import ISLAND_OUTLINE
OUT=ROOT/'static/art/v25'; S=2; P=.72

def blend(a,b,t): return tuple(round(x+(y-x)*t) for x,y in zip(a,b))
class Map:
    def __init__(self,key,frame,colors,seed):
        self.key=key;self.l,self.t,self.w,self.h=frame;self.r=random.Random(seed);self.size=(round(self.w*S),round(self.h*P*S));w,h=self.size
        rng=np.random.default_rng(seed);low=Image.fromarray(np.uint8(rng.random((11,18))*255)).resize(self.size,Image.Resampling.BICUBIC)
        noise=np.asarray(low,dtype=np.float32)/255;yy=np.linspace(0,1,h)[:,None];mix=np.clip(.30*noise+.68*yy,0,1)[...,None];a=np.array(colors[0]);b=np.array(colors[1]);self.im=Image.fromarray(np.uint8(a+(b-a)*mix),'RGB');self.d=ImageDraw.Draw(self.im)
    def xy(self,x,y):return round((x-self.l)*S),round((y-self.t)*P*S)
    def pts(self,ps):return [self.xy(*p) for p in ps]
    def ell(self,x,y,rx,ry,c):self.d.ellipse([self.xy(x-rx,y-ry),self.xy(x+rx,y+ry)],fill=c)
    def poly(self,ps,c):self.d.polygon(self.pts(ps),fill=c)
    def line(self,ps,c,w=1):self.d.line(self.pts(ps),fill=c,width=max(1,round(w*S)),joint='curve')
    def rect(self,x1,y1,x2,y2,c,r=0):self.d.rounded_rectangle([self.xy(x1,y1),self.xy(x2,y2)],radius=round(r*S),fill=c)
    def path(self,ps,w=30,c=(207,190,145)):
        # Catmull-Rom interpolation avoids sharp corners, round joins.
        a=[ps[0],*ps,ps[-1]];out=[]
        for j in range(1,len(a)-2):
            p0,p1,p2,p3=map(np.array,a[j-1:j+3]);
            for t in np.linspace(0,1,24):out.append(tuple(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)))
        for width,col in [(w+9,blend(c,(93,122,91),.25)),(w,c),(w-7,blend(c,(255,236,190),.18))]:
            self.line(out,col,width)
            for x,y in (out[0],out[-1]):self.ell(x,y,width/2,width/2/P,col)
        for i in range(0,len(out),9):
            x,y=out[i];self.ell(x+self.r.uniform(-w*.25,w*.25),y+self.r.uniform(-w*.25,w*.25),1.5,1,blend(c,(142,131,102),.25))
    def waves(self,n=290):
        for _ in range(n):
            x=self.r.uniform(self.l,self.l+self.w);y=self.r.uniform(self.t,self.t+self.h);w=self.r.uniform(4,26);c=self.r.choice([(105,167,163),(125,185,177),(85,151,153),(150,196,181)])
            self.line([(x-w,y),(x-2,y-1),(x+w*.6,y)],c,self.r.choice([.6,.8,1.1]))
    def grass(self,valid,n=500,colors=((109,147,106),(173,191,126),(213,216,150))):
        for _ in range(n):
            x=self.r.uniform(self.l,self.l+self.w);y=self.r.uniform(self.t,self.t+self.h)
            if not valid(x,y):continue
            c=self.r.choice(colors);self.line([(x-3,y),(x,y-5),(x+2,y-1)],c,.9)
            if self.r.random()<.19:self.ell(x+3,y-4,1.7,2.2,self.r.choice([(244,222,165),(226,164,144),(224,226,191)]))
    def bush(self,x,y,r,kind='tree'):
        if kind=='rock':
            self.ell(x+3,y+3,r, r*.45,(102,130,120));self.poly([(x-r,y),(x-r*.8,y-r*.85),(x-r*.3,y-r*1.2),(x+r*.65,y-r*.95),(x+r,y-r*.2),(x+r*.35,y+r*.22)],(124,146,138));self.poly([(x-r*.8,y-r*.85),(x-r*.3,y-r*1.2),(x+r*.65,y-r*.95),(x+r*.3,y-r*.45),(x-r*.36,y-r*.35)],(180,194,168));self.line([(x-r*.36,y-r*.35),(x+r*.3,y-r*.45),(x+r*.35,y+r*.22)],(102,132,127),1.5);return
        self.ell(x+5,y+2,r*.88,r*.34,(102,141,106));self.rect(x-r*.12,y-r*1.2,x+r*.12,y,rgb('90745b'),2)
        for dx,dy,s in [(-.45,-.88,.65),(.46,-.97,.65),(0,-1.45,.83),(0,-.72,.72)]:
            cx=x+dx*r;cy=y+dy*r;rr=r*s;self.ell(cx,cy,rr,rr/P,(77,137,115));self.ell(cx-rr*.12,cy-rr*.24,rr*.86,rr*.83/P,(120,169,123));self.ell(cx-rr*.24,cy-rr*.43,rr*.55,rr*.43/P,(163,191,134))
    def save(self):self.im.save(OUT/f'rc5-{self.key}.webp',quality=92,method=5)

def rgb(s):return tuple(bytes.fromhex(s))
WATER=((111,181,176),(67,133,145));GRASS=((183,207,151),(126,168,120));SCENE=(100,0,1000,600);HOME=(-85,-263,1370,1080);BATTLE=(-70,-175.5,1140,937)
# Home texture is aligned with the exact land image center (600,277).
m=Map('court39',HOME,WATER,510);m.waves(650)
def shoreline(rx,ry):
    return [(600+(rx+5*math.sin(a*7)+3*math.cos(a*11))*math.cos(a),338+(ry+4*math.sin(a*7)+2*math.cos(a*11))*math.sin(a)) for a in np.linspace(0,math.tau,240,endpoint=False)]
# Outer land always contains the server ellipse, even at the smallest irregular radius.
for rx,ry,c in [(501,282,(102,161,155)),(490,271,(143,194,176)),(480,261,(211,224,194)),(469,253,(226,211,168)),(461,250,(158,186,128))]:m.poly(shoreline(rx,ry),c)
# Gentle light from upper left and textured grass, clipped to inland.
mask=Image.new('L',m.size);ImageDraw.Draw(mask).polygon(m.pts(shoreline(458,247)),fill=255)
field=Map('field',HOME,((184,207,149),(132,175,123)),509);m.im.paste(field.im,(0,0),mask);m.d=ImageDraw.Draw(m.im)
# Foamy accents and clusters of exposed shoreline pebbles, outside walkable area.
for j,a in enumerate(np.linspace(0,math.tau,92,endpoint=False)):
    x=600+475*math.cos(a);y=338+259*math.sin(a)
    if j%3==0:m.ell(x,y,3.7,2.5,(184,178,143));m.ell(x-1,y-1,2.8,1.6,(227,219,182))
    if j%5==0:
        points=[(600+492*math.cos(a+k*.018),338+273*math.sin(a+k*.018)) for k in range(5)];m.line(points,(221,236,204),1.3)
valid=lambda x,y:((x-600)/425)**2+((y-338)/219)**2<1
for _ in range(170):
 x=m.r.uniform(175,1025);y=m.r.uniform(135,550)
 if valid(x,y):m.ell(x,y,m.r.uniform(8,27),m.r.uniform(4,13),m.r.choice([(166,193,137),(161,190,133),(172,197,141)]))
m.path([(360,245),(400,310),(520,350),(600,340),(720,320),(910,335)],24);m.path([(360,420),(400,380),(520,350)],22);m.path([(720,320),(770,385),(850,480)],23);m.path([(720,320),(810,245),(850,200)],22)
m.grass(valid,1000)
for x,y,r in [(224,250,25),(271,180,27),(450,133,26),(640,115,22),(758,135,23),(969,231,27),(985,400,23),(760,559,24),(426,552,22),(224,450,23)]:m.bush(x,y,r,'rock' if y>500 else 'tree')
m.save()
# Woodland / highlands: open path with soft silhouettes only outside the walkable bounds.
for name,mountain in [('rc2-forest',False),('rc2-mountain',True)]:
 colors=((172,195,156),(117,156,130)) if not mountain else ((198,207,180),(135,159,151));m=Map(name,SCENE,colors,511+mountain)
 # Layer softly varying clearing rather than a hard, solid rectangle.
 for n in range(90):
  x=m.r.uniform(180,1020);y=m.r.uniform(160,552);m.ell(x,y,m.r.uniform(12,40),m.r.uniform(6,20),m.r.choice([(158,184,139),(166,190,143),(171,194,147)] if not mountain else [(166,182,161),(179,191,169),(158,178,157)]))
 m.path([(245,505),(365,425),(520,350),(600,300),(765,300),(940,265)],36,(209,191,145) if not mountain else (204,194,164));m.path([(600,300),(720,400),(865,460)],24,(206,188,146))
 m.grass(lambda x,y:190<x<1010 and 160<y<550,570,((115,151,112),(176,193,143),(201,205,159)))
 for x in range(120,1120,55):
  m.bush(x,m.r.uniform(48,83),m.r.uniform(30,47),'rock' if mountain else 'tree')
 for x in range(115,1120,53):
  y=m.r.uniform(111,154);m.bush(x,y,m.r.uniform(20,33),'rock' if mountain else 'tree')
 for y in range(190,575,54):
  for x in [m.r.uniform(118,166),m.r.uniform(1040,1080)]:m.bush(x,y,m.r.uniform(20,30),'rock' if mountain else 'tree')
 for x in range(205,1020,65):m.bush(x,595,m.r.uniform(17,25),'rock' if mountain else 'tree')
 m.save()
# Town: continuous land across every authoritative walkable position.
m=Map('rc2-town',SCENE,WATER,514);m.waves();shore=[(145,158),(202,95),(950,95),(1056,155),(1070,520),(1015,574),(184,574),(145,520)]
m.poly(shore,(201,223,191));m.poly([(x+(600-x)*.025,y+(330-y)*.04) for x,y in shore],(228,213,171));m.rect(178,133,1022,555,(164,191,138),31)
m.rect(204,179,996,361,(168,170,148),18);m.rect(211,184,989,354,(211,202,172),15)
for row,y in enumerate(range(190,354,14)):
 for x in range(218+(row%2)*16,978,32):
  if x+29<987:m.rect(x,y,x+29,y+12,m.r.choice([(218,208,180),(202,196,170),(225,216,190),(213,203,176)]),3)
m.path([(240,505),(290,399),(340,355)],27);m.path([(710,350),(780,405),(870,460)],28)
for x in (420,540,660):
 for y in (400,470):
  m.rect(x-49,y-25,x+49,y+19,(113,129,92),7);m.rect(x-45,y-22,x+45,y+16,(155,119,90),5)
  for yy in range(y-17,y+15,9):m.line([(x-40,yy),(x+40,yy)],(127,99,76),2)
m.rect(816,440,970,505,(120,112,85),5);m.rect(820,442,965,500,(182,145,105),5)
for x in range(825,965,13):m.line([(x,444),(x,498)],(144,117,87),2)
m.grass(lambda x,y:185<x<1010 and 360<y<546 and not(365<x<710 and 370<y<500) and not(810<x<980 and 430<y<515),360)
for x in [230,470,550,760,960]:m.bush(x,158,23)
m.save()
# Sea and landing islands: circular obstructions remain at their exact server coordinates.
m=Map('sea32',SCENE,WATER,515);m.waves(480)
for x,y,r in [(540,265,90),(830,340,72)]:
 for delta,c in [(13,(133,197,187)),(5,(207,225,191)),(0,(228,215,171)),(-13,(160,186,134))]:m.ell(x,y,r+delta,r+delta,c)
 for dx,dy in [(-.28,-.15),(.27,.1),(.04,-.4)]:m.bush(x+r*dx,y+r*dy,r*.23)
m.rect(205,453,305,490,(135,118,86),4);m.rect(210,456,300,486,(194,157,111),3)
for x in range(216,300,10):m.line([(x,456),(x,486)],(150,123,87),1.5)
m.save()
for i,(kind,ground) in enumerate([('fern',(163,191,139)),('amber',(189,191,132)),('moon',(142,178,158))]):
 m=Map('island33-'+kind,SCENE,WATER,520+i);m.waves();m.poly([(600+(x-600)*1.07,330+(y-330)*1.07) for x,y in ISLAND_OUTLINE],(178,216,187));m.poly(ISLAND_OUTLINE,(231,215,171));m.poly([(600+(x-600)*.94,330+(y-330)*.91) for x,y in ISLAND_OUTLINE],ground);m.path([(290,480),(400,400),(465,365),(640,320),(820,260)],32);m.grass(lambda x,y:240<x<930 and 215<y<475,530);m.rect(244,463,325,493,(179,143,101),4)
 for x in range(250,325,10):m.line([(x,464),(x,492)],(135,109,81),1.4)
 for x,y in [(290,184),(550,163),(895,221),(903,470),(385,500)]:m.bush(x,y,20,'rock' if kind=='moon' else 'tree')
 m.save()
# Cavern and combat rooms share a muted mineral palette, but maintain distinct silhouettes.
for i,key in enumerate(['cave41','room-fight','room-elite','room-rest','room-boss','ruins','rampart']):
 cave=key=='cave41';frame=SCENE if cave else BATTLE; m=Map(key,frame,((66,100,106),(40,73,82)),530+i);l,t,r,b=(195,170,1005,545) if cave else (65,85,935,555)
 m.rect(l-30,t-45,r+30,b+34,(77,105,108),19);m.rect(l-15,t-25,r+15,b+20,(116,143,139),16);m.rect(l-5,t-5,r+5,b+6,(139,159,150) if key=='room-rest' else (111,137,135),9)
 for row,y in enumerate(range(t+6,b-3,30)):
  for x in range(l+5+(row%2)*26,r-48,52):m.rect(x,y,x+49,y+27,m.r.choice([(124,148,143),(117,141,138),(130,151,143),(120,144,140)]) if key!='room-rest' else m.r.choice([(157,174,145),(148,169,143),(164,180,148)]),4)
 for x in range(l-7,r+8,55):
  m.bush(x,t-30,22,'rock');m.bush(x,b+30,16,'rock')
 for y in range(t+22,b,60):
  m.bush(l-30,y,18,'rock');m.bush(r+30,y,18,'rock')
 if cave:
  for x,y in [(l-22,230),(r+20,300),(430,110),(740,110)]:
   m.poly([(x-10,y),(x-8,y-24),(x,y-44),(x+12,y-23),(x+10,y)],(108,190,184));m.poly([(x,y-44),(x+12,y-23),(x+10,y),(x,y-10)],(74,143,158))
 elif key=='room-rest':m.ell(500,300,82,53,(156,178,146));m.ell(500,300,70,44,(179,193,154))
 else:
  # Subtle floor inlay, not a hazard indicator.
  c=(103,129,126);m.line([(470,300),(500,270),(530,300),(500,330),(470,300)],c,1.5)
  # Decorative masonry variations outside action lane, unique room accents.
  accent={'room-fight':(176,182,151),'room-elite':(174,160,182),'room-boss':(208,175,132),'ruins':(175,184,150),'rampart':(143,192,178)}[key]
  for x in (l+30,r-30):
   m.rect(x-17,t-32,x+17,t-12,(70,103,103),4);m.rect(x-12,t-29,x+12,t-15,accent,3)
  if key=='room-boss':
   m.line([(l+12,t+15),(r-12,t+15),(r-12,b-14),(l+12,b-14),(l+12,t+15)],(155,151,124),2)
  elif key=='room-elite':
   for x in (l+28,r-28):m.line([(x,t+25),(x,b-25)],(140,139,157),3)
 m.save()
# Enemy sprites, consistent rounded rock/leaf silhouettes, distinctive role colors.
from art_rc4 import canvas, oval, poly, rect, line, W,H,S as SS
# Reuse the gradient drawing helpers, not the old artwork.
def monster(key,body,shade,accent,kind):
 im=canvas();boss=kind=='boss';caster=kind=='caster';runner=kind=='runner'
 # Wide squat shapes distinguish roles; preserve a bottom-centered foot anchor.
 for x in (116,244):
  oval(im,(x-40,286,x+40,360),body,shade);oval(im,(x-35,327,x+35,359),shade,tuple(int(v*.75) for v in shade))
 oval(im,(37,155,125,304),body,shade);oval(im,(235,155,323,304),body,shade)
 oval(im,(75,95 if not boss else 68,285,326),body,shade)
 if runner:
  for x,y in [(92,130),(180,85),(270,130)]:poly(im,[(x-35,y+32),(x,y-20),(x+32,y+40)],accent,shade)
 elif boss:
  for x in (86,274):poly(im,[(x-28,145),(x-13,65),(x+21,100),(x+30,157)],accent,shade)
 elif caster:
  poly(im,[(180,15),(231,88),(180,121),(129,88)],accent,shade);poly(im,[(180,15),(180,121),(129,88)],(205,239,222),accent)
 else:
  for x,y in [(115,113),(240,110),(180,88)]:oval(im,(x-34,y-23,x+35,y+26),accent,body)
 oval(im,(101,142,259,276),body,shade);oval(im,(113,153,247,258),tuple(min(255,v+23) for v in body),body)
 for x in (145,215):
  oval(im,(x-13,180,x+13,209),(49,66,66),(34,48,54));oval(im,(x-6,182,x+2,190),(245,241,204),(211,222,197))
 line(im,[(162,230),(180,235),(198,230)],(69,83,74),4)
 if boss or caster:poly(im,[(180,260),(199,280),(180,304),(161,280)],accent,shade)
 im.resize((360,370),Image.Resampling.LANCZOS).save(OUT/f'rc5-{key}.webp',lossless=True,method=5)
monster('grunt',(191,137,112),(123,91,86),(232,185,130),'grunt')
monster('runner',(118,180,176),(69,118,133),(190,225,207),'runner')
monster('guard',(158,181,124),(87,132,112),(210,219,144),'guard')
monster('caster',(155,148,188),(99,105,148),(192,222,226),'caster')
monster('golem',(185,142,121),(111,92,102),(251,198,132),'boss')

# Companion props use the same palette and depth cues as buildings, no new hitboxes.
def prop_save(im,k):
    # Existing render sizes describe visible artwork, not a transparent square.
    im=im.resize((360,370),Image.Resampling.LANCZOS);im=im.crop(im.getbbox());im.save(OUT/f'rc5-{k}.webp',lossless=True,method=5)
im=canvas()
for box,a,b in [((8,124,352,360),(214,210,164),(130,153,116)),((20,135,340,348),(175,209,181),(97,160,153)),((33,149,327,335),(99,180,177),(57,126,139))]:oval(im,box,a,b)
for x,y in [(55,225),(285,270),(100,314),(297,194)]:
 oval(im,(x-15,y-6,x+15,y+7),(148,192,171),(76,144,139));line(im,[(x-9,y),(x+4,y-1),(x+10,y)],(187,224,199),2)
for x,y in [(34,178),(310,170),(65,325),(265,330)]:
 oval(im,(x-13,y-5,x+15,y+12),(196,198,168),(126,151,131));line(im,[(x-3,y),(x-10,y-25)],(101,144,101),3)
# Fishing spot is on the left shore, so show a small wooden landing beneath it.
poly(im,[(9,224),(117,224),(148,270),(36,270)],(224,187,135),(164,119,84));poly(im,[(36,270),(148,270),(148,288),(36,288)],(160,116,84),(111,91,76))
for x in range(16,115,19):line(im,[(x,226),(x+26,267)],(166,124,88),3)
for x,y in [(19,229),(112,230),(42,271),(141,270)]:oval(im,(x-5,y-5,x+5,y+5),(237,206,151),(153,112,79))
prop_save(im,'pond')
for broken in (False,True):
 im=canvas();oval(im,(15,158,345,357),(108,178,171),(65,133,139))
 for x in (45,275):oval(im,(x-16,165,x+45,352),(193,200,158),(120,156,112))
 for i in range(10):
  if broken and i in (4,5,6):continue
  x=48+i*26;y=253-30*math.sin(i/9*math.pi);poly(im,[(x,y),(x+25,y),(x+35,y+66),(x+9,y+66)],(211,173,122),(138,106,81));line(im,[(x+7,y+8),(x+14,y+58)],(179,137,96),2)
 for j in (0,3,7,9):
  x=48+j*26;y=253-30*math.sin(j/9*math.pi)
  for d in (0,66):rect(im,(x-5,y+d-55,x+7,y+d+8),4,(140,109,82));oval(im,(x-6,y+d-57,x+9,y+d-48),(232,202,150),(171,127,91))
 for d in (0,66):
  for a,b in ([(0,3),(7,9)] if broken else [(0,9)]):line(im,[(48+i*26,253-30*math.sin(i/9*math.pi)+d-48) for i in range(a,b+1)],(175,135,95),7)
 prop_save(im,'bridge-broken' if broken else 'bridge-fixed')
for key in ('empty-plot','sprout','bloom'):
 im=canvas();poly(im,[(28,202),(296,202),(343,285),(77,285)],(172,134,95),(126,96,74));poly(im,[(77,285),(343,285),(343,327),(77,327)],(155,114,83),(99,86,67));poly(im,[(28,202),(77,285),(77,327),(28,244)],(155,119,85),(114,93,71));poly(im,[(54,219),(281,219),(314,270),(92,270)],(129,97,78),(99,82,68))
 for y in [230,248,263]:line(im,[(82,y),(282+(y-230)*.5,y)],(166,130,92),3)
 if key!='empty-plot':
  for x,y in [(110,252),(180,253),(249,251)]:
   line(im,[(x,y),(x,y-85)],(85,133,93),7);oval(im,(x-36,y-62,x,y-28),(169,196,129),(80,137,99));oval(im,(x,y-81,x+41,y-42),(182,205,135),(84,144,104))
   if key=='bloom':
    for a in np.linspace(0,math.tau,6,endpoint=False):
     cx=x+25*math.cos(a);cy=y-93+22*math.sin(a);oval(im,(cx-18,cy-18,cx+18,cy+18),(245,222,165),(218,164,133))
    oval(im,(x-13,y-106,x+13,y-80),(247,208,115),(202,149,85))
 prop_save(im,key)
im=canvas()
poly(im,[(52,300),(245,300),(309,260),(309,308),(245,349),(52,349)],(140,161,151),(82,115,116));poly(im,[(97,111),(229,111),(267,84),(267,285),(229,313),(97,313)],(157,178,159),(89,126,127));poly(im,[(229,111),(267,84),(267,285),(229,313)],(120,150,145),(74,108,113));poly(im,[(73,91),(217,91),(293,55),(142,55)],(200,210,176),(147,173,154));poly(im,[(73,91),(217,91),(217,132),(73,132)],(174,191,166),(117,148,140));poly(im,[(217,91),(293,55),(293,96),(217,132)],(131,162,151),(93,126,128));line(im,[(102,164),(229,164),(263,145)],(111,143,135),5);line(im,[(102,236),(229,236),(263,214)],(111,143,135),5);prop_save(im,'pillar')
# Consistent portrait artwork reused from the actual player sprites, not a different character style.
for role,outfit in {'vanguard':'warden','ranger':'ranger30','arcanist':'mystic','support':'mystic-alt'}.items():
 src=Image.open(OUT/f'rc3-battle-{outfit}.webp').convert('RGBA').crop((45,12,180,147)).resize((120,120),Image.Resampling.LANCZOS)
 bg=Image.new('RGBA',(128,128),(204,218,187,255));bg.alpha_composite(src,(4,4));bg.convert('RGB').save(OUT/f'rc5-portrait-{role}.webp',quality=94)
