"""Resident profile cards, composed from the existing unified character art."""
from pathlib import Path
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[1]/'static/art/v25'
styles={'walker':('mystic',(187,204,173),(120,151,120)),'guide':('warden-alt',(188,206,199),(102,145,143)),'smith':('warden',(222,189,150),(170,125,89)),'vendor':('mystic-alt',(225,208,167),(158,156,99)),'fisher':('warden-sailor',(185,211,211),(104,159,163))}
for key,(asset,bg,accent) in styles.items():
    im=Image.new('RGBA',(240,270));d=ImageDraw.Draw(im)
    d.rounded_rectangle((5,5,235,265),radius=26,fill=bg+(255,),outline=accent+(255,),width=3)
    d.ellipse((25,20,215,210),fill=tuple(min(255,x+20) for x in bg)+(255,))
    for j in range(10):
        x=17+(j*67)%205;y=20+(j*43)%210
        d.ellipse((x,y,x+4,y+4),fill=accent+(120,))
    sprite=Image.open(ROOT/f'rc8-idle-{asset}.webp').convert('RGBA');box=sprite.getbbox();sprite=sprite.crop((max(0,box[0]-4),box[1],min(sprite.width,box[2]+4),min(box[3],box[1]+145)));sprite.thumbnail((201,216),Image.Resampling.LANCZOS);sprite=sprite.resize((round(sprite.width*216/sprite.height),216),Image.Resampling.LANCZOS)
    im.alpha_composite(sprite,((240-sprite.width)//2,41));d=ImageDraw.Draw(im);d.rounded_rectangle((15,232,225,255),radius=10,fill=accent+(255,));d.line((30,244,210,244),fill=tuple(min(255,x+42) for x in accent)+(255,),width=2)
    im.save(ROOT/f'v52-npc-{key}.webp',quality=91)
