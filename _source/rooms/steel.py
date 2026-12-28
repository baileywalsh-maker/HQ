# the cool part of HQ's blade: real steel sampled from the blade's own tip, cut to its exact outline -> art/x/hq_steel_{day,gold,night}.webp
import numpy as np,cv2,os
D=os.path.join(os.path.dirname(__file__),'../../art/x/')
rd=lambda n:cv2.imread(D+n+'.webp')[...,:3].astype(np.float32)/255
L=cv2.resize(rd('hq_lamps'),(1440,810));K=[rd('hq_'+k) for k in('day','gold','night')];H,W=810,1440
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
# hot = bright and red in every light. Collar and stand are not.
hot=np.minimum.reduce([sm(.60,.80,i[...,2])*sm(.17,.30,i[...,2]-i[...,0]) for i in K])
yy,xx=np.mgrid[0:H,0:W]/np.array([H,W]).reshape(2,1,1)
hot[(xx<.313)|(xx>.712)|(yy<.28)|(yy>.385)]=0
b=(np.maximum.reduce([sm(.60,.80,i[...,2])*sm(.17,.30,i[...,2]-i[...,0]) for i in K])>.5).astype(np.uint8);b[(xx<.313)|(xx>.712)|(yy<.28)|(yy>.385)]=0
b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((5,5)));n,lab,st,_=cv2.connectedComponentsWithStats(b);b=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
# smooth top and bottom edges of the whole blade (stand arms cover part of it, so the edge is a curve through the clear columns)
cols=[x for x in range(W) if b[:,x].sum()>8];top=np.array([np.argmax(b[:,x]) for x in cols]);bot=np.array([H-np.argmax(b[::-1,x]) for x in cols]);h=bot-top
ok=h>np.percentile(h,35)*.0+0;c=np.array(cols)/W
def fit(v,good):
    for _ in range(4):
        p=np.polyfit(c[good],v[good],4);e=np.abs(np.polyval(p,c)-v);good=e<2.5
    return p
pt=fit(top,ok);pb=fit(bot,(c>.36)&(c<.67))
print('columns',c.min(),c.max(),'height px',np.median(h))
for k,i in zip(('day','gold','night'),K):
    s=1-(1-i)*(1-L*{'day':.5,'gold':.58,'night':.7}[k])
    # tip profile, spine to edge, read just past the heated part (picture pixels)
    P=[cv2.resize(s[int(round(248-(x-1020)*.12)):int(round(271.5-(x-1020)*.12)),x:x+1],(1,64),interpolation=cv2.INTER_LINEAR)[:,0] for x in range(1019,1032)]
    P=cv2.GaussianBlur(np.median(P,0).reshape(64,1,3),(1,5),0)[:,0]
    X=np.arange(W)/W;t=np.polyval(pt,X);q=np.polyval(pb,X);v=np.clip((np.arange(H)[:,None]-t)/np.maximum(4,q-t),0,1)
    C=np.stack([np.interp(v,np.linspace(0,1,64),P[:,j]) for j in range(3)],2)
    lum=cv2.GaussianBlur(i.max(2),(0,0),3);r=np.random.default_rng(2);nx=cv2.GaussianBlur(r.normal(0,1,(1,W)).astype(np.float32),(0,0),26);nx=nx/nx.std()*.07;C=C*(1+nx[...,None])
    ham=np.exp(-((v-.62-.035*np.sin(X*W/9)-.02*np.sin(X*W/4.1))/.035)**2)*.10;C=np.clip(C+ham[...,None]*P.max(),0,1)
    Y=np.arange(H)[:,None];geo=((Y>=t-.6)&(Y<=np.minimum(q,267.5))&(X*W>992)).astype(np.uint8)
    dt=Y-t;m=cv2.dilate(b,np.ones((3,3)));edge=((dt>-.6)&(dt<5)&(X>.3165)&(X*W<1000)).astype(np.uint8);m=np.where(dt<5,edge,m).astype(np.uint8)
    a=cv2.GaussianBlur(np.maximum(m,geo).astype(np.float32),(0,0),.8)*sm(1019,1012,X*W)[None]
    cv2.imwrite(D+f'hq_steel_{k}.webp',np.dstack([C,np.clip(a*1.1,0,1)]).__mul__(255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
