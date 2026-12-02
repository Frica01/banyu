"""Six layered partner pose sheets, generated from the existing costume art.
The renderer draws the connected forearms separately at the shared contact anchor.
"""
from PIL import Image
from art_rc8 import character, ROOT
for key in ('warden','mystic','warden-alt','mystic-alt','warden-sailor','mystic-garden'):
    sheet=Image.new('RGBA',(224*4,224*4))
    poses=[('front',None,'pairhold')]+[('front',i,'pairhold') for i in range(4)]+[('back',None,'pairhold')]+[('back',i,'pairhold') for i in range(4)]+[('side',None,'pairemb'),('side',None,'pairdance'),('front',None,'sit'),('back',None,'sit')]
    for i,(direction,phase,gesture) in enumerate(poses):sheet.alpha_composite(character(key,phase,False,direction,gesture),(i%4*224,i//4*224))
    sheet.save(ROOT/f'v51-pair-{key}.webp',lossless=True,method=4)
