"""Original small flower and vase sprites. Regenerate using Pillow."""
from PIL import Image,ImageDraw
from pathlib import Path
import math,random
ROOT=Path(__file__).resolve().parents[1]/'static/art/v25'
COLORS={'daisy':('#fff1ce','#dcb265'),'rose':('#d48c99','#a75773'),'lavender':('#b8a1d5','#8773b4'),'tulip':('#efb5a4','#c77f7e'),'sunflower':('#eac56b','#8d6349'),'hydrangea':('#8fb6ce','#648fae'),'blush':('#f5c39f','#d88987'),'moon':('#cbd4f3','#9896c8')}
S=3
for kind,(light,dark) in COLORS.items():
 for vase in (False,True):
  im=Image.new('RGBA',(112*S,124*S));d=ImageDraw.Draw(im)
  def ellipse(b,c):d.ellipse(tuple(round(x*S) for x in b),fill=c)
  def line(pts,c,w):d.line([(round(x*S),round(y*S)) for x,y in pts],fill=c,width=round(w*S),joint='curve')
  def poly(pts,c):d.polygon([(round(x*S),round(y*S)) for x,y in pts],fill=c)
  def flower(x,y,r):
   if kind=='tulip':
    poly([(x-r,y-r*.65),(x-r*.3,y-r*.35),(x,y-r),(x+r*.35,y-r*.3),(x+r,y-r*.7),(x+r*.82,y+r*.45),(x,y+r),(x-r*.8,y+r*.45)],dark);ellipse((x-r*.7,y-r*.55,x+r*.65,y+r*.55),light)
   elif kind in ('hydrangea','moon'):
    ellipse((x-r,y-r,x+r,y+r),dark)
    for i in range(8):
     a=i*math.tau/7;u=x+math.cos(a)*r*.62;v=y+math.sin(a)*r*.55;ellipse((u-r*.43,v-r*.4,u+r*.43,v+r*.4),light);ellipse((u-1,v-1,u+1,v+1),'#fff0ca')
   elif kind=='lavender':
    for i in range(5):
     for sign in (-1,1):
      u=x+sign*(r*.27+i*.38);v=y-r+i*r*.43;ellipse((u-r*.34,v-r*.42,u+r*.34,v+r*.42),light if sign==-1 else dark)
   elif kind in ('rose','blush'):
    ellipse((x-r,y-r,x+r,y+r),dark);ellipse((x-r*.88,y-r*.88,x+r*.65,y+r*.7),light);ellipse((x-r*.46,y-r*.46,x+r*.45,y+r*.45),dark);ellipse((x-r*.35,y-r*.34,x+r*.3,y+r*.23),light);line([(x-r*.15,y+r*.09),(x+r*.13,y-r*.09),(x-r*.05,y-r*.25)],dark,1.2)
   else:
    n=11 if kind=='sunflower' else 8
    for i in range(n):
     a=i*math.tau/n;u=x+math.cos(a)*r*.7;v=y+math.sin(a)*r*.7;ellipse((u-r*.46,v-r*.46,u+r*.46,v+r*.46),light)
    ellipse((x-r*.54,y-r*.54,x+r*.54,y+r*.54),dark);ellipse((x-r*.3,y-r*.36,x+r*.16,y+r*.08),'#f6d99d' if kind=='daisy' else '#ad825a')
  # stems and foliage; bottoms deliberately aligned for game anchors
  base=91 if vase else 111
  blooms=[(29,54,14),(56,25,17),(82,49,14)] if kind!='lavender' else [(31,48,13),(55,28,16),(79,43,14)]
  if not vase:ellipse((11,105,101,123),'#9b815b');ellipse((16,104,96,117),'#bda17b')
  for x,y,r in blooms:
   line([(56,base),(x+(56-x)*.4,(base+y)/2),(x,y)],'#66896a',4)
   u=(x+56)/2;v=(y+base)/2;ellipse((u-15,v-5,u+1,v+5),'#8fae78');ellipse((u,v+1,u+14,v+11),'#73996e')
  for x,y,r in blooms:flower(x,y,r)
  if vase:
   poly([(36,78),(76,78),(72,90),(79,106),(72,120),(40,120),(33,106),(40,90)],'#80a89e');ellipse((36,76,76,83),'#b3cfc1');ellipse((40,77,72,80),'#6b8e86');line([(42,95),(41,105),(46,113)],'#b6cfc4',3)
  im=im.resize((112,124),Image.Resampling.LANCZOS);im=im.crop(im.getbbox());im.save(ROOT/f'v55-{"vase" if vase else "flower"}-{kind}.webp',lossless=True)
