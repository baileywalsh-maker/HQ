from lib import *
HOT=(1,.36,.1)
def lantern_stone(x,y,z=0,s=1,lit=1,st=None,pp=None):
    """stone ishidoro lantern"""
    a=[]
    a.append(lathe([(0,0),(.30,0),(.31,.10),(.22,.16),(.13,.2),(.105,.3),(.10,.85),(.14,.92),(.27,1.0),(.29,1.08),(.0,1.08)],st,(x,y,z),seg=6,smooth=False,rot=(0,0,.52)))
    for i in range(6):
        t=.52+i*math.pi/3;a.append(box((.045,.045,.30),st,(x+.2*math.cos(t),y+.2*math.sin(t),z+1.23),(0,0,t),.008))
    q=cyl(.165,.27,pp,(x,y,z+1.095),seg=24);q.visible_shadow=False;a.append(q)
    a.append(lathe([(0,1.375),(.24,1.375),(.47,1.36),(.50,1.40),(.36,1.50),(.17,1.64),(.09,1.70),(.0,1.70)],st,(x,y,z),seg=6,smooth=False,rot=(0,0,.52)))
    a.append(lathe([(0,1.68),(.07,1.70),(.10,1.76),(.075,1.83),(.02,1.9),(0,1.92)],st,(x,y,z),seg=24))
    if lit:light('POINT',(x,y,z+1.24),95*lit,HOT,.10)
def torii(y,z,s,red,blk,st):
    X=1.75*s
    for sx in(-1,1):
        lathe([(.215*s,0),(.21*s,.4),(.195*s,3.3*s),(.0,3.3*s)],red,(sx*X,y,z),(0,-sx*.028,0),40);lathe([(0,0),(.36*s,0),(.38*s,.12),(.31*s,.22),(.0,.23)],st,(sx*X,y,z),seg=36);lathe([(.24*s,.2),(.245*s,.62),(.21*s,.63)],blk,(sx*X,y,z),seg=40)
    box((4.35*s,.17*s,.30*s),red,(0,y,z+2.62*s),bev=.015)
    for sx in(-1,1):box((.12*s,.24*s,.14*s),blk,(sx*X+sx*.34*s,y,z+2.66*s),bev=.01)
    box((.36*s,.12*s,.55*s),blk,(0,y-.02,z+3.03*s),bev=.01)
    def beam(w,t,d,z0,mat,cu,ov=0):
        v=[];f=[];K=33
        for k in range(K):
            u=2*k/(K-1)-1;zz=z0+cu*abs(u)**2.6*s;x=u*w/2+ (ov*u);v+=[(x*(1),-d/2,zz),(x,d/2,zz),(x+u*.05*s,d/2+.0,zz+t),(x+u*.05*s,-d/2,zz+t)]
        for k in range(K-1):
            for q in range(4):a=k*4+q;b=k*4+(q+1)%4;f.append((a,b,b+4,a+4))
        f+=[(3,2,1,0),(4*K-4,4*K-3,4*K-2,4*K-1)];o=obj('bm',mesh('bm',v,f),mat,(0,y,z));m=o.modifiers.new('b','BEVEL');m.width=.012;m.segments=2
    beam(4.9*s,.24*s,.26*s,3.27*s,red,.20);beam(5.25*s,.16*s,.42*s,3.51*s,blk,.23);beam(5.4*s,.05*s,.52*s,3.67*s,blk,.24)
def pines(hf,area,n,seed,mat,h=(9,16),avoid=None,kinds=4,dens=1):
    ms=[conifer(seed+i,12,mat,dens=dens) for i in range(kinds)];r=R;out=[];k=0
    while k<n:
        x=r.uniform(area[0],area[1]);y=r.uniform(area[2],area[3])
        if avoid and avoid(x,y):continue
        ms_=ms[k%kinds];inst(ms_,[(x,y,float(hf(np.array([x]),np.array([y]))[0])-.2,r.uniform(*h)/12,r.uniform(0,6.28))]);k+=1
def needle():
    n=N('needle');r=n.n('ObjectInfo').outputs['Random'];g=n.n('NewGeometry').outputs['Random Per Island'];c=n.mix(g,(.008,.013,.008),(.03,.036,.016))
    d=n.n('BsdfDiffuse',i={0:c});t=n.n('BsdfTranslucent',i={0:c});return n.surf(n.n('MixShader',i={0:.35,1:d.outputs[0],2:t.outputs[0]}).outputs[0])
def maple():
    n=N('maple');g=n.n('NewGeometry').outputs['Random Per Island'];c=n.mix(g,(.5,.03,.008),(.85,.16,.02));d=n.n('BsdfDiffuse',i={0:c});t=n.n('BsdfTranslucent',i={0:c});return n.surf(n.n('MixShader',i={0:.5,1:d.outputs[0],2:t.outputs[0]}).outputs[0])

def goals(lit=6):
    """torii path up a cedar forest, wet stone steps, stone lanterns = milestones"""
    reset();world((.0016,.0024,.0045),(.012,.0065,.006),1)
    st=stone(moss=.75);red=lacquer();blk=plain('blk',(.012,.011,.012),.4);nd=needle();G=3.1
    rise=lambda y:np.clip((y-3)*.115,0,None)
    def hf(x,y):
        b=np.where(abs(x)<2.0,0,(abs(x)-2.0));return rise(y)-.12+np.minimum(b*.35,2.6+b*.12)*1.0+(fbm(x*.5,y*.5,6,1)-.5)*np.minimum(b,1.5)*.9+(fbm(x*3,y*3,4,2)-.5)*.10
    n=N('soil');a=n.noise(2,10,.7);b=n.noise(30,8,.7);soil=n.pbr(Base_Color=n.mix(n.ramp(a,[(.4,0),(.6,1)]),(.014,.010,.007),(.017,.024,.008)),Roughness=.9,Normal=n.bump(n.math('ADD',a,b),.9,.06));terrain(60,72,300,360,hf,soil,(0,26,0))
    n=N('wet');a=n.noise(1.1,8,.6);b=n.noise(14,10,.7);wet=n.pbr(Base_Color=n.mix(b,(.012,.012,.014),(.05,.048,.048)),Roughness=n.ramp(a,[(.42,.06),(.6,.5)]),Normal=n.bump(b,n.ramp(a,[(.44,.02),(.62,.6)]),.02))
    y=-3.
    while y<44:                       # uneven stone slabs, turning into steps
        x=-1.45
        while x<1.4:
            w=R.uniform(.5,.95);w=min(w,1.5-x);d=.74;z=float(rise(np.array([y+.4]))[0]);z=round(z/.12)*.12
            box((w-.035,d-.035,.24),wet,(x+w/2,y+d/2,z-.11+R.uniform(-.008,.012)),(R.uniform(-.012,.012),R.uniform(-.01,.01),R.uniform(-.012,.012)),.022);x+=w
        y+=.76
    on=paper('on',(1,.40,.11),4.2);off=paper('off',st=0,base=(.12,.11,.10))
    for i in range(12):
        yy=2.2+i*G;z=float(rise(np.array([yy]))[0]);torii(yy,z-.05,1.0,red,blk,st)
        k=i;L=k<lit
        for sx in(-1,1):lantern_stone(sx*2.45,yy-1.15,float(rise(np.array([yy-1.15]))[0])-.02,1,1 if L else 0,st,on if L else off)
    pines(hf,(-26,26),160,3,nd,(11,22),lambda x,y:abs(x)<4.0 or y<1) if 0 else None
    pines(hf,(-24,24,2,60),150,3,nd,(11,22),lambda x,y:abs(x)<4.6)
    gm=N('fern');g=gm.n('NewGeometry').outputs['Random Per Island'];gm=gm.pbr(Base_Color=gm.mix(g,(.012,.02,.006),(.045,.05,.014)),Roughness=.6);cl=[grass(i,200,.42,.32,gm) for i in range(4)]
    for i in range(420):
        x=R.choice((-1,1))*R.uniform(1.75,6);y=R.uniform(-2,26);inst(cl[i%4],[(x,y,float(hf(np.array([x]),np.array([y]))[0])-.02,R.uniform(.6,1.4),R.uniform(0,6.28))])
    ml=maple();leaves(4,120,(6,16,3.4),.035,ml,(0,6,2.0));leaves(5,500,(5.4,22,.0),.045,ml,(0,8,.03))
    moon((0,900,338),92,2.1);light('SUN',(0,0,0),2.6,(1,.30,.13),.05,(math.radians(-70),0,0))
    fog((90,120,34),(0,48,16),.0075,(1,.93,.88),.55,.12)
    o=light('AREA',(-3,-8,7),420,(.42,.58,1),6);aim(o,(0,3,1.5));o=light('AREA',(5,-6,4),260,(1,.45,.25),4);aim(o,(0,3,2))
    cam((.0,-6.6,1.25),(0,6,3.75),24.5,5.6,(0,2.6,1.5),(0,-.062))
def katana_parts(hot=0,frac=.75):
    L=.71;K=160
    prof=[(-1,0),(-.55,.42),(.0,.80),(.30,1.0),(.92,.78),(1.0,.28),(1.0,-.28),(.92,-.78),(.30,-1.0),(0,-.80),(-.55,-.42)] # height(-1 edge..1 back), thickness
    v=[];at=[];ln=[];f=[];P=len(prof)
    for k in range(K+1):
        u=k/K;x=u*L;zc=.018*4*(u-.5)**2*-1+.018;zc=.020*(1-(2*(u-.42))**2)-.004;w=.0158-.0036*u;t=.0036-.0011*u;tip=max(0,(u-.945)/.055)
        for (h,q) in prof:
            hh=h*w
            if tip>0:lo=-w+2*w*tip**1.7;hh=max(hh,lo)*1.0;q=q*(1-tip**2.5*.9)
            v.append((x,q*t,zc*-1+hh+0));at.append((h+1)/2);ln.append(u)
        if k<K:
            for j in range(P):a=k*P+j;b=k*P+(j+1)%P;f.append((a,b,b+P,a+P))
    f+=[tuple(range(P))[::-1],tuple(range(K*P,K*P+P))]
    n=N('steel');h=n.attr('h');l=n.attr('l');wv=n.noise(46,3,.5,n.co('Object',(1,.001,.001)));wv2=n.noise(170,3,.5,n.co('Object',(1,.001,.3)))
    line=n.math('ADD',n.math('MULTIPLY_ADD',wv,.34,.10),n.math('MULTIPLY_ADD',wv2,.10,-.05));ham=n.math('MULTIPLY_ADD',n.math('SUBTRACT',line,h),14,.5,True)
    gr=n.noise(1,8,.75,n.co('Object',(60,900,900)),2.);rough=n.math('ADD',n.mix(ham,(.085,)*3,(.30,)*3),n.math('MULTIPLY',gr,.05));col=n.mix(ham,(.30,.31,.335),(.72,.72,.73));col=n.mix(n.ramp(h,[(.70,0),(.74,1)]),col,(.20,.205,.22))
    pr=n.n('BsdfPrincipled',i={'Base Color':col,'Metallic':1.,'Roughness':rough,'Normal':n.bump(gr,.05,.0004)});sh=pr.outputs[0]
    if hot:
        g=n.math('MULTIPLY_ADD',n.math('SUBTRACT',frac,l),30,.5,True);ed=n.ramp(h,[(0,1),(.45,.62),(1,.25)]);nz=n.math('MULTIPLY_ADD',n.noise(30,6,.7),.9,.45)
        tipg=n.math('POWER',n.math('SUBTRACT',1,n.math('MULTIPLY',n.math('ABSOLUTE',n.math('SUBTRACT',l,frac)),22),0,True),2);q=n.math('ADD',n.math('MULTIPLY',n.math('MULTIPLY',g,ed),nz),n.math('MULTIPLY',tipg,1.2))
        e=n.n('Emission',i={'Color':n.ramp(q,[(.05,(.4,.012,.001)),(.5,(1,.075,.006)),(1,(1,.24,.045))]),'Strength':n.math('MULTIPLY',q,hot)});sh=n.n('AddShader',i={0:sh,1:e.outputs[0]}).outputs[0]
    me=mesh('blade',v,f,{'h':at,'l':ln});root=D.objects.new('kat',None);link(root);o=obj('blade',me,n.surf(sh));parts=[o];m=o.modifiers.new('es','EDGE_SPLIT');m.split_angle=.32;me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    gold=plain('gold',(.62,.30,.09),.28,1);iron=N('iron');a=iron.noise(140,8,.7);iron=iron.pbr(Base_Color=iron.mix(a,(.02,.018,.018),(.07,.055,.05)),Metallic=.85,Roughness=iron.math('MULTIPLY_ADD',a,.35,.32),Normal=iron.bump(a,.5,.0006))
    z0=.0135 if 0 else .0
    def off(u):return -(.020*(1-(2*(u-.42))**2)-.004)
    hb=box((.026,.0095,.034),gold,(-.010,0,off(0)+.0),bev=.0012);parts.append(hb)
    def ts(a,r,z,t):return r*(1+.035*math.cos(4*a)) if r>.02 else r
    tb=lathe([(.008,0),(.036,0),(.0385,.0008),(.0395,.0025),(.0385,.0042),(.036,.005),(.008,.005)],iron,(-.0285,0,off(0)),(0,math.pi/2,0),96,ts);parts.append(tb)
    rim=lathe([(.0378,-.0002),(.0405,.0006),(.0410,.0025),(.0405,.0044),(.0378,.0052)],gold,(-.0285,0,off(0)),(0,math.pi/2,0),96,ts);parts.append(rim)
    for s in(1,-1):parts.append(cyl(.0165,.0022,gold,(-.0285-.0022 if s<0 else -.0235,0,off(0)),(0,math.pi/2,0),bev=.0005))
    # handle: slightly curved ellipse with ray skin and crossed wrap
    HL=.255;hx=lambda t:-.033-t*HL;hz=lambda t:off(0)+.006*t+.010*t*t;ea=lambda t:.0172-.0022*math.sin(math.pi*t);eb=lambda t:.0112-.0014*math.sin(math.pi*t)
    v=[];f=[];S=40;KK=60
    for k in range(KK+1):
        t=k/KK
        for i in range(S):a=2*math.pi*i/S;v.append((hx(t),eb(t)*math.cos(a),hz(t)+ea(t)*math.sin(a)))
    for k in range(KK):
        for i in range(S):a=k*S+i;b=k*S+(i+1)%S;f.append((a,b,b+S,a+S))
    n=N('ray');vo=n.n('TexVoronoi',i={'Scale':520.}).outputs[0];ray=n.pbr(Base_Color=n.mix(n.ramp(vo,[(.1,0),(.6,1)]),(.62,.55,.44),(.22,.18,.13)),Roughness=.45,Normal=n.bump(vo,1.,-.0012));parts.append(obj('ray',mesh('ray',v,f),ray,smooth=True))
    n=N('silk');w=n.n('TexWave',i={'Scale':420.,'Distortion':1.5}).outputs[1];b=n.noise(300,6,.7);silk=n.pbr(Base_Color=n.mix(b,(.006,.006,.008),(.035,.03,.032)),Roughness=.62,Sheen_Weight=.5,Normal=n.bump(n.math('ADD',w,b),.55,.0006))
    turns=11
    for sgn in(1,-1):
        for ph in(0,math.pi):
            v=[];f=[];M=1100;hw=.0049
            for k in range(M+1):
                t=.012+k/M*.976;a=sgn*(t*turns*math.pi)+ph;cross=.0011+.0007*math.cos(2*a*1)*sgn;tw=1
                for (o_,lift) in((-1,0),(-.55,.0013),(0,.0017),(.55,.0013),(1,0)):
                    tt=t+o_*hw/HL*.92;aa=a+0*o_;r=lift+cross*1.0;v.append((hx(tt),(eb(t)+r)*math.cos(aa),hz(t)+(ea(t)+r)*math.sin(aa)))
            for k in range(M):
                for j in range(4):a=k*5+j;f.append((a,a+1,a+6,a+5))
            parts.append(obj('ito',mesh('ito',v,np.array(f)),silk,smooth=True))
    for t,w in((.004,.012),(.985,.02)):
        parts.append(lathe([(0,-w/2),(1,-w/2),(1.10,-w/2+.0015),(1.12,0),(1.10,w/2-.0015),(1,w/2),(0,w/2)],gold,(hx(t),0,hz(t)),(0,math.pi/2,0),48,sc=(ea(t)+.0012,eb(t)+.0012,1)))
    for o in parts:o.parent=root
    return root
def hq(hot=0,frac=.75):
    """katana on a lacquer stand, moonlit room"""
    reset();world((.002,.0025,.004),(.004,.003,.003),1)
    k=katana_parts(hot,frac);k.location=(-.27,0,.262);k.rotation_euler=(0,math.radians(-1.2),0)
    lw=wood('lw',(.006,.004,.004),(.03,.012,.008),0,.25,.7,3);fl=wood('fl',(.010,.006,.004),(.05,.022,.011),0,.30,.35,1.4)
    box((1.05,.17,.026),lw,(.0,.0,.115),bev=.006);box((.95,.13,.018),lw,(.0,0,.093),bev=.005)
    for sx in(-.24,.31):                    # uprights with a hooked cradle
        P=[(-.017,.12),(.017,.12),(.013,.20),(.017,.236),(.030,.254),(.031,.262),(.022,.262),(.013,.247),(-.013,.247),(-.022,.262),(-.031,.262),(-.030,.254),(-.017,.236),(-.013,.20)]
        v=[(sx-.012,y,z) for y,z in P]+[(sx+.012,y,z) for y,z in P];m=len(P);f=[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(i,i+m,(i+1)%m+m,(i+1)%m) for i in range(m)];o=obj('up',mesh('up',v,f),lw);b=o.modifiers.new('b','BEVEL');b.width=.0025;b.segments=3
    for i in range(-9,10):box((3.2,.105,.03),fl,(R.uniform(-.4,.4),i*.108+.3,.062+R.uniform(-.0008,.0008)),bev=.0025)
    # open window behind: moon and pines, out of focus
    fr=wood('fr',(.006,.004,.003),(.022,.011,.007),2,.5,0,2)
    for x in(-1.55,-.52,.56,1.6):box((.055,.05,2.6),fr,(x,1.75,1.1),bev=.004)
    box((4.5,.07,.07),fr,(0,1.75,.17),bev=.004);box((4.5,.07,.07),fr,(0,1.75,1.12),bev=.004)
    moon((46,300,31),22,1.6);nd=needle();me=conifer(2,12,nd)
    for x,y,h in((-9,22,1.1),(-4.2,17,.75),(7.5,20,.9),(12,27,1.3),(-15,30,1.3),(2.2,30,.75)):inst(me,[(x,y,-2.5,h,x)])
    light('AREA',(.55,.95,.75),5.5,(1,.36,.18),.5).rotation_euler=(math.radians(-52),0,0);o=light('AREA',(.55,.95,.80),6,(1,.34,.16),.55);aim(o,(.05,0,.25))
    o=light('AREA',(-.75,-.55,.95),3.6,(.62,.75,1),.35);aim(o,(0,0,.25));o=light('AREA',(.1,-.3,1.25),2.2,(.8,.88,1),.9,shape='RECTANGLE',size_y=.05);aim(o,(.05,0,.25))
    fog((5,5,3),(0,.6,1.2),.02,(1,.92,.86),.5)
    o=light('AREA',(.1,-3.2,.75),46,(.72,.82,1),2.6,shape='RECTANGLE',size_y=.9);aim(o,(.05,0,.25));o=light('AREA',(-1.5,-2.2,.62),7,(1,.42,.2),.5);aim(o,(-.1,0,.26))
    cam((-.02,-1.50,.36),(-.02,0,.215),44,3.4,(0,-.0,.26))
def room(n=8,lit=5):
    """today: open veranda at night, one paper lantern per habit"""
    reset();world((.0018,.0026,.005),(.012,.007,.006),1)
    fl=wood('fl',(.010,.006,.004),(.06,.027,.013),1,.24,.45,.55);fr=wood('fr',(.006,.004,.003),(.028,.014,.009),2,.45,.1,1);cr=wood('cr',(.006,.004,.003),(.028,.014,.009),0,.45,.1,1)
    x=-4.2
    while x<4.2:box((.235,9,.05),fl,(x,1.2,R.uniform(-.002,.002)-.025),bev=.004);x+=.24
    on=paper('on',(1,.43,.13),2.5);off=paper('off',st=0,base=(.16,.14,.12));xs=np.linspace(-2.55,2.55,n)
    for i,x in enumerate(xs):                # floor lanterns, andon
        y=1.75+.22*math.cos(i*2.1);h=.62;L=i<lit;w=.15
        for a in(-1,1):
            for b in(-1,1):box((.018,.018,h+.07),fr,(x+a*w,y+b*w,h/2+.035),bev=.002)
        for z in(.075,h*.5+.02,h):
            for a in(-1,1):box((2*w,.012,.014),fr,(x,y+a*w,z),bev=.001);box((.012,2*w,.014),fr,(x+a*w,y,z),bev=.001)
        for a in(-1,1):box((2*w-.02,.002,h-.08),on if L else off,(x,y+a*(w-.004),h/2+.035),bev=0);box((.002,2*w-.02,h-.08),on if L else off,(x+a*(w-.004),y,h/2+.035),bev=0)
        box((2*w+.05,2*w+.05,.02),fr,(x,y,.035),bev=.004)
        if L:light('POINT',(x,y,h+.12),9,HOT,.12);light('POINT',(x,y-w-.07,.28),2.4,HOT,.08)
    for sx in(-3.35,3.35):box((.16,.16,3.2),fr,(sx,2.75,1.6),bev=.01);box((.16,.16,3.2),fr,(sx,-.6,1.6),bev=.01)
    box((8.6,.14,.24),cr,(0,2.75,2.62),bev=.01)
    for y in(-.6,.9):box((8.6,.12,.18),cr,(0,y,2.9),bev=.01)
    for i in range(-9,10):box((.07,6,.09),fr,(i*.45,1.0,3.02),bev=.006)
    # sliding paper screens at the sides
    pp=paper('sj',(1,.4,.14),.0,(.55,.48,.40))
    for sx in(-1,1):
        X=sx*3.2;box((.006,3.0,2.3),pp,(X,1.05,1.22),bev=0)
        for y in np.linspace(-.45,2.55,9):box((.022,.014,2.3),fr,(X-sx*.012,y,1.22),bev=.001)
        for z in np.linspace(.1,2.36,8):box((.022,3.0,.014),fr,(X-sx*.012,1.05,z),bev=.001)
    # garden, lake, mountains, moon
    st=stone(moss=.8);nd=needle();hf=lambda x,y:-.55+(fbm(x*.35,y*.35,6,4)-.5)*.5
    n=N('mossg');a=n.noise(3,10,.7);b=n.noise(50,8,.7);gd=n.pbr(Base_Color=n.mix(a,(.01,.014,.006),(.03,.042,.012)),Roughness=.95,Normal=n.bump(n.math('ADD',a,b),.9,.05));terrain(40,9,300,90,hf,gd,(0,7.3,0))
    for x,y,s in((-2.1,6,.5),(-1.6,6.6,.3),(2.9,7.4,.6),(3.6,6.7,.35)):
        o=lathe([(0,0),(.9,.0),(1.0,.3),(.75,.7),(.3,.95),(0,1)],st,(x,y,-.7),seg=40,fn=lambda a,r,z,t:r*(1+.3*noise.noise(Vector((math.cos(a)*1.3+x,math.sin(a)*1.3,z*2)))),sc=(s,s*.8,s*.8))
    lantern_stone(-2.75,5.9,-.55,1,1,st,paper('sl',(1,.5,.17),8))
    lakeland(0,(150,900,112),62,1.9,3.0)
    hs=lambda x,y:x*0-.8;pines(hs,(-60,-11,24,70),46,8,nd,(9,17));pines(hs,(13,60,26,74),46,18,nd,(9,17));pines(hf,(-9,-4.2,7,12),5,28,nd,(5,8));pines(hf,(5,9,8,12),4,31,nd,(4,7))
    pass
    ml=maple();leaves(9,46,(6,4,2.2),.032,ml,(0,3.6,1.4));leaves(11,40,(5.6,3.2,0),.036,ml,(0,1.1,.006))
    box((9.5,7,.02),fr,(0,.9,3.1),bev=0)
    o=light('AREA',(0,-2.4,2.6),14,(.55,.68,1),2.5);aim(o,(0,2,.3))
    o=light('AREA',(-6,14,9),260,(.45,.6,1),7);aim(o,(0,7,-.5))
    cam((0,-3.0,1.12),(0,3,1.02),25,5.6,(0,1.7,.4))

def fields(hf,mat,area,n,seed,h=.9,clear=None):
    cl=[grass(seed+i,170,h,.30,mat) for i in range(5)];k=0
    while k<n:
        x=R.uniform(*area[:2]);y=R.uniform(*area[2:])
        if clear and clear(x,y):continue
        inst(cl[k%5],[(x,y,float(hf(np.array([x]),np.array([y]))[0])-.03,R.uniform(.7,1.25),R.uniform(-.5,.5))]);k+=1
def cloth(o,frames,pin,mass=.35,stiff=12,q=8):
    m=o.modifiers.new('cl','CLOTH');c=m.settings;c.quality=q;c.mass=mass;c.tension_stiffness=c.compression_stiffness=stiff;c.shear_stiffness=6;c.bending_stiffness=.35;c.air_damping=1.2;c.vertex_group_mass=pin;m.collision_settings.use_self_collision=False;m.collision_settings.distance_min=.008;m.point_cache.frame_end=frames
def samurai(loc=(0,0,0),frames=70):
    """swordsman seen from behind: straw hat, wind-blown cloak and scarf (cloth simulated)"""
    x0,y0,z0=loc;sc=bpy.context.scene;sc.frame_end=frames
    n=N('cloak');w=n.n('TexWave',i={'Scale':260.,'Distortion':1.}).outputs[1];b=n.noise(9,8,.7);b2=n.noise(120,6,.7);ck=n.pbr(Base_Color=n.mix(b,(.006,.007,.010),(.028,.026,.030)),Roughness=.88,Sheen_Weight=.35,Sheen_Roughness=.4,Normal=n.bump(n.math('ADD',w,b2),.4,.002))
    n=N('hak');b=n.noise(40,8,.7);hk=n.pbr(Base_Color=n.mix(b,(.010,.010,.014),(.03,.028,.034)),Roughness=.9,Normal=n.bump(b,.3,.002))
    n=N('scarf');b=n.noise(60,8,.7);d=n.n('BsdfDiffuse',i={0:n.mix(b,(.42,.03,.01),(.62,.06,.02))});t=n.n('BsdfTranslucent',i={0:(.75,.09,.025,1)});sf=n.surf(n.n('MixShader',i={0:.45,1:d.outputs[0],2:t.outputs[0]}).outputs[0])
    n=N('straw');g=n.co('Object');sep=n.n('SeparateXYZ',i={0:g});an=n.math('ARCTAN2',sep.outputs[1],sep.outputs[0]);cv=n.n('CombineXYZ',i={0:n.math('MULTIPLY',an,42),1:n.math('MULTIPLY',sep.outputs[2],9)}).outputs[0];st=n.noise(1.6,8,.75,cv);rg=n.n('TexWave',bands_direction='Z',i={'Vector':g,'Scale':16.,'Distortion':.6}).outputs[1]
    straw=n.pbr(Base_Color=n.mix(st,(.035,.020,.009),(.20,.125,.055)),Roughness=.75,Normal=n.bump(n.math('ADD',st,n.math('MULTIPLY',rg,.5)),.8,.006))
    sk=plain('hair',(.006,.005,.005),.6);col=[]
    # body mass the cloth rests on
    P=[(0,.72),(.17,.72),(.165,.98),(.19,1.20),(.215,1.34),(.20,1.42),(.12,1.475),(.062,1.50),(.056,1.56),(0,1.56)]
    body=lathe(P,hk,(x0,y0,z0),seg=48,sc=(1.06,.72,1),fn=lambda a,r,z,t:r);col.append(body)
    for sx in(-1,1):                    # arms held low, hand on the hilt
        A=[(sx*.20,0,1.38),(sx*.275,-.01,1.20),(sx*.29,.05,1.02),(sx*.20,.17,.95)]
        for a,b,ra,rb in((A[0],A[1],.068,.062),(A[1],A[2],.062,.06),(A[2],A[3],.058,.05)):
            va=Vector(a);vb=Vector(b);o=cyl(ra,(vb-va).length+.05,hk,(0,0,0),r2=rb,seg=20,bev=.02);o.rotation_euler=(vb-va).to_track_quat('Z','Y').to_euler();o.location=va+Vector((x0,y0,z0));col.append(o)
    def pl(a,r,z,t):
        k=1-t;return r*(1+k*(.055*math.cos(18*a+1.5*math.sin(3*a))+.03*math.cos(7*a+2)+.10*abs(math.cos(a))))*(1-.10*k*math.exp(-((abs(math.sin(a))-1)/.05)**2))
    zz=np.linspace(0,1,26);col.append(lathe([(.33-.165*t**.75,.03+.80*t) for t in zz],hk,(x0,y0,z0),seg=220,fn=pl,sc=(1.0,.80,1)))
    for sx in(-1,1):cyl(.055,.10,sk,(x0+sx*.13,y0+.02,z0),seg=20)
    head=lathe([(0,1.53),(.07,1.55),(.092,1.62),(.098,1.68),(.088,1.75),(.05,1.80),(0,1.81)],sk,(x0,y0+.015,z0),seg=32)
    H=[(.0,.178),(.012,.177),(.03,.168),(.10,.128),(.18,.080),(.255,.030),(.305,-.012),(.310,-.018),(.300,-.018),(.25,.018),(.10,.110),(0,.15)]
    hat=lathe(H,straw,(x0,y0,z0+1.69),(math.radians(5),math.radians(-3),0),96,fn=lambda a,r,z,t:r*(1+.012*math.sin(5*a+1)+.006*math.sin(23*a)))
    for o in col:o.modifiers.new('c','COLLISION').settings if False else None
    for o in col:
        o.modifiers.new('c','COLLISION');o.collision.thickness_outer=.014;o.collision.cloth_friction=12
    # cloak: open ring draped from the shoulders
    nu,nv=150,64;v=[];g=[]
    for j in range(nv):
        t=j/(nv-1)
        for i in range(nu):
            a=math.radians(-62)+math.radians(304)*i/(nu-1)-math.pi/2+math.radians(0)
            a=math.pi/2+math.radians(28)+math.radians(304)*i/(nu-1);rr=.085+1.02*t+.02*math.sin(a*9)*t;v.append((x0+rr*math.cos(a)*1.05,y0+rr*math.sin(a)*.95,z0+1.505-.10*t-.16*max(0,t-.25)))
    f=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)];ro=np.random.default_rng(2)
    o=obj('cloak',mesh('cloak',v,np.array(f)),ck,smooth=True);vg=o.vertex_groups.new(name='p');vg.add(list(range(nu*2)),1,'REPLACE');cloth(o,frames,'p',.32,14)
    o.modifiers.new('s','SOLIDIFY').thickness=.006;q=o.modifiers.new('ss','SUBSURF');q.levels=q.render_levels=1
    mu,mv=70,9;v=[(x0+.03+i*.0155,y0-.115-.012*j*0-.004*i*0,z0+1.50+.012*(j-4)) for i in range(mu) for j in range(mv)];f=[(i*mv+j,i*mv+j+1,(i+1)*mv+j+1,(i+1)*mv+j) for i in range(mu-1) for j in range(mv-1)]
    o2=obj('scarf',mesh('scarf',v,np.array(f)),sf,smooth=True);vg=o2.vertex_groups.new(name='p');vg.add(list(range(mv*3)),1,'REPLACE');cloth(o2,frames,'p',.10,6);q=o2.modifiers.new('ss','SUBSURF');q.levels=q.render_levels=2
    lathe([(.075,-.035),(.105,-.03),(.118,0),(.105,.035),(.07,.045)],sf,(x0,y0-.004,z0+1.505),seg=60,fn=lambda a,r,z,t:r*(1+.05*math.sin(7*a+z*60)))
    for ty,st_,dr in(('WIND',5.2,(0,math.radians(78),0)),('TURBULENCE',2.6,(0,0,0))):
        e=D.objects.new('fx',None);link(e);bpy.context.view_layer.objects.active=e;e.select_set(True);bpy.ops.object.forcefield_toggle();e.field.type=ty;e.field.strength=st_*(150 if ty=='WIND' else 9)/10;e.field.flow=.4;e.field.seed=5;e.rotation_euler=dr;e.location=(x0-2,y0-.3,z0+1.1);e.select_set(False)
        if ty=='TURBULENCE':e.field.size=.6
    lq=plain('saya',(.010,.006,.006),.16);cur=[(x0-.10-.62*t,y0+.10-.55*t,z0+1.02-.30*t-.07*math.sin(math.pi*t)+.02) for t in np.linspace(-.25,1,30)];tube(cur,.0175,lq,16);sph=lathe([(0,-.02),(.019,-.018),(.0195,0),(.012,.012),(0,.014)],plain('kj',(.5,.25,.08),.3,1),cur[-1],seg=20)
    hd=[(x0-.10+.62*.25+.18*t,y0+.24+.17*t,z0+1.10+.075*t) for t in np.linspace(0,1,8)];tube(hd,.0165,lq,12)
    t=time.time()
    for fr in range(1,frames+1):sc.frame_set(fr)
    print('SIM',round(time.time()-t),'s',flush=True)
def lakeland(mist=.0005,moonp=(150,900,118),mr=66,ms=15,sun=3.2,z=-.75):
    n=N('lake');w=n.noise(1.4,6,.55,n.co('Object',(1,3,1)));w2=n.noise(.12,3,.5,n.co('Object',(1,2.2,1)));lk=n.pbr(Base_Color=(.004,.005,.007),Roughness=n.ramp(w2,[(.4,.03),(.65,.16)]),Normal=n.bump(w,.16,.08));terrain(1100,500,2,2,lambda x,y:x*0+z,lk,(0,(230 if moonp[0]==0 else 260),0))
    for k,(yy,hh,sd) in enumerate(((190,17,1),(290,30,5),(430,56,9))):
        n=N('mt%d'%k);z_=n.n('SeparateXYZ',i={0:n.n('NewGeometry').outputs['Position']}).outputs[2];h_=n.math('DIVIDE',z_,40.,0,True);e=n.n('Emission',i={'Color':n.mix(h_,(.20,.060,.030),(.05,.022,.020)),'Strength':(.10,.26,.55)[k]})
        o=terrain(1300,70,700,60,lambda x,y,hh=hh,sd=sd,yy=yy:z-1.5+hh*fbm(x*.011*(200/yy)**.5+sd*3,y*.02,8,sd,True)*np.clip(1-abs(y-yy)/36,0,1)*1.6,n.surf(e.outputs[0]),(0,yy,0));o.visible_shadow=False
    moon(moonp,mr,ms);light('SUN',(0,0,0),sun,(1,.33,.16),.03,(math.radians(-80),0,math.radians(-math.degrees(math.atan(moonp[0]/moonp[1])))))
def habits(frames=70):
    """red moon ridge with the swordsman"""
    reset();world((.0020,.0026,.0045),(.030,.010,.006),1)
    hf=lambda x,y:.55*np.exp(-((x-2.1)/5)**2-((y-1)/5)**2)+(fbm(x*.4,y*.4,6,3)-.5)*.35-np.clip(y-3,0,50)*.10
    n=N('dirt');b=n.noise(20,10,.7);dt=n.pbr(Base_Color=n.mix(b,(.01,.008,.006),(.035,.026,.016)),Roughness=.95,Normal=n.bump(b,.8,.05));terrain(44,34,260,220,hf,dt,(0,8,0))
    X=2.1;z=float(hf(np.array([X]),np.array([.6]))[0]);samurai((X,.6,z-.02),frames)
    n=N('susuki');g=n.n('NewGeometry').outputs['Random Per Island'];c=n.mix(g,(.05,.030,.013),(.16,.095,.045));d=n.n('BsdfDiffuse',i={0:c});t=n.n('BsdfTranslucent',i={0:c});gm=n.surf(n.n('MixShader',i={0:.5,1:d.outputs[0],2:t.outputs[0]}).outputs[0])
    fields(hf,gm,(-13,13,-4.5,7),900,40,.62,lambda x,y:(abs(x-X)<.5 and -7<y<.9));fields(hf,gm,(-8,9,-7.2,-4.4),130,60,.55)
    nd=needle();pines(lambda x,y:x*0-6,(-70,-12,45,90),50,8,nd,(12,22));pines(lambda x,y:x*0-6,(22,70,45,90),45,18,nd,(12,22));lakeland(0,(150,900,205),142,1.45,4.2,-7)
    ml=maple();leaves(9,70,(11,6,3.4),.034,ml,(1,-1,2.0))
    fog((50,40,3),(0,10,.9),.011,(1,.88,.8),.6,.35);o=light('AREA',(6,5,4.5),230,(1,.30,.12),2);aim(o,(X,.6,1.2));o=light('AREA',(-7,-8,5),300,(.45,.6,1),4);aim(o,(X,.6,1.2))
    cam((.35,-7.0,.98),(.75,.6,1.52),42,3.2,(X,.6,1.4))
def settings():
    """still water, a single gate, the moon"""
    reset();world((.0020,.0028,.005),(.030,.010,.006),1);st=stone(moss=.3);torii(26,-1.0,1.9,lacquer(),plain('blk',(.012,.011,.012),.4),st);lakeland(0,(0,900,150),96,1.8,5.0);nd=needle();hs=lambda x,y:x*0-1
    pines(hs,(-90,-30,60,110),45,8,nd,(12,22));pines(hs,(30,90,60,110),45,18,nd,(12,22));ml=maple();leaves(11,60,(20,18,0),.05,ml,(0,6,-.74))
    for x,y,s in((-6,9,1.1),(-7.6,11,.8),(7,8,.9),(8.6,10,1.3)):lathe([(0,0),(.9,.0),(1.0,.3),(.75,.7),(.3,.95),(0,1)],st,(x,y,-1.1),seg=60,fn=lambda a,r,z,t:r*(1+.35*noise.noise(Vector((math.cos(a)*1.3+x,math.sin(a)*1.3,z*2)))),sc=(s,s*.8,s*.8))
    o=light('AREA',(-14,-2,12),3500,(.45,.6,1),8);aim(o,(0,26,2));cam((0,-3,1.0),(0,26,3.0),36,8,(0,26,2))
def desk_window():
    fr=wood('fr2',(.006,.004,.003),(.022,.011,.007),2,.5,0,2)
    for x in(-1.7,-.6,.5,1.6):box((.05,.05,2.6),fr,(x,1.9,1.2),bev=.004)
    for z in(.42,1.25,2.1):box((4.6,.06,.055),fr,(0,1.9,z),bev=.004)
def flame(x,y,z,s=1):
    n=N('flm');q=n.n('SeparateXYZ',i={0:n.n('TexCoord').outputs['Generated']}).outputs[2];e=n.n('Emission',i={'Color':n.ramp(q,[(0,(.25,.12,.5)),(.18,(1,.30,.05)),(.6,(1,.55,.18)),(1,(1,.33,.06))]),'Strength':n.math('MULTIPLY',n.ramp(q,[(0,.1),(.3,.8),(.6,1),(1,.5)]),26)});m=n.surf(e.outputs[0])
    o=lathe([(0,0),(.0035,.002),(.0062,.010),(.0060,.018),(.0036,.030),(.0012,.040),(0,.044)],m,(x,y,z),seg=24,sc=(s,s,s));o.visible_shadow=False;light('POINT',(x,y,z+.02),2.6,(1,.40,.13),.012)
def journal(lit=1):
    """writing desk: open book, brush, ink stone, candle"""
    reset();world((.002,.0026,.0045),(.006,.004,.004),1);dw=wood('dw',(.012,.006,.004),(.075,.032,.015),0,.30,.4,1.6);fl=wood('fl',(.010,.006,.004),(.04,.018,.010),0,.4,.2,1);box((1.7,.78,.045),dw,(0,0,.3775),bev=.006);box((4.8,5,.03),fl,(0,1,-.015),bev=0);desk_window()
    n=N('washi');f=n.noise(1,9,.75,n.co('Object',(60,200,60)));f2=n.noise(5,6,.6);wp=n.pbr(Base_Color=n.mix(n.math('MULTIPLY_ADD',f,.6,n.math('MULTIPLY',f2,.4)),(.42,.33,.22),(.74,.64,.49)),Roughness=.9,Normal=n.bump(f,.25,.0012))
    ink=N('ln').pbr(Base_Color=(.35,.10,.05),Roughness=.9)
    def page(sx):
        v=[];K=40;M=14
        for i in range(K+1):
            t=i/K;x=sx*(.004+t*.215);z=.4015+.019*math.sin(math.pi*min(1,t*1.15)**.6)*(1-t*.55)+.004*(1-t)
            for j in range(M+1):u=j/M;v.append((x,-.155+.31*u,z+.0016*math.sin(u*5+t*4)))
        f=[(i*(M+1)+j,i*(M+1)+j+1,(i+1)*(M+1)+j+1,(i+1)*(M+1)+j) for i in range(K) for j in range(M)];o=obj('pg',mesh('pg',v,np.array(f)),wp,smooth=True);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.011;s.offset=sx;return o
    E=D.objects.new('bk',None);link(E);ps=[page(1),page(-1),box((.45,.325,.004),plain('cv',(.16,.018,.010),.6),(0,0,.4025),bev=.001)]
    for sx in(-1,1):                    # faint ruled columns
        for k in range(1,7):
            t=k/7;x=sx*(.004+t*.215);z=.4015+.019*math.sin(math.pi*min(1,t*1.15)**.6)*(1-t*.55)+.004*(1-t);ps.append(box((.0007,.255,.0004),ink,(x,0,z+.0017),bev=0))
    for o in ps:o.parent=E
    E.rotation_euler=(0,0,math.radians(-9));E.location=(-.06,-.10,0)
    ik=stone('ik',(.022,.022,.026),0,4);box((.10,.155,.020),ik,(.335,-.02,.410),(0,0,.16),.006);cyl(.035,.0012,plain('inkw',(.001,.001,.001),.03),(.332,-.035,.4196),seg=40,bev=.0002)
    bam=plain('bam',(.30,.16,.055),.35);dk=plain('dkh',(.012,.009,.008),.6)
    def brush(x,y,z,a,l=.21):
        d=Vector((math.cos(a),math.sin(a),-.045)).normalized();q=d.to_track_quat('Z','Y').to_euler();lathe([(0,0),(.0042,0),(.0046,.003),(.0044,l),(0,l)],bam,(x,y,z),q,20);p=Vector((x,y,z))+d*l;lathe([(.0046,-.012),(.0062,-.004),(.0060,.004),(.0068,.016),(.0052,.030),(.0018,.044),(0,.050)],dk,p,q,20)
    brush(.475,-.17,.4175,math.radians(108));brush(.515,-.15,.4175,math.radians(101),.185);box((.10,.018,.014),ik,(.462,-.02,.407),(0,0,.1),.005)
    iron=plain('ir',(.025,.022,.022),.45,.8);wax=N('wax');w=wax.noise(14,5,.6);z=wax.n('SeparateXYZ',i={0:wax.n('TexCoord').outputs['Generated']}).outputs[2];wax=wax.pbr(Base_Color=(.80,.62,.42),Roughness=.45,Subsurface_Weight=.6,Subsurface_Radius=(.03,.012,.005),Emission_Color=(1,.26,.05),Emission_Strength=wax.math('MULTIPLY',wax.math('POWER',z,2.5),.9*lit),Normal=wax.bump(w,.3,.003))
    cx,cy=-.40,.13;lathe([(0,0),(.055,0),(.058,.006),(.018,.012),(.009,.03),(.008,.075),(.035,.083),(.040,.092),(.012,.088),(0,.088)],iron,(cx,cy,.40));lathe([(0,0),(.0165,0),(.0172,.05),(.0168,.098),(.0145,.103),(.006,.0995),(0,.099)],wax,(cx,cy,.488),seg=40,fn=lambda a,r,z,t:r*(1+.03*math.sin(3*a+z*40)));tube([(cx,cy,.585),(cx+.001,cy,.597)],.0009,dk)
    if lit:flame(cx+.001,cy,.594)
    cp=plain('cup',(.05,.052,.056),.28,0,Coat_Weight=.4);lathe([(0,0),(.022,0),(.024,.004),(.034,.022),(.037,.055),(.0385,.062),(.0365,.063),(.034,.054),(.030,.024),(0,.018)],cp,(.60,.17,.40),seg=60,fn=lambda a,r,z,t:r*(1+.012*math.sin(2*a+z*50)));cyl(.0335,.001,plain('tea',(.06,.035,.008),.05),(.60,.17,.450),bev=.0002)
    ml=maple();leaves(3,3,(.5,.12,0),.026,ml,(.10,-.27,.406));leaves(5,2,(.2,.1,0),.024,ml,(-.52,-.12,.406))
    for i in range(5):o=lathe([(0,0),(.017,0),(.017,.30),(0,.30)],wp,(-.68+R.uniform(-.01,.01),.02+i*.037 if i<3 else .04+(i-3)*.037,.418 if i<3 else .449),(0,math.pi/2,R.uniform(-.05,.05)),24)
    moon((58,300,17),17,1.6);nd=needle();me=conifer(2,12,nd);inst(me,[(3.2,20,-2.5,.8,1),(9,24,-2.5,1.15,2),(-13,21,-2.5,1.1,3)])
    o=light('AREA',(-.75,1.6,1.4),7,(1,.34,.16),.7);aim(o,(0,0,.4));o=light('AREA',(1.2,-1.0,1.5),4.2,(.6,.74,1),.7);aim(o,(0,0,.4));fog((5,5,3),(0,.8,1.5),.03,(1,.92,.86),.5)
    cam((.02,-1.12,.80),(.02,.12,.60),32,2.8,(-.06,-.03,.41),(0,-.06))
def library():
    """scroll shelves by lantern light"""
    reset();world((.002,.0024,.004),(.004,.003,.003),1);w=wood('sh',(.010,.006,.004),(.055,.024,.012),0,.42,.15,1.2);wv=wood('shv',(.010,.006,.004),(.055,.024,.012),2,.42,.15,1.2);r=random.Random(3)
    ps=[]
    for i,c in enumerate(((.55,.42,.27),(.40,.29,.17),(.62,.52,.38),(.30,.06,.035),(.07,.075,.10))):
        n=N('sc%d'%i);a=n.noise(20,8,.7);ps.append(n.pbr(Base_Color=n.mix(a,tuple(x*.55 for x in c),c),Roughness=.85,Normal=n.bump(a,.3,.002)))
    rod=plain('rod',(.05,.022,.012),.3);gld=plain('gd',(.55,.27,.08),.3,1);cord=plain('cord',(.42,.035,.015),.7);nx,nz=9,5;CW,CH=.46,.36
    for i in range(nx+1):box((.028,.42,nz*CH+.06),wv,((i-nx/2)*CW,1.6,nz*CH/2+.12),bev=.003)
    for j in range(nz+1):box((nx*CW+.06,.44,.028),w,(0,1.6,j*CH+.12),bev=.003)
    box((nx*CW+.1,.02,nz*CH),w,(0,1.82,nz*CH/2+.12),bev=0)
    def scroll(x,z,rd,m,l=.36,y=1.57):
        y+=r.uniform(-.03,.02);R90=(math.pi/2,0,0);y0=y+l/2;sp=[(.0,0),(rd*.99,0),(rd,.002),(rd,l-.002),(rd*.985,l)]+[(rd*(.98-.13*k),l-(.004 if k%2 else 0)) for k in range(7)]+[(0,l)]
        lathe(sp,m,(x,y0,z),R90,30);lathe([(0,l),(.0085,l),(.0085,l+.012),(.0135,l+.015),(.0145,l+.028),(.010,l+.034),(0,l+.034)],rod if r.random()<.7 else gld,(x,y0,z),R90,20)
        if r.random()<.75:lathe([(rd+.0005,l*.80),(rd+.003,l*.803),(rd+.003,l*.822),(rd+.0005,l*.825)],cord,(x,y0,z),R90,30)
        if r.random()<.05:box((.026,.0012,.075),ps[2],(x+r.uniform(-.004,.004),y0-l-.012,z-rd-.022),(r.uniform(-.1,.05),r.uniform(-.1,.1),0),bev=0)
    for i in range(nx):
        for j in range(nz):
            x0=(i-nx/2)*CW+.02;z0=j*CH+.136;k=r.random()
            if k<.03:continue
            if k<.24:                   # stacked bound books
                z=z0;x=x0+CW/2
                for q in range(r.randint(4,8)):h=r.uniform(.018,.034);box((r.uniform(.25,.30),.33,h-.002),ps[r.choice((3,4,4,1))],(x+r.uniform(-.012,.012),1.57,z+h/2),(0,0,r.uniform(-.05,.05)),bev=.002);box((.27,.325,h*.6),ps[2],(x,1.574,z+h/2),bev=0);z+=h
                continue
            rd=r.uniform(.034,.046);rows=r.randint(3,4);m=ps[r.choice((0,0,1,2,2,3,4))];n0=int((CW-.05)/(2*rd))
            for q in range(rows):
                for p in range(n0-q):
                    if q==rows-1 and r.random()<.35:continue
                    scroll(x0+rd+.006+(p+q*.5)*2*rd*1.01,z0+rd+q*rd*1.76,rd*r.uniform(.9,1),m if r.random()<.75 else ps[r.randint(0,4)])
    fl=wood('fl',(.010,.006,.004),(.05,.022,.011),1,.26,.4,.6);box((9,6,.04),fl,(0,0,-.02),bev=0);fr=wood('fr',(.006,.004,.003),(.028,.014,.009),2,.45,.1,1)
    for x,y in((-1.38,.62),(1.62,.80)):
        h=.60;wd=.14;on=paper('on%d'%int(x*10),(1,.43,.13),2.4)
        for a in(-1,1):
            for b in(-1,1):box((.018,.018,h+.07),fr,(x+a*wd,y+b*wd,h/2+.035),bev=.002)
            box((2*wd-.02,.002,h-.08),on,(x,y+a*(wd-.004),h/2+.035),bev=0);box((.002,2*wd-.02,h-.08),on,(x+a*(wd-.004),y,h/2+.035),bev=0)
        for z in(.075,.32,h):
            for a in(-1,1):box((2*wd,.012,.014),fr,(x,y+a*wd,z),bev=.001);box((.012,2*wd,.014),fr,(x+a*wd,y,z),bev=.001)
        light('POINT',(x,y,h+.12),16,HOT,.10);light('POINT',(x,y-wd-.07,.3),2.4,HOT,.08);light('POINT',(x,y+wd+.1,.4),7,HOT,.08)
    lw=wood('lw',(.006,.004,.004),(.03,.012,.008),0,.25,.7,3);box((.62,.34,.03),lw,(.12,.55,.26),(0,0,.12),.005)
    for sx in(-1,1):box((.03,.30,.245),lw,(.12+sx*.25,.55+sx*.03,.1225),(0,0,.12),.004)
    v=[];K=60
    for i in range(K+1):
        t=i/K;x=-.24+.48*t;z=.2775+.0015*math.sin(t*9);v+=[(x,.42,z),(x,.66,z)]
    o=obj('open',mesh('open',v,np.array([(2*i,2*i+2,2*i+3,2*i+1) for i in range(K)])),ps[2]);o.location=(.12,0,0)
    for sx in(-1,1):lathe([(0,-.12),(.022,-.12),(.022,.12),(0,.12)],ps[2],(.12+sx*.245,.54,.298),(math.pi/2,0,0),24);lathe([(0,-.14),(.008,-.14),(.008,.14),(0,.14)],rod,(.12+sx*.245,.54,.298),(math.pi/2,0,0),16)
    o=light('AREA',(-1.8,-1.6,2.4),46,(.55,.7,1),1);aim(o,(0,1.6,1));o=light('AREA',(2.6,-.6,2.6),10,(1,.36,.17),.8);aim(o,(0,1.6,1.2));fog((6,5,3),(0,.6,1.5),.03,(1,.9,.84),.5)
    cam((-.35,-2.05,1.02),(.10,1.4,.93),30,3.2,(0,1.35,.9))
S={'goals':goals,'hq':hq,'today':room,'habits':habits,'settings':settings,'journal':journal,'library':library}
if __name__=='__main__':
    a=sys.argv;nm=a[1];kw=eval('dict(%s)'%(a[6] if len(a)>6 else ''));rk={k:kw.pop(k) for k in('exp','w','h') if k in kw};S[nm](**kw);render(a[2],pct=int(a[3]),spp=int(a[4]),**rk)
