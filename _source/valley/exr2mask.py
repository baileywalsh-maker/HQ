"""depth + material passes -> mask picture. python exr2mask.py file.exr ..."""
import sys,json,math,numpy as np,OpenEXR
from PIL import Image
for f in sys.argv[1:]:
    J=json.load(open(f[:-4]+'.json'));w,h=J['w'],J['h'];ch={k:v for p in OpenEXR.File(f,separate_channels=True).parts for k,v in p.channels.items()};z=next(v.pixels for k,v in ch.items() if 'Depth' in k);ix=next(v.pixels for k,v in ch.items() if 'IndexMA' in k or 'Material Index' in k)
    H,W=z.shape;F=J['lens']/36*max(2*w,2*h);yy,xx=np.mgrid[0:H,0:W];L=z.astype(np.float64)*np.sqrt(1+((xx+J['x0']*2*w-w)/F)**2+((yy+J['y0']*2*h-h)/F)**2);q=np.clip(np.log(np.clip(L,2,400))/math.log(400.),0,1)
    a=np.stack([q,(np.round(ix)==1)*1.,(np.round(ix)==2)*1.],2)[:H//2*2,:W//2*2];a=(a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4;Image.fromarray((a*255+.5).astype('uint8')).save(f[:-4]+'.png');print(f,a.shape,q.min(),q.max(),a[...,1].mean(),a[...,2].mean())
