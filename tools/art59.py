"""Eight-phase walk sheets, independent of existing gestures."""
from PIL import Image
import numpy as np
from art_rc8 import character, ROOT
BASE=('warden','mystic','warden-alt','mystic-alt','warden-sailor','mystic-garden')
def recolor(im,hue):
    hsv=np.array(im.convert('RGB').convert('HSV'));h,s,v=hsv.transpose(2,0,1);orig=h.copy()
    m=((h>=72)&(h<=151)|(h>=178)&(h<=235))&(s>35)&(v>55)
    h[m]=np.clip(hue+(orig[m].astype(int)%11)-5,0,255);s[m]=np.clip(s[m].astype(int)*.72+12,0,255)
    out=Image.fromarray(hsv,'HSV').convert('RGBA');out.putalpha(im.getchannel('A'));return out
if __name__=='__main__':
    for battle,keys in [(False,BASE),(True,('warden','mystic','warden-alt','mystic-alt','ranger30'))]:
        for key in keys:
            sheet=Image.new('RGBA',(224*8,224*3))
            for row,direction in enumerate(('front','side','back')):
                for i in range(8):sheet.alpha_composite(character(key,battle=battle,direction=direction,gait=i),(i*224,row*224))
            sheet.save(ROOT/f'v59-walk-{"battle" if battle else "daily"}-{key}.webp',lossless=True,method=4)
            if not battle and key in ('warden','mystic'):
                for idx,hue in ([(6,239),(8,145)] if key=='warden' else [(7,239),(9,145)]):
                    recolor(sheet,hue).save(ROOT/f'v59-walk-daily-collection{idx}.webp',lossless=True,method=4)
