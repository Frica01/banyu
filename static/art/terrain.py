from PIL import Image
import numpy as np
from pathlib import Path
rng=np.random.default_rng(240)
for name,base,contrast in [('meadow',(121,147,83),19),('stone',(112,119,113),20),('water',(64,126,133),12)]:
    n=256; noise=np.zeros((n,n))
    for size,weight in [(4,.55),(16,.28),(64,.12),(256,.05)]:
        arr=rng.random((size,size))*255
        tiled=np.tile(arr,(3,3)).astype('uint8')
        noise+=np.asarray(Image.fromarray(tiled).resize((n*3,n*3),Image.Resampling.BICUBIC))[n:2*n,n:2*n].astype(float)*weight
    noise=(noise-noise.mean())/(noise.std()+1e-8)*contrast
    a=np.clip(np.array(base)[None,None,:]+noise[:,:,None]+rng.normal(0,2,(n,n,1)),0,255).astype('uint8')
    Image.fromarray(a).save(Path(__file__).parent/f'{name}.png')
