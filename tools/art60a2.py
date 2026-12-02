"""Generate layered room finishes and directional furniture sprites (Pillow)."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
import numpy as np
ROOT=Path(__file__).resolve().parents[1]/'static/art/v25'
base=Image.open(ROOT/'rc7-rc2-interior.webp').convert('RGBA')
W,H=base.size
# masks from normalized coordinates of the existing room texture
regions={'wall':[[(136,63),(189,63),(189,111),(136,111)],[(292,63),(308,63),(308,111),(292,111)],[(317,63),(328,63),(328,111),(317,111)],[(342,63),(368,63),(368,111),(342,111)],[(431,63),(456,63),(456,111),(431,111)],[(474,63),(484,63),(484,111),(474,111)],[(493,63),(508,63),(508,111),(493,111)],[(612,63),(664,63),(664,111),(612,111)]], 'floor':[[(129,124),(672,124),(688,309),(112,309)]], 'curtain':[[(193,64),(208,64),(207,100),(189,100)],[(272,64),(287,64),(291,100),(274,100)],[(512,64),(528,64),(526,100),(508,100)],[(592,64),(608,64),(612,100),(594,100)]]}
palettes={'wall':{'cream':('#aa987e','#fff1d8'),'sage':('#849b82','#d5e2c7'),'rose':('#b3898b','#f4d8d4')},'floor':{'oak':('#8d6244','#edd3a4'),'white':('#a7a09a','#fff4df'),'walnut':('#64432f','#c5a078')},'curtain':{'linen':('#ad9678','#f8e9cb'),'ocean':('#668d93','#b8d7dd'),'rose':('#ab7e86','#f1cad0')}}
for part,choices in palettes.items():
    mask=Image.new('L',base.size);d=ImageDraw.Draw(mask)
    for poly in regions[part]:d.polygon([(round(x*W/800),round(y*H/345.6)) for x,y in poly],fill=255)
    if part=='wall':
        # All plaster pixels, not rectangular stickers. Exclude the fixed picture,
        # windows and sconces, keeping their original themed art intact.
        mask=Image.new('L',base.size);d=ImageDraw.Draw(mask)
        def rect(coords,fill):d.rectangle(tuple(round(v*W/800) for v in coords),fill=fill)
        rect((136,63,664,111),255)
        for coords in ((369,66,431,106),(309,63,316,111),(485,63,492,111)):rect(coords,0)
        a=np.asarray(base).astype('int16');m=np.asarray(mask).copy();m[(a[:,:,0]<215)|(a[:,:,1]<205)|(a[:,:,2]<170)|(a[:,:,0]-a[:,:,1]>35)|(a[:,:,1]-a[:,:,2]<10)]=0;mask=Image.fromarray(m)
    if part=='curtain':
        a=np.asarray(base).astype('int16');m=np.asarray(mask).copy();m[(a[:,:,1]-a[:,:,0]<8)|(a[:,:,1]-a[:,:,2]<5)]=0;mask=Image.fromarray(m)
    for name,(dark,light) in choices.items():
        layer=ImageOps.colorize(ImageOps.grayscale(base),dark,light).convert('RGBA');layer.putalpha(mask);layer.save(ROOT/f'v60-finish-{part}-{name}.webp',quality=91,method=6)
# Procedural 2.5D props: draw visible faces in painter order, not rotated flat images.
styles={'classic':('#c5a17b','#f0dfc0','#96aaa0'),'rose':('#c5a0a1','#f3d4d4','#ca8c98'),'ocean':('#96aaa9','#e0ecdf','#81a5ac'),'oak':('#ab8057','#f4e4c5','#b1a16f')}
new=['doublebed','nightstand','dresser','sideboard'];rot=['rug','bed','sofa','table',*new]
def shade(c,m):return tuple(max(0,min(255,round(int(c[i:i+2],16)*m))) for i in (1,3,5))
def make(item,style,side):
    wood,cloth,accent=styles[style];im=Image.new('RGBA',(480,400));d=ImageDraw.Draw(im)
    def pt(x,y,z):
        if side:x,y=-y,x
        return (240+x*1.15-y*.8,305+x*.22+y*.46-z*1.05)
    def face(points,c):
        ps=[pt(*v) for v in points];d.polygon(ps,fill=c);d.line(ps+[ps[0]],fill='#796456',width=3,joint='curve')
    def box(x,y,z,w,l,h,c):
        a,b,cx,dd=(x,y,z),(x+w,y,z),(x+w,y+l,z),(x,y+l,z)
        A,B,C,D=[(i,j,k+h) for i,j,k in (a,b,cx,dd)]
        if side:face([a,dd,D,A],shade(c,.78))
        else:face([b,cx,C,B],shade(c,.78))
        face([dd,cx,C,D],shade(c,.9));face([A,B,C,D],c)
    if item=='rug':
        box(-100,-56,0,200,112,2,cloth);box(-88,-44,2,176,88,1,accent);box(-77,-33,3,154,66,1,cloth)
    elif item in ('bed','doublebed'):
        w=150 if item=='doublebed' else 110;box(-w/2,-95,0,w,180,24,wood);box(-w/2,-95,24,w,180,20,cloth)
        box(-w/2,-102,24,w,10,75,wood)
        box(-w/2+4,-45,44,w-8,125,10,accent)
        for xx in ([-w/2+8,5] if item=='doublebed' else [-w/2+10]):box(xx,-83,44,w/2-13 if item=='doublebed' else w-20,35,9,'#fff1df')
        box(-w/2+4,62,54,w-8,13,3,cloth)
    elif item=='sofa':
        box(-98,-50,0,196,100,22,wood);box(-94,-45,22,188,88,22,cloth);box(-98,-55,22,196,18,70,accent)
        for xx in (-98,78):box(xx,-37,22,20,78,40,accent)
        for xx in (-68,4):box(xx,-33,44,64,65,7,cloth)
    elif item=='table':
        for xx in (-70,55):
            for yy in (-42,29):box(xx,yy,0,15,15,65,wood)
        box(-85,-55,65,170,110,12,wood);box(-34,-24,77,68,48,2,cloth);box(-12,-10,79,24,20,10,accent)
    else:
        w,l,h={'nightstand':(74,55,68),'dresser':(126,54,63),'sideboard':(170,60,76)}[item]
        box(-w/2,-l/2,0,w,l,h,wood);box(-w/2-4,-l/2-3,h,w+8,l+6,7,cloth)
        # Drawer fronts on the facing visible surface.
        for z in (12,35):
            face([(-w/2+5,l/2+.1,z),(w/2-5,l/2+.1,z),(w/2-5,l/2+.1,z+17),(-w/2+5,l/2+.1,z+17)],shade(wood,1.08));a,b=pt(-7,l/2+1,z+9),pt(7,l/2+1,z+9);d.line([a,b],fill='#81654e',width=5)
        if item=='dresser':box(-40,-l/2, h+7,80,8,85,wood);face([(-33,-l/2+9,h+17),(33,-l/2+9,h+17),(33,-l/2+9,h+81),(-33,-l/2+9,h+81)],'#c9e0df')
        elif item=='sideboard':box(-51,-10,h+7,25,24,22,accent);box(12,-4,h+7,32,18,6,cloth)
        else:box(-11,-8,h+7,22,22,12,accent)
    # Preserve the bottom-center anchor using a symmetric horizontal crop.
    bb=im.getbbox();half=max(240-bb[0],bb[2]-240)+5;im=im.crop((240-half,max(0,bb[1]-5),240+half,bb[3]+5));return im
for item in rot:
    for style in styles:
        for side in (False,True):
            if not side and item not in new and style!='oak':continue
            name=f'v60-{style}-{item}'+('-side' if side else '')
            im=make(item,style,side);im.save(ROOT/(name+'.webp'),quality=92,method=6)
            if not side and style=='classic' and item in new:im.save(ROOT/f'rc1-{item}.webp',quality=92,method=6)
# oak palette for non-rotatable existing furniture
for item in ('plant','lamp','hearth','bookshelf'):
    src=Image.open(ROOT/f'rc1-{item}.webp').convert('RGBA');tint=ImageOps.colorize(ImageOps.grayscale(src),'#624631','#f6dfb9').convert('RGBA');tint.putalpha(src.getchannel('A'));Image.blend(src,tint,.45).save(ROOT/f'v60-oak-{item}.webp',quality=91,method=6)
