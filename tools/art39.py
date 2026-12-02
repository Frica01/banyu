"""Original derivative art. Preserve the v25 art and all world-space collision geometry.
Run from any directory; requires Pillow, NumPy, OpenCV (art build only).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
import numpy as np
import cv2, random, math
P=Path(__file__).resolve().parents[1]/'static/art/v25'
def load(k):return Image.open(P/(k+'.webp')).convert('RGBA')
def save(im,k):im.save(P/(k+'.webp'),quality=93,method=4)
# Hand-marked weapon-only regions for the original idle and four-frame sheets.
# Where the staff crosses fabric, reconstruct the underlying fabric from neighboring pixels.
warden_idle=[[(0,310),(0,328),(18,320),(99,228),(115,211),(111,202),(104,201),(105,194),(86,179),(77,179),(78,187),(92,199),(87,209),(73,213),(0,301)]]
# Mystic staff masks: fully transparent parts above and below the grip; crossed fabric is inpainted.
mi_clear=[[(0,0),(77,0),(87,36),(65,77),(63,106),(71,145),(58,145),(43,118),(33,91),(0,94)]]
mi_fill=[[(65,161),(73,160),(89,226),(85,259),(77,258),(74,230)]]
# Per-frame local coordinates (not sheet-global).
mc=[(44,11,86,91,77),(46,11,94,95,83),(43,11,90,94,80),(39,10,88,95,76)]
# Blade polygons are fitted per source frame; frame 2 crosses the tunic and is repaired separately.
warden_walk=[[(18,192),(18,177),(52,131),(55,128),(49,125),(48,119),(58,117),(77,130),(77,143),(66,139),(60,137),(31,187)],[(33,194),(33,180),(58,129),(54,126),(50,125),(51,116),(70,116),(80,133),(78,138),(70,136),(48,183),(40,196)],[],[(33,194),(33,179),(58,129),(51,125),(49,120),(52,116),(70,116),(80,132),(78,139),(69,136),(48,183),(40,196)]]
def clean(im):
 a=np.array(im);n,labels,stats,_=cv2.connectedComponentsWithStats((a[:,:,3]>24).astype('uint8'),8)
 if n>1:
  biggest=1+np.argmax(stats[1:,4]);keep=(labels==biggest).astype('uint8');keep=cv2.dilate(keep,np.ones((3,3),np.uint8));a[:,:,3]*=keep
 return Image.fromarray(a)
def erase(im,polys):
 a=im.getchannel('A');d=ImageDraw.Draw(a)
 for poly in polys:d.polygon(poly,fill=0)
 im.putalpha(a);return im

def repair(im,polys):
 a=np.array(im);m=Image.new('L',im.size);d=ImageDraw.Draw(m)
 for p in polys:d.polygon(p,fill=255)
 mask=np.array(m);mask[a[:,:,3]<128]=0
 a[:,:,:3]=cv2.inpaint(a[:,:,:3].copy(),mask,3,cv2.INPAINT_TELEA)
 return Image.fromarray(a)
for key in ('warden','warden-alt','mystic','mystic-alt'):
 male=key.startswith('warden'); idle=load(key)
 idle=erase(idle,warden_idle if male else mi_clear)
 if not male:idle=repair(idle,mi_fill)
 save(clean(idle),'daily39-'+key)
 old=load(key+'-walk');new=Image.new('RGBA',old.size)
 for i in range(4):
  f=old.crop((i*224,0,(i+1)*224,224))
  if male:
   if i==2:
    f=repair(f,[[(94,129),(100,121),(109,122),(119,138),(146,166),(151,179),(143,175),(108,143),(95,141)]])
    f=erase(f,[[(146,173),(155,177),(155,187),(148,182)]])
   else:f=erase(f,[warden_walk[i]])
  else:
   l,t,r,b,g=mc[i]
   f=erase(f,[[(l-5,0),(r+5,0),(r+2,44),(g-3,62),(g+3,b),(g-7,b),(g-16,61),(l-4,57)]])
   f=repair(f,[[(g-6,b+9),(g+1,b+9),(g+9,157),(g+4,177),(g-2,160)]])
  new.alpha_composite(clean(f),(i*224,0))
 save(new,'daily39-'+key+'-walk')
# Ground rendering uses sampled painted terrain, multiscale shading, and soft textured roads.
source=load('court').convert('RGB')
W,H=2000,864
rng=np.random.default_rng(390)
def noise(w,h,low=20):
 a=rng.integers(0,256,(max(2,low*h//w),low),dtype=np.uint8)
 return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC),dtype=float)/255-.5

def texture(w,h,kind):
 # sample the existing painted grass, mirror tiles and blend low-frequency tonal changes.
 patch=source.crop((550,280,1250,860)).resize((w//2,h),Image.Resampling.LANCZOS)
 tile=Image.new('RGB',(w,h));tile.paste(patch,(0,0));tile.paste(ImageOps.mirror(patch),(w//2,0))
 a=np.array(tile,dtype=float);lum=a.mean(2,keepdims=True)
 if kind=='forest': a=a*.63+np.array([24,42,23]);a=a*.84+lum*.16
 elif kind=='mountain':a=lum*.64+np.array([40,45,49])+a*.13
 n=noise(w,h,12)*32+noise(w,h,55)*9
 a+=n[:,:,None];return Image.fromarray(np.uint8(np.clip(a,0,255)))

def road(im,paths,transform,width,kind):
 w,h=im.size; mask=Image.new('L',(w,h));d=ImageDraw.Draw(mask)
 for path in paths:
  pts=[transform(x,y) for x,y in path];d.line(pts,fill=255,width=width,joint='curve')
  for x,y in pts:d.ellipse((x-width/2,y-width/2,x+width/2,y+width/2),fill=255)
 m=np.asarray(mask.filter(ImageFilter.GaussianBlur(8)),dtype=float)/255
 n=noise(w,h,27);m=np.clip(m+n*.23*m*(1-m)*4,0,1)
 a=np.asarray(im,dtype=float);l=a.mean(2,keepdims=True)
 target=l*.72+np.array([76,53,22] if kind=='forest' else [88,76,56] if kind=='mountain' else [70,50,21]);target+=noise(w,h,95)[:,:,None]*10
 out=Image.fromarray(np.uint8(np.clip(a*(1-m[:,:,None]*.82)+target*m[:,:,None]*.82,0,255)))
 return out

def stamp(im,sprite,x,y,w,h,shadow=True):
 if shadow:
  layer=Image.new('RGBA',im.size);dr=ImageDraw.Draw(layer);dr.ellipse((x-w*.39,y-h*.13,x+w*.5,y+h*.04),fill=(15,29,20,100));im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(8)))
 spr=sprite.resize((int(w),int(h)),Image.Resampling.LANCZOS);im.alpha_composite(spr,(int(x-w/2),int(y-h)))

# New region backgrounds: decoration stays outside actual walkable bounds, roads join the actual gates.
for kind in ('forest','mountain'):
 im=texture(W,H,kind);transform=lambda x,y:((x-100)*2,y*1.44)
 paths=[[(245,505),(335,454),(438,401),(535,338),(600,300),(725,300),(840,280),(940,265)]]
 im=road(im,paths,transform,86,kind)
 a=np.asarray(im,dtype=float);yy,xx=np.mgrid[0:H,0:W];edge=np.maximum(np.maximum(0,(190-xx)/190),np.maximum(0,(xx-1810)/190));edge=np.maximum(edge,np.maximum(0,(245-yy)/245));edge=np.maximum(edge,np.maximum(0,(yy-785)/79));edge=np.clip(edge,0,1);a*=1-edge[:,:,None]*.28;im=Image.fromarray(np.uint8(np.clip(a,0,255))).convert('RGBA')
 rand=random.Random(392 if kind=='forest' else 393);grove=load('grove')
 if kind=='mountain':grove=ImageEnhance.Color(grove).enhance(.37);grove=ImageEnhance.Brightness(grove).enhance(.87)
 # Backdrop treeline; no new collision shapes or foreground occlusion in valid space.
 for x in range(115,1110,65):
  wx,wy=transform(x+rand.uniform(-15,15),rand.uniform(130,158));sz=rand.uniform(150,245);stamp(im,grove,wx,wy,sz,sz*.94)
 for x in (140,1055):
  for y in range(225,550,86):
   wx,wy=transform(x,y);sz=rand.uniform(112,155);stamp(im,grove,wx,wy,sz,sz*.92)
 # Vary surface with sparse leaf/pebble and floral details (non-blocking).
 d=ImageDraw.Draw(im,'RGBA')
 for i in range(920):
  x=rand.uniform(195,1005);y=rand.uniform(170,545);px,py=transform(x,y)
  if abs(y-(505-(x-245)*.345))<28:continue
  c=rand.choice([(221,207,136,150),(151,176,116,140),(226,222,190,140)] if kind=='forest' else [(160,160,139,140),(106,119,109,130),(202,194,170,135)])
  r=rand.uniform(1.0,3.0);d.ellipse((px-r,py-r*.6,px+r,py+r*.6),fill=c)
 save(im.convert('RGB'),'world39-'+kind)
# Home paths integrate with the existing landscape, not a replacement background.
w,h=source.size
tr=lambda x,y:((x+85)/1370*w,(y+263)/1080*h)
paths=[[(360,245),(360,310),(360,420)],[(360,310),(490,410),(550,350),(600,340),(690,340),(845,335),(910,335)],[(690,340),(850,270),(850,200)],[(845,335),(850,480)]]
save(road(source,paths,tr,45,'home'),'court39')
# Campfire artwork: detailed stone ring, shaded logs and layered flames.
import io, cairosvg
fire='''<svg xmlns="http://www.w3.org/2000/svg" width="180" height="160" viewBox="0 0 180 160"><defs><linearGradient id="rock" x2=".3" y2="1"><stop stop-color="#c7b9a1"/><stop offset="1" stop-color="#615e50"/></linearGradient><linearGradient id="wood" x2="0" y2="1"><stop stop-color="#bb895a"/><stop offset="1" stop-color="#593727"/></linearGradient><linearGradient id="flame" x2="0" y2="1"><stop stop-color="#ffe5a0"/><stop offset=".48" stop-color="#ffac4e"/><stop offset="1" stop-color="#df5b2d"/></linearGradient></defs><ellipse cx="90" cy="132" rx="66" ry="20" fill="#252719" opacity=".25"/><ellipse cx="90" cy="119" rx="47" ry="23" fill="#4b372b"/><g fill="url(#rock)" stroke="#746b57" stroke-width="1.5">'''
for i in range(10):
 a=math.tau*i/10;x=90+49*math.cos(a);y=119+24*math.sin(a);fire+=f'<path d="M{x-11} {y-4} l6 -7 13 1 5 7 -3 8 -15 2 -6 -7z"/>'
fire+='''</g><g stroke="#4d3224" stroke-width="1.4"><path d="M49 120L113 91 124 99 60 132Z" fill="url(#wood)"/><ellipse cx="55" cy="126" rx="7" ry="6" fill="#d5ac7a"/><path d="M119 119L65 94 54 102 108 132Z" fill="url(#wood)"/><ellipse cx="114" cy="125" rx="7" ry="6" fill="#d5ac7a"/></g><path d="M90 121C57 120 60 99 71 82C66 100 85 93 80 75C74 54 103 36 99 10C119 38 111 61 118 78C129 91 127 119 90 121Z" fill="url(#flame)"/><path d="M92 119C75 120 77 104 87 91C92 80 87 68 100 55C95 80 116 98 102 113Z" fill="#fff0a4"/><path d="M91 117C86 111 89 104 95 95C94 107 104 112 97 117Z" fill="#fffbe4"/></svg>'''
save(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=fire.encode()))).convert('RGBA'),'campfire39')
