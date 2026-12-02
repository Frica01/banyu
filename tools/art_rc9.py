"""Original skill emblems. Draw at 3x for clean edges; no external assets."""
from pathlib import Path
from PIL import Image, ImageDraw
import math
ROOT=Path(__file__).resolve().parents[1]/'static/art/v25'
S=3
palette={'vanguard':('#554334','#f8d29a'),'ranger':('#344f40','#cce6a2'),'arcanist':('#454365','#d9d1ff'),'support':('#315756','#a9f4d5')}
shapes={'vanguard':['sword','swirl','charge','shield','crown','dash'],'ranger':['arrow','triple','retreat','powerarrow','rain','dash'],'arcanist':['gem','fire','snow','bolt','storm','dash'],'support':['orb','leaf','shield','boost','revive','dash']}
abilities=['attack','skill','skill2','skill3','ultimate','dash']
def icon(role,kind):
    bg,fg=palette[role];im=Image.new('RGBA',(96*S,96*S));d=ImageDraw.Draw(im)
    def pts(p):return [(round(x*S),round(y*S)) for x,y in p]
    def line(p,w=5,c=fg):d.line(pts(p),fill=c,width=w*S,joint='curve')
    def poly(p,c=fg):d.polygon(pts(p),fill=c)
    def ellipse(x,y,r,c=fg):d.ellipse(tuple(int(z*S) for z in (x-r,y-r,x+r,y+r)),fill=c)
    def arc(box,start,end,w=5,c=fg):d.arc(tuple(int(z*S) for z in box),start,end,fill=c,width=w*S)
    def arrow(x,y,dx,dy,w=5):
        n=math.hypot(dx,dy);ux,uy=dx/n,dy/n;ex,ey=x+dx,y+dy;line([(x,y),(ex,ey)],w);poly([(ex,ey),(ex-ux*17-uy*9,ey-uy*17+ux*9),(ex-ux*17+uy*9,ey-uy*17-ux*9)])
    d.rounded_rectangle((3*S,3*S,93*S,93*S),radius=22*S,fill=bg,outline=fg,width=S*2)
    d.rounded_rectangle((8*S,8*S,88*S,88*S),radius=18*S,outline='#ffffff30',width=S)
    if kind=='sword':poly([(29,63),(64,20),(77,19),(76,32),(41,70)]);line([(27,52),(49,74)],7);line([(36,63),(22,79)],7)
    elif kind=='swirl':arc((19,19,77,77),15,310,8);poly([(68,18),(82,28),(64,37)]);arc((32,32,64,64),185,490,5)
    elif kind=='charge':arrow(21,70,49,-49,9);line([(19,39),(34,24)],4);line([(58,77),(75,60)],4)
    elif kind=='shield':poly([(48,16),(76,27),(71,56),(48,79),(25,56),(20,27)]);poly([(48,25),(65,33),(62,52),(48,67),(34,52),(31,33)],bg);line([(48,35),(48,57)],4);line([(39,46),(57,46)],4)
    elif kind=='crown':poly([(19,30),(34,49),(48,20),(62,49),(77,30),(70,70),(26,70)]);line([(26,77),(70,77)],4);ellipse(48,57,5,bg)
    elif kind in ('arrow','powerarrow'):arrow(21,76,53,-53,8 if kind=='powerarrow' else 5);line([(20,59),(20,76),(37,76)],4); 
    elif kind=='triple':
        for x,y in [(23,70),(36,80),(15,50)]:arrow(x,y,43,-43,4)
    elif kind=='retreat':arrow(70,32,-43,43,6);arrow(43,28,30,0,3)
    elif kind=='rain':
        for x,y in [(25,22),(48,16),(71,22)]:arrow(x,y,0,53,4)
    elif kind=='gem':poly([(48,15),(74,38),(65,70),(48,82),(31,70),(22,38)]);poly([(48,15),(48,82),(22,38)],'#978fce');line([(22,38),(74,38)],2,bg)
    elif kind=='fire':poly([(49,15),(67,38),(64,26),(79,54),(69,73),(48,82),(27,73),(18,54),(37,32),(35,48)]);poly([(48,43),(60,61),(48,74),(36,61)],'#f0aa7a')
    elif kind=='snow':
        for a in range(0,360,60):
            r=math.radians(a);ux,uy=math.cos(r),math.sin(r);x,y=48+ux*30,48+uy*30;line([(48,48),(x,y)],4);line([(x-ux*12-uy*9,y-uy*12+ux*9),(x-ux*6,y-uy*6),(x-ux*12+uy*9,y-uy*12-ux*9)],3)
    elif kind=='bolt':poly([(52,13),(24,54),(45,54),(37,83),(74,39),(53,39)])
    elif kind=='storm':
        for a in range(0,360,90):arc((17,17,79,79),a,a+72,6)
        poly([(48,25),(58,42),(74,48),(58,58),(48,73),(38,58),(22,48),(38,42)])
    elif kind=='orb':ellipse(48,48,26);ellipse(48,48,18,bg);ellipse(43,41,8);ellipse(70,20,4)
    elif kind=='leaf':poly([(22,68),(25,36),(75,20),(66,60),(39,75)]);line([(24,78),(62,39)],4,bg);line([(48,48),(48,62),(63,62)],4,bg)
    elif kind=='boost':poly([(20,49),(48,21),(76,49),(65,49),(65,70),(31,70),(31,49)]);line([(24,78),(72,78)],4)
    elif kind=='revive':ellipse(48,48,30);ellipse(48,48,24,bg);line([(48,29),(48,67)],9);line([(29,48),(67,48)],9);ellipse(78,19,4)
    elif kind=='dash':
        for x in (22,42):line([(x,28),(x+20,48),(x,68)],7)
        line([(62,34),(75,48),(62,62)],4)
    return im.resize((96,96),Image.Resampling.LANCZOS)
if __name__=='__main__':
    for role,ss in shapes.items():
        for ability,kind in zip(abilities,ss):icon(role,kind).save(ROOT/f'rc9-skill-{role}-{ability}.webp',lossless=True)

    from art_rc8 import character
    for key in ('warden-sailor','mystic-garden'):
        sheet=Image.new('RGBA',(1120,1120))
        for row,direction in enumerate(('front','side','back')):
            for col in range(5):sheet.alpha_composite(character(key,None if col==0 else col-1,False,direction),(224*col,224*row))
        for col,gesture in enumerate(('sit','reach','wave','embrace')):sheet.alpha_composite(character(key,None,False,'side' if gesture in ('reach','embrace') else 'front',gesture),(224*col,672))
        for i in range(4):
            n=19+i;sheet.alpha_composite(character(key,i,False,'front','reach'),(n%5*224,n//5*224))
        sheet.save(ROOT/f'rc8-daily-{key}.webp',lossless=True,method=4)
        character(key).save(ROOT/f'rc8-idle-{key}.webp',lossless=True)
