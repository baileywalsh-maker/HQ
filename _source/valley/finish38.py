"""f/ renders -> art/w. python finish38.py valley|unlock|close|snow [wide|tall|page...]"""
import sys,os,json,subprocess,numpy as np
from PIL import Image,ImageFilter,ImageOps
from scipy.ndimage import label,binary_dilation
import post
OUT='/home/claude/hq/art/w';VS=('day','night','lamps','gold','over');cmd,ks=sys.argv[1],sys.argv[2:];os.makedirs('g',exist_ok=True);UN=dict(wide=dict(a=(.44,.86,.38,.88),b=(.29,.70,.54,.83),c=(.14,.36,.30,.86)),tall=dict(a=(.02,.98,.38,.90),b=(.25,.75,.55,.93)))
def grade(a,v,lift=1.):
    A=np.asarray(a.convert('RGB'),np.float32)/255
    if v=='day':A=np.clip(A,0,1)**.80*np.array((1.03,1.0,.95),np.float32)
    if v=='night':A=np.clip(A,0,1)**.88+np.array((.004,.007,.016),np.float32)
    A=np.clip(A,0,1)**lift
    im=Image.fromarray((np.clip(A,0,1)*255+.5).astype('uint8')).convert('RGBA');im.putalpha(a.split()[3]);return im
rd=lambda f:Image.open(f).convert('RGB')
def mask(k):
    if not os.path.exists(f'f/v_{k}_mask.png'):subprocess.run([sys.executable,'exr2mask.py',f'f/v_{k}_mask.exr'],check=True)
def noise(h,w,s,seed=2):
    r=np.random.default_rng(seed);return np.asarray(Image.fromarray((r.random((max(2,h//s),max(2,w//s)))*255).astype('uint8')).resize((w,h),Image.BICUBIC),np.float32)/255
if cmd=='valley':
    for k in ks:
        mask(k);rd(f'f/v_{k}_mask.png').save(f'{OUT}/{k}_mask.png',optimize=True)
        for v in VS:
            if os.path.exists(f'f/v_{k}_{v}.png'):post.go('f/v',k,v,f'{OUT}/{k}_{v}.webp',86);print(k,v)
if cmd=='snow':
    for k in ks:
        a=Image.open(f'f/v_{k}_snow.png').convert('L')
        if k in('wide','tall'):a.resize((a.width//2,a.height//2),Image.LANCZOS).save(f'{OUT}/{k}_snow.webp',quality=80,method=6);continue
        a=a.resize((800,450),Image.LANCZOS);mask(k);wa=np.asarray(rd(f'f/v_{k}_mask.png').split()[2].resize((800,450)),np.float32)/255
        u=np.asarray(a,np.float32)/255*(1-wa)+noise(450,800,2)*.16+noise(450,800,7)*.10-.13;t=np.clip((u-.16)/.62,0,1);t=t*t*(3-2*t)
        im=Image.new('RGBA',(800,450),(255,255,255,0));im.putalpha(Image.fromarray((t*255).astype('uint8')))
        if k=='library':im=ImageOps.mirror(im)
        im.save(f'{OUT}/{k}_snow.webp',quality=70,method=6);print(k,t.mean())
if cmd=='close':
    for k in ks:
        mask(k)
        for v in('day','gold','night','lamps'):
            f=f'f/v_{k}_{v}.png'
            if not os.path.exists(f):print('missing',f);continue
            im=post.go('f/v',k,v)
            if k=='library':im=ImageOps.mirror(im)
            im.save(f'{OUT}/{k}_{v}.webp',quality=84,method=6)
        if k=='habits':
            for src,name,lift in(('c','cape',.82),('m','man',1.)):
                bb=Image.open(f'f/{src}_habits_day.png').convert('RGBA').split()[3].getbbox()
                for v in('day','gold','night'):grade(Image.open(f'f/{src}_habits_{v}.png').convert('RGBA').crop(bb),v,lift).save(f'{OUT}/habits_{v}_{name}.webp',quality=90,method=6)
                print(name,[928+bb[0],54+bb[1],bb[2]-bb[0],bb[3]-bb[1]])
if cmd=='unlock':
    UB=json.load(open('ub38.json')) if os.path.exists('ub38.json') else {}
    for k in ks:
        UB[k]={};bx={};P={}
        for s in UN[k]:bx[s]=json.load(open(f'f/{s}_{k}_box.json'))
        for v in VS:
            b=rd(f'f/v_{k}_{v}.png');W,H=b.size;b.save(f'g/m_{k}_{v}.png');rd(f'f/v_{k}_mask.png').save(f'g/m_{k}_mask.png');P[v]={'m':post.go('g/m',k,v)}
            for s in UN[k]:
                q=UN[k][s];c=rd(f'f/{s}_{k}_{v}.png');w,h=c.size;X,Y=round(q[0]*W),round(q[2]*H);cc=np.asarray(c,float);rim=np.zeros((h,w),bool);rim[2:9]=rim[-9:-2]=1;rim[:,2:9]=rim[:,-9:-2]=1
                best=min((np.abs(np.asarray(b.crop((X+dx,Y+dy,X+dx+w,Y+dy+h)),float)-cc)[rim].mean(),X+dx,Y+dy) for dx in range(-2,3) for dy in range(-2,3) if 0<=X+dx<=W-w and 0<=Y+dy<=H-h)
                print(k,v,s,[round(best[0],2),best[1]-X,best[2]-Y]);a=b.copy();a.paste(c,best[1:]);a.save(f'g/{s}_{k}_{v}.png');rd(f'f/v_{k}_mask.png').save(f'g/{s}_{k}_mask.png');P[v][s]=post.go(f'g/{s}',k,v)
        for s in UN[k]:
            q=UN[k][s]
            for it,(x0,x1,y0,y1) in bx[s].items():
                w_,h_=x1-x0,y1-y0;pad=.008;dn=dict(bridge=.45,boat=.7,blossom=.12,fire=.35,streamers=.05,cape=.04,banners=.05)[it]
                r=[max(q[0],x0-pad),min(q[1],x1+pad+(.02 if it in('streamers','blossom','banners') else 0)),max(q[2],y0-pad),min(q[3],y1+pad+h_*dn)];px=[round(r[0]*W),round(r[2]*H),round(r[1]*W),round(r[3]*H)];UB[k][it]=[round(px[0]/W,5),round(px[2]/W,5),round(px[1]/H,5),round(px[3]/H,5)];D={}
                for v in VS:D[v]=np.abs(np.asarray(P[v][s].crop(px),np.float32)-np.asarray(P[v]['m'].crop(px),np.float32)).max(2)/255
                h,w=D['day'].shape;yy,xx=np.mgrid[0:h,0:w];e=max(4,W*.004);reg=np.clip(np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,h-1-yy))/e,0,1);sh=np.maximum(np.maximum(D['day'],D['over']),D['gold']);core=sh>.10;L,n=label(binary_dilation(core,iterations=2));sz=np.bincount(L.ravel());ok=sz>max(60,W*H*2e-5);ok[0]=False;keep=binary_dilation(ok[L],iterations=4)
                keep=np.asarray(Image.fromarray((keep*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)),np.float32)/255;sh=np.asarray(Image.fromarray((np.clip((sh-.045)/.07,0,1)*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.8)),np.float32)/255*keep
                for v in VS:
                    a=np.clip((D[v]-.04)/.07,0,1);a=np.asarray(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)),np.float32)/255*(1 if v=='lamps' and it in('fire','boat') else keep);a=np.maximum(a,sh)*reg;im=P[v][s].crop(px).convert('RGBA');im.putalpha(Image.fromarray((a*255).astype('uint8')));im.save(f'{OUT}/{k}_{v}_{it}.webp',quality=82,method=6)
    json.dump(UB,open('ub38.json','w'));print(json.dumps(UB))
