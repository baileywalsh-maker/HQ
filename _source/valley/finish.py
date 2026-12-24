"""renders -> the app's pictures. python finish.py close|valley|unlock [preview]"""
import sys,os,json,numpy as np
from PIL import Image,ImageFilter,ImageOps
import post
OUT='/home/claude/hq/art/v';what=sys.argv[1:]
VS=('day','gold','night','over','lamps')
if 'close' in what:
    for k in('habits','today','hq','journal','library','settings'):
        for v in('day','gold','night','lamps'):
            f=f'r3/v_{k}_{v}.png'
            if not(os.path.exists(f) and os.path.exists(f'r3/v_{k}_mask.png')):print('missing',f);continue
            im=post.go('r3/v',k,v)
            if k=='library':im=ImageOps.mirror(im)
            im.save(f'{OUT}/{k}_{v}.webp',quality=84,method=6)
def lay(a,b,box,feather):
    W,H=a.size;w,h=b.size
    if b.size==a.size:X,Y,X1,Y1=[round(q) for q in(box[0]*W,box[2]*H,box[1]*W,box[3]*H)];b=b.crop((X,Y,X1,Y1));w,h=b.size
    else:X,Y=min(round(box[0]*W),W-w),min(round(box[2]*H),H-h)
    # the renderer rounds a window's edge by a pixel: slide it to where its rim fits best
    bb=np.asarray(b,float);rim=np.zeros((h,w),bool);rim[2:14]=rim[-14:-2]=1;rim[:,2:14]=rim[:,-14:-2]=1;best=(1e9,X,Y)
    for dx in(-2,-1,0,1,2):
        for dy in(-2,-1,0,1,2):
            if 0<=X+dx<=W-w and 0<=Y+dy<=H-h:best=min(best,(np.abs(np.asarray(a.crop((X+dx,Y+dy,X+dx+w,Y+dy+h)),float)-bb)[rim].mean(),X+dx,Y+dy))
    print('  shift',best[1]-X,best[2]-Y,end=' ');X,Y=best[1:]
    yy,xx=np.mgrid[0:h,0:w];d=np.minimum(np.minimum(xx if X>0 else 9e9,w-1-xx if X+w<W else 9e9),np.minimum(yy if Y>0 else 9e9,h-1-yy if Y+h<H else 9e9));m=np.clip(d/feather,0,1) if feather else (d>0)*1.
    A=np.asarray(a.crop((X,Y,X+w,Y+h)),float);print('  edge diff',round(float(np.abs(A-np.asarray(b,float))[(d>0)&(d<14)].mean()),2));a=a.copy();a.paste(b,(X,Y),Image.fromarray((m*255).astype('uint8')));return a
os.makedirs('r5',exist_ok=True);rd=lambda f:Image.open(f).convert('RGB')
if 'valley' in what:
    B=json.load(open('box.json'))
    for k in('wide','tall'):
        for v in VS+('mask',):print(k,v);a=rd(f'r/v_{k}_{v}.png');lay(a,rd(f'r3/v_{k}_{v}.png'),B[k],0 if v=='mask' else max(6,a.width//60)).save(f'r5/full_{k}_{v}.png')
        for v in VS:post.go('r5/full',k,v,f'{OUT}/{k}_{v}.webp')
        rd(f'r5/full_{k}_mask.png').save(f'{OUT}/{k}_mask.png',optimize=True)
if 'unlock' in what:
    X=json.load(open('xbox.json'));UB={};WA=dict(wide=(.4372,.8393,.4372,.8),tall=X['un']['tall']);WB=(.2219,.5809,.55,1.)
    for k in('wide','tall'):
        P={}
        for v in VS:
            print(k,v);b=rd(f'r5/full_{k}_{v}.png');xa=lay(b,rd(f'r4/a_{k}_{v}.png'),WA[k],10);xb=lay(xa,rd(f'r4/b_{k}_{v}.png'),WB,10) if k=='wide' else xa
            for n,i in(('m',b),('a',xa),('b',xb)):
                i.save(f'r5/{n}_{k}_{v}.png')
                if not os.path.exists(f'r5/{n}_{k}_mask.png'):rd(f'r5/full_{k}_mask.png').save(f'r5/{n}_{k}_mask.png')
            P[v]=[post.go(f'r5/{n}',k,v) for n in('m','a','b')]
        W,H=P['day'][0].size;UB[k]={}
        for it,bx in X['items'][k].items():
            q=[min(b[0] for b in bx),max(b[1] for b in bx),min(b[2] for b in bx),max(b[3] for b in bx)];p=.006;q=[max(0,q[0]-p),min(1,q[1]+p),max(0,q[2]-p),min(1,q[3]+p)]
            px=[round(q[0]*W),round(q[2]*H),round(q[1]*W),round(q[3]*H)];UB[k][it]=[round(px[0]/W,5),round(px[2]/W,5),round(px[1]/H,5),round(px[3]/H,5)]
            u,w=(0,1) if it!='banners' or k=='tall' else (1,2);D={}
            for v in VS:D[v]=np.abs(np.asarray(P[v][w].crop(px),np.float32)-np.asarray(P[v][u].crop(px),np.float32)).max(2)/255
            # only inside this thing's own boxes, soft at their edge
            h,wd=D['day'].shape;yy,xx=np.mgrid[0:h,0:wd];reg=np.zeros((h,wd),np.float32)
            for b in bx:
                x0,x1,y0,y1=(b[0]-p)*W-px[0],(b[1]+p)*W-px[0],(b[2]-p)*H-px[1],(b[3]+p)*H-px[1];e=max(4,W*.004);reg=np.maximum(reg,np.clip(np.minimum(np.minimum(xx-x0 if px[0]>0 else 1e9,x1-xx),np.minimum(yy-y0,y1-yy if b[3]<.995 else 1e9))/e,0,1))
            sh=np.maximum(np.maximum(D['day'],D['over']),D['gold']);sh=np.asarray(Image.fromarray((np.clip((sh-.045)/.07,0,1)*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.8)),np.float32)/255
            for v in VS:
                a=np.clip((D[v]-.03)/.06,0,1);a=np.asarray(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2)),np.float32)/255;a=np.maximum(a,sh)*reg
                im=P[v][w].crop(px).convert('RGBA');im.putalpha(Image.fromarray((a*255).astype('uint8')));im.save(f'{OUT}/{k}_{v}_{it}.webp',quality=82,method=6)
    json.dump(UB,open('ub.json','w'));print(UB)
