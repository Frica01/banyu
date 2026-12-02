"""Generate a small hand-drawn style kitchen counter on transparent canvas."""
from pathlib import Path
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]/'static/art/v25'
im=Image.new('RGBA',(600,360));d=ImageDraw.Draw(im)
def poly(points,fill,outline='#806951',width=5):
    d.polygon(points,fill=fill);d.line(points+[points[0]],fill=outline,width=width,joint='curve')
# warm timber cupboard, deep perspective, enamel worktop
poly([(45,126),(480,126),(550,188),(550,306),(113,306),(45,244)],'#b38b67')
poly([(45,126),(113,188),(113,306),(45,244)],'#a17c60')
poly([(113,188),(550,188),(550,306),(113,306)],'#d1b18b')
for x in (126,266,406):
    d.rounded_rectangle((x,199,x+125,294),radius=7,fill='#cfac81',outline='#9b785d',width=4)
    d.rounded_rectangle((x+46,211,x+80,220),radius=4,fill='#8a6b53')
poly([(34,112),(474,112),(563,177),(563,196),(108,196),(34,131)],'#eee0bf')
poly([(34,112),(474,112),(563,177),(108,177)],'#f8eacb')
# sink, chopping board, stove burners and kettle
poly([(85,120),(192,120),(240,159),(132,159)],'#9cb7ac','#759184',4)
d.ellipse((116,126,211,153),fill='#799f9c',outline='#617e77',width=3)
d.arc((131,83,165,134),180,360,fill='#b9bca9',width=8);d.line((165,107,165,134),fill='#b9bca9',width=8)
poly([(224,122),(303,122),(349,160),(266,160)],'#c79c67','#99734d',4)
for x,y in ((281,139),(292,145),(305,150)):
    d.ellipse((x-10,y-6,x+10,y+6),fill='#d68b73',outline='#ad715d',width=2)
poly([(337,119),(461,119),(514,160),(389,160)],'#929388','#777b72',4)
for x,y in ((375,131),(430,131),(402,148),(459,148)):
    d.ellipse((x-17,y-8,x+17,y+8),fill='#535d57',outline='#d0c9af',width=3)
d.ellipse((413,70,466,126),fill='#a7c1a6',outline='#6d927b',width=4);d.arc((442,77,484,114),270,90,fill='#6d927b',width=6);poly([(415,96),(395,78),(403,110),(420,112)],'#a7c1a6','#6d927b',3);d.rounded_rectangle((430,64,448,76),5,fill='#d7bf8f')
im.save(ROOT/'v60-kitchen-counter.webp',quality=91,method=6)
