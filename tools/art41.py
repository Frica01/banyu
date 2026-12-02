from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from pathlib import Path
import random
root=Path(__file__).resolve().parents[1]/'static/art/v25'
im=Image.open(root/'room-rest.webp').convert('RGB').resize((1600,691),Image.Resampling.LANCZOS)
im=ImageEnhance.Color(im).enhance(.72);im=Image.blend(im,Image.new('RGB',im.size,(31,52,65)),.28).convert('RGBA')
# Layer translucent mineral glows along non-walkable edges; preserve existing wall/floor detail.
r=random.Random(41); glow=Image.new('RGBA',im.size);g=ImageDraw.Draw(glow)
for i in range(38):
 x=r.randrange(40,1560);y=r.choice([r.randrange(20,95),r.randrange(620,680)]);w=r.randrange(9,24);h=r.randrange(13,40);g.ellipse((x-w*2,y-h,x+w*2,y+h),fill=(99,206,197,65))
im=Image.alpha_composite(im,glow.filter(ImageFilter.GaussianBlur(16)));d=ImageDraw.Draw(im)
r=random.Random(41)
for i in range(38):
 x=r.randrange(40,1560);y=r.choice([r.randrange(20,95),r.randrange(620,680)]);w=r.randrange(9,24);h=r.randrange(13,40);d.polygon([(x-w//2,y),(x-w//3,y-h//2),(x,y-h),(x+w//3,y-h//2),(x+w//2,y)],fill=(69,132,135,255));d.polygon([(x,y-h),(x+w//3,y-h//2),(x+w//2,y),(x,y)],fill=(144,219,207,255))
im.convert('RGB').save(root/'cave41.webp',quality=88)
