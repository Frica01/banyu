"""Reusable 112px pose atlases, color-coded base and transparent accessories."""
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from art_rc8 import character, ROOT
SIZE=112; COLS=8
POSES=[dict(direction=d,gait=i) for d in ('front','side','back') for i in range(8)]
POSES += [dict(direction=d,phase=None if i==0 else i-1) for d in ('front','side','back') for i in range(5)]
POSES += [dict(direction='side' if g in ('reach','embrace') else 'front',gesture=g) for g in ('sit','reach','wave','embrace')]
POSES += [dict(direction=d,phase=None if i==0 else i-1,gesture='pairhold') for d in ('front','back') for i in range(5)]
POSES += [dict(direction=d,gesture=g) for d,g in [('side','pairemb'),('side','pairdance'),('front','sit'),('back','sit')]]
assert len(POSES)==57

def build(job):
    hair,bottom,accessory=job
    name=f'v60a4-accessory-{accessory}' if accessory else f'v60a4-base-{hair}-{bottom}'
    atlas=Image.new('RGBA',(SIZE*COLS,SIZE*8));preview=Image.new('RGBA',(224*4,224))
    preview_frames={24:0,29:1,34:2,55:3}
    for i,pose in enumerate(POSES):
        raw=character('warden',custom=(hair,bottom),accessory=accessory,**pose)
        if i in preview_frames:preview.alpha_composite(raw,(preview_frames[i]*224,0))
        frame=raw.resize((SIZE,SIZE),Image.Resampling.LANCZOS)
        atlas.alpha_composite(frame,(i%COLS*SIZE,i//COLS*SIZE))
    atlas.save(ROOT/f'{name}.webp',lossless=True,method=4)
    preview.save(ROOT/f'{name}-preview.webp',lossless=True,method=4)
    print(name,flush=True)
if __name__=='__main__':
    jobs=[(h,b,None) for h in ('short','bob','long','bun') for b in ('pants','skirt')]+[('short','pants',a) for a in ('bow','beret','sunhat','glasses','scarf')]
    with ProcessPoolExecutor(max_workers=4) as pool:list(pool.map(build,jobs))
