"""The valley's rich surfaces and planting (hq-v38). Overrides the plain materials of lib/land and adds dress()."""
from lib import *
import land,hall,os
WIN=os.environ.get('SEASON')=='winter'
def wn(n,vec): # one random number per cell / object
    return n.n('TexWhiteNoise',noise_dimensions='3D',i={'Vector':vec}).outputs[0]
def upz(n):return n.n('SeparateXYZ',i={0:n.n('NewGeometry').outputs['Normal']}).outputs[2]
def pos(n,s=(1,1,1)):return n.n('Mapping',i={'Vector':n.n('NewGeometry').outputs['Position'],'Scale':s}).outputs[0]
def hz(n):return n.n('SeparateXYZ',i={0:n.co('Object')}).outputs[2]
def snowed(n,c,lo=.45,amt=.95,sc=1.,edge=.10,thin=.5):
    """lying snow on whatever faces up, broken by patches"""
    if not WIN:return c
    P=pos(n);p=n.math('ADD',n.math('MULTIPLY',n.noise(1.1*sc,12,.72,P,.4),.65),n.math('MULTIPLY',n.noise(9*sc,10,.75,P),.35));k=n.math('MULTIPLY',n.ramp(upz(n),[(lo,0),(min(.99,lo+.25),1)]),n.ramp(p,[(thin,0),(thin+edge,amt)]));return n.mix(k,c,n.mix(n.noise(3.,8,.6,P),(.62,.68,.78),(.86,.89,.93)))
def wood(name='wood',c1=(.018,.009,.006),c2=(.075,.035,.018),ax=0,rough=.42,gloss=0,sc=1):
    n=N(name);S=[16*sc]*3;S[ax]=.6*sc;v=n.co('Object',tuple(S));g=n.noise(2.2,12,.66,v,1.4);f=n.noise(9,8,.74,n.co('Object',tuple(x*2.6 for x in S)));big=n.noise(1.1,7,.65,pos(n));r=n.n('ObjectInfo').outputs['Random']
    c=n.mix(n.ramp(g,[(.30,0),(.70,1)]),c1,c2);c=n.mix(n.ramp(f,[(.42,0),(.66,.8)]),c,tuple(x*.25 for x in c1));c=n.mix(n.math('MULTIPLY',r,.45),c,tuple(x*1.9 for x in c2))
    c=n.mix(n.ramp(n.math('ADD',n.math('MULTIPLY',big,.7),n.math('MULTIPLY',f,.35)),[(.52,0),(.66,.42)]),c,(.17,.150,.125)) # silvered by the weather
    return n.pbr(Base_Color=c,Roughness=n.math('MULTIPLY_ADD',f,.4,rough-.1),Normal=n.bump(n.math('ADD',g,f),.6,.010),Coat_Weight=gloss*.6,Coat_Roughness=.2)
def lacquer(name='lac',c=(.42,.022,.008),wear=.5):
    n=N(name);a=n.noise(3.5,10,.68,n.co('Object',(3,3,.35)));b=n.noise(26,8,.7);st=n.noise(9,8,.7,n.co('Object',(6,6,.25)));p=n.noise(5,12,.75,pos(n))
    col=n.mix(n.ramp(a,[(.34,0),(.66,1)]),tuple(x*.38 for x in c),c);col=n.mix(n.ramp(st,[(.54,0),(.66,.55)]),col,tuple(x*.30 for x in c));col=n.mix(n.ramp(st,[(.30,.40),(.42,0)]),col,(min(1,c[0]*1.35),c[1]*3.2,c[2]*4))
    chip=n.ramp(n.math('ADD',n.math('MULTIPLY',p,.7),n.math('MULTIPLY',b,.3)),[(.575,0),(.595,1)]);col=n.mix(n.math('MULTIPLY',chip,.85),col,(.10,.060,.040))
    return n.pbr(Base_Color=col,Roughness=n.math('MULTIPLY_ADD',b,.4,.24),Normal=n.bump(n.math('SUBTRACT',n.math('ADD',a,n.math('MULTIPLY',st,.4)),n.math('MULTIPLY',chip,.6)),.6,.014))
def stone(name='stone',c=(.075,.075,.08),moss=.5,sc=1):
    n=N(name);P=pos(n);a=n.noise(2.4*sc,13,.70,P);b=n.noise(20*sc,12,.76,P);g=n.noise(140*sc,3,.8,P);li=n.noise(4.6*sc,12,.78,P,.6);dr=n.noise(3*sc,9,.7,pos(n,(2.2,2.2,.25)));r=n.n('ObjectInfo').outputs['Random'];up=upz(n)
    c0=n.mix(n.ramp(a,[(.30,0),(.70,1)]),tuple(x*.34 for x in c),tuple(x*1.15 for x in c));c0=n.mix(n.math('MULTIPLY',r,.35),c0,(c[0]*.8,c[1]*.66,c[2]*.5));c0=n.mix(n.ramp(dr,[(.52,0),(.68,.65)]),c0,tuple(x*.22 for x in c));c0=n.mix(n.ramp(g,[(.58,0),(.68,.6)]),c0,(.04,.04,.042))
    c0=n.mix(n.ramp(li,[(.575,0),(.61,.75)]),c0,(.34,.35,.27));c0=n.mix(n.ramp(n.noise(6.5*sc,10,.8,P,.9),[(.645,0),(.665,.8)]),c0,(.40,.20,.045)) # pale + orange lichen
    ms=n.math('MULTIPLY',n.ramp(up,[(.25,.25),(.80,1)]),n.ramp(n.math('ADD',n.math('MULTIPLY',n.noise(3.4*sc,11,.74,P),.75),n.math('MULTIPLY',b,.25)),[(.46,0),(.55,min(1,moss*1.5))]))
    return n.pbr(Base_Color=snowed(n,n.mix(ms,c0,n.mix(b,(.022,.040,.007),(.105,.135,.024))),.55,.96,1.,.07,.43),Roughness=n.math('MULTIPLY_ADD',b,.35,.55),Normal=n.bump(n.math('ADD',n.math('ADD',a,n.math('MULTIPLY',b,.55)),n.math('MULTIPLY',ms,.5)),.95,.035/sc))
def plain(name,c,rough=.5,metal=0,**k):
    n=N(name)
    if name!='plaster':
        b=n.noise(30,8,.65);d=n.noise(5,9,.7);return n.pbr(Base_Color=n.mix(n.ramp(d,[(.4,0),(.7,.5)]),c,tuple(x*.45 for x in c)),Roughness=n.math('MULTIPLY_ADD',b,.35,rough-.12),Metallic=metal,Normal=n.bump(b,.25,.005),**k)
    P=pos(n);a=n.noise(1.3,11,.7,P);dr=n.noise(2.6,10,.72,pos(n,(3,3,.22)));b=n.noise(45,8,.75,P);col=n.mix(n.ramp(a,[(.36,0),(.66,1)]),(.40,.33,.245),(.66,.60,.50));col=n.mix(n.ramp(dr,[(.50,0),(.68,.60)]),col,(.17,.135,.095))
    ck=n.ramp(n.n('TexVoronoi',feature='DISTANCE_TO_EDGE',i={'Vector':P,'Scale':2.1}).outputs[0],[(0,.5),(.006,0)]);return n.pbr(Base_Color=n.mix(ck,col,(.10,.08,.06)),Roughness=.92,Normal=n.bump(n.math('ADD',a,n.math('MULTIPLY',b,.5)),.5,.012))
def tiles():
    n=N('tiles');P=pos(n);cell=n.n('VectorMath',operation='FLOOR',i={0:n.co('Object',(1/.17,1/.17,1/.13))}).outputs[0];r=wn(n,cell);a=n.noise(1.6,11,.72,P);b=n.noise(34,9,.74,P)
    c=n.mix(r,(.022,.025,.031),(.098,.104,.118));c=n.mix(n.ramp(a,[(.44,0),(.66,.55)]),c,(.135,.120,.100));ms=n.ramp(n.math('ADD',n.math('MULTIPLY',n.noise(1.0,12,.76,P),.75),n.math('MULTIPLY',b,.28)),[(.555,0),(.625,.85)])
    c=n.mix(ms,c,n.mix(b,(.030,.042,.010),(.120,.125,.036)));c=n.mix(n.ramp(n.noise(8,10,.8,P),[(.63,0),(.66,.5)]),c,(.27,.28,.23));c=snowed(n,c,.38,.97,.8,.09,.435);return n.pbr(Base_Color=c,Roughness=n.math('MULTIPLY_ADD',n.math('ADD',a,ms),.35,.20),Normal=n.bump(n.math('ADD',b,ms),.5,.012))
_box=box
def roof(w,d,h,z,mat,rib=.17,lift=.34,gab=.62,ridge=True,dk=None):
    """as land.roof, with overlapping rows of tiles and round end caps along the eaves"""
    rows=max(8,round(d/2/.21));nx,ny=int(w/rib*8)+1,rows*2*7+1;X,Y=np.meshgrid(np.linspace(-w/2,w/2,nx),np.linspace(-d/2,d/2,ny));ex=w/2-abs(X);ey=d/2-abs(Y);side=ex<ey*1.0;t=np.minimum(ex,ey)/(d/2);t=np.where(side&(t>gab*.62),ey/(d/2),t);side=side&(t==np.minimum(ex,ey)/(d/2))
    zf=lambda t,cx,cy:h*(.42*t+.58*t**1.9)+lift*(cx**5*cy**3+.35*cy**8*cx**4);cx=abs(X)/(w/2);cy=abs(Y)/(d/2);Z=zf(t,cx,cy)
    q=np.where(side,Y,X);Z+=.042*np.abs(np.cos(q*math.pi/rib))**.55*(t<.985);fr=(t*rows)%1;Z+=.034*(1-fr)*(t<.985);v=np.stack([X,Y,Z],-1).reshape(-1,3);i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel()
    o=obj('roof',mesh('roof',v,np.stack([i,i+1,i+nx+1,i+nx],1)),mat,(0,0,z),smooth=False);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.10;s.offset=-1
    V=[];F=[] # eave caps
    def cap_(x,y,zz,nxn):
        b=len(V);r=rib*.36;V.append((x+nxn[0]*.045,y+nxn[1]*.045,zz))
        for k in range(10):a=k*.6283;V.append((x+nxn[0]*.04+(-nxn[1])*r*math.cos(a),y+nxn[1]*.04+nxn[0]*r*math.cos(a),zz+r*math.sin(a)))
        F.extend((b,b+1+k,b+1+(k+1)%10) for k in range(10))
    for s_ in(-1,1):
        for k in range(-int(w/2/rib),int(w/2/rib)+1):x=k*rib;cap_(x,s_*d/2,z+float(zf(0,abs(x)/(w/2),1))+.012,(0,s_))
        for k in range(-int(d/2/rib),int(d/2/rib)+1):y=k*rib;cap_(s_*w/2,y,z+float(zf(0,1,abs(y)/(d/2)))+.012,(s_,0))
    obj('caps',mesh('caps',V,np.array(F)),mat)
    if ridge:
        L=w-d*gab*.62;P=[(x*L/2,0,z+h+.06+.16*abs(x)**4) for x in np.linspace(-1,1,25)];tube(P,.105,mat,16);tube([(a,b,c-.12) for a,b,c in P],.13,mat,16);tube([(a,b,c-.26) for a,b,c in P],.155,mat,16)
        for s_ in(-1,1):lathe([(0,0),(.14,.0),(.10,.22),(.03,.42),(0,.46)],mat,(s_*L/2,0,z+h+.16),(0,s_*.25,0),14)
        for sx in(-1,1):
            for sy in(-1,1):
                P=[]
                for k in np.linspace(0,gab*.62,14):e=k*d/2;zz=h*(.42*k+.58*k**1.9)+lift*(1-k*2)**3*(k<.5)*1.0+.05;P.append((sx*(w/2-e),sy*(d/2-e),z+zz))
                tube(P,.078,mat,12)
land.roof=roof
GINKGO=[(.28,(.30,.16,.008)),(.5,(.62,.38,.018)),(.72,(.84,.60,.045)),(.92,(.74,.70,.14))]
def bamboo(seed,mat,cm,n=9,h=6.5,spread=.9):
    r=np.random.default_rng(seed);o0=set(D.objects);P=[];U=[];V=[]
    for i in range(n):
        x,y=r.normal(0,spread,2);l=r.uniform(-.10,.18);H=h*r.uniform(.75,1.15);pt=lambda t:np.array([x+l*H*t*t+.35*t**4,y+.05*H*t*t,H*(t-.03*t**6)]);m=16
        for k in range(m):a,b=pt(k/m),pt((k+.985)/m);rd=.038*(1-.75*k/m)+.004;tube([tuple(a),tuple(b)],rd,cm,8);tube([tuple(b-(b-a)*.03),tuple(b)],rd*1.18,cm,8)
        for k in range(int(m*.35),m):
            for q in range(5):
                c=pt((k+r.random())/m);a=r.uniform(0,6.283);d=np.array([math.cos(a),math.sin(a),-.1]);L=r.uniform(.4,1.0);tube([tuple(c),tuple(c+d*L*.6+np.array([0,0,.06])),tuple(c+d*L+np.array([0,0,-.10]))],.004,cm,4);j=26;t=r.uniform(.25,1.05,j)[:,None];p=c+d*L*t+r.normal(0,.09,(j,3));dn=d*.8+r.normal(0,.45,(j,3))+np.array([0,0,-.55]);dn/=np.linalg.norm(dn,axis=1)[:,None];s=np.cross(dn,r.normal(0,1,(j,3)));s/=np.linalg.norm(s,axis=1)[:,None];ln=r.uniform(.07,.13,j)[:,None];P.append(p);U.append(dn*ln);V.append(s*ln*.13)
    v,f=quads(*[np.concatenate(x) for x in(P,U,V)]);obj('bl',mesh('bl',v,f),mat);return [o for o in D.objects if o not in o0]
def under(new,loc,sc=1):
    e=D.objects.new('g',None);link(e);e.location=loc;e.scale=(sc,)*3
    for o in new:
        if o.parent is None:o.parent=e
def clear(x,y,r_):
    for o in list(D.objects):
        if o.name.split('.')[0]=='i' and math.hypot(o.location.x-x,o.location.y-y)<r_:D.objects.remove(o)
def zen(x,y,z,R_):
    """raked gravel round three stones"""
    n=N('gravel');P=pos(n);b=n.noise(55,5,.85,P);g=n.pbr(Base_Color=n.mix(n.ramp(b,[(.35,0),(.65,1)]),(.13,.122,.105),(.36,.34,.30)),Roughness=.95,Normal=n.bump(b,.9,.02));K=((-.30,.22,.50),(.42,.30,.36),(.12,-.42,.28));m=420;X,Y=np.meshgrid(np.linspace(-1,1,m),np.linspace(-1,1,m));rr=np.hypot(X,Y);d=np.min([np.hypot(X-a,Y-b)-c*.42 for a,b,c in K],0);h=np.where(d<.17,np.cos(d*R_*42),np.cos(Y*R_*36));Z=.018*h*(rr<.95)+.10*(rr<.985)-.35*(rr>=1);i=np.arange((m-1)*m).reshape(m-1,m)[:,:-1].ravel();keep=(rr.ravel()[i]<1.02);i=i[keep];obj('zen',mesh('zen',np.stack([X*R_*1.25,Y*R_,Z],-1).reshape(-1,3),np.stack([i,i+1,i+m+1,i+m],1)),g,(x,y,z),smooth=True);return [(x+a*R_*1.25,y+b*R_,c) for a,b,c in K]
def ground():
    """meadow floor: earth, moss, dry grass and fallen leaves in patches"""
    n=N('gr');P=pos(n);a=n.noise(.30,12,.68,P);m=n.noise(.9,12,.74,P,.5);b=n.noise(9,12,.8,P);f=n.noise(60,6,.8,P);c=n.mix(n.ramp(a,[(.36,0),(.62,1)]),(.030,.044,.010),(.135,.110,.034));c=n.mix(n.ramp(m,[(.50,0),(.62,.85)]),c,(.044,.066,.012));c=n.mix(n.ramp(m,[(.34,.9),(.43,0)]),c,(.070,.044,.024))
    c=n.mix(n.ramp(b,[(.42,.75),(.60,0)]),c,(.014,.016,.006));c=n.mix(n.ramp(f,[(.60,0),(.70,.7)]),c,(.20,.165,.070));cell=n.n('TexVoronoi',i={'Vector':P,'Scale':9.});lf=n.math('MULTIPLY',n.ramp(cell.outputs[0],[(.15,1),(.19,0)]),n.ramp(n.noise(.35,7,.7,P),[(.52,0),(.62,.9)]));c=n.mix(lf,c,(.34,.080,.018))
    c=snowed(n,c,.30,.97,.55,.08,.40)
    return n.pbr(Base_Color=c,Roughness=.95,Normal=n.bump(n.math('ADD',n.math('ADD',a,m),b),1.,.11))
def paving():
    n=N('wet');P=pos(n);r=n.n('ObjectInfo').outputs['Random'];a=n.noise(1.1,9,.65,P);b=n.noise(13,12,.76,P);g=n.noise(120,3,.8,P);c=n.mix(n.ramp(b,[(.30,0),(.72,1)]),(.060,.058,.056),(.235,.222,.200));c=n.mix(n.math('MULTIPLY',r,.62),c,n.mix(b,(.055,.050,.047),(.170,.140,.110)));c=n.mix(n.ramp(g,[(.58,0),(.67,.55)]),c,(.035,.034,.035))
    ck=n.ramp(n.n('TexVoronoi',feature='DISTANCE_TO_EDGE',i={'Vector':n.n('Mix',data_type='VECTOR',i={0:.2,4:P,5:n.n('TexNoise',i={'Vector':P,'Scale':3.,'Detail':8.}).outputs[1]}).outputs[1],'Scale':1.0}).outputs[0],[(0,.8),(.007,0)]);c=n.mix(ck,c,(.020,.020,.015))
    c=n.mix(n.ramp(n.noise(5,12,.8,P),[(.60,0),(.635,.65)]),c,(.30,.31,.235));ms=n.ramp(n.math('ADD',n.math('MULTIPLY',n.noise(2.1,12,.78,P),.75),n.math('MULTIPLY',b,.3)),[(.545,0),(.61,.9)]);c=n.mix(ms,c,n.mix(b,(.022,.038,.007),(.100,.125,.022)));c=snowed(n,c,.5,.9,1.3,.07,.52)
    return n.pbr(Base_Color=c,Roughness=n.math('MAXIMUM',n.ramp(a,[(.42,.20),(.6,.62)]),n.math('MULTIPLY',ms,.9)),Normal=n.bump(n.math('SUBTRACT',n.math('ADD',b,n.math('MULTIPLY',ms,.6)),n.math('MULTIPLY',ck,.6)),.8,.028))
def leafy(nm,stops,tr=.45,rough=.55):
    """leaves with their own colour each, deeper at the back of the tree, a little shine"""
    n=N(nm);g=n.n('NewGeometry').outputs['Random Per Island'];o=n.n('ObjectInfo').outputs['Random'];v=n.noise(1.1,5,.6,pos(n));k=n.math('ADD',n.math('MULTIPLY',g,.55),n.math('ADD',n.math('MULTIPLY',o,.18),n.math('MULTIPLY',v,.42)));c=n.ramp(k,stops)
    if WIN and nm in('needle','fern','susuki') and max(q[1][2] for q in stops)>.05:
        zz=n.math('ABSOLUTE',n.n('SeparateXYZ',i={0:n.n('NewGeometry').outputs['True Normal']}).outputs[2]);c=n.mix(n.math('MULTIPLY',n.ramp(n.math('ADD',n.math('MULTIPLY',zz,.6),n.math('MULTIPLY',g,.4)),[(.46,0),(.70,1)]),.92 if nm=='needle' else .55),c,(.80,.84,.90))
    d=n.n('BsdfPrincipled',i={'Base Color':c,'Roughness':rough,'Specular IOR Level':.25});t=n.n('BsdfTranslucent',i={0:c});return n.surf(n.n('MixShader',i={0:tr,1:d.outputs[0],2:t.outputs[0]}).outputs[0])
MAPLE=[(.28,(.20,.010,.006)),(.46,(.46,.030,.009)),(.62,(.70,.105,.014)),(.78,(.84,.27,.035)),(.92,(.88,.46,.08))]
NEEDLE=[(.25,(.010,.024,.013)),(.55,(.034,.062,.026)),(.85,(.105,.130,.045))]
SUSUKI=[(.22,(.20,.115,.040)),(.5,(.46,.315,.135)),(.72,(.70,.56,.34)),(.9,(.86,.77,.58))]
MEADOW=[(.22,(.030,.046,.010)),(.48,(.085,.105,.022)),(.68,(.20,.180,.055)),(.88,(.36,.275,.105))]
if WIN:
    MAPLE=[(.28,(.075,.026,.012)),(.5,(.17,.060,.022)),(.72,(.30,.115,.040)),(.92,(.42,.20,.08))];GINKGO=[(.3,(.16,.10,.03)),(.8,(.36,.26,.10))]
    NEEDLE=[(.25,(.012,.024,.018)),(.55,(.040,.064,.046)),(.80,(.12,.150,.125)),(.93,(.42,.47,.50))]
    SUSUKI=[(.22,(.24,.170,.095)),(.5,(.50,.41,.28)),(.72,(.74,.67,.55)),(.9,(.90,.87,.82))]
    MEADOW=[(.22,(.050,.048,.024)),(.48,(.145,.125,.066)),(.68,(.29,.255,.165)),(.88,(.55,.53,.48))]
def twigs(T,seed,h,mat,loc):
    """bare crown: every branch end splits into fine twigs, one mesh"""
    r=np.random.default_rng(seed+500);V=[];F=[]
    def tw(p,d,L,w,lv):
        P=[p]
        for k in range(4):d=d+r.normal(0,.17,3)+np.array([0,0,.05]);d=d/np.linalg.norm(d);p=p+d*L/4;P.append(p)
        a=np.cross(d,[0.,0,1.]);a/=np.linalg.norm(a)+1e-6;b=np.cross(d,a);o=len(V)
        for k,q in enumerate(P):
            ww=w*(1-.72*k/4)
            for t in(0,2.094,4.189):V.append(tuple(q+ww*(a*math.cos(t)+b*math.sin(t))))
        for k in range(4):
            for t in range(3):F.append((o+3*k+t,o+3*k+(t+1)%3,o+3*k+3+(t+1)%3,o+3*k+3+t))
        if lv<3:
            for k in range(3):q=d*.7+r.normal(0,.55,3)+np.array([0,0,.12]);tw(P[r.integers(1,5)],q/np.linalg.norm(q),L*.66,w*.60,lv+1)
    c=T.mean(0);S=T[::max(1,len(T)//150)]
    for p in S:q=(p-c)*np.array([1,1,.7]);q=q/(np.linalg.norm(q)+1e-6)+r.normal(0,.45,3)+np.array([0,0,.25]);tw(p,q/np.linalg.norm(q),h*.105,h*.0016,0)
    obj('tw',mesh('tw',V,np.array(F)),mat,loc)
def blades(seed,mat,n=120,h=.5,spread=.4,w=.010,curl=.8):
    """broad arching blades: sedge, iris, reeds"""
    r=np.random.default_rng(seed);v=[];f=[];K=7
    for i in range(n):
        x,y=r.normal(0,spread,2);a=r.uniform(0,6.283);b=r.uniform(.15,1)*curl;L=h*r.uniform(.6,1.2);d=np.array([math.cos(a),math.sin(a)]);s0=len(v)
        for k in range(K):
            t=k/(K-1);q=w*(1-t**2.2)*(.6+t);p=(x+d[0]*b*L*t*t,y+d[1]*b*L*t*t,L*(t-.45*b*t**3));v+=[(p[0]-q*d[1],p[1]+q*d[0],p[2]),(p[0]+q*d[1],p[1]-q*d[0],p[2]+.2*q)]
        f+=[(s0+2*k,s0+2*k+1,s0+2*k+3,s0+2*k+2) for k in range(K-1)]
    me=mesh('bl%d'%seed,v,np.array(f));me.materials.append(mat);return me
def shrub(seed,mat,n=5200,r0=.6,leaf=.030):
    r=np.random.default_rng(seed);U=r.normal(0,1,(n,3));U/=np.linalg.norm(U,axis=1)[:,None];U[:,2]=abs(U[:,2]);R_=r0*r.uniform(.80,1.03,n)*(1+.16*np.sin(U[:,0]*5+seed)*np.cos(U[:,1]*6));P=U*R_[:,None]*np.array([1.15,1.05,.80]);A=U*.5+r.normal(0,.7,(n,3));A/=np.linalg.norm(A,axis=1)[:,None];B=np.cross(A,r.normal(0,1,(n,3)));B/=np.linalg.norm(B,axis=1)[:,None];s=leaf*r.uniform(.6,1.3,n)[:,None]
    v,f=quads(P,A*s,B*s*.55);me=mesh('sh%d'%seed,v,f);me.materials.append(mat);return me
def lily(seed,stem,red,n=7,spread=.28):
    """red spider lilies (higanbana)"""
    r=np.random.default_rng(seed);v=[];f=[];mi=[]
    def strip(P,w,side,m):
        b=len(v)
        for k,p in enumerate(P):q=w*(1-.75*k/(len(P)-1));v.append(tuple(p-side*q));v.append(tuple(p+side*q))
        for k in range(len(P)-1):f.append((b+2*k,b+2*k+1,b+2*k+3,b+2*k+2));mi.append(m)
    for i in range(n):
        x,y=r.normal(0,spread,2);h=r.uniform(.34,.56);l=r.normal(0,.05,2);c=np.array([x+l[0],y+l[1],h])
        for s in(np.array([1.,0,0]),np.array([0,1.,0])):strip([np.array([x,y,0]),np.array([x+l[0]*.4,y+l[1]*.4,h*.5]),c],.006,s,0)
        for k in range(30):
            a=r.uniform(0,6.283);d=np.array([math.cos(a),math.sin(a),0]);sd=np.array([-d[1],d[0],0]);thin=k%3==0;L=r.uniform(.11,.15) if thin else r.uniform(.075,.10);strip([c+d*L*t+np.array([0,0,(.10*math.sin(t*2.4)+(.05*t if thin else -.05*t*t))]) for t in(0,.3,.6,.85,1.)],.0025 if thin else .0065,sd,1)
    me=mesh('ly%d'%seed,v,np.array(f));me.materials.append(stem);me.materials.append(red);me.polygons.foreach_set('material_index',mi);return me
def pads(seed,mat,pink,n=26,spread=1.0,flowers=2):
    r=np.random.default_rng(seed);v=[];f=[];mi=[];C=[]
    for i in range(n*6):
        x,y=r.normal(0,spread,2)*np.array([1.3,.8]);s=r.uniform(.11,.24)
        if any(math.hypot(x-a,y-b)<(s+q)*.92 for a,b,q in C):continue
        C.append((x,y,s));b=len(v);v.append((x,y,.004));a0=r.uniform(0,6.283)
        for k in range(17):a=a0+.18+k/16*(6.283-.36);v.append((x+s*math.cos(a),y+s*math.sin(a),.010+.012*r.random()+.012*math.sin(a*3)))
        for k in range(16):f.append((b,b+1+k,b+2+k));mi.append(0)
        if len(C)>=n:break
    for x,y,s in C[:flowers]:
        for ring,(m,l,el) in enumerate(((9,.15,.5),(8,.13,.95),(6,.10,1.3))):
            for k in range(m):
                a=k/m*6.283+ring*.4;d=np.array([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]);sd=np.array([-math.sin(a),math.cos(a),0])*.035;o=np.array([x+.05,y,.03]);b=len(v);v+= [tuple(o),tuple(o+d*l*.6-sd),tuple(o+d*l),tuple(o+d*l*.6+sd)];f+=[(b,b+1,b+2),(b,b+2,b+3)];mi+=[1,1]
    me=mesh('pd%d'%seed,v,np.array(f));me.materials.append(mat);me.materials.append(pink);me.polygons.foreach_set('material_index',mi);return me
def only_on(o,names):
    """a light that touches nothing but the things whose names start so"""
    c=D.collections.get('_lit') or D.collections.new('_lit')
    if not len(c.objects):
        for q in D.objects:
            if q.name.startswith(names):c.objects.link(q)
    o.light_linking.receiver_collection=c
def dress(E):
    """planting: E = valley()'s own names"""
    H1,px,gd,PO,HQ,LIB,JR,GO,SM,BL,CB,T,st,q=[E[k] for k in 'H1 px gd PO HQ LIB JR GO SM BL CB T st q'.split()];r=np.random.default_rng(4);U=r.uniform
    put=lambda me,x,y,s,a=None,dz=-.03:_put(me,x,y,H1(x,y)+dz,s,U(0,6.28) if a is None else a)
    def _put(me,x,y,z,s,a):o=link(D.objects.new('i',me));o.location=(x,y,z);o.scale=(s,)*3;o.rotation_euler=(U(-.06,.06),U(-.06,.06),a)
    sed=leafy('fern',[(.25,(.022,.044,.010)),(.55,(.062,.100,.020)),(.85,(.20,.215,.055))],.35);box_=leafy('fern',[(.25,(.012,.026,.008)),(.6,(.034,.062,.014)),(.88,(.095,.125,.030))],.25,.4);rs=leafy('maple',[(.3,(.24,.012,.010)),(.6,(.48,.035,.014)),(.9,(.66,.13,.03))],.4);stem=leafy('fern',[(.3,(.05,.09,.02)),(.8,(.10,.15,.03))],.2);hig=leafy('fern',[(.3,(.55,.008,.010)),(.8,(.86,.045,.022))],.35);wh=leafy('fern',[(.3,(.62,.58,.48)),(.8,(.85,.82,.74))],.3)
    pad=leafy('pad',[(.3,(.022,.052,.014)),(.6,(.060,.110,.026)),(.9,(.17,.185,.045))],.1,.28);pk=leafy('padf',[(.3,(.80,.42,.48)),(.8,(.92,.74,.76))],.4)
    hyd=leafy('fern',[(.25,(.06,.10,.34)),(.5,(.16,.18,.56)),(.72,(.34,.24,.62)),(.92,(.58,.50,.78))],.3);bam=leafy('fern',[(.25,(.030,.070,.012)),(.6,(.085,.150,.026)),(.9,(.26,.29,.06))],.45);n=N('culm');cm=n.pbr(Base_Color=n.mix(n.noise(3,8,.7,pos(n)),(.055,.105,.022),(.22,.26,.075)),Roughness=.38);gk=leafy('maple',GINKGO,.5)
    if WIN:hyd=leafy('fern',[(.25,(.10,.085,.075)),(.6,(.26,.22,.19)),(.92,(.48,.46,.46))],.3);pad=leafy('pad',[(.3,(.050,.038,.016)),(.9,(.19,.14,.06))],.1,.4);sed=leafy('fern',[(.25,(.030,.040,.014)),(.6,(.11,.105,.045)),(.9,(.36,.34,.24))],.35)
    HY=[shrub(236+i,hyd,5200,.5,.034) for i in range(2)]
    S=[blades(200+i,sed,130,.46,.26) for i in range(4)];RD=[blades(210+i,sed,70,1.05,.22,.011,.35) for i in range(4)];B_=[shrub(220+i,box_) for i in range(3)];RB=[shrub(230+i,rs) for i in range(2)];LY=[shrub(240+i,hig,34,.30,.020) for i in range(4)] if WIN else [lily(240+i,stem,hig) for i in range(4)];WD=[shrub(250+i,wh,60,.34,.022) for i in range(3)];PD=[pads(260+i,pad,pk,flowers=0 if WIN else i) for i in range(3)]
    def rock(x,y,s,dz=-.25,sq=.72):lathe([(0,0),(.9,.0),(1.02,.25),(.92,.55),(.62,.82),(.25,.96),(0,1)],st,(x,y,H1(x,y)+dz*s),(0,0,U(0,6)),seg=72,fn=lambda a,rr,z,t:rr*(1+.30*noise.noise(Vector((math.cos(a)*1.3+x,math.sin(a)*1.3+y,z*2)))+.10*noise.noise(Vector((math.cos(a)*4+x,math.sin(a)*4,z*6+y)))),sc=(s,s*U(.7,1),s*sq))
    # beside the stone path: stones, sedge, moss-green mounds, red spider lilies
    y=-27.
    while y<HQ[1]-6.2:
        for s in(-1,1):
            x=float(px(y))+s*U(1.45,1.62)
            if U()<.62:rock(x,y+U(-.2,.2),U(.10,.22))
            if U()<.75:put(S[r.integers(4)],x+s*U(.15,.5),y+U(-.3,.3),U(.45,.9))
            if U()<.34 and y>-22:put(LY[r.integers(4)],x+s*U(.7,1.6),y+U(-.4,.4),U(.8,1.15))
        y+=.5
    # drifts of lilies and small white flowers in the open meadow
    dr=[(SM[0]-3.0,SM[1]+.2,.7,10),(SM[0]+3.3,SM[1]-1.0,.8,12),(-6.4,-16.5,.8,9),(2.6,-15.8,.7,9),(PO[0]-PO[2]*.98,PO[1]-4.5,.8,8)]
    if T:dr=[(SM[0]-2.3,SM[1]-1,.6,9),(SM[0]+2.6,SM[1]-1.6,.7,12),(-3.4,-15,.7,8),(3.,-20,.7,8)]
    for a,b,sp,c in dr:
        for k in range(c):
            x,y=a+r.normal(0,sp),b+r.normal(0,sp)
            if H1(x,y)>-.3 and abs(x-px(y))>1.8 and math.hypot(x-SM[0],y-SM[1])>1.9:put(LY[r.integers(4)],x,y,U(.8,1.2))
    c=0
    while c<int(420*q):
        y=-27+r.random()**1.4*46;x=U(-1,1)*(y+CB[0])*CB[1];d=float(fbm(np.array([x*.22+3]),np.array([y*.22+8]),3,71)[0]);c+=1
        if d<.47 or H1(x,y)<-.3 or abs(x-px(y))<1.8 or E['busy'](x,y,-1):continue
        put(WD[r.integers(3)],x,y,U(.5,1.),dz=.10);put(S[r.integers(4)],x+U(-.3,.3),y,U(.5,1))
    # clipped mounds round the buildings
    for (a,b),rad,m in((HQ,7.6,20),(LIB,4.6,11),(JR,3.2,8),(BL,3.0,8)):
        for k in range(m):
            t=k/m*6.283+U(-.15,.15);x,y=a+rad*math.cos(t)*1.12,b+rad*math.sin(t)*(.86 if (a,b)==HQ else 1)
            if abs(x-px(y))<2.6 and y<HQ[1] or (math.sin(t)<-.55 and abs(math.cos(t))<.62 and (a,b)!=HQ):continue
            put((HY if (a,b)==BL and U()<.75 else RB if U()<.22 else B_)[r.integers(2)],x,y,U(.55,1.05),dz=-.06)
            if U()<.5:rock(x+U(-.6,.6),y-U(.4,.9),U(.16,.38))
    # the water's edge: stones, reeds, iris; pads on the water
    n_=int(120*(PO[2]+PO[3])/20)
    for k in range(n_):
        t=k/n_*6.283+U(-.03,.03);lo,hi=.6,1.5
        for _ in range(16):
            m=(lo+hi)/2
            if H1(PO[0]+PO[2]*m*math.cos(t),PO[1]+PO[3]*m*math.sin(t))<-.50:lo=m
            else:hi=m
        x,y=PO[0]+PO[2]*lo*math.cos(t),PO[1]+PO[3]*lo*math.sin(t);front=math.sin(t)<-.25
        if U()<.80:rock(x+U(-.15,.15),y+U(-.15,.15),U(.12,.42) if U()<.8 else U(.5,.8),-.18)
        if U()<(.34 if front else .5):put(RD[r.integers(4)],x-math.cos(t)*.2,y-math.sin(t)*.2,U(.45,.75) if front else U(.7,1.15),dz=-.05)
        if U()<.6:put(S[r.integers(4)],x+math.cos(t)*.4,y+math.sin(t)*.4,U(.7,1.2))
    for a,b,k in((-.62,-.30,0),(-.50,.35,1),(.10,-.62,2),(.62,-.18,1),(.35,.55,0),(-.15,.70,2)):
        o=link(D.objects.new('pads',PD[k]));o.location=(PO[0]+PO[2]*a,PO[1]+PO[3]*b,-.548);o.rotation_euler=(0,0,U(0,6));o.scale=(1.1,1.1,1)
    # rough growth on the slopes so nothing is bare
    c=0
    while c<int(1500*q):
        c+=1;y=U(14,64);x=U(-1,1)*(y+CB[0])*min(CB[1],.72)
        if E['busy'](x,y,0):continue
        k=U();put(E['P'][r.integers(5)] if k<.40 else E['G'][r.integers(5)] if k<.80 else B_[r.integers(3)] if k<.95 else RB[0],x,y,U(.8,1.5)*(1+.35*(k>.40)*(k<.8)),dz=-.1)
    for k in range(40):
        y=U(18,60);x=U(-1,1)*(y+CB[0])*.7
        if not E['busy'](x,y,0):rock(x,y,U(.4,1.3),-.3)
    # Journal: bamboo behind the hut and a raked stone garden beside it
    for i,(a,b,s) in enumerate(((-3.4,2.6,1.),(-2.0,3.6,.9),(3.1,2.9,.85),(-4.0,.4,.8)) if not T else ((-3.0,2.6,.8),(-1.8,3.4,.8),(2.9,2.6,.7))):x,y=JR[0]+a,JR[1]+b;under(bamboo(300+i,bam,cm,8),(x,y,H1(x,y)-.05),s)
    zx,zy,zr=(JR[0]+4.5,JR[1]-.9,1.75) if not T else (JR[0]+3.25,JR[1]-1.7,1.0);clear(zx,zy,zr*1.45);[clear(zx-.1*k,zy-zr-.45*k,zr*1.15) for k in range(1,5)]
    for a,b,c in zen(zx,zy,H1(zx,zy)-.02,zr):rock(a,b,c*.95*(zr/1.75),-.06,1.0)
    for k in range(26):t=k/26*6.283;rock(zx+math.cos(t)*zr*1.31,zy+math.sin(t)*zr*1.05,U(.13,.22),-.2)
    # Library: a carpet of gold under the ginkgo
    for i,(x,y) in enumerate(((-9.4,7.5),(LIB[0]+3,LIB[1]-6)) if T else ((-12.4,10.5),(-15.6,8.6),(-27,8))):
        L=leaves(330+i,520,(5.5,4.5,0),.05,gk);me=L.data;n_=len(me.vertices);co=np.empty(n_*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);co[:,2]+=E['hf'](co[:,0]+x,co[:,1]+y)+.10;me.vertices.foreach_set('co',co.ravel());L.location=(x,y,0)
def noren(pv):
    """HQ's half curtain with the house mark"""
    r=leafy('banq',[(.3,(.30,.018,.008)),(.8,(.44,.034,.012))],.3);w=plain('norw',(.72,.64,.52),.9)
    for k in range(6):
        x0=-4.2+k*1.42;n_,m=14,12;v=[(x0+1.34*i/(n_-1),-2.86+.035*math.sin(i*1.1+k*2)*j/m,4.30-.80*j/(m-1)) for j in range(m) for i in range(n_)];f=np.array([(j*n_+i,j*n_+i+1,(j+1)*n_+i+1,(j+1)*n_+i) for j in range(m-1) for i in range(n_-1)],np.int32);obj('noren',mesh('noren',v,f),r,smooth=True);c=(x0+.67,-2.925,3.90);tube([(c[0]+.20*math.cos(a),c[1],c[2]+.20*math.sin(a)) for a in np.linspace(0,6.283,28)],.018,w,6);tube([(c[0]-.2,c[1],c[2]),(c[0]+.2,c[1],c[2])],.016,w,6)
    cyl(.035,8.8,pv,(-4.4,-2.86,4.32),(0,math.pi/2,0))
def sacred(pv):
    """Goals: the twisted rope and paper streamers on the gate, and a rack of wishes"""
    n=N('rope');s=n.n('TexWave',bands_direction='DIAGONAL',i={'Vector':n.co('Object'),'Scale':3.2,'Distortion':.4}).outputs[1];rp=n.pbr(Base_Color=n.mix(s,(.16,.10,.040),(.56,.42,.20)),Roughness=.9,Normal=n.bump(s,1.,.05));wp=leafy('banp',[(.3,(.74,.72,.66)),(.8,(.88,.86,.80))],.4);z=lambda x:4.86-.42*(1-(x/3.25)**2)
    for a in range(3):tube([(x,-.30+.055*math.sin(x*7+a*2.094),z(x)+.055*math.cos(x*7+a*2.094)) for x in np.linspace(-3.25,3.25,150)],.075,rp,10)
    for x in(-2.2,-.75,.75,2.2):
        for sd in(-1,1):
            zz=z(x)-.08;xx=x+sd*.05;v=[];f=[]
            for k in range(4):b=len(v);o=sd*(.075 if k%2 else 0)+sd*.05*k*.4;v+=[(xx+o,-.33-.02*k,zz-.21*k),(xx+o+sd*.15,-.33-.02*k,zz-.21*k),(xx+o+sd*.15,-.35-.02*k,zz-.21*(k+1.12)),(xx+o,-.35-.02*k,zz-.21*(k+1.12))];f.append((b,b+1,b+2,b+3))
            obj('shide',mesh('shide',v,np.array(f)),wp)
    X,Y=-5.7,-3.6
    for s in(-1,1):cyl(.06,1.9,pv,(X+s*1.15,Y,0),seg=16)
    for h in(.75,1.2,1.65):box((2.5,.05,.06),pv,(X,Y,h))
    box((2.9,.5,.05),pv,(X,Y-.05,1.98),(.28,0,0));r=np.random.default_rng(5);wd=plain('emaw',(.50,.31,.14),.7);rd=plain('emar',(.55,.06,.02),.7)
    for h in(.72,1.17,1.62):
        for k in range(9):x=X-1.0+k*.25+r.uniform(-.03,.03);box((.20,.018,.14),wd,(x,Y-.05,h-.10),(r.uniform(-.1,.1),r.uniform(-.12,.12),0),.004);box((.05,.02,.05),rd,(x,Y-.062,h-.10),bev=.002)
