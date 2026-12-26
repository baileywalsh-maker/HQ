"""The Valley: one place, seven sections. python world.py outprefix pct spp cam(s) variants
 cams: wide tall habits goals | variants: day over gold night lamps mask"""
from land import *
from land import WIDE
from skimage import measure
import lush
from lush import *
LAMPS=[]
def lamp(fn):
    old=set(D.objects);fn();[LAMPS.append(o) for o in D.objects if o not in old and o.type=='LIGHT']
HQ=(-5.0,15.);LIB=(-19.5,15.);JR=(-13.6,-7.2);GO=(16.8,20.);GR=-.27;SM=(6.7,-15.6);BL=(27.5,10.5)
import os
T=os.environ.get('LAYOUT')=='tall' # the phone gets its own arrangement of the same valley
PX0=-1.3;PO=(11.5,-.5,10.8,9.2);MX=98;CB=(33,.92)
if T:HQ=(-3.6,15.);LIB=(-14.2,30.);JR=(-7.6,-5.);GO=(9.6,25.);GR=-.06;SM=(4.7,-13.5);BL=(12.3,9.5);PX0=.1;PO=(5.2,3.2,6.2,7.4);MX=30;CB=(50,.40)
px=lambda y:PX0+(HQ[0]-PX0)*np.clip((y+27)/36,0,1)**1.25
LY=(-20.5,-16.5,-11.5,-5.5)
def gd(x,y):return (x-GO[0])*math.cos(GR)+(y-GO[1])*math.sin(GR),-(x-GO[0])*math.sin(GR)+(y-GO[1])*math.cos(GR)
rise=lambda v:np.clip(v-1.5,0,60)*.21
def hf(x,y):
    n=(fbm(x*.16,y*.16,7,4)-.5);z=n*1.5+.1;u,v=gd(x,y)
    hill=np.clip((y-24)/40,0,1)**1.2*8.5*(1+.5*n)+np.clip((-x-16)/26,0,1)**1.5*np.clip((y+8)/30,0,1)*9;z=z+hill
    w=np.clip((abs(u)-2.2)/3.5,0,1);w=np.where(v<-6,1,w);w=w*w*(3-2*w);z=z*w+(rise(v)+.02)*(1-w)
    p=np.clip((abs(x-px(y))-1.8)/2.2,0,1);p=np.where(y>HQ[1],1,p);p=p*p*(3-2*p);z=z*p
    for a,b,r,zz in((*HQ,8.2,.0),(*LIB,5.6,1.3),(*JR,4.0,0),(*BL,3.4,.5),(*SM,1.5,.35)):q=np.clip((np.hypot(x-a,y-b)-r)/3.0,0,1);q=q*q*(3-2*q);z=z*q+zz*(1-q)
    # the pond
    d=np.hypot((x-PO[0])/PO[2],(y-PO[1])/PO[3])+.16*(fbm(x*.13+3,y*.13,4,11)-.5)*2;k=np.clip((1.12-d)/.24,0,1);k=k*k*(3-2*k);return z*(1-k)-1.5*k
H1=lambda x,y:float(hf(np.array([float(x)]),np.array([float(y)]))[0])
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def sdfmesh(fn,lo,hi,s,mat,name):
    ax=[np.arange(a,b,s) for a,b in zip(lo,hi)];X,Y,Z=np.meshgrid(*ax,indexing='ij');V=fn(X,Y,Z);v,f,_,_=measure.marching_cubes(V,0,spacing=(s,)*3);v=v+np.array(lo);return obj(name,mesh(name,v,f[:,::-1].astype(np.int32)),mat,smooth=True)
def cap(X,Y,Z,a,b,r,r2=None):
    a=np.array(a,float);b=np.array(b,float);d=b-a;t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/(d@d),0,1);return np.sqrt((X-a[0]-t*d[0])**2+(Y-a[1]-t*d[1])**2+(Z-a[2]-t*d[2])**2)-(r+((r2 or r)-r)*t)
def ell(X,Y,Z,c,r):q=np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2);return (q-1)*min(r)
def monk():
    """masked swordsman meditating, faces -y, sits on z=0"""
    def fab(nm,c1,c2,sh=.4):
        n=N(nm);w=n.n('TexWave',i={'Scale':190.,'Distortion':1.}).outputs[1];b=n.noise(7,8,.7);b2=n.noise(90,6,.7);return n.pbr(Base_Color=n.mix(b,c1,c2),Roughness=.88,Sheen_Weight=sh,Sheen_Roughness=.4,Normal=n.bump(n.math('ADD',w,b2),.35,.002))
    kim=fab('kim',(.010,.014,.026),(.034,.042,.064));hak=fab('hakm',(.020,.018,.018),(.060,.054,.050));msk=fab('msk',(.20,.012,.008),(.36,.030,.014));dk=fab('dkc',(.008,.008,.010),(.025,.024,.028));sk=plain('skn',(.32,.17,.10),.5)
    nz=lambda X,Y,Z,s,q:np.sin(X*s[0]+Y*s[1]+Z*s[2]+2.2*np.sin(X*q+1.3)*np.cos(Z*q*.8+Y*q*.6))
    def legs(X,Y,Z):
        d=ell(X,Y,Z,(0,.05,.14),(.22,.20,.17))
        for s in(-1,1):d=smin(d,cap(X,Y,Z,(s*.10,.0,.14),(s*.41,-.23,.115),.125,.105),.08);d=smin(d,cap(X,Y,Z,(s*.41,-.23,.10),(-s*.04,-.37,.075),.10,.075),.07)
        d=smin(d,ell(X,Y,Z,(0,-.10,.03),(.52,.40,.07)),.07);r=np.hypot(X,Y);a=np.arctan2(Y-.1,X);return d+.020*np.abs(np.sin(a*13+1.6*np.sin(a*5)+Z*6+r*3))**.55*np.clip(r/.42,0,1)-.010+.003*nz(X,Y,Z,(28,44,34),17)
    def top(X,Y,Z):
        d=cap(X,Y,Z,(0,.05,.22),(0,.02,.56),.150,.155);d=smin(d,cap(X,Y,Z,(-.17,.02,.615),(.17,.02,.615),.080),.09);d=smin(d,cap(X,Y,Z,(0,.02,.60),(0,.005,.71),.075,.055),.05)
        for s in(-1,1):d=smin(d,cap(X,Y,Z,(s*.20,.02,.60),(s*.315,-.03,.36),.072,.068),.045);d=smin(d,cap(X,Y,Z,(s*.315,-.03,.35),(s*.10,-.255,.235),.068,.082),.035);d=smin(d,cap(X,Y,Z,(s*.27,-.10,.27),(s*.13,-.23,.17),.05,.055),.04)
        e=np.hypot(np.abs(X)-.31,(Z-.36)*.8);return d+.013*np.abs(np.sin(e*46+3*np.sin(Y*13)))**.5*np.exp(-(e/.17)**2)+.010*np.abs(np.sin(X*26+Z*9*np.sign(X)+2*np.sin(Z*10)))**.6*np.clip((.58-Z)/.2,0,1)-.006+.0025*nz(X,Y,Z,(30,38,50),15)
    sdfmesh(legs,(-.62,-.60,-.02),(.62,.36,.40),.009,hak,'legs');sdfmesh(top,(-.46,-.42,.08),(.46,.26,.80),.0085,kim,'top')
    sdfmesh(lambda X,Y,Z:ell(X,Y,Z,(0,.03,.265),(.182,.176,.05))+.004*np.sin(Z*150),(-.24,-.2,.18),(.24,.26,.35),.008,msk,'obi')
    for s in(-1,1): # crossed collar + hands resting in the lap
        tube([(s*.055*(1-t)-s*.075*t,-.062-.095*math.sin(t*2.0),.70-.32*t) for t in np.linspace(0,1,14)],.0145,dk,10)
        sdfmesh(lambda X,Y,Z,s=s:smin(ell(X,Y,Z,(s*.035,-.335,.215),(.065,.045,.024)),cap(X,Y,Z,(s*.075,-.29,.225),(s*.03,-.34,.215),.034,.028),.02),(-.14,-.41,.16),(.14,-.24,.28),.005,sk if 0 else dk,'hand')
    sdfmesh(lambda X,Y,Z:ell(X,Y,Z,(0,-.02,.815),(.080,.098,.118)),(-.1,-.14,.68),(.1,.1,.95),.006,sk,'head')
    sdfmesh(lambda X,Y,Z:smin(ell(X,Y,Z,(0,-.026,.785),(.088,.108,.092)),ell(X,Y,Z,(0,-.01,.705),(.125,.120,.050)),.05)+.0045*np.sin(Z*95+X*20+2*np.sin(X*22))+.003*np.sin(Y*60+Z*40),(-.16,-.17,.63),(.16,.15,.845),.005,msk,'mask')
    tube([(.06,.10,.73),(.13,.17,.66),(.17,.21,.54),(.16,.23,.40),(.21,.25,.27)],.021,msk,12);tube([(.05,.10,.72),(.09,.18,.62),(.10,.22,.47),(.07,.24,.33)],.018,msk,12)
    n=N('straw2');g=n.co('Object');sep=n.n('SeparateXYZ',i={0:g});an=n.math('ARCTAN2',sep.outputs[1],sep.outputs[0]);cv=n.n('CombineXYZ',i={0:n.math('MULTIPLY',an,42),1:n.math('MULTIPLY',sep.outputs[2],9)}).outputs[0];st=n.noise(1.6,8,.75,cv);rg=n.n('TexWave',bands_direction='Z',i={'Vector':g,'Scale':22.,'Distortion':.6}).outputs[1]
    straw=n.pbr(Base_Color=n.mix(st,(.09,.055,.024),(.40,.27,.13)),Roughness=.75,Normal=n.bump(n.math('ADD',st,n.math('MULTIPLY',rg,.5)),.8,.006))
    H=[(.0,.168),(.012,.167),(.03,.158),(.10,.118),(.18,.072),(.265,.022),(.325,-.018),(.330,-.024),(.320,-.024),(.26,.010),(.10,.100),(0,.14)];lathe(H,straw,(0,-.015,.862),(math.radians(-7),0,0),110,fn=lambda a,r,z,t:r*(1+.012*math.sin(5*a+1)+.006*math.sin(23*a)))
    pl=lacquer('sode',(.05,.012,.010),.4);gd_=plain('sg',(.55,.28,.08),.3,1) # laced shoulder guards
    for s in(-1,1):
        for k in range(6):
            t=k/5;o=box((.175+.012*k,.012,.052),pl,(s*(.262+.050*t),.015-.01*t,.625-.044*k),(0,s*math.radians(-68+26*t+90-90),0),.004);o.rotation_euler=Euler((0,s*math.radians(24-8*t),math.radians(90)),'XYZ')
            for q in(-.06,0,.06):box((.010,.016,.040),msk,(s*(.268+.050*t),.015-.01*t+q,.600-.044*k),(0,s*.3,0),.002)
        lathe([(0,0),(.010,0),(.012,.006),(0,.010)],gd_,(s*.255,.0,.660),seg=16)
    saya=plain('saya2',(.012,.007,.007),.14);P=[(-.52+1.04*t,-.60+.05*math.sin(math.pi*t),.030+.012*math.sin(math.pi*t)) for t in np.linspace(.27,1,30)];tube(P,.0185,saya,16);tube([(-.52+1.04*t,-.60+.05*math.sin(math.pi*t),.032+.012*math.sin(math.pi*t)) for t in np.linspace(0,.255,12)],.0165,dk,12)
    lathe([(.004,0),(.040,0),(.041,.003),(.040,.006),(.004,.006)],plain('ts',(.10,.08,.07),.35,1),(-.52+1.04*.262,-.565,.038),(0,math.pi/2,.1),40);tube([(-.25,-.568,.052),(-.20,-.60,.052),(-.15,-.545,.054),(-.08,-.60,.034)],.007,msk,8)
def swordsman(loc,rot,sc):
    """the seated samurai made by monk2.py + mjoin.py"""
    with D.libraries.load('/home/claude/ren/monk_j.blend') as (a,b):b.objects=[n for n in a.objects if n.startswith('monk_')]
    e=D.objects.new('sam',None);link(e)
    for o in b.objects:link(o);o.parent=e
    e.location=loc;e.rotation_euler=(0,0,rot);e.scale=(sc,)*3
def pampas(seed,mat,n=70,h=1.15):
    r=np.random.default_rng(seed);v=[];f=[];K=6
    for i in range(n):
        x,y=r.normal(0,.36,2);a=r.uniform(0,6.283);b=r.uniform(.1,.45);L=h*r.uniform(.6,1.2);d=np.array([math.cos(a),math.sin(a)])*b+np.array([.30,.05]);s0=len(v);w=.0045
        for k in range(K):
            t=k/(K-1);q=w*(1-t*.5);p=(x+d[0]*L*t*t*.7,y+d[1]*L*t*t*.7,L*(t-.15*b*t*t));v+=[(p[0]-q*math.sin(a),p[1]+q*math.cos(a),p[2]),(p[0]+q*math.sin(a),p[1]-q*math.cos(a),p[2])]
        f+=[(s0+2*k,s0+2*k+1,s0+2*k+3,s0+2*k+2) for k in range(K-1)]
        if i%2==0:
            tip=np.array(p);dr=np.array([d[0]*.8+.35,d[1]*.8,.55]);dr/=np.linalg.norm(dr)
            for q in range(16):
                t=q/16;c=tip+dr*(.20*t-.05);e=r.normal(0,1,3);e[2]=abs(e[2])*.3;e/=np.linalg.norm(e);e=dr*.7+e*.6;e*=.055*(1-.5*t);s=np.cross(e,r.normal(0,1,3));s/=np.linalg.norm(s)+1e-9;s*=.006;b0=len(v);v+=[tuple(c-s),tuple(c+s),tuple(c+e+s*.4),tuple(c+e-s*.4)];f.append((b0,b0+1,b0+2,b0+3))
    me=mesh('pam%d'%seed,v,np.array(f));me.materials.append(mat);return me
def leafmat(nm,c1,c2,tr=.45):
    n=N(nm);g=n.n('NewGeometry').outputs['Random Per Island'];o=n.n('ObjectInfo').outputs['Random'];c=n.mix(n.math('MULTIPLY_ADD',o,.4,n.math('MULTIPLY',g,.6)),c1,c2);d=n.n('BsdfDiffuse',i={0:c});t=n.n('BsdfTranslucent',i={0:c});return n.surf(n.n('MixShader',i={0:tr,1:d.outputs[0],2:t.outputs[0]}).outputs[0])
def valley(q=1.):
    reset();sc=bpy.context.scene
    pv=wood('pv',(.018,.009,.006),(.085,.036,.020),2,.42,.15,1);ph=wood('ph',(.018,.009,.006),(.085,.036,.020),0,.42,.15,1);fl=wood('fl',(.03,.016,.010),(.15,.075,.038),0,.35,.3,.55);st=stone('stone',(.17,.165,.155),.65);tl=tiles();red=lacquer('lac',(.50,.040,.014),.35);blk=plain('blk',(.016,.014,.015),.4);pl=plain('plaster',(.62,.56,.47),.9)
    g_=ground()
    terrain(150,112,900,680,hf,g_,(0,20,0),'grass_t')
    n=N('lakew');w=n.noise(1.1,6,.55,n.co('Object',(1,2.4,1)));lk=n.pbr(Base_Color=(.010,.016,.018),Roughness=.035,Normal=n.bump(w,.10,.05));terrain(60,40,2,2,lambda x,y:x*0-.55,lk,(11,0,0),'water') if 0 else None;terrain(60,40,2,2,lambda x,y:x*0-.55,lk,(PO[0],PO[1],0),'water')
    # the mountain
    n=N('mtn');ge=n.n('NewGeometry');z_=n.n('SeparateXYZ',i={0:ge.outputs['Position']}).outputs[2];up=n.n('SeparateXYZ',i={0:ge.outputs['Normal']}).outputs[2];a=n.noise(.07,12,.7);b=n.noise(.6,10,.75);alt=n.math('MULTIPLY_ADD',a,26,z_)
    d_=n.noise(2.4,12,.78);stt=n.noise(.5,10,.72,n.co('Object',(.25,.25,3.2)));rock=n.mix(n.math('MULTIPLY_ADD',stt,.6,n.math('MULTIPLY',b,.4)),(.030,.028,.032),(.215,.190,.170));rock=n.mix(n.ramp(d_,[(.52,0),(.62,.6)]),rock,(.030,.030,.034));wd=n.mix(n.ramp(d_,[(.40,0),(.62,1)]),(.010,.020,.010),(.085,.080,.026));c=n.mix(n.ramp(n.math('DIVIDE',alt,100.),[(.30,0),(.46,1)]),wd,rock);sn=n.math('MULTIPLY',n.ramp(n.math('DIVIDE',alt,100.),[(.24,0),(.50,1)] if WIN else [(.60,0),(.72,1)]),n.ramp(n.math('MULTIPLY_ADD',d_,.35,n.math('SUBTRACT',up,.17)),[(.50,0),(.64,1)]));mm=n.pbr(Base_Color=n.mix(sn,c,(.80,.83,.88)),Roughness=.9,Normal=n.bump(n.math('ADD',n.math('ADD',a,b),n.math('MULTIPLY',d_,.35)),1.,2.2))
    def mt(x,y):
        wx=x+14*(fbm(x*.02+9,y*.02,4,51)-.5);wy=y+14*(fbm(x*.02,y*.02+5,4,52)-.5);dx=(wx-MX)/1.15;dy=wy-268;r=np.hypot(dx,dy);th=np.arctan2(dy,dx);rd=fbm(x*.022+4,y*.022+2,11,21,True);gul=np.abs(np.sin(th*7+2.2*np.sin(th*3)+r*.018))**.7
        v=104*np.clip(1-r/222,0,1)**2.15*(.93+.12*rd)+np.clip(r/45,0,1)*np.clip(1-r/190,0,1)*(15*rd-9*gul+2)
        for cx_,cy_,h_,R_ in((-120,250,34,150),(238,230,36,140),(-30,330,34,150),(-240,300,44,170)):q=np.hypot(x-cx_,y-cy_);v=np.maximum(v,h_*np.clip(1-q/R_,0,1)**1.15*(.5+.85*rd)+5*rd)
        return v*np.clip((y-62)/80,0,1)**.8-6+np.clip((y-62)/70,0,1)*3
    terrain(760,330,int(1300*q),int(620*q),mt,mm,(20,226,0),'mount')
    # forests
    nd=leafy('needle',NEEDLE,.30);ms=[conifer(40+i,12,nd,dens=.9*q) for i in range(4)];ml=leafy('maple',MAPLE,.42);bk=wood('bk',(.020,.014,.010),(.09,.060,.040),2,.8,0,1)
    def busy(x,y,pad=0):
        u,v=gd(x,y);return (abs(u)<4.5+pad and -10<v<46) or math.hypot(x-HQ[0],y-HQ[1])<9+pad or math.hypot(x-LIB[0],y-LIB[1])<6+pad or math.hypot(x-JR[0],y-JR[1])<4.6+pad or math.hypot(x-BL[0],y-BL[1])<4.5+pad or abs(x-px(y))<2.6+pad and y<HQ[1] or H1(x,y)<-.35 or math.hypot(x-SM[0],y-SM[1])<3.5+pad
    c=k=0
    while c<430 and k<9000:
        k+=1;x=R.uniform(-66,70);y=R.uniform(22,72)
        if R.random()<.25:x=R.choice((-1,1))*R.uniform(27,60);y=R.uniform(-4,40)
        az=math.degrees(math.atan2(x,y+CB[0]));low=(-12<az<16) if T else 1<az<36
        if busy(x,y,1) or (y<33 and 1<x<34) or (low and R.random()<.45):continue
        inst(ms[c%4],[(x,y,H1(x,y)-.3,(R.uniform(4.5,8) if low else R.uniform(7,11) if -17<az<=1 else R.uniform(9,15))/12,R.uniform(0,6.28))]);c+=1
    trees=[]
    gk=leafy('maple',GINKGO,.5)
    def mtree(x,y,h,seed,cnt):
        old=set(D.objects);tree(seed,h,gk if seed in((61,) if T else (61,66,67)) else ml,bk,(0,0,0),int(cnt*1.9*q));e=D.objects.new('mt',None);link(e)
        for o in D.objects:
            if o not in old and o is not e and o.parent is None:o.parent=e;o.location=(0,0,0)
        e.location=(x,y,H1(x,y)-.1)
    for i,(x,y,h,cnt) in enumerate(((7.4,-10.6,4.8,22000),(-9.4,7.5,5.6,14000),(3.2,24,6.5,14000),(14.5,17,5.0,12000),(-10.8,-1.5,4.6,12000)) if T else ((9.6,-13.2,5.6,26000),(-12.4,10.5,6.5,16000),(3.6,21.5,7.5,16000),(23.0,15.0,5.5,12000),(-18.2,-3.0,5.4,16000),(9.8,26,7,12000),(-27,8,7,12000),(-12.9,20.5,7,16000))):mtree(x,y,h,60+i,cnt)
    # grass: golden pampas in drifts, low meadow everywhere
    pm=leafy('susuki',SUSUKI,.45);gm=leafy('fern',MEADOW,.38);P=[pampas(70+i,pm) for i in range(5)];G=[grass(i,230,.30,.42,gm) for i in range(5)]
    c=0
    while c<int(6800*q):
        y=-28.5+R.random()**1.6*52;x=R.uniform(-1,1)*(y+CB[0])*CB[1]
        if abs(x-px(y))<1.55 or H1(x,y)<-.42 or math.hypot(x-HQ[0],y-HQ[1])<6.5 or math.hypot(x-JR[0],y-JR[1])<3.1 or (abs(gd(x,y)[0])<1.8 and gd(x,y)[1]>-7) or math.hypot(x-SM[0],y-SM[1])<1.2 or math.hypot(x-BL[0],y-BL[1])<2.4 or math.hypot(x-LIB[0],y-LIB[1])<3.6:continue
        inst(G[c%5],[(x,y,H1(x,y)-.03,R.uniform(.6,1.4),R.uniform(0,6.28))]);c+=1
    CL=not any(q in sys.argv[4] for q in('wide','tall'));NOPAM=((-17.9,8.6,3.6),(25.9,5.0,3.4),(-13.3,-11.4,2.8)) if CL else () # the valley views keep their grass exactly as first rendered
    c=k=0
    while c<int(2300*q) and k<40000:
        k+=1;y=-27+R.random()**1.5*48;x=R.uniform(-1,1)*(y+CB[0])*CB[1];d=float(fbm(np.array([x*.10+7]),np.array([y*.10]),4,33)[0])
        if any(math.hypot(x-a_,y-b_)<r_ for a_,b_,r_ in NOPAM) or d<.50 or abs(x-px(y))<2.5 or H1(x,y)<-.30 or busy(x,y,-.6) or (abs(x-SM[0])<2.6 and (-26 if CL else -21)<y-0<SM[1]+1) or (y<-23):continue
        inst(P[c%5],[(x,y,H1(x,y)-.04,R.uniform(.7,1.2),R.uniform(-.5,.5))]);c+=1
    # stone path
    wet=paving()
    def slabs(fx,fz,y0,y1,w0=1.25,sp=.76):
        y=y0
        while y<y1:
            x=-w0
            while x<w0-.1:w=min(R.uniform(.5,.95),w0+.05-x);cx,cy_=fx(x+w/2,y);box((w-.04,sp-.06,.2),wet,(cx,cy_,fz(cx,cy_)-.06+R.uniform(-.008,.012)),(R.uniform(-.012,.012),R.uniform(-.012,.012),R.uniform(-.02,.02)),.02);x+=w
            y+=sp
    slabs(lambda x,y:(float(px(y))+x,y),lambda x,y:.03,-30,HQ[1]-5)
    for i in range(34): # branch path round the pond to the gate
        t=i/33;x=(HQ[0]+3)*(1-t)**2+2*(1-t)*t*6+GO[0]*t*t;y=9.8*(1-t)**2+2*(1-t)*t*12.5+(GO[1]-3)*t*t;lathe([(0,0),(.42,0),(.45,.06),(.40,.10),(0,.11)],wet,(x,y,H1(x,y)-.02),(0,0,i),seg=9,sc=(1.25,.8,1))
    # ---- Today
    pon=paper('pon',(1,.43,.13),2.0,(.80,.74,.62));keep=paper('keep',(1,.43,.13),2.3,(.80,.74,.62));slo=paper('slo',(1,.40,.11),4.2,(.7,.62,.5));shj=paper('shj',(1,.40,.14),1.0,(.82,.76,.64))
    def daylamp(x,y,k):
        andon(x,y,.0,1.15,.22,pv,pon,3.2);w=.232;TXT=LTX;kj_=plain('sumi',(.030,.022,.020),.9)
        for a in(-1,1):
            for b in(-1,1):box((.030,.030,1.24),pv,(x+a*w,y+b*w,.62),bev=.004)
            for z_ in(.05,.32,1.16):box((2*w,.022,.026),pv,(x,y+a*w,z_),bev=.003);box((.022,2*w,.026),pv,(x+a*w,y,z_),bev=.003)
        text(TXT[k],.34,kj_,x,y-w-.004,.74,True,.0008);lathe([(0,0),(.40,0),(.42,.05),(.36,.09),(0,.10)],st,(x,y,-.06),(0,0,k),seg=9)
    lamp(lambda:[daylamp(float(px(y))+s*1.95,y,i*2+(s>0)) for i,y in enumerate(LY) for s in(-1,1)])
    # ---- HQ: the great hall, two storeys
    def hq():
        for w,d,z,h in((13.4,9.2,.0,.55),(12.2,8.0,.55,.55)):box((w,d,h),st,(0,0,z+h/2),bev=.06)
        grp(lambda:house(9.6,5.6,3.3,pv,ph,tl,2.1,.55,None,6,1.35,False,fl,st),(0,0,1.0));box((9.4,.05,2.9),shj,(0,2.5,3.1),bev=0)
        for i in range(-15,16):box((.035,.03,2.9),pv,(i*.31,2.46,3.1),bev=.002)
        for z in np.linspace(1.7,4.5,8):box((9.4,.03,.026),ph,(0,2.46,z),bev=.002)
        for s in(-1,1):box((.05,5.4,3.2),pl,(s*4.78,0,3.15),bev=0);andon(s*3.7,-2.4,1.62,.85,.19,pv,keep,2.2)
        box((6.4,3.7,1.9),pl,(0,0,7.0),bev=.02);box((5.6,.04,.95),shj,(0,-1.87,7.05),bev=0)
        for i in range(-13,14):box((.03,.04,.98),pv,(i*.215,-1.90,7.05),bev=.001)
        for s in(-1,1):
            for y in(-1.86,1.86):box((.16,.16,2.0),pv,(s*3.2,y,7.0),bev=.01)
        roof(9.0,6.4,1.9,8.0,tl,.17,.5);box((8.4,5.8,.06),ph,(0,0,7.96),bev=0)
        for s in(-1,1):lathe([(0,0),(.17,.0),(.20,.25),(.10,.55),(.16,.85),(.03,1.1),(0,1.12)],plain('shachi',(.55,.32,.10),.35,1),(s*2.55,0,10.0),(0,s*.35,0),20)
        for k in range(6):box((3.4,.42,.19*(6-k)),st,(0,-4.75-k*.40,.19*(6-k)/2),bev=.02)
        box((4.6,1.0,.62),ph,(0,.9,1.95),bev=.02);o=light('AREA',(0,-1.9,4.4),110,(1,.70,.46),1.6);aim(o,(0,.9,2.4));light('AREA',(0,2.2,3.2),110,(1,.36,.14),3,(math.radians(-90),0,0));light('POINT',(0,0,7.1),60,HOT,.3)
        pass
    grp(lambda:noren(pv),(*HQ,0));lamp(lambda:grp(hq,(*HQ,0)));grp(lambda:exec(src(SC.hq,"k=katana_parts(hot,frac)","    for i in range(-9,10)",(("hot,frac","1.6,.8"),)),{**SC.__dict__}),(HQ[0],HQ[1]+.7,2.26-.084*4.0),0,4.0)
    # ---- Journal
    def jh():
        house(3.3,2.6,2.15,pv,ph,tl,1.5,.42,pl,2,.75,True,fl,st);box((.62,.02,1.35),plain('hs',(.70,.60,.44),.85),(.95,1.12,1.75),bev=0);ik=plain('ink1',(.012,.010,.010),.7);text('日',.34,ik,.95,1.10,1.92,True,.001);text('記',.34,ik,.95,1.10,1.48,True,.001);light('AREA',(.0,-.9,2.3),44,(1,.50,.22),1.0)
    J=src(SC.journal,"dw=wood(","    moon(",((";desk_window()",""),("fl=wood('fl',(.010,.006,.004),(.04,.018,.010),0,.4,.2,1);",""),("box((4.8,5,.03),fl,(0,1,-.015),bev=0)","pass")))
    lamp(lambda:(grp(jh,(*JR,0),.42,1.12),grp(lambda:exec(J,{**SC.__dict__,'lit':1}),(*JR,.52),.42,1.96)))
    # ---- Library
    def lb():
        house(4.6,3.8,2.75,pv,ph,tl,1.25,.5,ph,2,.95,True,fl,st)
        for k,(w,z) in enumerate(((3.6,4.6),(3.0,6.75),(2.4,8.9))):
            box((w,w*.85,1.4),pl,(0,0,z+.45),bev=.01);box((w*.62,.03,.72),shj,(0,-w*.425-.01,z+.5),bev=0)
            for i in range(-4,5):box((.022,.03,.74),pv,(i*w*.072,-w*.425-.03,z+.5),bev=.001)
            for s in(-1,1):box((.12,.12,1.5),pv,(s*w/2,-w*.425,z+.45),bev=.01)
            roof(w+1.9,w*.85+1.9,1.35 if k==2 else 1.0,z+1.15,tl,.16,.34);box((w+1.4,w*.85+1.4,.05),ph,(0,0,z+1.12),bev=0);light('POINT',(0,-.3,z+.5),14,HOT,.2)
        tube([(0,0,11.3),(0,0,13.4)],.05,blk);[lathe([(0,-.02),(.24-.02*i,-.02),(.24-.02*i,.02),(0,.02)],blk,(0,0,11.9+i*.20),seg=20) for i in range(6)];o=light('AREA',(0,-1.3,2.9),70,(1,.55,.27),1.4);aim(o,(0,1.2,1.5));[andon(s*1.75,-1.6,.56,.62,.14,pv,keep,1.4) for s in(-1,1)]
    lamp(lambda:grp(lb,(*LIB,1.3),.34));grp(lambda:exec(src(SC.library,"w=wood('sh'","    fl=wood(",(("nx,nz=9,5","nx,nz=9,7"),)),{**SC.__dict__}),(LIB[0],LIB[1],1.75),.34)
    # ---- Goals: the gate at the foot of the mountain, then steps and lanterns all the way up
    def goal():
        y=-7.
        while y<40:
            x=-1.6;z=float(rise(y))
            while x<1.5:w=min(R.uniform(.55,.95),1.65-x);box((w-.035,.72,.26),wet,(x+w/2,y,z-.05),(R.uniform(-.01,.01),R.uniform(-.01,.01),0),.02);x+=w
            y+=.76
        torii(0,-.05,2.0,red,blk,st)
        for yy in(13,23,33):torii(yy,float(rise(yy))-.05,1.25,red,blk,st)
        for i in range(8):
            yy=-3.2+i*4.6
            for s in(-1,1):lantern_stone(s*(3.0 if i else 4.6),yy,float(rise(yy))-.04,1.25,1.5,st,slo)
    lamp(lambda:grp(goal,(*GO,0),GR));grp(lambda:sacred(pv),(*GO,0),GR)
    tr=[];sm=emit('trail',(1,.42,.12),26) # lamps up the mountain itself
    for i in range(16):
        t=i/15;x=(12+t*(MX-26)) if T else 24+t*60+math.sin(t*15)*(15*(1-t)+3);y=74+t*176;z=float(mt(np.array([x]),np.array([y]))[0])+1.4;o=lathe([(0,-.55),(.3,-.45),(.42,0),(.3,.45),(0,.55)],sm,(x,y,z),seg=14,name='trail');o.visible_shadow=False;o['trail']=1;tr.append((x,y,z))
    sc['trail']=[v for p in tr for v in p]
    # ---- Settings: the bell tower
    def bell():
        house(2.7,2.7,2.7,pv,ph,tl,1.5,.7,None,2,.95,False,fl,st);br=plain('bronze',(.17,.20,.13),.45,.85)
        lathe([(0,1.62),(.12,1.62),(.34,1.50),(.44,1.28),(.48,.70),(.56,.30),(.60,.18),(.60,.10),(.54,.10),(.42,.70),(.36,1.3),(0,1.45)],br,(0,0,1.45),seg=64,fn=lambda a,r,z,t:r*(1+.012*(abs(math.cos(4*a))>.96)));tube([(0,0,3.05),(0,0,3.4)],.05,br);cyl(.09,1.7,pv,(-1.35,-.75,2.15),(0,math.pi/2,.5));light('POINT',(0,-.6,2.95),30,HOT,.15);andon(1.0,-1.0,.78,.55,.13,pv,keep,1.3)
    lamp(lambda:grp(bell,(*BL,.5),-.35))
    # ---- Habits
    z=H1(*SM);n=N('granite');a=n.noise(3.2,12,.7);b=n.noise(38,10,.78);c=n.noise(240,4,.8);vo=n.n('TexVoronoi',feature='DISTANCE_TO_EDGE',i={'Vector':n.n('Mix',data_type='VECTOR',i={0:.22,4:n.co('Object'),5:n.n('TexNoise',i={'Vector':n.co('Object'),'Scale':2.5,'Detail':8.}).outputs[1]}).outputs[1],'Scale':1.5}).outputs[0];ck=n.ramp(vo,[(0,.25),(.0055,1)])
    col=n.mix(n.ramp(a,[(.34,0),(.66,1)]),(.060,.058,.056),(.165,.157,.146));col=n.mix(n.ramp(b,[(.44,0),(.60,.7)]),col,(.30,.285,.26));col=n.mix(n.ramp(c,[(.56,0),(.64,.8)]),col,(.035,.034,.035));col=n.mix(n.ramp(ck,[(0,1),(1,0)]),col,(.030,.028,.024));up=n.n('SeparateXYZ',i={0:n.n('NewGeometry').outputs['Normal']}).outputs[2]
    li=n.math('MULTIPLY',n.ramp(n.noise(5.5,12,.75),[(.55,0),(.62,.85)]),n.ramp(b,[(.40,.2),(.55,1)]));col=n.mix(li,col,(.27,.29,.20));ms=n.math('MULTIPLY',n.ramp(up,[(.75,1),(.93,0)]),n.ramp(a,[(.46,0),(.56,.85)]));col=n.mix(ms,col,(.050,.066,.018));gran=n.pbr(Base_Color=col,Roughness=n.math('MULTIPLY_ADD',b,.3,.62),Normal=n.bump(n.math('ADD',n.math('ADD',n.math('MULTIPLY',b,.7),n.math('MULTIPLY',c,.25)),n.math('MULTIPLY',ck,.5)),.8,.012))
    PR=[(0,0),(1.30,0),(1.40,.20),(1.30,.37),(1.12,.455),(.9,.478),(.45,.480),(0,.48)];pl_=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(np.array(PR).T)))]);tt=np.linspace(pl_[1]*.75,pl_[-1],190);pr=np.interp(tt,pl_,[q[0] for q in PR]);pz=np.interp(tt,pl_,[q[1] for q in PR]);NS=560;an=np.arange(NS)*2*np.pi/NS;AN,PRr=np.meshgrid(an,pr,indexing='ij');PZ=np.meshgrid(an,pz,indexing='ij')[1]
    bg=np.array([noise.noise(Vector((math.cos(q)*1.4,math.sin(q)*1.4,3.4)))*.13+noise.noise(Vector((math.cos(q)*3.3+5,math.sin(q)*3.3,1.4)))*.06 for q in an])[:,None];RR=PRr*(1+bg*np.clip(PRr/.6,0,1));X_=RR*np.cos(AN)*1.22;Y_=RR*np.sin(AN)*1.16
    d1=fbm(X_*1.7+PZ*1.3+9,Y_*1.7-PZ*1.9+4,7,61,True)-.45;d2=fbm(X_*7+PZ*6,Y_*7-PZ*5,6,62)-.5;edg=np.clip((np.hypot(X_/1.22,Y_/1.16)-.80)/.35,0,1);nz_=np.clip((np.abs(tt-pl_[5])<9)*np.interp(tt,pl_,[.2,.2,.1,.5,.8,1,1,1]),0,1)[None];dd=d1*.15*(.10+.90*edg)+d2*.035*(.30+.70*edg);k=1+dd*(1-nz_)*.9;V_=np.stack([X_*k,Y_*k,PZ*1.08+dd*nz_],-1).reshape(-1,3);m_=len(tt);id_=np.arange(NS*m_).reshape(NS,m_);i2=np.roll(id_,-1,0);obj('boulder',mesh('boulder',V_,np.stack([id_[:,:-1],i2[:,:-1],i2[:,1:],id_[:,1:]],-1).reshape(-1,4).astype(np.int32)),gran,(*SM,z-.12),smooth=True);swordsman((SM[0]+.05,SM[1]+.10,z+.392),-1.28,1.32)
    fw=(-math.sin(1.02),-math.cos(1.02));sd=(-fw[1],fw[0]);at=lambda f,q,z_:(SM[0]+fw[0]*f+sd[0]*q,SM[1]+.18+fw[1]*f+sd[1]*q,z+z_)
    def glow():
        q=at(.55,.98,.392);andon(q[0],q[1],q[2],.42,.10,pv,pon,3.0);o=light('AREA',at(1.5,.9,1.3),7,(1,.52,.22),.5);aim(o,at(.1,0,2.1));o=light('AREA',at(-1.7,.9,2.7),15,(1,.46,.18),.6);aim(o,at(0,0,1.9))
    lamp(glow)
    lamp(lambda:[lantern_stone(SM[0]+a,SM[1]+b,H1(SM[0]+a,SM[1]+b)-.05,.95,1,st,slo) for a,b in((-2.0,1.5),(1.9 if T else 2.3,-.6 if T else -.3))])
    for x,y,s in(((0.6,-3.4,.6),(9.6,-3.6,.7),(-.6,6,.6),(11.4,3.5,.7)) if T else ((3.0,-7.2,.7),(3.6,-8.6,.45),(10.6,-10.0,.8),(18.5,-8.6,.9),(1.6,3.6,.8),(20.5,6.8,.7),(-6.8,-14,.6),(-3.9,-22,.45),(12.4,-9.2,.5))):lathe([(0,0),(.9,.0),(1.0,.3),(.75,.7),(.3,.95),(0,1)],st,(x,y,H1(x,y)-.25),seg=60,fn=lambda a,r,z,t:r*(1+.35*noise.noise(Vector((math.cos(a)*1.3+x,math.sin(a)*1.3,z*2)))),sc=(s,s*.8,s*.8))
    for i,(x,y,w,d,c) in enumerate(((SM[0]+1.5,SM[1]+1,7,6,700),(-15,-4,8,7,260),(1,-18,14,18,260),(-9,9,8,6,200))):
        L=leaves(20+i,c,(w,d,0),.045,ml,(0,0,0));me=L.data;n_=len(me.vertices);co=np.empty(n_*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);co[:,2]+=np.maximum(hf(co[:,0]+x,co[:,1]+y),-.54)+.05;me.vertices.foreach_set('co',co.ravel());L.location=(x,y,0)
    dress({**globals(),**locals()})
    if os.environ.get('UNL'):extras()
SET=os.environ.get('UNL','');GRP={}
XT=dict(ban=[(s_,y) for y in((-14.0,-8.6,-2.4) if T else (-8.6,-2.4)) for s_ in(-1,1)],boat=(4.0,3.6) if T else (8.2,1.6),cher=(6.6,14.6) if T else (2.3,7.4))
LTX='今日習慣目標記今'
def extras():
    """things he unlocks: banners, a cherry tree, a lantern boat, fire baskets"""
    def rec(k,fn):
        old=set(D.objects);fn();GRP[k]=[o for o in D.objects if o not in old and o.type in('MESH','CURVE')]
    C_=SET in('c','all') or (T and SET=='a');A=SET in('a','c','all');B_=SET in('b','all')
    pv=D.materials['pv'];pon=D.materials['pon'];cl=leafmat('ban',(.27,.016,.008),(.38,.028,.011),.30);wh=leafmat('banw',(.60,.52,.42),(.72,.64,.52),.3)
    def bans():
        for i,(s_,y) in enumerate(XT['ban']):
            x=float(px(y))+s_*3.05;z=H1(x,y);cyl(.030,3.7,pv,(x,y,z),seg=16);cyl(.018,.66,pv,(x,y,z+3.55),(0,math.pi/2,0));v=[];n,m=12,40
            for j in range(m):
                for k in range(n):u=k/(n-1);t=j/(m-1);v.append((x+.03+.58*u,y+.10*math.sin(u*3.2+t*7+i)*u+.05*math.sin(t*11+i*2)*u,z+3.53-2.55*t))
            f=np.array([(j*n+k,j*n+k+1,(j+1)*n+k+1,(j+1)*n+k) for j in range(m-1) for k in range(n-1)],np.int32);obj('nobori',mesh('nobori',v,f),cl,smooth=True)
            def em(a,b,r):return [(x+.32+r*math.cos(q),y-.115,z+2.72+r*math.sin(q)) for q in np.linspace(a,b,30)]
            tube(em(0,6.283,.17),.020,wh,8);tube([(x+.17,y-.115,z+2.72),(x+.47,y-.115,z+2.72)],.016,wh,6)
            for t in np.linspace(.03,.97,8):cyl(.006,.05,pv,(x,y,z+3.53-2.55*t),(0,math.pi/2,0))
    if B_:rec('banners',bans)
    bx,by=XT['boat'];wb=wood('boat',(.05,.026,.016),(.17,.095,.055),0,.5,.1,1);v=[];n,m=17,30
    for j in range(m):
        t=j/(m-1)*2-1;w=.46*(1-abs(t)**3.0)+.05;sh=.34*abs(t)**2.6
        for k in range(n):q=k/(n-1)*2-1;v.append((t*1.75,q*w,-.10+.36*abs(q)**2.2+sh))
    f=np.array([(j*n+k,j*n+k+1,(j+1)*n+k+1,(j+1)*n+k) for j in range(m-1) for k in range(n-1)],np.int32)
    def boat():
        o=obj('hull',mesh('hull',v,f),wb,smooth=True);q=o.modifiers.new('s','SOLIDIFY');q.thickness=.035
        for t in(-.95,0,.85):box((.16,.80*(1-abs(t/1.75)**3),.035),wb,(t,0,.14),bev=.006)
        cyl(.022,1.55,pv,(1.05,0,.10));tube([(1.05,0,1.63),(1.25,0,1.70),(1.45,0,1.62)],.014,pv,8);lathe([(0,-.20),(.11,-.19),(.15,-.10),(.16,0),(.15,.10),(.11,.19),(0,.20)],pon,(1.45,0,1.36),seg=28);light('POINT',(1.45,0,1.36),26,HOT,.16)
        for z_ in(-.2,.2):lathe([(0,-.018),(.075,-.018),(.075,.018),(0,.018)],D.materials['blk'],(1.45,0,1.36+z_),seg=20)
        tube([(-1.3,-.5,.55),(.2,.1,.20)],.018,pv,8)
    if B_:rec('boat',lambda:lamp(lambda:grp(boat,(bx,by,-.50),.55,1.25)))
    if not A:return
    # carp streamers
    KX,KY=(-13.2,11.) if T else (-9.0,-7.6);kz=H1(KX,KY)
    def carp():
        cyl(.055,7.0,pv,(KX,KY,kz-.1),r2=.035,seg=20);gd2=plain('shachi',(.55,.32,.10),.35,1)
        for k in range(8):a=k/8*6.283;tube([(KX,KY,kz+6.98),(KX+.26*math.cos(a),KY,kz+6.98+.26*math.sin(a))],.014,gd2,6)
        tube([(KX+.26*math.cos(a),KY,kz+6.98+.26*math.sin(a)) for a in np.linspace(0,6.283,24)],.016,gd2,6)
        for i,(zc,L,c1,c2) in enumerate(((6.15,2.3,(.018,.020,.030),(.42,.40,.38)),(5.25,1.95,(.52,.022,.010),(.80,.52,.36)),(4.45,1.6,(.030,.10,.34),(.40,.56,.74)))):
            n=N('bankoi%d'%i);uv=n.n('UVMap').outputs[0];S_=n.n('SeparateXYZ',i={0:uv});u,w=S_.outputs[0],S_.outputs[1];m=n.math
            row=m('MULTIPLY',u,15.);odd=m('MULTIPLY',m('MODULO',m('FLOOR',row),2.),.5);fx=m('SUBTRACT',m('FRACT',row),.0);fy=m('SUBTRACT',m('FRACT',m('ADD',m('MULTIPLY',w,10.),odd)),.5);dd=m('SQRT',m('ADD',m('MULTIPLY',fx,fx),m('MULTIPLY',m('MULTIPLY',fy,fy),3.2)));sc_=n.ramp(dd,[(.68,0),(.74,1),(.90,1),(.96,0)]);body=n.mix(sc_,c1,c2);belly=n.ramp(m('ABSOLUTE',m('SUBTRACT',w,.75)),[(.07,1),(.12,0)]);body=n.mix(m('MULTIPLY',belly,.8),body,(.80,.74,.64));head=n.ramp(u,[(.17,1),(.185,0)]);body=n.mix(head,body,c1);band=m('SUBTRACT',n.ramp(u,[(.17,1),(.185,0)]),n.ramp(u,[(.145,1),(.16,0)]));body=n.mix(band,body,(.72,.45,.12))
            ey=n.n('Combine'+'XYZ',i={0:m('MULTIPLY',m('SUBTRACT',u,.085),L),1:m('MULTIPLY',m('SUBTRACT',m('ABSOLUTE',m('SUBTRACT',w,.25)),.20),1.5)}).outputs[0];ed=n.n('VectorMath',operation='LENGTH',i={0:ey}).outputs['Value'];body=n.mix(n.ramp(ed,[(.085,1),(.092,0)]),body,(.86,.83,.76));body=n.mix(n.ramp(ed,[(.045,1),(.050,0)]),body,(.008,.008,.010));d_=n.n('BsdfDiffuse',i={0:body});t_=n.n('BsdfTranslucent',i={0:body});mt_=n.surf(n.n('MixShader',i={0:.4,1:d_.outputs[0],2:t_.outputs[0]}).outputs[0])
            nu,nv=70,32;v=[];f=[];U=[]
            for a in range(nu):
                t=a/(nu-1);r0=.235*(L/2.3)**.6*(1-.62*t**1.6)*(.86+.14*min(1,t*6));fl=max(0,(t-.84)/.16);cx=KX+.07+L*t;cz=kz+zc-.30*t*t+.09*math.sin(t*8+i*2)*t;cy_=KY-.05+.10*math.sin(t*6+i*1.7)*t
                for b in range(nv):q=b/nv*6.283;sq=1-.35*t;notch=.34*fl*abs(math.sin(q));v.append((cx-(.20*L*fl*(1-abs(math.sin(q))**.7)),cy_+r0*sq*math.cos(q)*(1-.7*fl),cz+r0*math.sin(q)*(1+1.3*fl)));U.append((t,b/nv))
            for a in range(nu-1):
                for b in range(nv):f.append((a*nv+b,a*nv+(b+1)%nv,(a+1)*nv+(b+1)%nv,(a+1)*nv+b))
            me=mesh('koi',v,np.array(f));me.materials.append(mt_);lay=me.uv_layers.new(name='UVMap');vi=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',vi);Ua=np.array(U)[vi];big=np.repeat(np.arange(len(f)),4)%nv==nv-1;Ua[big&(Ua[:,1]<.01),1]=1.;lay.data.foreach_set('uv',Ua.astype(np.float32).ravel());obj('koi',me,None,smooth=True)
            for q in(0,1.57,3.14,4.71):tube([(KX,KY,kz+zc+.16),(KX+.08,KY-.05+.22*math.cos(q),kz+zc+.22*math.sin(q))],.006,gd2,4)
    C_ and rec('streamers',carp)
    if SET=='c':return
    ch=leafmat('maple',(.72,.34,.42),(.95,.66,.72),.5);ch.name='maple_cherry';bk=D.materials['bk'];cx_,cy_=XT['cher'];old=set(D.objects);old0=set(old);tree(91,5.6,ch,bk,(0,0,0),26000);e=D.objects.new('cher',None);link(e)
    for o in D.objects:
        if o not in old and o is not e and o.parent is None:o.parent=e;o.location=(0,0,0)
    e.location=(cx_,cy_,H1(cx_,cy_)-.1);L=leaves(77,420,(5.2,4.4,0),.040,ch,(0,0,0));me=L.data;n_=len(me.vertices);co_=np.empty(n_*3,np.float32);me.vertices.foreach_get('co',co_);co_=co_.reshape(-1,3);co_[:,2]+=np.maximum(hf(co_[:,0]+cx_,co_[:,1]+cy_),-.54)+.06;me.vertices.foreach_set('co',co_.ravel());L.location=(cx_,cy_,0);GRP['blossom']=[o for o in D.objects if o not in old0 and o.type in('MESH','CURVE')]
    ir=plain('ironb',(.035,.033,.033),.5,.9);coal=emit('flm',(1,.33,.07),20)
    def basket():
        for a in range(3):q=a*2.094;tube([(.42*math.cos(q),.42*math.sin(q),0),(.10*math.cos(q+3.14),.10*math.sin(q+3.14),1.55)],.022,ir,8)
        for a in np.linspace(0,6.283,11)[:-1]:tube([(.14*math.cos(a),.14*math.sin(a),1.42),(.30*math.cos(a),.30*math.sin(a),1.62),(.36*math.cos(a),.36*math.sin(a),1.95)],.013,ir,6)
        for z_,r_ in((1.42,.14),(1.66,.31),(1.95,.36)):tube([(r_*math.cos(a),r_*math.sin(a),z_) for a in np.linspace(0,6.283,30)],.014,ir,6)
        for k in range(9):a=k*2.4;cyl(.040,.5,D.materials['bk'],(.10*math.cos(a),.10*math.sin(a),1.60),(1.1,0,a),seg=8)
        for k in range(13):
            a=k*2.4;r_=.045*math.sqrt(k);h=R.uniform(.35,.85)*(1.15-r_*2.5);o=lathe([(0,0),(.060,.05),(.085,.16*h+.04),(.062,.45*h),(.022,.80*h),(0,h)],coal,(r_*math.cos(a),r_*math.sin(a),1.72),(R.uniform(-.2,.2),R.uniform(-.2,.2),a),12,fn=lambda q,r,z,t:r*(1+.18*math.sin(3*q+z*14)));o['trail']=1
        light('POINT',(0,0,2.25),150,(1,.42,.13),.25)
    def fires():
        for s_ in(-1,1):grp(basket,(s_*6.6,-2.0,H1(GO[0]+s_*6.6*math.cos(GR)+2.0*math.sin(GR),GO[1]+s_*6.6*math.sin(GR)-2.0*math.cos(GR))),0,1.25)
    rec('fire',lambda:lamp(lambda:grp(fires,(*GO,0),GR)))
    # the moon bridge
    red=D.materials['lac'];st=D.materials['stone'];wd=wood('deck',(.05,.028,.018),(.20,.12,.07),1,.5,0,1);BX,BY,BA,BL_=(3.0,5.6,.10,4.6) if T else (5.4,5.0,.16,6.4)
    def bridge():
        L=BL_;zz=lambda x:.10+1.25*(1-(2*x/L)**2);K=int(L/.17)
        for k in range(K+1):x=-L/2+L*k/K;a=math.atan(-1.25*8*x/L/L);box((.155,1.7,.06),wd,(x,0,zz(x)),(0,-a,0),.01)
        for sd in(-1,1):
            tube([(x,sd*.78,zz(x)-.13) for x in np.linspace(-L/2,L/2,30)],.10,red,12);tube([(x,sd*.80,zz(x)+.78) for x in np.linspace(-L/2,L/2,30)],.052,red,12);tube([(x,sd*.80,zz(x)+.42) for x in np.linspace(-L/2,L/2,30)],.030,red,10)
            for x in np.linspace(-L/2,L/2,9):end=abs(x)>L/2-.01;cyl(.085 if end else .055,1.15 if end else .82,red,(x,sd*.80,zz(x)-.02),seg=20);(end or abs(x)<.01 or abs(abs(x)-L/4)<.01) and lathe([(0,0),(.075,0),(.095,.05),(.06,.11),(.085,.17),(.05,.25),(0,.32)],plain('shachi',(.55,.32,.10),.35,1),(x,sd*.80,zz(x)+(1.12 if end else .80)),seg=20)
            for x in(-L/5,L/5):cyl(.11,2.6,red,(x,sd*.62,-1.5+zz(x)-1.2+.0),seg=20)
        for sd in(-1,1):box((1.0,2.3,.5),st,(sd*(L/2+.25),0,-.10),bev=.05)
    rec('bridge',lambda:grp(bridge,(BX,BY,-.16),BA))
    CAPEM={m.name.split('.')[0] for o in D.objects if o.name.startswith('monk_capefly') for m in o.data.materials if m};print('CAPE',CAPEM,[[x.type for x in m.node_tree.nodes] for o in D.objects if o.name.startswith('monk_capefly') for m in o.data.materials])
    # the swordsman's crimson cape
    for m_ in D.materials:
        if m_.name.split('.')[0] in CAPEM:
            for x in m_.node_tree.nodes:
                if x.type=='BSDF_PRINCIPLED':
                    s_=x.inputs['Base Color'];l_=s_.links[0].from_socket if s_.is_linked else None;mx=m_.node_tree.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='ADD';mx.inputs[0].default_value=1.
                    if l_:m_.node_tree.links.new(l_,mx.inputs[6])
                    mx.inputs[7].default_value=(.44,.010,.006,1);m_.node_tree.links.new(mx.outputs[2],s_)
    GRP['cape']=[o for o in D.objects if o.name.startswith('monk_capefly')]
CAMS=dict(wide=((0,-33,7.6),(1.2,6,4.9),25,(2048,1152)),tall=((0,-50,22),(0,4,10.4),33,(936,1998)),today=((-2.35,-25.6,.95),(-2.2,-8,1.75),27,(1600,900)),hq=((-5.35,12.28,2.72),(-4.95,16,2.36),20,(1600,900)),
 journal=((-13.35,-11.6,1.95),(-13.15,-6,1.12),32,(1600,900)),library=((-17.9,7.7,2.75),(-18.55,16,2.75),27,(1600,900)),settings=((25.6,3.4,2.1),(27.0,12,2.85),27,(1600,900)),
 habits=((4.0,-20.75,2.05),(7.35,-9,1.80),32,(1600,900)),goals=((11.2,1.2,2.0),(17.9,23.5,6.6),25,(1600,900)))
def setcam(k):
    c,t,l,r=CAMS[k];cam(c,t,l,*((3.2,(SM[0],SM[1],2.0)) if k=='habits' else ()));return r
BASE={};EXPO=dict(day=.55,over=.9,gold=1.05,night=2.3,lamps=.8)
def sky(v):
    s=bpy.context.scene;w=s.world;w.use_nodes=True;t=w.node_tree;t.nodes.clear();L=t.links.new;nn=lambda ty:t.nodes.new('ShaderNode'+ty)
    for o in list(D.objects):
        if o.get('sky'):D.objects.remove(o)
    out=nn('OutputWorld');bg=nn('Background');L(bg.outputs[0],out.inputs[0])
    def sun(az,el,e,c,size=.01):
        a=math.radians(az);b=math.radians(el);o=light('SUN',(0,0,0),e,c,size);o.data.angle=size;o.rotation_euler=Vector((-math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),-math.sin(b))).to_track_quat('-Z','Y').to_euler();o['sky']=1
    if v=='lamps':bg.inputs[1].default_value=0
    else:
        co=nn('TexCoord');sx=nn('SeparateXYZ');L(co.outputs['Generated'],sx.inputs[0])
        def m(op,a,b=0.,c=0.):
            x=nn('Math');x.operation=op
            for i,q in enumerate((a,b,c)):
                if isinstance(q,(int,float)):x.inputs[i].default_value=q
                else:L(q,x.inputs[i])
            return x.outputs[0]
        z=m('MAXIMUM',sx.outputs[2],.035);cv=nn('CombineXYZ');L(m('DIVIDE',sx.outputs[0],m('ADD',z,.12)),cv.inputs[0]);L(m('DIVIDE',sx.outputs[1],m('ADD',z,.12)),cv.inputs[1]);nz=nn('TexNoise');nz.inputs['Scale'].default_value=.55;nz.inputs['Detail'].default_value=12;nz.inputs['Roughness'].default_value=.58;nz.inputs['Distortion'].default_value=.4;L(cv.outputs[0],nz.inputs[0])
        G=dict(day=[(0,(.62,.72,.80)),(.10,(.34,.52,.74)),(.5,(.10,.23,.50))],over=[(0,(.55,.58,.60)),(.25,(.42,.45,.48)),(1,(.30,.33,.37))],gold=[(0,(1.0,.40,.13)),(.07,(.92,.36,.15)),(.20,(.45,.24,.22)),(.5,(.10,.12,.22))],night=[(0,(.060,.045,.060)),(.08,(.024,.028,.055)),(.5,(.005,.009,.024))])[v]
        def ramp(f,S):
            r=nn('ValToRGB');e=r.color_ramp.elements;e[0].position,e[0].color=S[0][0],(*S[0][1],1);e[1].position,e[1].color=S[-1][0],(*S[-1][1],1)
            for p,c in S[1:-1]:q=e.new(p);q.color=(*c,1)
            L(f,r.inputs[0]);return r.outputs[0]
        base=ramp(sx.outputs[2],G);cl=ramp(nz.outputs[0],[(dict(day=.50,over=.28,gold=.47,night=.52)[v],(0,0,0)),(dict(day=.68,over=.75,gold=.70,night=.78)[v],(1,1,1))]);mx=nn('Mix');mx.data_type='RGBA';L(cl,mx.inputs[0]);L(base,mx.inputs[6]);cc=dict(day=(.95,.95,.96),over=(.66,.68,.70),gold=(1.25,.42,.17),night=(.050,.050,.070))[v];mx.inputs[7].default_value=(*cc,1);L(mx.outputs[2],bg.inputs[0]);bg.inputs[1].default_value=1.
        if v=='day':sun(-128,34,3.6,(1,.93,.82))
        if v=='over':sun(-100,55,.5,(.9,.95,1),.6)
        if v=='gold':
            sun(-17,12,6.5,(1,.50,.20));sun(150,30,.35,(.6,.7,1),1.)
        if v=='night':
            sun(-15,17,.75,(.62,.74,1),.02);o=moon((33*0+900*math.sin(math.radians(-11)),900*math.cos(math.radians(-11)),900*math.tan(math.radians(15.5))),34,.62,(1,.90,.74),(.50,.44,.38));o['sky']=1;o.visible_diffuse=False
        if v=='gold':
            a=math.radians(-17);n=N('sunm');n.surf(n.n('Emission',i={'Color':(1,.62,.28,1),'Strength':9.}).outputs[0]);o=lathe([(0,-1),(.5,-.87),(.87,-.5),(1,0),(.87,.5),(.5,.87),(0,1)],n.m,(900*math.sin(a),900*math.cos(a),900*math.tan(math.radians(11.5))),seg=60,sc=(17,17,17));o['sky']=1;o.visible_shadow=o.visible_diffuse=o.visible_glossy=False
    if v!='lamps': # soft light on the swordsman's face, so the mask reads under the hat
        z=H1(*SM);fw=(-math.sin(1.02),-math.cos(1.02));e,c,rm,rc=dict(day=(34,(1,.96,.90),60,(1,.95,.88)),over=(30,(.92,.96,1),46,(.92,.96,1)),gold=(13,(1,.66,.40),85,(1,.52,.24)),night=(4.5,(.55,.70,1),34,(.50,.66,1)))[v];o=light('AREA',(SM[0]+fw[0]*2.4-.2,SM[1]+fw[1]*2.4-1.3,z+2.2),e,c,1.3);o['sky']=1;only_on(o,('monk_',));aim(o,(SM[0],SM[1],z+2.2));o=light('AREA',(SM[0]+2.6,SM[1]+2.6,z+3.6),rm,rc,.9);o['sky']=1;only_on(o,('monk_',));aim(o,(SM[0],SM[1],z+1.9))
    on=v in('lamps',)
    for o in D.objects:
        if o.get('trail'):o.hide_render=not on
    for o in LAMPS:
        o['e']=o.get('e',o.data.energy);o.data.energy=o['e'] if on else 0
    for m_ in D.materials:
        if m_.name.split('.')[0] in('pon','slo','flm','keep','shj','trail'):
            for x in m_.node_tree.nodes:
                if x.type=='EMISSION':
                    s_=x.inputs['Strength'];key=(m_.name,x.name)
                    if key not in BASE:BASE[key]=(s_.links[0].from_socket if s_.is_linked else None,s_.default_value)
                    src_,val=BASE[key]
                    for l in list(s_.links):m_.node_tree.links.remove(l)
                    if on:
                        if src_:m_.node_tree.links.new(src_,s_)
                        else:s_.default_value=val
                    else:s_.default_value=0
def passes(path,w,h):
    """R depth (log 2-400 m), G things the wind moves, B water. Read from the renderer's own depth and material passes, so it needs no more memory than a picture"""
    s=bpy.context.scene;s.render.engine='CYCLES'
    for m in D.materials:b=m.name.split('.')[0];m.pass_index=1 if b in('susuki','fern','maple','needle','monk_capefly','monk_hakama') or b.startswith('ban') else 2 if b=='lakew' else 0
    for o in list(D.objects):
        if o.get('sky'):D.objects.remove(o)
    vl=s.view_layers[0];vl.use_pass_z=True;vl.use_pass_material_index=True;vl.cycles.denoising_store_passes=False
    c=s.cycles;c.samples=1;c.use_denoising=False;c.max_bounces=0;r=s.render;r.resolution_x=w*2;r.resolution_y=h*2;r.resolution_percentage=100
    if hasattr(r.image_settings,'media_type'):r.image_settings.media_type='MULTI_LAYER_IMAGE'
    r.image_settings.file_format='OPEN_EXR_MULTILAYER';r.image_settings.color_depth='32';r.filepath=path[:-4]+'.exr';bpy.ops.render.render(write_still=True)
    import json;json.dump(dict(w=w,h=h,lens=s.camera.data.lens,x0=r.border_min_x if r.use_border else 0,y0=1-r.border_max_y if r.use_border else 0),open(path[:-4]+'.json','w'));print('EXR',path,flush=True)
def motion(path,w_,h_):
    """how each thing moves in the wind: R metres it can travel (grows from its own root, or from where it hangs), G one number per plant, B kind (.25 tree .5 grass .75 hanging cloth 1 banner)"""
    s=bpy.context.scene
    for o in list(D.objects):
        if o.get('sky'):D.objects.remove(o)
        elif o.type=='LIGHT':o.hide_render=True
    t=s.world.node_tree;t.nodes.clear();BODY={x for o in D.objects if o.name.startswith('monk_') for x in o.data.materials}
    for m in list(D.materials):
        if not m.node_tree:continue
        b=m.name.split('.')[0];m.node_tree.nodes.clear();n=N.__new__(N);n.m=m;n.t=m.node_tree;n.out=n.t.nodes.new('ShaderNodeOutputMaterial');M=n.math;P=n.n('SeparateXYZ',i={0:n.n('NewGeometry').outputs['Position']}).outputs;ol=n.n('ObjectInfo').outputs['Location'];L=n.n('SeparateXYZ',i={0:ol}).outputs;G=n.n('SeparateXYZ',i={0:n.n('TexCoord').outputs['Generated']}).outputs;h=M('MAXIMUM',M('SUBTRACT',P[2],L[2]),0.);hang=M('SUBTRACT',1.,G[2]);k=0.;w=0.
        pw=lambda a,e:M('MULTIPLY',a,M('POWER',h,e))
        if b in('maple','bk','culm'):k,w=(.25 if b=='maple' else .3125),M('MINIMUM',pw(.034,1.5),.40)
        elif b=='norw':k,w=.75,.085
        
        elif b=='needle':k,w=.25,pw(.0105,1.5)
        elif b in('susuki','fern'):k,w=.5,M('MINIMUM',pw(.30,1.4),.55)
        elif b.startswith('ban') and b not in('banp','banq') and not b.startswith('bankoi'):k,w=1.,M('MULTIPLY_ADD',hang,.20,.05)
        elif b.startswith('bankoi'):k,w=1.,M('MULTIPLY',G[0],.34)
        elif b.startswith('ban'):k,w=.75,M('MULTIPLY',hang,.17)
        elif b=='capefly':k,w=1.,M('MULTIPLY',hang,.24)
        elif b=='hakama':k,w=.75,M('MULTIPLY',hang,.035)
        elif m in BODY:k,w=.125,M('MULTIPLY',G[2],.014)
        r=n.n('TexWhiteNoise',noise_dimensions='3D',i={'Vector':ol}).outputs[0];c=n.n('CombineXYZ',i={0:w,1:r,2:k}).outputs[0];e=n.n('Emission',i={'Color':c,'Strength':1.});n.surf(e.outputs[0]);m.cycles.emission_sampling='NONE'
    print('MATS',sorted({m.name.split('.')[0] for m in D.materials if not m.name.startswith('mv_')}),flush=True)
    keep={m.name:m.pass_index for m in D.materials};s.render.filter_size=.01;passes(path,w_//2,h_//2)
def season(path,w,h,pct):
    """what a season repaints: R maple (and red flowers), G grass and meadow floor, B ginkgo and red shrubs"""
    s=bpy.context.scene
    for o in list(D.objects):
        if o.get('sky'):D.objects.remove(o)
        elif o.type=='LIGHT':o.hide_render=True
    s.world.node_tree.nodes.clear()
    for m in list(D.materials):
        if not m.node_tree:continue
        b=m.name.split('.')[0];st=[tuple(e.color)[:3] for x in m.node_tree.nodes if x.type=='VALTORGB' for e in x.color_ramp.elements];red=any(c[0]>.4 and c[1]<.06 for c in st);yel=any(c[0]>.6 and c[1]>.38*1. and c[2]<.06 for c in st)
        c=(0,0,0)
        if b=='maple':c=(0,0,1) if (yel and not red) or (st and max(q[0] for q in st)<.70) else (1,0,0)
        elif b=='fern':c=(1,0,0) if red else (0,0,0) if st and max(q[2] for q in st)>.3 else (0,1,0)
        elif b in('susuki','gr'):c=(0,1,0)
        m.node_tree.nodes.clear();n=N.__new__(N);n.m=m;n.t=m.node_tree;n.out=n.t.nodes.new('ShaderNodeOutputMaterial');e=n.n('Emission',i={'Color':(*c,1),'Strength':1.});n.surf(e.outputs[0]);m.cycles.emission_sampling='NONE'
    ims=s.render.image_settings
    if hasattr(ims,'media_type'):ims.media_type='IMAGE'
    ims.file_format='PNG';ims.color_depth='8';s.view_layers[0].use_pass_z=False;render(path,w,h,pct,12,0,'None',0)
def above(path,w,h,pct):
    sc=bpy.context.scene
    for o in list(D.objects):
        if o.get('sky'):D.objects.remove(o)
        elif o.type=='LIGHT':o.hide_render=True
    n=N('white');n.surf(n.n('BsdfDiffuse',i={0:(1,1,1,1)}).outputs[0]);t=sc.world.node_tree;t.nodes.clear();sc.view_layers[0].material_override=n.m
    ims=sc.render.image_settings
    if hasattr(ims,'media_type'):ims.media_type='IMAGE'
    ims.file_format='PNG';ims.color_depth='8';sc.render.use_border=False
    o=light('SUN',(0,0,0),math.pi,(1,1,1),.7);o.data.angle=.7;sc.view_layers[0].use_pass_z=False;render(path,w,h,pct,24,0,'None',0);sc.view_layers[0].material_override=None
def boxes(path):
    from bpy_extras.object_utils import world_to_camera_view as wc
    import json;sc=bpy.context.scene;bpy.context.view_layer.update();sc.render.use_border=False;out={}
    for k,os_ in GRP.items():
        P=[wc(sc,sc.camera,o.matrix_world@Vector(c)) for o in os_ for c in o.bound_box];x=[p[0] for p in P];y=[1-p[1] for p in P];out[k]=[min(x),max(x),min(y),max(y)]
    json.dump(out,open(path,'w'));print('BOX',out,flush=True)
def capemode():
    mode=os.environ.get('CAPE')
    if not mode:return
    sc=bpy.context.scene
    for o in D.objects:
        cp=o.name.startswith('monk_capefly')
        if mode=='hide':o.hide_render=o.hide_render or cp
        elif mode=='nobody':
            if o.name.startswith('monk_'):o.visible_camera=False
        elif o.type!='LIGHT':o.visible_camera=cp if mode=='only' else (o.name.startswith('monk_') and not cp)
    if mode in('only','front'):sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
if __name__=='__main__':
    if os.environ.get('BOX'):
        x0,x1,y0,y1=[float(q) for q in os.environ['BOX'].split(',')];_r=bpy.app.handlers
        def crop(*_):q=bpy.context.scene.render;q.use_border=q.use_crop_to_border=True;q.border_min_x,q.border_max_x,q.border_min_y,q.border_max_y=x0,x1,1-y1,1-y0
        _r.render_init.append(crop);_f=setcam
        def setcam(k):o=_f(k);crop();return o
    a=sys.argv;t=time.time();valley(float(a[6]) if len(a)>6 else 1.);print('BUILT',round(time.time()-t),len(D.objects),flush=True)
    V=a[5].split(',')
    for k in a[4].split(','):
        W,H=setcam(k)
        if SET:_q=bpy.context.scene.render;_q.resolution_x,_q.resolution_y=W,H;boxes(f'{a[1]}_{k}_box.json');setcam(k)
        for v in V:
            if v not in('mask','snow','motion','season'):sky(v);capemode();render(f'{a[1]}_{k}_{v}.png',W,H,int(a[2]),int(a[3]),EXPO[v],bounce=6)
    if 'mask' in V:
        for k in a[4].split(','):W,H=setcam(k);p=int(a[2]);passes(f'{a[1]}_{k}_mask.png',W*p//200,H*p//200)
    if 'snow' in V:
        for k in a[4].split(','):W,H=setcam(k);above(f'{a[1]}_{k}_snow.png',W,H,int(a[2]))
    if 'season' in V:
        for k in a[4].split(','):W,H=setcam(k);capemode();season(f'{a[1]}_{k}_season.png',W,H,int(a[2]))
    if 'motion' in V:
        for k in a[4].split(','):W,H=setcam(k);capemode();motion(f'{a[1]}_{k}_motion.png',W*int(a[2])//100,H*int(a[2])//100)
    print('DONE',flush=True)
