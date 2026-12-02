"""Original antialiased pet portraits/sprites and beds, using only Pillow."""
from pathlib import Path
from PIL import Image,ImageDraw
OUT=Path(__file__).resolve().parents[1]/'static/art/v25'
S=3

def canvas():
 im=Image.new('RGBA',(128*S,128*S));d=ImageDraw.Draw(im)
 def ell(b,c,o=None):d.ellipse(tuple(int(x*S) for x in b),fill=c,outline=o,width=S if o else 1)
 def poly(pts,c):d.polygon([(int(x*S),int(y*S)) for x,y in pts],fill=c)
 def line(pts,c,w=2):d.line([(int(x*S),int(y*S)) for x,y in pts],fill=c,width=int(w*S),joint='curve')
 return im,ell,poly,line

def save(im,name):
 im=im.crop(im.getbbox());im.resize((round(im.width/S*2),round(im.height/S*2)),Image.Resampling.LANCZOS).save(OUT/(name+'.webp'),lossless=True)
for species,fur,shade,cream in [('cat','#dca16e','#b87c58','#f5dfbd'),('dog','#d1ab78','#987452','#f2e2c7'),('rabbit','#c1b2bc','#9e8d9d','#f1e5e3'),('fox','#d58e5e','#a5654e','#f6dfc1')]:
 im,e,p,l=canvas()
 # Soft volume: tail, body, paws, ears, face and a tiny neck scarf.
 if species=='fox':e((78,65,123,109),shade);e((84,65,123,99),fur);e((106,65,123,85),cream)
 elif species=='cat':l([(93,91),(112,80),(113,58),(104,51)],shade,10);l([(94,88),(110,78),(111,59),(104,53)],fur,6)
 elif species=='rabbit':e((93,76,113,96),cream)
 else:l([(96,91),(110,80),(116,72)],shade,10)
 e((30,65,98,112),shade);e((33,64,94,107),fur);e((47,78,81,109),cream)
 for x in (35,72):e((x,99,x+22,116),shade);e((x+2,98,x+20,112),cream)
 if species=='rabbit':
  e((31,3,54,59),shade);e((34,4,51,53),fur);e((39,11,47,45),'#e6b4be');e((73,3,96,59),shade);e((75,4,93,53),fur);e((80,11,89,45),'#e6b4be')
 elif species in ('cat','fox'):
  p([(22,52),(24,15),(54,38)],shade);p([(26,47),(28,22),(49,40)],fur);p([(30,43),(31,29),(44,41)],'#e8b5a0');p([(105,52),(103,15),(73,38)],shade);p([(101,47),(99,22),(78,40)],fur);p([(96,43),(96,29),(83,41)],'#e8b5a0')
 e((21,33,107,88),shade);e((23,31,104,85),fur);e((34,34,82,59),fur)
 if species=='dog':e((14,37,33,76),shade);e((94,37,113,76),shade)
 if species=='fox':e((27,58,64,85),cream);e((64,58,101,85),cream)
 else:e((42,57,86,84),cream)
 if species=='cat':
  for x in (53,64,75):l([(x,35),(x,43)],shade,3)
 for x in (46,82):e((x-4,53,x+4,63),'#494c48');e((x-2,54,x,56),'#fff7df')
 for x in (39,89):e((x-5,65,x+5,70),'#e8aa9e')
 e((60,64,68,70),'#86665e');l([(64,70),(64,74),(59,76)],'#86665e',1);l([(64,74),(69,76)],'#86665e',1)
 l([(43,86),(64,92),(86,86)],'#78a998',6);p([(64,90),(59,103),(73,96)],'#78a998');e((61,88,67,94),'#e9ca87')
 save(im,'v54-pet-'+species)
 # Closed eyes for the same companion while resting.
 for x in (46,82):
  e((x-5,52,x+5,64),fur);l([(x-4,57),(x,60),(x+4,57)],'#69594d',1.8)
 save(im,'v54-pet-'+species+'-sleep')
for key,base,light,dark in [('mint','#91b5a1','#d9e5c4','#6e9786'),('rose','#c69ea8','#f2d7d3','#a67d8d'),('sand','#c7a77a','#f2e0b5','#a98a65')]:
 im,e,p,l=canvas();e((7,50,121,111),dark);e((7,44,121,105),base);e((16,44,112,92),dark);e((22,48,106,86),light);e((27,52,101,82),light)
 for x in (24,43,63,83,102):l([(x-2,97),(x,102)],light,2)
 save(im,'v54-nest-'+key)
