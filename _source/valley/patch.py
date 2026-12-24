"""lay the freshly rendered window (BOX) into the full picture, soft edges, then finish it. python patch.py"""
import json,numpy as np
from PIL import Image,ImageFilter
B=json.load(open('box.json'))
for k in('wide','tall'):
    for v in('day','gold','night','over','lamps','mask'):
        a=Image.open(f'r/v_{k}_{v}.png').convert('RGB');b=Image.open(f'r2/v_{k}_{v}.png').convert('RGB');W,H=a.size;x0,x1,y0,y1=B[k];X,Y=round(x0*W),round((y0)*H)
        if b.size==a.size:b=b.crop((X,Y,round(x1*W),round(y1*H)))
        w,h=b.size;X=min(X,W-w);Y=min(Y,H-h);m=np.ones((h,w),np.float32);r=0 if v=='mask' else max(6,W//60)
        if r:
            yy,xx=np.mgrid[0:h,0:w];d=np.minimum(np.minimum(xx if X>0 else 9e9,w-1-xx if X+w<W else 9e9),np.minimum(yy if Y>0 else 9e9,h-1-yy if Y+h<H else 9e9));m=np.clip(d/r,0,1)
        else:m[[0,-1]]=0;m[:,[0,-1]]=0
        if v!='mask':
            A=np.asarray(a.crop((X,Y,X+w,Y+h)),float);print(k,v,(X,Y,w,h),'edge diff',round(float(np.abs(A-np.asarray(b,float))[(m>0)&(m<.5)].mean()),2))
        a.paste(b,(X,Y),Image.fromarray((m*255).astype('uint8')));a.save(f'r2/full_{k}_{v}.png')
