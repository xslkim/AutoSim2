from beijing_polish03 import *
from PIL import Image,ImageFilter
import numpy as np
def sample(f):
    with Image.open(f) as im:
        return np.array(im.convert('RGB').resize((400,round(400*im.height/im.width)),Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(1)),dtype=np.int16)
out={}
for c,keys in p.read(A/'target.json').items():
    out[c]={}
    for k in keys:
        row=out[c][k]={}
        for mode in ('detail','UE'):
            a,b=[sample(SHOW/mode/v/c/(k+'.png')) for v in ['before','after']]
            x=np.abs(b-a)
            row[mode]=round(100*float((x.max(axis=-1)>=16).mean()),3)
        print(c,k,*row.values())
p.save(A/'change.json',out)
