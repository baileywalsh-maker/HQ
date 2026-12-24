import sys,json,os,numpy as np
from PIL import Image
import post
OUT='/home/claude/hq/art/v';what=sys.argv[1:]
def grade(a,v,lift=1.):
    A=np.asarray(a.convert('RGB'),np.float32)/255
    if v=='day':A=np.clip(A,0,1)**.80*np.array((1.03,1.0,.95),np.float32)
    if v=='night':A=np.clip(A,0,1)**.88+np.array((.004,.007,.016),np.float32)
    A=np.clip(A,0,1)**lift
    im=Image.fromarray((np.clip(A,0,1)*255+.5).astype('uint8')).convert('RGBA');im.putalpha(a.split()[3]);return im
if 'habits' in what:
    for v in('day','gold','night','lamps'):
        post.go('r3/v','habits',v).save(f'{OUT}/habits_{v}.webp',quality=84,method=6)
    X0,Y0=928,54
    for src,name,lift in(('only','cape',.82),('front','man',1.)):
        bb=Image.open(f'r3/{src}_habits_day.png').convert('RGBA').split()[3].getbbox()
        for v in('day','gold','night'):
            grade(Image.open(f'r3/{src}_habits_{v}.png').convert('RGBA').crop(bb),v,lift).save(f'{OUT}/habits_{v}_{name}.webp',quality=90,method=6)
        print(name,[X0+bb[0],Y0+bb[1],bb[2]-bb[0],bb[3]-bb[1]])
if 'valley' in what:
    box=dict(wide=(.585,.91,.6,1.0),tall=(.55,.91,.7,.865))
    for k,(x0,x1,y0,y1) in box.items():
        for v in('day','gold','night','over','lamps','mask'):
            f=f'{OUT}/{k}_{v}.'+('png' if v=='mask' else 'webp')
            base=Image.open(f).convert('RGB');W,H=base.size
            if v=='mask':p=Image.open(f'r3/v_{k}_mask.png').convert('RGB')
            else:
                Image.new('RGB',(4,4)).save(f'r3/g_{k}_mask.png');Image.open(f'r3/v_{k}_{v}.png').save(f'r3/g_{k}_{v}.png');p=post.go('r3/g',k,v)
            X,Y=round(x0*W),round(y0*H);w,h=min(W-X,round((x1-x0)*W)),min(H-Y,round((y1-y0)*H))
            print(k,v,p.size,(w,h),end=' ');p=p.resize((w,h),Image.NEAREST if v=='mask' else Image.LANCZOS)
            f_=1 if v=='mask' else max(8,W//80);yy,xx=np.mgrid[0:h,0:w]
            d=np.minimum(np.minimum(xx,w-1-xx if X+w<W else 9e9),np.minimum(yy,h-1-yy if Y+h<H else 9e9));m=np.clip(d/f_,0,1)
            old=np.asarray(base.crop((X,Y,X+w,Y+h)),np.float32)
            print('rim diff',round(float(np.abs(old-np.asarray(p,np.float32))[(d>0)&(d<8)].mean()),1))
            base.paste(p,(X,Y),Image.fromarray((m*255).astype('uint8')))
            base.save(f,optimize=True) if v=='mask' else base.save(f,quality=86,method=6)
