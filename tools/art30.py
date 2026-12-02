"""Deterministic derivative assets for 3.0. Source: bundled original v25 art."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps, ImageEnhance, ImageFilter
import math, io
import cairosvg
P=Path(__file__).resolve().parents[1]/'static/art/v25'
def save(im,name):im.save(P/(name+'.webp'),quality=92,method=4)
def svg(body,w=64,h=64):
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'.encode()))).convert('RGBA')
# Replace the blade on the existing alternative warden; preserve the arm and body.
base=Image.open(P/'warden-alt.webp').convert('RGBA'); mask=base.getchannel('A'); d=ImageDraw.Draw(mask);d.polygon([(0,220),(76,170),(94,177),(117,219),(108,244),(37,340),(0,345)],fill=0);base.putalpha(mask)
# Curved wooden bow, string, leather grip and arrow; artwork is local original vector.
bow=svg('<path d="M80 7 Q12 58 35 131 Q48 171 16 206" stroke="#33251d" stroke-width="11" fill="none" stroke-linecap="round"/><path d="M80 7 Q12 58 35 131 Q48 171 16 206" stroke="#b47c43" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M80 7 L16 206" stroke="#eeddb2" stroke-width="2"/><path d="M27 100 L38 119" stroke="#634b34" stroke-width="10"/><path d="M24 112 L105 100" stroke="#b99563" stroke-width="3"/><path d="M105 100 l-14 -5 2 11z" fill="#dce6d5"/><path d="M25 112 l-12 -8 3 11 -2 8z" fill="#c7c5aa"/>',112,214)
# Grip near original sword hand.
base.alpha_composite(bow,(59,76));save(base,'ranger30')
# Four pose frames derived from the same bow silhouette (not a hand-animated gait).
sheet=Image.new('RGBA',(896,224));
for i,(ang,dy) in enumerate([(2,0),(-2,3),(-3,0),(1,3)]):
    x=base.rotate(ang,Image.Resampling.BICUBIC,expand=True);x.thumbnail((210,210));sheet.alpha_composite(x,(i*224+(224-x.width)//2,219-x.height-dy))
save(sheet,'ranger30-walk')
roles={'vanguard':'warden','ranger':'ranger30','arcanist':'mystic','support':'mystic-alt'}
for role,k in roles.items():
    im=Image.open(P/(k+'.webp')).convert('RGBA'); crop=im.crop((int(im.width*.37),0,int(im.width*.85),int(im.height*.39)));save(ImageOps.fit(crop,(96,96)), 'portrait-'+role)
# Room-specific floor inlays with perspective-matched geometry. The source walls remain.
source=Image.open(P/'ruins.webp').convert('RGB'); w,h=source.size
for kind,color,accent in [('fight',(43,84,101),(156,205,222)),('elite',(106,61,36),(234,180,106)),('rest',(34,95,67),(147,231,179)),('boss',(77,36,74),(228,143,183))]:
    im=Image.blend(source,ImageOps.colorize(ImageOps.grayscale(source),tuple(int(c*.28) for c in color),tuple(min(255,int(c*1.1+130)) for c in color)),.23).convert('RGBA')
    overlay=Image.new('RGBA',im.size);d=ImageDraw.Draw(overlay);cx,cy=w/2,h*.54
    def ellipse(x,y,rx,ry,fill=None,outline=None,width=1):d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=fill,outline=outline,width=width)
    if kind=='elite':
        for x in [w*.34,w*.66]:
            d.polygon([(x-61,250),(x+61,250),(x+110,850),(x-110,850)],fill=(*color,50));d.line([(x-61,250),(x-110,850)],fill=(*accent,115),width=3);d.line([(x+61,250),(x+110,850)],fill=(*accent,115),width=3)
    elif kind=='rest':
        ellipse(cx,cy,235,150,(*color,105),(*accent,150),4);ellipse(cx,cy,204,128,None,(*accent,125),2)
        for i in range(12):
            a=i*math.tau/12;x=cx+180*math.cos(a);y=cy+110*math.sin(a);d.polygon([(x,y-10),(x+7,y),(x,y+10),(x-7,y)],fill=(*accent,140))
    elif kind=='boss':
        for r in [160,260,315]:ellipse(cx,cy,r,r*.65,None,(*accent,135),4)
        pts=[(cx+290*math.cos(i*math.tau/6),cy+188*math.sin(i*math.tau/6)) for i in range(6)]
        for i in range(6):d.line([pts[i],pts[(i+2)%6]],fill=(*accent,115),width=4)
    else:
        for x in [w*.31,w*.69]:d.line([(x,310),(x,810)],fill=(*accent,90),width=3)
    im.alpha_composite(overlay);save(im.convert('RGB'),'room-'+kind)
# Original skill glyphs; use distinct action icons and role colors.
shapes={
'sword':'<path d="M15 48 L43 13 L52 9 L49 20 L23 53Z" fill="#fff0cc"/><path d="M12 39 L29 54 M14 51 L8 57" stroke="#d1a46e" stroke-width="5" stroke-linecap="round"/>',
'bow':'<path d="M14 12 Q56 29 14 53 M14 12 V53 M8 32 H53 M53 32 L44 26 M53 32 L44 38" fill="none" stroke="#edf5d2" stroke-width="4" stroke-linecap="round"/>',
'orb':'<circle cx="34" cy="29" r="14" fill="#bde9ff"/><path d="M9 53 Q16 25 32 20 M16 57 Q34 52 49 38" fill="none" stroke="#faf6dc" stroke-width="4"/>',
'heal':'<path d="M26 12 H38 V25 H51 V37 H38 V51 H26 V37 H13 V25 H26Z" fill="#d5ffdc"/>',
'guard':'<path d="M32 9 L51 17 V33 Q48 46 32 55 Q16 46 13 33 V17Z" fill="#86d4d5" stroke="#dff8d8" stroke-width="3"/><path d="M32 16 V46" stroke="#eafff1" stroke-width="3"/>',
'flame':'<path d="M33 7 Q49 24 45 32 Q52 26 55 37 Q54 55 32 57 Q11 54 11 38 Q12 25 25 18 Q21 34 30 32 Q38 23 33 7Z" fill="#ffd09a"/><path d="M32 34 Q43 43 32 54 Q20 46 32 34Z" fill="#fff6ca"/>',
'ice':'<path d="M32 8 V56 M11 20 L53 44 M11 44 L53 20 M24 14 L32 23 L40 14 M24 50 L32 41 L40 50" stroke="#e1f8ff" stroke-width="4" fill="none" stroke-linecap="round"/>',
'light':'<path d="M34 6 L14 35 H29 L25 58 L52 25 H36 L44 6Z" fill="#fff2b3"/>',
'wind':'<path d="M9 21 H44 Q56 21 50 11 M8 32 H54 M9 43 H38 Q49 43 45 54" stroke="#e8f4d3" stroke-width="4" fill="none" stroke-linecap="round"/>',
'burst':'<path d="M32 5 L39 22 L57 17 L47 33 L59 48 L39 44 L32 60 L25 44 L5 48 L17 33 L7 17 L25 22Z" fill="#ffe1a2"/>',
'armor':'<path d="M20 12 L12 20 L16 34 L23 30 V53 H41 V30 L48 34 L52 20 L44 12 L38 19 H26Z" fill="#b8cfe0" stroke="#e5f1ef" stroke-width="2"/>',
'charm':'<path d="M32 7 L49 22 L45 43 L32 57 L19 43 L15 22Z" fill="#b5a0e6" stroke="#eee4ff" stroke-width="3"/><path d="M32 7 V57 M15 22 H49" stroke="#f0dcff" stroke-width="2"/>',
'arrow':'<path d="M10 50 L52 12 M52 12 L35 15 M52 12 L49 29 M10 50 L11 37 M10 50 L24 49" stroke="#f3e7c9" stroke-width="4" fill="none" stroke-linecap="round"/>',
}
sets={'vanguard':['sword','burst','arrow','guard','light','wind'],'ranger':['bow','burst','wind','arrow','light','wind'],'arcanist':['orb','flame','ice','light','burst','wind'],'support':['orb','heal','guard','light','burst','wind']}
colors={'vanguard':'#6b4938','ranger':'#3e624c','arcanist':'#4a487e','support':'#285e60'}
def icon(name,glyph,color):save(svg(f'<defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="{color}"/><stop offset="1" stop-color="#14262c"/></linearGradient></defs><rect x="2" y="2" width="60" height="60" rx="11" fill="url(#bg)" stroke="#c0ad80" stroke-width="2"/>{shapes[glyph]}'),name)
for r,items in sets.items():
    for a,g in zip(['attack','skill','skill2','skill3','ultimate','dash'],items):icon('skill-'+r+'-'+a,g,colors[r])
for a,g in [('weapon','sword'),('armor','armor'),('charm','charm')]:icon('item-'+a,g,'#3b5159')
