"""Recolor original mint collars; no new body animation or external assets."""
from pathlib import Path
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parents[1]/'static'/'art'/'v25'
for style,hue in [('lavender',191),('honey',31)]:
    for species in ('cat','dog','rabbit','fox'):
        for suffix in ('','-sleep'):
            im=Image.open(P/f'v54-pet-{species}{suffix}.webp').convert('RGBA')
            hsv=np.array(im.convert('RGB').convert('HSV'));h,s,v=hsv.transpose(2,0,1);mask=(h>=65)&(h<=145)&(s>35)&(v>55);h[mask]=np.clip(hue+h[mask].astype(int)%11-5,0,255);s[mask]=np.clip(s[mask].astype(int)*.72+12,0,255)
            out=Image.fromarray(hsv,'HSV').convert('RGBA');out.putalpha(im.getchannel('A'));out.save(P/f'v58-pet-{style}-{species}{suffix}.webp',quality=94,method=4)
