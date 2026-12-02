"""Generate local 5.8 palette variants and hand-drawn collection icons from existing art."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np, math
P=Path(__file__).resolve().parents[1]/'static'/'art'/'v25'
def recolor(src,dst,hue,mask='clothes'):
    im=Image.open(P/(src+'.webp')).convert('RGBA'); hsv=np.array(im.convert('RGB').convert('HSV')); h,s,v=hsv.transpose(2,0,1);h0=h.copy();
    if mask=='clothes':
        m=((h>=72)&(h<=151)|(h>=178)&(h<=235))&(s>35)&(v>55)
    elif mask=='pet':m=(h>=65)&(h<=145)&(s>35)&(v>55)
    else:m=((h>=65)&(h<=155)|(h>=8)&(h<=45))&(s>35)&(v>65)
    h[m]=np.clip(hue+(h0[m].astype(int)%11)-5,0,255);s[m]=np.clip(s[m].astype(int)*.72+12,0,255)
    out=Image.fromarray(hsv,'HSV').convert('RGBA');out.putalpha(im.getchannel('A'));out.save(P/(dst+'.webp'),quality=94,method=4)
for i,base,hue in [(6,'warden',239),(7,'mystic',239),(8,'warden',145),(9,'mystic',145)]:
    for prefix in ['rc8-idle-','rc8-daily-','v51-pair-']:
        recolor(prefix+base,prefix+'collection'+str(i),hue)
    im=Image.open(P/('v51-pair-collection'+str(i)+'.webp')).crop((0,672,224,896));im=im.crop(im.getbbox());im.thumbnail((100,100));im.save(P/('v57-look-'+str(i)+'.webp'),quality=94)
for style,hue in [('rose',239),('ocean',145)]:
    for k in ('sofa','rug','bed','table','lamp','bookshelf','hearth'):
        recolor('rc1-'+k,'v58-'+style+'-'+k,hue,'furniture')
    for k in ('cat','dog','rabbit','fox'):
        for suffix in ('','-sleep'):recolor('v54-pet-'+k+suffix,'v58-pet-'+style+'-'+k+suffix,hue,'pet')

def canvas():return Image.new('RGBA',(128,128))
def save(im,k):im.save(P/('v58-'+k+'.webp'),quality=94)
def icon(k):
    im=canvas();d=ImageDraw.Draw(im);line='#876b59';gold='#f4d18d';cream='#f9e5c4';green='#7caa91';pink='#e8a4ab';blue='#85b4d0'
    if k=='butterfly':
        for sign in [-1,1]:
            d.ellipse((18 if sign<0 else 65,18,63 if sign<0 else 110,72),fill=blue,outline='#557e9b',width=3);d.ellipse((28 if sign<0 else 64,62,64 if sign<0 else 100,96),fill='#a9d7df',outline='#557e9b',width=3)
            d.ellipse((36 if sign<0 else 78,36,48 if sign<0 else 90,48),fill=cream)
        d.rounded_rectangle((59,32,69,91),radius=5,fill=line);d.line((63,37,51,20),fill=line,width=3);d.line((65,37,77,20),fill=line,width=3)
    elif k=='shell':
        d.pieslice((12,13,116,108),190,350,fill=pink,outline=line,width=3);d.polygon([(14,55),(114,55),(86,100),(42,100)],fill=pink,outline=line);d.ellipse((41,78,88,111),fill=cream,outline=line,width=3)
        for x in (25,42,64,86,103):d.line((64,94,x,53),fill='#f5cbd0',width=4)
        d.ellipse((50,71,78,99),fill='#fff2da',outline='#d4b6a5',width=2)
    elif k=='stone':
        d.polygon([(13,82),(30,35),(72,20),(106,48),(115,87),(78,108),(38,108)],fill='#9da9ae',outline='#627b80',width=4);d.polygon([(64,35),(69,55),(91,63),(70,69),(64,92),(57,71),(37,63),(57,56)],fill=gold)
    elif k=='flower':
        d.line((63,62,64,115),fill=green,width=7);d.ellipse((38,84,65,99),fill=green);d.ellipse((62,91,89,105),fill=green)
        for a in range(0,360,72):x=64+25*math.cos(math.radians(a));y=48+25*math.sin(math.radians(a));d.ellipse((x-17,y-17,x+17,y+17),fill=pink,outline='#c48590',width=2)
        d.ellipse((50,34,78,62),fill=gold)
    elif k=='leaf':
        for x,y in [(48,37),(80,37),(48,69),(80,69)]:d.ellipse((x-20,y-20,x+20,y+20),fill=green,outline='#567e65',width=3)
        d.line((64,60,58,110),fill='#567e65',width=6)
    elif k=='fish':
        d.rounded_rectangle((13,14,115,114),radius=12,fill=cream,outline=line,width=4);d.ellipse((28,43,85,83),fill=blue,outline='#537d94',width=3);d.polygon([(80,62),(105,42),(105,83)],fill=blue,outline='#537d94');d.ellipse((39,53,46,60),fill=line);d.arc((51,47,73,80),85,275,fill='#537d94',width=2)
    elif k.startswith('island-'):
        hue={'fern':green,'amber':gold,'moon':blue}[k.split('-')[1]];d.rounded_rectangle((14,14,114,114),radius=18,fill=cream,outline=line,width=4);d.ellipse((27,30,101,101),fill='#9bc5d3');d.ellipse((32,66,96,91),fill='#d8bd8a');d.polygon([(39,72),(60,38),(80,72)],fill=hue,outline=line);d.ellipse((78,35,89,46),fill=gold)
    elif k=='story':
        d.rounded_rectangle((15,28,113,105),radius=8,fill=line);d.polygon([(22,23),(62,32),(64,99),(22,91)],fill=cream);d.polygon([(64,32),(106,23),(106,91),(64,99)],fill='#f6d9af');
        for y in (43,55,67,79):d.line((30,y,54,y+5),fill='#bda381',width=3);d.line((74,y+5,98,y),fill='#bda381',width=3)
    elif k=='toy':
        pts=[(64+ (46 if i%2==0 else 22)*math.sin(i*math.pi/5),64-(46 if i%2==0 else 22)*math.cos(i*math.pi/5)) for i in range(10)];d.polygon(pts,fill=gold,outline=line,width=4);d.ellipse((48,49,55,56),fill=line);d.ellipse((73,49,80,56),fill=line);d.arc((53,55,75,73),0,180,fill=line,width=3)
    return im
for k in ['butterfly','shell','stone','flower','leaf','fish','island-fern','island-amber','island-moon','story','toy']:save(icon(k),k)
# Wall mounted, decorative, no collision footprint. Shelf has three visual cells.
im=Image.new('RGBA',(330,152));d=ImageDraw.Draw(im);d.rounded_rectangle((6,6,324,146),radius=13,fill='#a57e59',outline='#684b3b',width=5);d.rounded_rectangle((17,17,313,132),radius=7,fill='#ead8b7',outline='#d7b990',width=3)
for x in (116,214):d.rounded_rectangle((x-4,18,x+4,132),radius=3,fill='#a57e59')
d.rounded_rectangle((0,129,330,151),radius=5,fill='#8d6447',outline='#684b3b',width=3);save(im,'shelf')
