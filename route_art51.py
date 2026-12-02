"""Handbook preview compositions using the actual game maps and representative sprites.
Not live screenshots or a promise of the exact enemy positions in a random run.
"""
from PIL import Image, ImageOps, ImageDraw
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'static/art/v25'
layouts={
 'room-fight':[('grunt',65,88,45),('runner',115,78,44),('guard',166,88,45)],
 'room-elite':[('guard',63,91,53),('caster',117,74,53),('runner',172,91,48)],
 'room-rest':[('campfire39',112,85,57)],
 'room-boss':[('guard',43,93,36),('golem',112,89,83),('caster',180,93,36)],
 'ruins':[('grunt',59,86,44),('runner',108,77,44),('golem',169,92,61)],
}
for k,props in layouts.items():
    im=ImageOps.fit(Image.open(root/f'rc5-{k}.webp').convert('RGBA'),(448,252),Image.Resampling.LANCZOS)
    # Keep the actual map edges while increasing thumbnail readability.
    for prop,x,y,h in props:
        path=root/(('campfire39' if prop=='campfire39' else 'rc5-'+prop)+'.webp');sprite=Image.open(path).convert('RGBA');bbox=sprite.getbbox();sprite=sprite.crop(bbox);sprite.thumbnail((h*2,h*2),Image.Resampling.LANCZOS)
        shadow=Image.new('RGBA',im.size);d=ImageDraw.Draw(shadow);d.ellipse((x*2-sprite.width*.4,y*2-4,x*2+sprite.width*.4,y*2+7),fill=(26,41,42,65));im.alpha_composite(shadow);im.alpha_composite(sprite,(round(x*2-sprite.width/2),y*2-sprite.height))
    im.convert('RGB').resize((224,126),Image.Resampling.LANCZOS).save(root/f'v51-thumb-{k}.webp',quality=87)
