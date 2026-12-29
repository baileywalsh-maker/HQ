# frames -> art/x/sp_crane.webp (8 x 6 cells of 240 x 228).  python3 sheet.py <framesdir>
from PIL import Image
import numpy as np,sys,os
S=Image.new('RGBA',(1920,1368))
for i in range(48):
    f=Image.open(f'{sys.argv[1]}/c_{i:03d}.png').convert('RGBA');a=np.asarray(f).astype(np.float32)/255;a[...,:3]*=a[...,3:];p=np.stack([np.asarray(Image.fromarray(a[...,c]).resize((240,228),Image.LANCZOS)) for c in range(4)],2).clip(0,1);p[...,:3]=np.where(p[...,3:]>.003,p[...,:3]/np.maximum(p[...,3:],.003),.8);S.paste(Image.fromarray((p.clip(0,1)*255).round().astype(np.uint8)),(i%8*240,i//8*228))
S.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../art/x/sp_crane.webp'),quality=88,method=6)
b=Image.new('RGBA',S.size,(70,90,120,255));b.alpha_composite(S);b.convert('RGB').save('/tmp/t/q.png')
