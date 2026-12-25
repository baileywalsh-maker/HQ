"""f/*_motion.exr -> art/x/<k>_move.webp : R sqrt(travel / .03 of the picture's width), G one number per plant, B kind.
Each thing's movement is carried a little past its own outline so the outline itself moves, and eased to nothing beside solid things in front of it."""
import sys,json,numpy as np,OpenEXR,os
from PIL import Image,ImageOps
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf,median_filter
OUT='/home/claude/hq/art/x';DM=.03
def load(f):
    J=json.load(open(f[:-4]+'.json'));ch={k:v.pixels for p in OpenEXR.File(f,separate_channels=True).parts for k,v in p.channels.items()}
    g=lambda s:next(np.asarray(v,np.float32) for k,v in ch.items() if s(k));z=g(lambda k:'Depth' in k);C=[g(lambda k,c=c:'Combined' in k and k.endswith('.'+c)) for c in 'RGB']
    H,W=z.shape;w=np.nan_to_num(C[0]);a=w*J['lens']/(36*np.maximum(z,2))*max(W,H)/W;return np.where(z>1e5,1e4,z),np.clip(a,0,DM),np.clip(np.nan_to_num(C[1]),0,1),np.round(np.nan_to_num(C[2])*16)/16
def make(z,a,g,b):
    H,W=z.shape;k=W/1024;fg=b>0;out=np.zeros((H,W));wt=np.zeros((H,W))
    for q,s in((.125,1.5),(.25,2.2),(.3125,2.2),(.5,5.),(.75,1.),(1.,.8)):
        m=(b==q).astype(np.float32);n=gf(m,s*k);A=gf(a*m,s*k)/np.maximum(n,1e-4);out=np.where(m>0,A,out)
    d,ix=edt(~fg,return_indices=True);A=out[ix[0],ix[1]];G=g[ix[0],ix[1]];B=b[ix[0],ix[1]];zf=z[ix[0],ix[1]]
    G=np.where((B==.25)|(B==.3125),median_filter(G,5),G)
    G=np.where(B==.5,gf(G,4*k),G)
    far=z>zf*1.25;solid=(b==0)&(z<300);reach=np.where(~solid,14*k,1.5*k);A=np.where(fg,A,A*np.clip(1-d/reach,0,1))
    # solid things standing in front: ease to nothing beside them
    front=(b==0)&(z<150);ds,jx=edt(~front,return_indices=True);infr=z[jx[0],jx[1]]<np.where(fg,z,zf)*1.02;px=A*W;need=np.maximum(3*k,px*1.6);A=np.where(infr&~front,A*np.clip(ds/need,0,1),A)
    A=np.where(~front&~infr,A*(.35+.65*np.clip(ds/(5*k),0,1)),A)
    B=np.where(~fg&(B==.25),.3125,B);A=np.where(front,A,gf(A,1.6*k)*np.clip(np.where(infr,ds/(3*k),1),0,1));return np.stack([np.sqrt(np.clip(A/DM,0,1)),G,B],2)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for k in sys.argv[1:]:
        src=f'f/v_{k}_motion.exr';L=load(src);r=make(*L);im=Image.fromarray((r*255+.5).astype('uint8'))
        if k=='library':im=ImageOps.mirror(im)
        im.save(f'{OUT}/{k}_move.webp',lossless=True,method=6);print(k,im.size,'max',round(float(r[...,0].max()),2),os.path.getsize(f'{OUT}/{k}_move.webp')//1024,'KB')
        if k in('wide','tall'):
            UB=json.load(open('ub38.json'))[k]
            for s in('abc' if k=='wide' else 'ab'):
                f=f'f/{s}_{k}_motion.exr'
                if not os.path.exists(f):continue
                q=make(*load(f));H,W=q.shape[:2]
                for it,(x0,x1,y0,y1) in UB.items():
                    grp=dict(blossom='a',bridge='a',cape='a',fire='a',boat='b',banners='b',streamers='c' if k=='wide' else 'a')[it]
                    if grp==s:Image.fromarray((q[round(y0*H):round(y1*H),round(x0*W):round(x1*W)]*255+.5).astype('uint8')).save(f'{OUT}/{k}_move_{it}.webp',lossless=True,method=6)
