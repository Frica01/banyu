from PIL import Image, ImageDraw
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]/'static/art/v25'
for kind in ('rabbit','bird','firefly','snail','ore'):
    im=Image.new('RGBA',(128,128));d=ImageDraw.Draw(im)
    def ellipse(box,fill,outline=None,width=2):d.ellipse(box,fill,outline,width)
    if kind=='rabbit':
        ellipse((27,61,104,115),'#b89e85','#776553',3);ellipse((94,78,115,101),'#e1d6bf');ellipse((25,84,52,115),'#e0c5ab');ellipse((16,40,64,88),'#d9c0a6','#776553',3);ellipse((20,7,37,56),'#c2a78b','#776553',3);ellipse((41,3,56,51),'#d9c0a6','#776553',3);ellipse((26,13,32,42),'#d7a6a0');ellipse((46,10,51,37),'#d7a6a0');ellipse((24,58,31,66),'#332d29');ellipse((15,69,23,74),'#8d635e');ellipse((48,70,56,76),'#f1dfc8')
    elif kind=='bird':
        d.polygon([(83,81),(120,62),(107,98),(81,103)],fill='#526d77');ellipse((22,40,105,105),'#728c95','#425f69',3);ellipse((16,30,59,75),'#9ab4b4','#425f69',3);ellipse((31,65,84,108),'#e6c58d');ellipse((55,57,94,92),'#546f83');d.polygon([(17,49),(3,56),(18,62)],fill='#cf945a');ellipse((24,43,31,50),'#303f42');d.line((48,104,42,116,32,116),fill='#886346',width=4);d.line((64,104,61,116,70,116),fill='#886346',width=4)
    elif kind=='firefly':
        for r,a in [(48,10),(36,18),(27,35),(20,72)]:ellipse((64-r,70-r,64+r,70+r),(240,219,111,a))
        ellipse((43,35,63,76),'#c2ded3','#829b99');ellipse((65,35,86,76),'#c2ded3','#829b99');ellipse((54,42,74,86),'#e5dc80','#837e4e');ellipse((56,64,72,86),'#fff7a5');ellipse((57,34,71,49),'#53605a')
    elif kind=='snail':
        ellipse((13,84,115,112),'#b7bc83','#72865c',3);ellipse((29,36,90,102),'#bc9672','#795d48',3);d.arc((43,48,77,85),15,325,fill='#765b48',width=4);ellipse((94,63,116,99),'#c4cd9a');d.line((99,70,95,48),fill='#83915f',width=4);d.line((111,70,119,48),fill='#83915f',width=4);ellipse((91,43,99,51),'#4d5946');ellipse((115,43,123,51),'#4d5946')
    else:
        for points,c in [([(13,113),(18,70),(45,38),(66,79),(60,115)],'#5d9da3'), ([(50,116),(49,56),(77,11),(101,60),(94,116)],'#80b6b9'), ([(89,116),(88,77),(111,51),(124,82),(118,116)],'#50848b')]:d.polygon(points,fill=c,outline='#436f79');d.line([points[1],points[2],points[3]],fill='#d2e8d9',width=3)
    im.save(OUT/f'eco48-{kind}.webp',lossless=True)
