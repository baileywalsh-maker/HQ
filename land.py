"""The Grounds: one wide night landscape holding all seven sections. python land.py out.png pct spp wide|tall [parts]"""
import inspect
from lib import *
from scenes import *
import scenes as SC, hall as HL
from hall import text,andon,src
DYN=[]
def grp(fn,loc=(0,0,0),rot=0,sc=1):
    old=set(D.objects);fn();new=[o for o in D.objects if o not in old];e=D.objects.new('g',None);link(e);e.location=loc;e.rotation_euler=(0,0,rot);e.scale=(sc,)*3
    for o in new:
        if o.parent is None:o.parent=e
        if o.type=='LIGHT' and sc!=1:o.data.energy*=sc*sc
    return new
def dyn(fn):
    old=set(D.objects);fn()
    for o in D.objects:
        if o not in old and o.type=='LIGHT':DYN.append(o)
def tiles():
    n=N('tiles');a=n.noise(5,9,.7);b=n.noise(40,6,.7);return n.pbr(Base_Color=n.mix(a,(.016,.016,.019),(.055,.052,.055)),Roughness=n.math('MULTIPLY_ADD',a,.4,.22),Normal=n.bump(b,.3,.01))
def roof(w,d,h,z,mat,rib=.17,lift=.34,gab=.62,ridge=True,dk=None):
    """hipped-and-gabled temple roof, curved up at the corners; w,d = eave size"""
    nx,ny=int(w/rib*8)+1,int(d/rib*5)+1;X,Y=np.meshgrid(np.linspace(-w/2,w/2,nx),np.linspace(-d/2,d/2,ny));ex=w/2-abs(X);ey=d/2-abs(Y);side=ex<ey*1.0;t=np.minimum(ex,ey)/(d/2);t=np.where(side&(t>gab*.62),ey/(d/2),t);side=side&(t==np.minimum(ex,ey)/(d/2))
    Z=h*(.42*t+.58*t**1.9);cx=abs(X)/(w/2);cy=abs(Y)/(d/2);Z+=lift*(cx**5*(cy>.0)*cy**3+.35*(cx*0+cy**8)*cx**4)
    q=np.where(side,Y,X);Z+=.035*np.abs(np.cos(q*math.pi/rib))**.6*(t<.985);v=np.stack([X,Y,Z],-1).reshape(-1,3);i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel()
    o=obj('roof',mesh('roof',v,np.stack([i,i+1,i+nx+1,i+nx],1)),mat,(0,0,z),smooth=False);s=o.modifiers.new('s','SOLIDIFY');s.thickness=.10;s.offset=-1
    if ridge:
        L=w-d*gab*.62;P=[(x*L/2,0,z+h+.06+.16*abs(x)**4) for x in np.linspace(-1,1,25)];tube(P,.105,mat,16);tube([(a,b,c-.12) for a,b,c in P],.13,mat,16)
        for s_ in(-1,1):lathe([(0,0),(.14,.0),(.10,.22),(.03,.42),(0,.46)],mat,(s_*L/2,0,z+h+.16),(0,s_*.25,0),14)
        for sx in(-1,1):
            for sy in(-1,1):
                P=[]
                for k in np.linspace(0,gab*.62,14):e=k*d/2;zz=h*(.42*k+.58*k**1.9)+lift*(1-k*2)**3*(k<.5)*1.0+.05;P.append((sx*(w/2-e),sy*(d/2-e),z+zz))
                tube(P,.07,mat,12)
def house(w,d,H,pv,ph,tl,rh,base=.55,back=None,cols=4,over=.95,side=True,fl=None,st=None):
    box((w+.9,d+.9,base*.6),st,(0,0,base*.3),bev=.05);box((w+.35,d+.35,.12),fl,(0,0,base),bev=.02)
    for i in range(cols):
        x=-w/2+w*i/(cols-1);cyl(.105,H,pv,(x,-d/2,base),seg=24);cyl(.105,H,pv,(x,d/2,base),seg=24)
    for y in(-d/2,d/2):box((w+.3,.14,.24),ph,(0,y,base+H-.12),bev=.02);box((w+.2,.10,.12),ph,(0,y,base+H-.42),bev=.01)
    for i in range(int(w/.30)+4):box((.07,d+over*1.7,.09),pv,(-w/2-.5+i*.30,0,base+H+.08),bev=.008)
    if back:box((w,.05,H),back,(0,d/2-.1,base+H/2),bev=0)
    if side:
        for s in(-1,1):box((.05,d,H),back or ph,(s*(w/2-.02),0,base+H/2),bev=0)
    roof(w+2*over,d+2*over,rh,base+H+.16,tl);box((w+over*1.6,d+over*1.6,.06),ph,(0,0,base+H+.12),bev=0)
def steps(w,n,y,st,rise=.18):
    for i in range(n):box((w,.36,rise*(n-i)),st,(0,y-i*.34,rise*(n-i)/2),bev=.02)
def tree(seed,h,mat,bk,loc,n=9000,sp=1):
    r=np.random.default_rng(seed);tips=[]
    def br(p,d,L,rad,lv):
        P=[p]
        for k in range(6):d=d+r.normal(0,.16,3)+np.array([0,0,.03]);d/=np.linalg.norm(d);p=p+d*L/6;P.append(p)
        tube([tuple(q) for q in P],rad,bk,8)
        if lv>=2:tips.extend(P[2:])
        if lv<4:
            for k in range(3 if lv<2 else 2):a=r.uniform(0,6.28);q=d*.65+np.array([math.cos(a),math.sin(a),r.uniform(-.1,.45)])*.8*sp;br(P[r.integers(3,7)],q/np.linalg.norm(q),L*.68,rad*.58,lv+1)
    br(np.array([0.,0,0]),np.array([r.uniform(-.25,.25),0,1.]),h*.42,h*.020,0);T=np.array(tips)
    if __import__('os').environ.get('SEASON')=='winter' and mat.name.startswith('maple'):
        import lush;lush.twigs(T,seed,h,bk,loc);n=int(n*.014)
    c=T[r.integers(0,len(T),n)]+r.normal(0,h*.055,(n,3))*np.array([1.3,1.3,.7]);U=r.normal(0,1,(n,3));U/=np.linalg.norm(U,axis=1)[:,None];W=np.cross(U,r.normal(0,1,(n,3)));W/=np.linalg.norm(W,axis=1)[:,None];s=r.uniform(.03,.065,n)[:,None]*(h/5)**.5
    v,f=quads(c,U*s,W*s*.6);o=obj('lv',mesh('lv',v,f),mat,loc)
    for q in list(D.objects)[-400:]:
        if q.type=='CURVE' and q.parent is None and q.location.length==0 and q.name.startswith('tube') and not q.get('t'):q.location=loc;q['t']=1
def freeze_sam(loc,rot=0,sc=1):
    old=set(D.objects);samurai((0,0,0),66);new=[o for o in D.objects if o not in old];dg=bpy.context.evaluated_depsgraph_get();e=D.objects.new('sam',None);link(e)
    for o in new:
        if o.modifiers and o.type=='MESH':me=D.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me
        if o.parent is None:o.parent=e
        if o.field and o.field.type!='NONE':D.objects.remove(o)
    e.location=loc;e.rotation_euler=(0,0,rot);e.scale=(sc,)*3
WIDE=dict(cam=(0,-14,3.5),tgt=(0,8,3.15),lens=24,hq=(-.9,9),jr=(-5.65,4.0),jrr=.2,go=(-10.3,3.2),gor=.30,st=(11.0,34),sts=1.6,sam=(3.75,-3.6),samz=3.15,lib=(12.5,7.2),libr=-.42,moon=17.2,mel=7.6,mr=6.6,path=(-.6,-.9),lake=(6.5,16),res=(2560,1600),
 bare=lambda x,y,az:(1.5<az<27) or (y<10 and abs(x)<11.5) or (-9<x and y<17 and az<2),trees=((-6.6,13.2,7.2),(-8.6,-5.6,6.0),(17.2,8.6,6.4)),mtl=((-6.2,11.6,1.2,260),(-7.6,-6.4,1.0,60),(16.0,6.4,1,110)))
TALL=dict(cam=(0,-22,11),tgt=(0,0,5.51),lens=29,hq=(.6,12.5),jr=(4.25,.6),jrr=-.16,go=(-4.0,-2.2),gor=.13,ng=4,st=(9.0,42),sts=2.4,sam=(2.55,-9.3),samz=1.9,lib=(-7.6,17),libr=.25,libz=2.7,moon=6.6,mel=7.2,mr=5.4,path=(-1.15,.4),lake=(4.5,20),res=(1080,2304),spread=.36,
 bare=lambda x,y,az:(-6<az<30) or (y<21 and abs(az)<20),ly=(-8.4,-6.5,-4.4,-2.1),rocks=((5.6,9.5,.7),(-2.2,3.5,.5),(6.5,18,.9)),trees=((7.6,5.2,5.2),(-9.4,7.4,5.6)),mtl=((6.6,4.2,1,120),(-8.4,6.2,1,120)))
def grounds(L,quick=0,sam=1):
    reset();world((.0022,.0034,.0068),(.060,.021,.013),1);cx,cy,cz=L['cam']
    pv=wood('pv',(.008,.005,.004),(.050,.022,.012),2,.38,.25,1);ph=wood('ph',(.008,.005,.004),(.050,.022,.012),0,.38,.25,1);fl=wood('fl',(.012,.007,.005),(.085,.038,.018),0,.24,.5,.55);st=stone(moss=.55);tl=tiles();red=lacquer();blk=plain('blk',(.012,.011,.012),.4);pl=plain('plaster',(.10,.075,.058),.9)
    hx,hy=L['hq'];gx,gy=L['go'];gr=L['gor'];sx,sy=L['sam'];lx,ly=L['lake'];G=3.0;NG=L.get('ng',9)
    gd=lambda x,y:((x-gx)*math.cos(gr)+(y-gy)*math.sin(gr),-(x-gx)*math.sin(gr)+(y-gy)*math.cos(gr)) # across, along the gate path
    def hf(x,y):
        n=(fbm(x*.35,y*.35,6,4)-.5);z=-.02+n*.35;u,v=gd(x,y);rise=np.clip(v-1,0,40)*.155;hill=np.clip((-x-6.5)/9,0,1)*np.clip((y+2)/16,0,1)*5.2;z=z+hill+n*np.clip(hill,0,1)*1.2
        w=np.clip((abs(u)-1.6)/2.2,0,1);w=np.where(v<-3,1,w);z=z*w+(rise-.05)*(1-w)
        k=np.exp(-(((x-sx)/1.9)**2+((y-sy)/1.7)**2)**1.2);z=z+L['samz']*k
        px=L['path'][0]+(L['path'][1]-L['path'][0])*np.clip((y+12)/20,0,1);p=np.clip((abs(x-px)-1.5)/1.2,0,1)*1.;p=np.where(y>hy+3,1,p);z=z*p+(-.03)*(1-p)
        for (a,b,r,zz) in((hx,hy,6.2,0),(*L['jr'],2.9,0),(*L['lib'],3.9,L.get('libz',0))):q=np.clip((np.hypot(x-a,y-b)-r)/1.6,0,1);z=z*q+(zz-.03)*(1-q)
        wet=np.clip((x-(lx+.9*np.sin(y*.5))-(0))/2.2,0,1)*np.clip((y-ly+1.6*np.sin(x*.6))/3,0,1);wet=np.maximum(wet,np.clip((y-ly-10)/6,0,1)*np.clip((x+3)/3,0,1));return z-wet*2.4
    H1=lambda x,y:float(hf(np.array([x]),np.array([y]))[0])
    n=N('gr');a=n.noise(2,10,.7);b=n.noise(30,8,.7);g_=n.pbr(Base_Color=n.mix(a,(.012,.012,.007),(.034,.038,.014)),Roughness=.95,Normal=n.bump(n.math('ADD',a,b),.9,.06));terrain(90,80,460,420,hf,g_,(0,24,0))
    n=N('lake');w=n.noise(1.4,6,.55,n.co('Object',(1,3,1)));w2=n.noise(.12,3,.5,n.co('Object',(1,2.2,1)));lk=n.pbr(Base_Color=(.004,.005,.007),Roughness=n.ramp(w2,[(.4,.03),(.65,.14)]),Normal=n.bump(w,.16,.08));terrain(1300,500,2,2,lambda x,y:x*0-.62,lk,(0,256,0))
    # far mountains and the moon
    for k,(yy,hh,sd) in enumerate(((210,16,1),(300,34,5),(430,62,9))):
        n=N('mt%d'%k);z_=n.n('SeparateXYZ',i={0:n.n('NewGeometry').outputs['Position']}).outputs[2];h_=n.math('DIVIDE',z_,46.,0,True);e=n.n('Emission',i={'Color':n.mix(h_,(.24,.070,.034),(.045,.022,.022)),'Strength':(.12,.30,.60)[k]})
        o=terrain(1300,70,700,60,lambda x,y,hh=hh,sd=sd,yy=yy:-2+hh*fbm(x*.011*(200/yy)**.5+sd*3,y*.02,8,sd,True)*np.clip(1-abs(y-yy)/36,0,1)*1.6,n.surf(e.outputs[0]),(0,yy,0));o.visible_shadow=False
    a=math.radians(L['moon']);el=math.radians(L['mel']);M=900;moon((cx+M*math.sin(a),cy+M*math.cos(a),cz+M*math.tan(el)),M*math.tan(math.radians(L['mr'])),1.5)
    o=light('SUN',(0,0,0),3.6,(1,.31,.14),.04);o.rotation_euler=Vector((-math.sin(a),-math.cos(a),-.17)).to_track_quat('-Z','Y').to_euler();o=light('SUN',(0,0,0),.42,(.40,.56,1),.6);o.rotation_euler=Vector((.5,.75,-.9)).to_track_quat('-Z','Y').to_euler()
    # forest
    nd=needle();ms=[conifer(40+i,12,nd,dens=.5 if quick else 1) for i in range(4)];c=0;lib=L['lib'];jr=L['jr']
    tries=0
    while c<230 and tries<9000:
        tries+=1
        x=R.uniform(-46,46);y=R.uniform(4,62);u,v=gd(x,y);az=math.degrees(math.atan2(x-cx,y-cy))
        if (abs(u)<4.2 and -4<v<G*NG+6) or math.hypot(x-hx,y-hy)<7.4 or math.hypot(x-jr[0],y-jr[1])<4.2 or math.hypot(x-lib[0],y-lib[1])<5.0 or L['bare'](x,y,az) or H1(x,y)<-.5:continue
        inst(ms[c%4],[(x,y,H1(x,y)-.2,R.uniform(8,17)/12,R.uniform(0,6.28))]);c+=1
    # ---- Today: stone path with eight lanterns
    n=N('wet');a=n.noise(1.1,8,.6);b=n.noise(14,10,.7);wet=n.pbr(Base_Color=n.mix(b,(.014,.014,.016),(.06,.057,.056)),Roughness=n.ramp(a,[(.42,.07),(.6,.45)]),Normal=n.bump(b,n.ramp(a,[(.44,.03),(.62,.6)]),.02))
    pxf=lambda y:L['path'][0]+(L['path'][1]-L['path'][0])*min(1,max(0,(y+12)/20));y=cy+3
    while y<hy-3.9:
        x=-1.25
        while x<1.2:w=min(R.uniform(.5,.95),1.3-x);box((w-.04,.70,.2),wet,(pxf(y)+x+w/2,y,-.06+R.uniform(-.008,.012)),(R.uniform(-.012,.012),R.uniform(-.012,.012),R.uniform(-.012,.012)),.022);x+=w
        y+=.76
    pon=paper('pon',(1,.43,.13),1.75);slo=paper('slo',(1,.40,.11),4.2);keep=paper('keep',(1,.43,.13),2.3)
    def path():
        for i,y in enumerate(L.get('ly',(-5.4,-3.2,-.8,1.8))):
            for s in(-1,1):andon(pxf(y)+s*1.72,y,-.02,1.0,.19,pv,pon,2.6)
    dyn(path)
    # ---- HQ: the great hall with the glowing blade
    shj=paper('shj',(1,.33,.09),.85,(.62,.52,.42))
    def hq():
        house(8,4.6,3.1,pv,ph,tl,2.5,.72,None,5,1.15,False,fl,st);box((7.8,.05,2.7),shj,(0,2.05,2.1),bev=0)
        for i in range(-13,14):box((.03,.03,2.7),pv,(i*.3,2.01,2.1),bev=.002)
        for z in np.linspace(.8,3.4,8):box((7.8,.03,.024),ph,(0,2.01,z),bev=.002)
        for s in(-1,1):box((.05,4.4,3.0),pl,(s*3.98,0,2.2),bev=0);andon(s*3.1,-1.9,.78,.7,.16,pv,keep,1.6)
        grp(lambda:steps(2.9,4,-2.75,st),(0,0,0));box((4.2,.9,.55),ph,(0,.9,1.05),bev=.02);o=light('AREA',(0,-1.6,3.4),46,(1,.70,.46),1.2);aim(o,(0,.9,1.6));light('AREA',(0,1.8,2.2),70,(1,.36,.14),3,(math.radians(-90),0,0))
    grp(hq,(hx,hy,0));grp(lambda:exec(src(SC.hq,"k=katana_parts(hot,frac)","    for i in range(-9,10)",(("hot,frac","2.2,.8"),)),{**SC.__dict__}),(hx,hy+.7,1.32-.084*3.7),0,3.7)
    # ---- Journal: tea hut with the writing desk
    def jh():
        house(3.3,2.6,2.15,pv,ph,tl,1.5,.42,pl,2,.75,True,fl,st);box((.62,.02,1.35),plain('hs',(.60,.50,.36),.85),(.95,1.12,1.75),bev=0);ik=plain('ink1',(.012,.010,.010),.7);text('日',.34,ik,.95,1.10,1.92,True,.001);text('記',.34,ik,.95,1.10,1.48,True,.001)
    grp(jh,(*jr,0),L['jrr']);dyn(lambda:grp(lambda:light('AREA',(.0,-.9,2.3),40,(1,.50,.22),1.0),(*jr,0),L['jrr']))
    J=src(SC.journal,"dw=wood(","    moon(",((";desk_window()",""),("fl=wood('fl',(.010,.006,.004),(.04,.018,.010),0,.4,.2,1);",""),("box((4.8,5,.03),fl,(0,1,-.015),bev=0)","pass")));dyn(lambda:grp(lambda:exec(J,{**SC.__dict__,'lit':1}),(jr[0],jr[1],.46),L['jrr'],1.75))
    # ---- Library: three-roofed tower of scrolls
    def lb():
        house(4.0,3.2,2.75,pv,ph,tl,1.25,.5,ph,2,.85,True,fl,st)
        for k,(w,z) in enumerate(((3.1,4.6),(2.3,6.75))):
            box((w,w*.8,1.4),pl,(0,0,z+.45),bev=.01);box((w*.62,.03,.72),shj,(0,-w*.4-.01,z+.5),bev=0)
            for i in range(-4,5):box((.022,.03,.74),pv,(i*w*.072,-w*.4-.03,z+.5),bev=.001)
            for s in(-1,1):box((.12,.12,1.5),pv,(s*w/2,-w*.4,z+.45),bev=.01)
            roof(w+1.7,w*.8+1.7,1.0 if k==0 else 1.35,z+1.15,tl,.16,.30,ridge=True);box((w+1.2,w*.8+1.2,.05),ph,(0,0,z+1.12),bev=0)
        tube([(0,0,9.2),(0,0,11.0)],.045,blk);[lathe([(0,-.02),(.20-.02*i,-.02),(.20-.02*i,.02),(0,.02)],blk,(0,0,9.65+i*.19),seg=20) for i in range(6)]
        o=light('AREA',(0,-1.3,2.9),64,(1,.55,.27),1.4);aim(o,(0,1.2,1.5))
    grp(lb,(*lib,L.get('libz',0)),L['libr']);grp(lambda:exec(src(SC.library,"w=wood('sh'","    fl=wood(",(("nx,nz=9,5","nx,nz=8,7"),)),{**SC.__dict__}),(lib[0],lib[1],.45+L.get('libz',0)),L['libr'],1.0)
    grp(lambda:[andon(s*1.55,-1.35,.56,.62,.14,pv,keep,1.4) for s in(-1,1)],(*lib,L.get('libz',0)),L['libr'])
    # ---- Goals: gates climbing the hill, a lantern pair for every step
    def goal():
        y=-3.
        while y<G*NG:
            x=-1.2;z=max(0,y-1)*.155
            while x<1.15:w=min(R.uniform(.5,.9),1.25-x);box((w-.035,.70,.2),wet,(x+w/2,y,z-.06),(R.uniform(-.01,.01),R.uniform(-.01,.01),0),.02);x+=w
            y+=.76
        for i in range(NG):
            yy=i*G;z=max(0,yy-1)*.155;torii(yy,z-.05,1.0,red,blk,st)
            for s in(-1,1):lantern_stone(s*2.3,yy-1.1,max(0,yy-2.1)*.155-.05,1,1,st,slo)
    dyn(lambda:grp(goal,(gx,gy,0),gr));u=gx+4.2;o=light('AREA',(u,gy-6.5,3.6),130,(1,.50,.26),1.4);aim(o,(gx,gy,2.4))
    for q,e in((hx,150),):o=light('AREA',(q-7,hy-9,8.5),e*2.2,(.62,.70,1),3);aim(o,(q,hy,5))
    # ---- Settings: the gate in the lake
    grp(lambda:torii(0,-.9,L['sts'],lacquer('lac2',(.50,.028,.010)),blk,st),(*L['st'],0),-.12);o=light('AREA',(L['st'][0]-9,L['st'][1]-13,7),3800,(1,.38,.18),5);aim(o,(*L['st'],3.5))
    # ---- Habits: the swordsman on his rise
    if sam:freeze_sam((sx,sy,H1(sx,sy)-.03),L.get('samr',-.1),L.get('sams',1.0))
    o=light('AREA',(sx+3.4,sy+2.6,H1(sx,sy)+2.6),330,(1,.32,.13),1.4);aim(o,(sx,sy,H1(sx,sy)+.6));o=light('AREA',(sx+.6,sy+3.4,H1(sx,sy)+.9),60,(1,.34,.14),1.0);aim(o,(sx-.4,sy-1,H1(sx,sy)));o=light('AREA',(sx-2.6,sy-4.5,H1(sx,sy)+2.6),75,(.6,.72,1),2);aim(o,(sx,sy,H1(sx,sy)+1))
    n=N('susuki');g=n.n('NewGeometry').outputs['Random Per Island'];cc=n.mix(g,(.05,.030,.013),(.17,.10,.047));d=n.n('BsdfDiffuse',i={0:cc});t=n.n('BsdfTranslucent',i={0:cc});gm=n.surf(n.n('MixShader',i={0:.5,1:d.outputs[0],2:t.outputs[0]}).outputs[0]);cl=[grass(70+i,150,.62,.32,gm) for i in range(4)];c=0
    while c<520:
        x=R.gauss(sx,1.7);y=R.gauss(sy,1.5)
        if math.hypot(x-sx,y-sy)<.42 or (abs(x-sx)<.5 and y<sy and y>sy-3.2) or abs(x-pxf(y))<2.1:continue
        inst(cl[c%4],[(x,y,H1(x,y)-.03,R.uniform(.55,1.05),R.uniform(-.5,.5))]);c+=1
    gm=N('fern');g=gm.n('NewGeometry').outputs['Random Per Island'];gm=gm.pbr(Base_Color=gm.mix(g,(.012,.02,.006),(.05,.052,.015)),Roughness=.6);cl=[grass(i,170,.34,.36,gm) for i in range(4)];c=0
    while c<1500:
        y=R.uniform(cy+2,22);x=cx+R.uniform(-1,1)*(y-cy)*L.get('spread',.86)
        if abs(x-pxf(y))<1.5 and y<hy or H1(x,y)<-.45 or math.hypot(x-jr[0],y-jr[1])<2.6 or math.hypot(x-lib[0],y-lib[1])<3 or (abs(x-hx)<4.7 and abs(y-hy)<3.4) or (abs(gd(x,y)[0])<1.5 and gd(x,y)[1]>-3):continue
        inst(cl[c%4],[(x,y,H1(x,y)-.02,R.uniform(.5,1.3),R.uniform(0,6.28))]);c+=1
    for x,y,s in L.get('rocks',((2.4,4.4,.55),(3.1,5.0,.8),(6.2,11.5,.9),(7.6,13.5,.6),(-4.6,1.4,.5),(8.4,1.0,.6))):lathe([(0,0),(.9,.0),(1.0,.3),(.75,.7),(.3,.95),(0,1)],st,(x,y,H1(x,y)-.2),seg=60,fn=lambda a,r,z,t:r*(1+.35*noise.noise(Vector((math.cos(a)*1.3+x,math.sin(a)*1.3,z*2)))),sc=(s,s*.8,s*.8))
    ml=maple();bk=wood('bk',(.010,.007,.005),(.05,.03,.02),2,.8,0,1)
    for q,(x,y,h) in enumerate(L.get('trees',())):tree(60+q,h,ml,bk,(x,y,H1(x,y)-.05),3000 if quick else 11000)
    for x,y,z,e in L.get('mtl',()):light('POINT',(x,y,z),e,(1,.42,.16),.3)
    leaves(9,260,(26,20,0),.05,ml,(0,-1,.06));leaves(10,70,(20,10,4),.045,ml,(0,-4,2.6))
    cam(L['cam'],L['tgt'],L['lens'])
def lit(on):
    for o in DYN:
        o['e']=o.get('e',o.data.energy);o.data.energy=o['e'] if on else 0
    for m in D.materials:
        if m.name.split('.')[0] in('pon','slo','flm'):
            for x in m.node_tree.nodes:
                if x.type=='EMISSION':
                    s=x.inputs['Strength']
                    if not on:
                        for l in list(s.links):m.node_tree.links.remove(l)
                        s.default_value=0
def depth(path,w,h):
    s=bpy.context.scene;n=N('dep');d=n.n('CameraData').outputs['View Distance'];q=n.math('DIVIDE',n.math('LOGARITHM',n.math('MAXIMUM',d,2.),math.e),math.log(400.),0,True);e=n.n('Emission',i={'Color':q,'Strength':1.});n.surf(e.outputs[0]);bpy.context.view_layer.material_override=n.m;world((1,1,1),(1,1,1),1);s.cycles.samples=8;s.cycles.use_denoising=False;s.cycles.max_bounces=0
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.view_settings.view_transform='Raw';s.view_settings.look='None';s.view_settings.exposure=0;s.render.image_settings.color_mode='BW';s.render.image_settings.color_depth='16';s.render.filepath=path;bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    a=sys.argv;t=time.time();L=dict(WIDE) if a[4]=='wide' else dict(TALL);mode=a[5] if len(a)>5 else 'draft';W,H=L['res'];p=int(a[2]);spp=int(a[3])
    grounds(L,mode=='draft');print('BUILT',round(time.time()-t),flush=True);EXP=L.get('exp',.55)
    render(a[1],W,H,p,spp,EXP)
    from bpy_extras.object_utils import world_to_camera_view as wc
    if mode=='full':
        lit(0);render(a[1].replace('.png','_off.png'),W,H,p,spp,EXP);depth(a[1].replace('.png','_d.png'),W//2,H//2)
    print('DONE',flush=True)
