import inspect,json,re
from lib import *

from scenes import *
import scenes as SC
GL=json.load(open('/home/claude/ren/glyphs.json'));A=3.4;SEC=['HQ','Today','Habits','Goals','Journal','Library','Settings'];KA=['本部','今日','習慣','目標','日記','書庫','設定'];STEP=2*math.pi/7
def src(fn,a,b,sub=()):
    t=inspect.getsource(fn);i=t.index(a);j=t.index(b,i);t=t[i:j]
    for x,y in sub:
        assert x in t,x;t=t.replace(x,y)
    return 'if 1:\n    '+t
def bay(k,fn,off=(0,0,0),sc=1):
    """build in local space (x right, y outwards, z up), then turn into bay k"""
    old=set(D.objects);fn();new=[o for o in D.objects if o not in old];e=D.objects.new('bay%d'%k,None);link(e);e.rotation_euler=(0,0,-k*STEP);a=k*STEP
    e.location=(off[0]*math.cos(a)+off[1]*math.sin(a),-off[0]*math.sin(a)+off[1]*math.cos(a),off[2]);e.scale=(sc,)*3
    for o in new:
        if o.parent is None:o.parent=e
    if sc!=1:
        for o in new:
            if o.type=='LIGHT':o.data.energy*=sc*sc
def text(t,h,mat,x,y,z,center=False,ext=.007):
    w=sum(GL[c][1] for c in t)*h;x0=x-(w/2 if center else 0);cu=D.curves.new('t','CURVE');cu.dimensions='2D';cu.fill_mode='BOTH';cu.extrude=ext;cu.bevel_depth=.0015;cu.materials.append(mat)
    for c in t:
        for p in GL[c][0]:
            s=cu.splines.new('POLY');s.points.add(len(p)-1);s.use_cyclic_u=True
            for q,(a,b) in zip(s.points,p):q.co=(x0+a*h,b*h,0,1)
        x0+=GL[c][1]*h
    o=link(D.objects.new('t',cu));o.location=(0,y,z);o.rotation_euler=(math.pi/2,0,0);return w
def andon(x,y,z,h,w,fr,on,e=1):
    for a in(-1,1):
        for b in(-1,1):box((.018,.018,h+.07),fr,(x+a*w,y+b*w,z+h/2+.035),bev=.002)
        for q in(.075,h*.5+.02,h):box((2*w,.012,.014),fr,(x,y+a*w,z+q),bev=.001);box((.012,2*w,.014),fr,(x+a*w,y,z+q),bev=.001)
        box((2*w-.02,.002,h-.08),on,(x,y+a*(w-.004),z+h/2+.035),bev=0);box((.002,2*w-.02,h-.08),on,(x+a*(w-.004),y,z+h/2+.035),bev=0)
    box((2*w+.05,2*w+.05,.02),fr,(x,y,z+.035),bev=.004);light('POINT',(x,y,z+h+.14),9*e,HOT,.12);light('POINT',(x,y-w-.09,z+.28),2.6*e,HOT,.08)
def hall():
    reset();world((.0016,.0022,.0042),(.050,.016,.009),1)
    pv=wood('pv',(.008,.005,.004),(.045,.020,.011),2,.38,.25,1);ph=wood('ph',(.008,.005,.004),(.045,.020,.011),0,.38,.25,1);fl=wood('fl',(.012,.007,.005),(.085,.038,.018),1,.24,.5,.55);pl=plain('plaster',(.045,.034,.028),.9)
    H=2*A*math.tan(STEP/2);RR=A/math.cos(STEP/2);x=-4.6
    while x<4.6:box((.235,9.2,.05),fl,(x,0,R.uniform(-.002,.002)-.025),bev=.004);x+=.24
    on=paper('on',(1,.43,.13),2.2);gold=plain('goldt',(.80,.46,.18),.4,.5,Emission_Color=(1,.50,.18),Emission_Strength=.42);red=plain('redt',(.85,.16,.05),.45,0,Emission_Color=(1,.10,.015),Emission_Strength=.75);board=wood('brd',(.012,.007,.005),(.060,.027,.014),0,.35,.35,1.6);cord=plain('cd',(.40,.035,.015),.7)
    for k in range(7):
        def frame(k=k):
            b=H/2;cyl(.125,3.25,pv,(-b,A,0),seg=36);lathe([(0,0),(.20,0),(.20,.09),(.15,.13),(0,.13)],stone('sb%d'%k,moss=0),(-b,A,0))
            box((H,.15,.24),ph,(0,A,2.86),bev=.012);box((H,.11,.12),ph,(0,A,3.16),bev=.008);box((H,.20,.05),ph,(0,A,.01),bev=.006)
            for i in range(-6,7):box((.028,.05,.17),pv,(i*H/13,A,3.03),bev=.003)
            # hanging sign: Japanese mark + the section name
            w1=len(KA[k])*.21;w2=sum(GL[c][1] for c in SEC[k])*.29;W=w1+w2+.40;zc=2.38;box((W,.045,.44),board,(0,A-.16,zc),bev=.014);box((W+.07,.03,.035),pv,(0,A-.16,zc+.235),bev=.008)
            text(KA[k],.21,red,-W/2+.13,A-.186,zc-.075);text(SEC[k],.29,gold,-W/2+.13+w1+.12,A-.186,zc-.10)
            for s in(-1,1):tube([(s*W*.36,A-.16,zc+.24),(s*W*.36,A-.07,2.78)],.007,cord)
            o=light('AREA',(0,A-1.0,2.62),2.2,(1,.62,.34),.5);aim(o,(0,A-.16,zc-.05))
            andon(-b+.02,A-.52,0,.50,.115,pv,on,.75)
            rf=box((.11,4.6,.16),ph,(-b*.5,A*.5,3.9),bev=.01) if 0 else None
        bay(k,frame)
    # roof underside: planked cone with rafters
    lathe([(4.6,3.05),(.35,4.55),(.0,4.6)],wood('rf',(.007,.0045,.0035),(.035,.016,.009),2,.5,.1,.8),seg=7,rot=(0,0,math.pi/2+STEP/2),smooth=False)
    for i in range(28):
        a=i*2*math.pi/28;o=box((.075,4.35,.12),ph,(math.sin(a)*2.45,math.cos(a)*2.45,3.72),(0,0,-a),.008);o.rotation_euler=Euler((-math.atan2(1.5,4.25),0,-a),'XYZ')
    # ---- outside
    dirs=lambda x,y:np.arctan2(x,y);dif=lambda x,y,k:abs((dirs(x,y)-k*STEP+math.pi)%(2*math.pi)-math.pi)
    def hf(x,y):
        r=np.hypot(x,y);z=-.42+(fbm(x*.35,y*.35,6,4)-.5)*.45*np.clip((r-5)/3,0,1);d=dif(x,y,6);wet=np.clip((.62-d)/.16,0,1)*np.clip((r-6.2)/2.2,0,1);z=z-wet*1.5
        g=dif(x,y,3);lx=r*np.sin((dirs(x,y)-3*STEP));path=(g<1)*np.clip(1-abs(lx)/3.2,0,1);z=z*(1-path)+(-.40)*path;z=z+np.clip(dif(x,y,3)*r-3,0,3)*np.clip(1-g/.8,0,1)*.30
        s=dif(x,y,2);z=z+1.15*np.exp(-((r-6.4)/2.2)**2)*np.clip(1-s/.5,0,1);return z
    n=N('gr');a=n.noise(2,10,.7);b=n.noise(30,8,.7);gd=n.pbr(Base_Color=n.mix(a,(.012,.011,.007),(.030,.032,.013)),Roughness=.95,Normal=n.bump(n.math('ADD',a,b),.9,.06));terrain(120,120,420,420,hf,gd)
    for rr,hh,sd,cc,st_ in((190,17,1,(.10,.035,.022),.22),(300,32,5,(.16,.050,.026),.42)):
        m=360;an=np.linspace(0,2*math.pi,m,endpoint=False);ht=hh*fbm(np.cos(an)*3.2+9,np.sin(an)*3.2+9,8,sd,True)*1.5;v=[];f=[]
        for i in range(m):v+=[(rr*math.sin(an[i]),rr*math.cos(an[i]),-4),(rr*math.sin(an[i]),rr*math.cos(an[i]),ht[i])]
        f=[(2*i,2*((i+1)%m),2*((i+1)%m)+1,2*i+1) for i in range(m)];o=obj('mt',mesh('mt',v,f),emit('mt%d'%rr,cc,st_));o.visible_shadow=False
    nd=needle();ms=[conifer(40+i,12,nd) for i in range(4)];c=0
    while c<210:
        a=R.uniform(0,6.283);r=R.uniform(13,46)
        x,y=r*math.sin(a),r*math.cos(a);X=np.array([x]);Y=np.array([y])
        if dif(X,Y,2)[0]<.27 or dif(X,Y,6)[0]<.40 or (dif(X,Y,3)[0]<.7 and abs(r*math.sin(a-3*STEP))<4.4) or (dif(X,Y,1)[0]<.16 and r<40):continue
        inst(ms[c%4],[(x,y,float(hf(X,Y)[0])-.2,R.uniform(9,19)/12,R.uniform(0,6.28))]);c+=1
    n=N('susuki');g=n.n('NewGeometry').outputs['Random Per Island'];cc=n.mix(g,(.05,.030,.013),(.16,.095,.045));d=n.n('BsdfDiffuse',i={0:cc});t=n.n('BsdfTranslucent',i={0:cc});gm=n.surf(n.n('MixShader',i={0:.5,1:d.outputs[0],2:t.outputs[0]}).outputs[0]);cl=[grass(70+i,150,.75,.32,gm) for i in range(4)];c=0
    while c<900:
        a=2*STEP+R.gauss(0,.42);r=R.uniform(5.2,15);x,y=r*math.sin(a),r*math.cos(a);X=np.array([x]);Y=np.array([y])
        if dif(X,Y,3)[0]<.45 or (r<7.0 and abs(a-2*STEP+.05)<.09):continue
        inst(cl[c%4],[(x,y,float(hf(X,Y)[0])-.03,R.uniform(.6,1.1),R.uniform(-.5,.5))]);c+=1
    a=2*STEP+.045;moon((700*math.sin(a),700*math.cos(a),62),82,1.45);o=light('SUN',(0,0,0),2.6,(1,.31,.14),.04);o.rotation_euler=Vector((-math.sin(a),-math.cos(a),-.20)).to_track_quat('-Z','Y').to_euler()
    # ---- the seven places
    shj=paper('shj',(1,.33,.09),.26,(.62,.52,.42))
    def alcove(back=4.35,wall=None):
        b=H/2
        for s in(-1,1):box((.05,back-A,2.75),pl,(s*(b-.02),(A+back)/2,1.37),bev=0)
        box((H,.05,2.8),wall or pl,(0,back,1.4),bev=0);box((H,back-A,.05),ph,(0,(A+back)/2,2.76),bev=0)
    def hq():
        alcove(4.35,shj)
        for i in range(-5,6):box((.022,.02,2.7),pv,(i*.30,4.31,1.38),bev=.001)
        for z in np.linspace(.15,2.6,9):box((H,.02,.016),ph,(0,4.31,z),bev=.001)
        box((2.5,.62,.56),ph,(0,3.86,.28),bev=.012);o=light('AREA',(0,2.5,2.2),9,(1,.72,.5),.7);aim(o,(0,3.8,.9));light('AREA',(.2,4.22,1.2),7,(1,.36,.14),1.2,(math.radians(-90),0,0))
    bay(0,hq);bay(0,lambda:exec(src(SC.hq,"k=katana_parts(hot,frac)","    for i in range(-9,10)",(("hot,frac","1.5,.8"),)),{**SC.__dict__}),(0,3.82,.56-.084*2.0),2.0)
    def today():
        for i in range(-7,8):box((.23,2.0,.05),fl,(i*.24,4.45,-.03),bev=.004)
        for i,x in enumerate((-1.18,-.60,0,.60,1.18)):andon(x,4.55+.10*math.cos(i*2.1),0,.58,.14,pv,on,1)
        lantern_stone(-2.3,9,-.5,1,1,stone(moss=.7),paper('sl',(1,.42,.12),4));lantern_stone(2.6,11,-.5,1,1,stone(moss=.7),paper('sl2',(1,.42,.12),4))
    bay(1,today)
    X,Y=6.5*math.sin(2*STEP-.05),6.5*math.cos(2*STEP-.05);z=float(hf(np.array([X]),np.array([Y]))[0])
    def sam():samurai((0,0,0),66)
    old=set(D.objects);samurai((0,0,0),66);new=[o for o in D.objects if o not in old]
    dg=bpy.context.evaluated_depsgraph_get();e=D.objects.new('sam',None);link(e)
    for o in new:                       # freeze the cloth, then move the figure into place
        if o.modifiers and o.type=='MESH':
            me=D.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me
        if o.parent is None:o.parent=e
        if o.field and o.field.type!='NONE':D.objects.remove(o)
    e.location=(X,Y,z-.02);q=2*STEP+.35;o=light('AREA',(9*math.sin(q),9*math.cos(q),3.6),620,(1,.32,.13),1.6);aim(o,(X,Y,z+1.2));pass
    def goals_():
        stn=stone(moss=.75);rd=lacquer();bk=plain('blk',(.012,.011,.012),.4);sl=paper('gl',(1,.40,.11),4.2);n=N('wet');a=n.noise(1.1,8,.6);b=n.noise(14,10,.7);wet=n.pbr(Base_Color=n.mix(b,(.012,.012,.014),(.05,.048,.048)),Roughness=n.ramp(a,[(.42,.06),(.6,.5)]),Normal=n.bump(b,n.ramp(a,[(.44,.02),(.62,.6)]),.02))
        y=4.6
        while y<34:
            x=-1.2
            while x<1.15:w=min(R.uniform(.5,.9),1.25-x);box((w-.035,.70,.2),wet,(x+w/2,y,-.40+R.uniform(-.006,.012)),(R.uniform(-.01,.01),R.uniform(-.01,.01),0),.02);x+=w
            y+=.76
        for i in range(9):
            yy=7.2+i*2.9;torii(yy,-.45,.92,rd,bk,stn)
            for s in(-1,1):lantern_stone(s*2.15,yy-1.0,-.45,1,1,stn,sl)
    bay(3,goals_)
    bay(4,lambda:(alcove(4.5),light('AREA',(.2,3.0,2.45),13,(1,.52,.24),.9),box((.52,.012,1.25),plain('hs',(.60,.50,.36),.85),(.80,4.46,1.72),bev=0),box((.60,.03,.035),pv,(.80,4.45,2.36),bev=.006),box((.60,.03,.035),pv,(.80,4.45,1.08),bev=.006),text('日',.30,plain('ink1',(.012,.010,.010),.7),.80,4.445,1.80,True,.001),text('記',.30,plain('ink2',(.012,.010,.010),.7),.80,4.445,1.44,True,.001)));bay(4,lambda:exec(src(SC.journal,"    dw=wood(","    moon(") if "    dw=wood(" in inspect.getsource(SC.journal) else src(SC.journal,"dw=wood(","    moon(",((";desk_window()",""),("fl=wood('fl',(.010,.006,.004),(.04,.018,.010),0,.4,.2,1);",""),("box((4.8,5,.03),fl,(0,1,-.015),bev=0)","pass"))),{**SC.__dict__,'lit':1}),(0,3.55,.02),1.62)
    bay(4,lambda:box((2.75,1.2,.04),ph,(0,3.6,.60),bev=.008) if 0 else None)
    bay(5,lambda:exec(src(SC.library,"w=wood('sh'","    fl=wood(",(("nx,nz=9,5","nx,nz=7,7"),)),{**SC.__dict__}),(0,2.28,-.10),1);bay(5,lambda:(andon(-.95,3.05,0,.62,.14,pv,on,1.5),light('AREA',(.3,1.9,2.3),10,(1,.55,.28),.8)))
    def gl_card():
        n=N('glow');p=n.n('SeparateXYZ',i={0:n.co('Object')});d=n.math('SQRT',n.math('ADD',n.math('POWER',n.math('DIVIDE',p.outputs[0],205.),2),n.math('POWER',n.math('DIVIDE',n.math('SUBTRACT',p.outputs[2],0.),95.),2)));e=n.n('Emission',i={'Color':(1,.20,.055,1),'Strength':n.math('MULTIPLY',n.math('POWER',n.math('SUBTRACT',1,d,0,True),1.6),.55)});tr=n.n('BsdfTransparent');o=box((560,.1,220),n.surf(n.n('AddShader',i={0:tr.outputs[0],1:e.outputs[0]}).outputs[0]),(0,400,10),bev=0);o.visible_shadow=False
    def settings_():
        v=[];f=[];M=96;b=H/2
        for i in range(M):
            a=2*math.pi*i/M;c,s=math.cos(a),math.sin(a);q=1/max(abs(c)/b,abs(s)/1.40);v+=[(1.08*c,0,1.38+1.08*s),(q*c,0,1.40+q*s)]
        f=[(2*i,2*((i+1)%M),2*((i+1)%M)+1,2*i+1) for i in range(M)];o=obj('rw',mesh('rw',v,f),pl,(0,A,0));m=o.modifiers.new('s','SOLIDIFY');m.thickness=.10;m.offset=0
        tor=[(1.08*math.cos(t),A,1.38+1.08*math.sin(t)) for t in np.linspace(0,2*math.pi,97)];tube(tor,.045,pv,12);torii(24,-1.6,1.9,lacquer(),plain('bk2',(.012,.011,.012),.4),stone(moss=.3))
        n=N('lake');w=n.noise(1.4,6,.55,n.co('Object',(1,3,1)));lk=n.pbr(Base_Color=(.004,.005,.007),Roughness=.06,Normal=n.bump(w,.16,.08));terrain(420,190,2,2,lambda x,y:x*0-.95,lk,(0,101,0))
        gl_card();o=light('AREA',(-6,14,8),3800,(1,.36,.17),6);aim(o,(0,24,2));light('AREA',(-1.0,2.3,2.3),3.5,(1,.6,.35),.5)
        for s,x in((.9,-3.4),(.6,-4.4),(.8,3.9)):lathe([(0,0),(.9,.0),(1.0,.3),(.75,.7),(.3,.95),(0,1)],stone(moss=.4),(x,8.6,-1.2),seg=50,fn=lambda a,r,z,t:r*(1+.35*noise.noise(Vector((math.cos(a)*1.3+x,math.sin(a)*1.3,z*2)))),sc=(s,s*.8,s*.8))
        nd2=conifer(90,12,nd)
        for x,y,h in((-13,30,1.2),(-17,34,1.5),(15,32,1.3),(20,38,1.6),(-22,30,1.2)):inst(nd2,[(x,y,-1.4,h,x)])
    bay(6,settings_)
    ml=maple();leaves(9,34,(6,6,0),.034,ml,(0,0,.006))
    o=light('AREA',(0,0,3.6),20,(1,.55,.30),1.6)
def shoot(path,w,spp,depth=False):
    s=bpy.context.scene;c=D.cameras.new('pc');o=link(D.objects.new('pc',c));o.location=(0,0,1.5);o.rotation_euler=(math.pi/2,0,0);s.camera=o;c.type='PANO';t=c if hasattr(c,'panorama_type') else c.cycles;t.panorama_type='EQUIRECTANGULAR';L=math.radians(40)
    t.latitude_min=-L;t.latitude_max=L;t.longitude_min=-math.pi;t.longitude_max=math.pi;c.clip_end=3000;h=round(w*80/360)
    if depth:
        n=N('dep');d=n.n('CameraData').outputs['View Distance'];q=n.math('DIVIDE',n.math('LOGARITHM',n.math('MAXIMUM',d,1.),math.e),math.log(60.),0,True);e=n.n('Emission',i={'Color':q,'Strength':1.});n.surf(e.outputs[0]);bpy.context.view_layer.material_override=n.m;world((1,1,1),(1,1,1),1);s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.use_denoising=False;s.cycles.max_bounces=0;s.render.film_transparent=False;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.view_settings.view_transform='Raw';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='BW';s.render.image_settings.color_depth='16';s.render.filepath=path;bpy.ops.render.render(write_still=True);print('DEPTH',flush=True)
    else:render(path,w,h,100,spp,.25)
if __name__=='__main__':
    t=time.time();hall();print('BUILT',round(time.time()-t),len(D.objects),flush=True);shoot(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]));shoot(sys.argv[1].replace('.png','_d.png'),2048,4,True)
