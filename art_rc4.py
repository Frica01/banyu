"""Original rounded coastal scenery. Stable foot anchors; gameplay geometry unchanged."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
ROOT=Path(__file__).resolve().parents[1]/'static/art/v25'
S=2; W=360; H=370

def canvas(): return Image.new('RGBA',(W*S,H*S))
def shade(im,shape,coords,top,bot):
    m=Image.new('L',im.size);d=ImageDraw.Draw(m)
    if shape=='poly':d.polygon([(int(x*S),int(y*S)) for x,y in coords],fill=255)
    else:d.ellipse(tuple(int(v*S) for v in coords),fill=255)
    a,b,c,e=m.getbbox(); yy,xx=np.mgrid[b:e,a:c];t=(.82*(yy-b)/max(1,e-b-1)+.18*(xx-a)/max(1,c-a-1))[...,None];rgb=np.uint8(np.array(top)*(1-t)+np.array(bot)*t);layer=Image.fromarray(rgb).convert('RGBA');layer.putalpha(m.crop((a,b,c,e)));im.alpha_composite(layer,(a,b))
def poly(im,pts,a,b):shade(im,'poly',pts,a,b)
def oval(im,box,a,b):shade(im,'oval',box,a,b)
def line(im,pts,c,w=2):ImageDraw.Draw(im).line([(int(x*S),int(y*S)) for x,y in pts],fill=c,width=int(w*S),joint='curve')
def rect(im,box,r,c):ImageDraw.Draw(im).rounded_rectangle(tuple(int(x*S) for x in box),r*S,fill=c)
def save(im,key):im.resize((W,H),Image.Resampling.LANCZOS).save(ROOT/f'rc4-{key}.webp',lossless=True,method=5)

def house(key,roof,roofdark,wall,accent):
    im=canvas()
    # Footprint, right wall and main facade; walls meet the same baseline.
    poly(im,[(42,300),(250,300),(322,268),(322,163),(250,195),(42,195)],(146,131,100),(92,117,109))
    poly(im,[(47,163),(248,163),(248,333),(47,333)],wall,(188,169,137))
    poly(im,[(248,163),(316,125),(316,298),(248,333)],(192,186,155),(118,151,139))
    # Roof silhouette, projecting eaves and side pitch.
    poly(im,[(22,178),(137,62),(268,173),(252,195),(38,195)],roof,roofdark)
    poly(im,[(137,62),(218,23),(337,139),(268,173)],tuple(min(255,x+20) for x in roof),roofdark)
    poly(im,[(268,173),(337,139),(320,158),(252,195)],roofdark,(71,103,104))
    line(im,[(22,178),(137,62),(218,23)],(249,230,179),5)
    for y in [112,136,161,185]:
        left=137-(y-62)*.99;right=137+(y-62)*1.1
        line(im,[(max(29,left),y),(min(260,right),y)],roofdark,3)
    for i in range(4):
        x=163+i*18;line(im,[(x,50-i*9),(min(330,x+99),151-i*7)],roofdark,2)
    # Door and two windows with rounded frames, warm reflected light.
    rect(im,(113,236,177,333),24,(106,101,83));rect(im,(120,242,170,333),20,accent);line(im,[(145,251),(145,328)],(119,108,85),2);oval(im,(157,285,164,292),(245,223,150),(168,129,77))
    for x in [60,184]:
        rect(im,(x,218,x+44,274),9,(105,119,109));rect(im,(x+5,223,x+39,269),6,(181,218,208));line(im,[(x+22,225),(x+22,268)],(249,240,207),4);line(im,[(x+7,247),(x+37,247)],(249,240,207),4);rect(im,(x-3,273,x+47,281),3,(151,109,80))
    rect(im,(268,201,301,249),6,(102,127,117));rect(im,(272,205,297,244),4,(153,197,184));line(im,[(285,205),(285,244)],(235,230,191),3)
    poly(im,[(106,333),(183,333),(194,344),(94,344)],(218,204,174),(150,160,143))
    # Chimney and small planted flowers.
    poly(im,[(233,72),(251,62),(251,110),(233,120)],(181,167,139),(118,130,120));poly(im,[(218,69),(233,72),(233,120),(218,116)],(227,205,167),(164,145,111));rect(im,(215,65,251,76),4,(109,127,113))
    for x in (64,80,213,228):
        oval(im,(x-10,311,x+10,331),(152,188,133),(78,125,111));oval(im,(x-5,309,x+5,319),(248,218,166),(219,163,117))
    save(im,key)

def grove():
    im=canvas()
    # Soft clumped canopies, readable at mobile sprite scale.
    for cx,cy,r in [(90,173,63),(257,162,70),(180,119,95)]:
        poly(im,[(cx-13,cy+18),(cx+12,cy+18),(cx+13,336),(cx-14,344)],(167,130,91),(103,104,83))
        line(im,[(cx,cy+65),(cx-25,cy+23)],(130,107,76),8)
        oval(im,(cx-r,cy-r,cx+r,cy+r),(161,195,133),(67,129,110))
        oval(im,(cx-r*.86,cy-r*.9,cx+r*.25,cy+r*.2),(192,213,151),(107,160,120))
        oval(im,(cx-r*.05,cy-r*.75,cx+r*.78,cy+r*.45),(164,200,133),(87,144,113))
        oval(im,(cx-r*.75,cy+r*.05,cx+r*.65,cy+r*.83),(141,183,125),(65,124,108))
        for dx,dy in [(-.48,-.35),(-.15,-.6),(.42,-.1)]:
            x=cx+r*dx;y=cy+r*dy;oval(im,(x-5,y-3,x+5,y+3),(218,230,176),(161,194,141))
    for x,y in [(60,332),(113,337),(240,338),(294,328)]:oval(im,(x-18,y-15,x+18,y+10),(154,188,125),(76,129,110))
    save(im,'grove')
if __name__ == '__main__':
    house('cottage',(193,143,111),(132,103,102),(246,224,181),(99,153,142))
    house('lodge',(118,164,153),(66,108,115),(241,216,168),(176,128,96))
    grove()
