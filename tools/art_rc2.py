"""Deterministic offline terrain/material pass. No runtime dependencies added."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt, gaussian_filter
ROOT=Path(__file__).resolve().parents[1]/'static/art/v25'
rng=np.random.default_rng(492)
def noise(w,h,scale):
    small=rng.normal(0,1,(max(2,h//scale),max(2,w//scale))).astype('float32')
    return np.asarray(Image.fromarray(small).resize((w,h),Image.Resampling.BICUBIC))
def save(im,name):im.save(ROOT/f'rc2-{name}.webp',quality=91,method=6)
def material(name,kind):
    im=Image.open(ROOT/f'{name}.webp').convert('RGBA'); a=np.array(im).astype('float32'); h,w=a.shape[:2]; y,x=np.mgrid[:h,:w];r,g,b=a[:,:,:3].transpose(2,0,1)
    n=noise(w,h,110)*5+noise(w,h,28)*3+noise(w,h,7)*1.8+rng.normal(0,.8,(h,w))
    if kind=='town':
        water=(b>r+15)&(g>r+15); land=~water; green=(g>r+7)&(g>b+10)&land; sand=(r>g+6)&(g>b+8)&land
        # Soft shore foam and tidal depth, with all original path and farm coordinates intact.
        dist=distance_transform_edt(water);edge=np.exp(-dist/13)*water; foam=np.exp(-((dist-5)/3)**2)*water
        a[:,:,:3]+=n[:,:,None]*np.where(water,.55,1.4)[:,:,None]
        a[:,:,:3]+=edge[:,:,None]*np.array([10,28,22])+foam[:,:,None]*np.array([24,31,22])
        a[:,:,:3]+=green[:,:,None]*np.array([-8,5,-7]);a[:,:,:3]+=sand[:,:,None]*np.array([3,0,-4])
        # Contact light from the top-left, extracted from original masonry seams.
        lum=(r+g+b)/3; dy,dx=np.gradient(gaussian_filter(lum,1.1)); shade=np.clip((dx+dy)*.65,-11,11)*land
        a[:,:,:3]+=shade[:,:,None]
        out=Image.fromarray(np.uint8(np.clip(a,0,255))); d=ImageDraw.Draw(out,'RGBA')
        # Grass tufts and tiny shore stones, never added on walkable masonry or crops.
        for i in range(650):
            px=int(rng.integers(15,w-15));py=int(rng.integers(15,h-15))
            if green[py,px]:
                col=tuple(np.uint8(np.clip(a[py,px,:3]+[-16,-10,-16],0,255)))+(150,)
                for j in range(3):d.line((px+j*2-2,py,px+j*3-4,py-int(rng.integers(3,9))),fill=col,width=2)
            elif water[py,px] and i%4==0:
                d.line((px,py,px+int(rng.integers(5,20)),py-1),fill=(158,208,194,45),width=1)
        # Broken, irregular pebble border; small accents rather than a continuous bright outline.
        shore=distance_transform_edt(land);candidates=np.argwhere(land & (shore>=9) & (shore<=16))
        for py,px in candidates[rng.choice(len(candidates),min(135,len(candidates)),replace=False)]:
            rr=int(rng.integers(3,8));d.ellipse((px-rr,py-rr//2,px+rr,py+rr//2),fill=(111,123,106,150));d.line((px-rr+2,py-rr//2,px+rr-2,py-rr//2),fill=(194,189,152,170),width=2)
        # Fade only the surrounding sea at the texture edges; no land or interactive pixels fade.
        a=np.array(out);margin=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y));a[:,:,3]=np.where(water,np.uint8(np.clip(margin/72,0,1)*255),255)
        save(Image.fromarray(a),'town');return
    # The forest and mountain retain the original painted landscape. Refine path margins and ground-cover, not new collision objects.
    a[:,:,:3]+=n[:,:,None]*.7
    out=Image.fromarray(np.uint8(np.clip(a,0,255)));d=ImageDraw.Draw(out,'RGBA')
    green=(g>r-9)&(g>b+18)&(r<185)&(g<195)
    for i in range(1200):
        px=int(rng.integers(20,w-20));py=int(rng.integers(h//4,h-15))
        if not green[py,px]:continue
        c=tuple(np.uint8(np.clip(a[py,px,:3]+[-17,-8,-14],0,255)))+(135,)
        for j in range(3):d.line((px+j*2-2,py,px+j*3-4,py-int(rng.integers(2,7))),fill=c,width=1)
    save(out.convert('RGB'),kind)

def interior():
    im=Image.open(ROOT/'cottage-interior31.webp').convert('RGBA');w,h=im.size;a=np.array(im).astype('float32');yy,xx=np.mgrid[:h,:w];r,g,b=a[:,:,:3].transpose(2,0,1)
    # Keep the original wall/floor silhouette and all gameplay coordinates. Add a material/light pass on existing surfaces.
    floor=(yy>320)&(yy<775)&(r>g+12)&(g>b+12)&(a[:,:,3]>245)
    wall=(yy<330)&(r>g+6)&(g>b+5)&(a[:,:,3]>245)
    n=noise(w,h,85)*3+noise(w,h,18)*2+noise(w,h,4)*.8
    grain=noise(w,h,10)*1.8+np.sin(yy*.6+noise(w,h,120)*3)*1.2
    light=(np.exp(-((xx-610)/300)**2-((yy-430)/260)**2)+np.exp(-((xx-1430)/285)**2-((yy-450)/300)**2))*15
    a[:,:,:3]+=((n+grain)*floor+n*wall+light*floor)[:,:,None]
    a[:,:,:3]+=floor[:,:,None]*np.array([5,2,-1]);a[:,:,:3]+=wall[:,:,None]*np.array([15,17,19]);
    # soft depth along wall base, side edges and near doorway
    occlusion=np.exp(-((yy-332)/30)**2)*floor*17+(np.exp(-((xx-385)/55)**2)+np.exp(-((xx-1620)/55)**2))*floor*10
    a[:,:,:3]-=occlusion[:,:,None]
    out=Image.fromarray(np.uint8(np.clip(a,0,255))); overlay=Image.new('RGBA',(w,h));d=ImageDraw.Draw(overlay)
    # Window casings, shelves, curtains and soft window panes on existing openings.
    for cx in (585,1415):
        d.rounded_rectangle((cx-104,174,cx+104,315),radius=7,fill=(105,78,58,255));d.rounded_rectangle((cx-91,184,cx+91,299),radius=4,fill=(156,193,191,255))
        for k in range(110):
            q=k/110;d.line((cx-89,186+k,cx+89,186+k),fill=(int(184-52*q),int(216-35*q),int(211-45*q),255),width=1)
        d.polygon([(cx-90,272),(cx-50,240),(cx-8,270),(cx+35,245),(cx+90,270),(cx+90,298),(cx-90,298)],fill=(94,133,104,255))
        d.line((cx,185,cx,300),fill=(114,85,60,255),width=9);d.line((cx-90,244,cx+90,244),fill=(114,85,60,255),width=8)
        d.rounded_rectangle((cx-108,301,cx+108,317),radius=5,fill=(160,115,74,255));d.line((cx-104,302,cx+104,302),fill=(214,171,113,255),width=3)
        for s in (-1,1):
            e=cx+s*96;d.polygon([(e-20,174),(e+20,174),(e+12,278),(e+25,296),(e-25,296),(e-12,278)],fill=(205,197,165,255));d.line((e-7,180,e-4,278),fill=(170,167,141,255),width=3);d.line((e-14,278,e+14,278),fill=(118,140,119,255),width=5)
        d.line((cx-112,170,cx+112,170),fill=(110,86,63,255),width=7)
    # Wall lanterns and warm fireplace stone trim.
    for cx in (780,1220):
        d.rounded_rectangle((cx-13,214,cx+13,249),radius=5,fill=(116,87,60,255));d.rounded_rectangle((cx-8,219,cx+8,242),radius=3,fill=(255,212,129,255));d.line((cx,216,cx,245),fill=(163,112,68,255),width=3)
    # Floorboards remain exactly in place; additional soft sunlight is baked below furniture.
    out=Image.alpha_composite(out,overlay); rays=Image.new('RGBA',(w,h));rd=ImageDraw.Draw(rays)
    for cx in (585,1415):
        rd.polygon([(cx-60,330),(cx+60,330),(cx+170,565),(cx-15,565)],fill=(255,237,185,23))
        rd.line((cx,333,cx+77,565),fill=(103,93,70,10),width=6)
    rays=rays.filter(ImageFilter.GaussianBlur(15));out=Image.alpha_composite(out,rays);save(out,'interior')

if __name__=='__main__':
    interior();material('town32','town');material('world39-forest','forest');material('world39-mountain','mountain')
