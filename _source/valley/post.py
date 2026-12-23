"""mist, glow and grain, then WebP. python post.py prefix cam outdir"""
import sys,numpy as np
from PIL import Image,ImageFilter
def go(pre,cam,v,out=None,q=86):
    a=Image.open(f'{pre}_{cam}_{v}.png').convert('RGB');W,H=a.size;m=Image.open(f'{pre}_{cam}_mask.png').convert('RGB');A=np.asarray(a,np.float32)/255
    d=np.asarray(m.split()[0].resize((W,H),Image.BICUBIC),np.float32)/255;z=np.exp(d*np.log(400));sky=np.clip((d-.985)/.012,0,1)
    if v!='lamps':
        C,D,S=dict(day=((.70,.80,.90),360,.44),over=((.66,.70,.74),150,.85),gold=((1.0,.62,.40),260,.52),night=((.13,.16,.27),300,.55))[v];y=np.linspace(0,1,H)[:,None]
        f=S*(1-np.exp(-np.clip(z-34,0,None)/D*1.6))*(1-sky);A=A*(1-f[...,None])+np.array(C,np.float32)*f[...,None]
    if v=='day':A=np.clip(A,0,1)**.80*np.array((1.03,1.0,.95),np.float32)
    if v=='over':A=np.clip(A,0,1)**.92
    if v=='night':A=np.clip(A,0,1)**.88+np.array((.004,.007,.016),np.float32)
    b=np.asarray(Image.fromarray((np.clip((A-.62)/.38,0,1)*255).astype('uint8')).resize((W//8,H//8),Image.BILINEAR).filter(ImageFilter.GaussianBlur(W/8*.014)).resize((W,H),Image.BICUBIC),np.float32)/255;A=1-(1-A)*(1-b*(.16 if v in('day','over') else .34))
    A+=np.random.default_rng(1).normal(0,.004,A.shape[:2])[...,None];im=Image.fromarray((np.clip(A,0,1)*255+.5).astype('uint8'))
    if out:im.save(out,quality=q,method=6)
    return im
if __name__=='__main__':
    pre,cam,o=sys.argv[1:4]
    for v in sys.argv[4].split(','):go(pre,cam,v,f'{o}/{cam}_{v}.webp')
    m=Image.open(f'{pre}_{cam}_mask.png').convert('RGB');m.save(f'{o}/{cam}_mask.png',optimize=True)
