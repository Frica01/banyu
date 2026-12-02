"""Illustrative date previews from existing map art plus original decorative motifs.
The album uses untinted map crops and stored outfits, not a claimed screenshot.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance
import sys, math
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));from dates57 import SPOTS
p=ROOT/'static'/'art'/'v25'
def stamp(im,key,xy,size):
    a=Image.open(p/(key+'.webp')).convert('RGBA');box=a.getbbox();a=a.crop(box) if box else a;a.thumbnail(size,Image.Resampling.LANCZOS);im.alpha_composite(a,(int(xy[0]-a.width/2),int(xy[1]-a.height)))
def blend(im,color,amount):return Image.blend(im,Image.new('RGBA',im.size,color),amount)
for k,v in SPOTS.items():
    im=Image.open(p/(v['art']+'.webp')).convert('RGB');x,y=v['point'];cx=(x-(600-(685 if v['scene']=='home' else 500)))/(1370 if v['scene']=='home' else 1000)*im.width;cy=(y-(277-540 if v['scene']=='home' else 0))/(1080 if v['scene']=='home' else 600)*im.height
    width=im.width*.46;height=width*9/16;left=max(0,min(im.width-width,cx-width/2));top=max(0,min(im.height-height,cy-height*.60))
    base=im.crop((int(left),int(top),int(left+width),int(top+height))).resize((400,225),Image.Resampling.LANCZOS).convert('RGBA')
    base.convert('RGB').save(p/('v57-base-'+k+'.webp'),quality=85)
    im=base.copy()
    if k=='sunset':im=blend(im,(211,140,102,255),.24)
    if k=='stars':im=blend(im,(41,60,104,255),.52)
    d=ImageDraw.Draw(im,'RGBA')
    if k=='picnic':
        d.ellipse((119,124,286,205),fill=(38,60,46,43));d.rounded_rectangle((112,105,287,191),radius=14,fill=(194,137,142,255),outline=(242,220,187,255),width=2)
        for x in range(128,280,24):d.line((x,109,x,187),fill=(245,220,193,175),width=2)
        for y in range(122,190,22):d.line((116,y,283,y),fill=(245,220,193,175),width=2)
        d.ellipse((146,124,193,151),fill=(247,232,202,255));d.ellipse((158,129,182,144),fill=(212,164,103,255));d.rounded_rectangle((213,114,246,148),radius=6,fill=(178,132,90,255));d.arc((215,103,243,126),180,360,fill=(151,105,67,255),width=4)
        stamp(im,'v54-pet-cat',(278,183),(48,48))
    elif k=='garden':
        for j,key in enumerate(['daisy','rose','lavender','tulip','sunflower']):
            stamp(im,'v55-flower-'+key,(87+j*56,182-(j%2)*13),(62,88))
        for x,y in [(90,70),(258,92),(312,60)]:d.ellipse((x-5,y-4,x,y+4),fill=(243,211,149,220));d.ellipse((x,y-4,x+6,y+4),fill=(243,211,149,220))
    elif k=='stars':
        for x,y in [(61,44),(124,70),(177,31),(250,57),(315,32),(351,79)]:
            d.line((x-7,y,x+7,y),fill=(255,236,183,210),width=2);d.line((x,y-7,x,y+7),fill=(255,236,183,210),width=2);d.ellipse((x-2,y-2,x+2,y+2),fill=(255,248,208,255))
        d.rounded_rectangle((130,130,273,148),radius=5,fill=(158,123,84,255));d.rounded_rectangle((130,109,273,128),radius=5,fill=(184,148,104,255));d.rectangle((141,148,152,163),fill=(106,83,67,255));d.rectangle((251,148,262,163),fill=(106,83,67,255))
    elif k=='sunset':
        d.ellipse((290,22,350,82),fill=(245,188,111,180));d.ellipse((300,32,340,72),fill=(255,226,160,230));d.rounded_rectangle((115,143,286,174),radius=6,fill=(160,119,78,230));d.line((115,155,286,155),fill=(214,177,124,240),width=3)
        for x in (126,272):d.rounded_rectangle((x-5,120,x+5,141),radius=3,fill=(124,97,65,255));d.ellipse((x-7,111,x+7,125),fill=(255,220,147,235))
    else:
        for x,sign in [(143,-1),(240,1)]:
            tx=x+sign*46;d.line((x,161,tx,75),fill=(140,99,63,255),width=5);d.line((tx,75,tx+sign*27,176),fill=(252,238,205,235),width=2);d.ellipse((tx+sign*27-4,172,tx+sign*27+4,180),fill=(218,126,128,255));d.ellipse((tx+sign*27-17,175,tx+sign*27+17,184),outline=(241,240,212,200),width=2)
        stamp(im,'rc1-fish',(200,163),(43,43))
    im.convert('RGB').save(p/('v57-date-'+k+'.webp'),quality=90)
for i,key in enumerate(['warden','mystic','warden-alt','mystic-alt','warden-sailor','mystic-garden']):
    im=Image.open(p/('v51-pair-'+key+'.webp')).convert('RGBA');im=im.crop((0,672,224,896));box=im.getbbox();im=im.crop(box) if box else im;im.thumbnail((100,100),Image.Resampling.LANCZOS);im.save(p/('v57-look-'+str(i)+'.webp'),quality=90)
