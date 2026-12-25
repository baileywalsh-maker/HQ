"""living unlocks as small lit pictures: koi (3), crane (8 wing beats), sky lantern, floating lantern"""
from lib import *
from lush import leafy
import sys
W=set(sys.argv[1].split(','))
def stage(w,h,scale,loc,tgt,day=1):
    reset();s=bpy.context.scene;world((.55,.65,.80),(.80,.78,.74),.8);o=light('SUN',(0,0,0),3.2,(1,.93,.82),.05);o.rotation_euler=Vector((.45,.35,-.9)).to_track_quat('-Z','Y').to_euler();c=cam(loc,tgt,50);c.data.type='ORTHO';c.data.ortho_scale=scale;s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA'
def shot(n,w,h,spp=40):
    bpy.context.scene.render.image_settings.color_mode='RGBA';render(f'sp/{n}.png',w,h,100,spp,.4)
if 'koi' in W:
    for k,(base,patch,sd) in enumerate((((.80,.76,.68),(.78,.060,.012),3),((.86,.30,.035),(.60,.075,.010),8),((.80,.76,.70),(.016,.016,.022),13))):
        stage(0,0,2.5,(0,0,5),(0.0001,0,0));nu,nv=140,40;v=[];f=[]
        for a in range(nu):
            t=a/(nu-1);x=1-1.62*t;r=.232*(math.sin(math.pi*min(1,(t*1.02+.035))**.62)**.80)*(1-.30*t)*min(1,(t*11))**.5+.022*min(1,t*14)
            for b in range(nv):q=b/nv*6.283;v.append((x,r*math.cos(q),r*1.15*math.sin(q)))
        for a in range(nu-1):
            for b in range(nv):f.append((a*nv+b,(a+1)*nv+b,(a+1)*nv+(b+1)%nv,a*nv+(b+1)%nv))
        n=N('koi');P=n.co('Object');a=n.noise(1.7,5,.55,n.co('Object',(1,1.6,.4)),.5);a=n.n('TexNoise',i={'Vector':n.n('Mapping',i={'Vector':P,'Location':(sd,sd*2.,0),'Scale':(1,1.3,.2)}).outputs[0],'Scale':2.1,'Detail':4.}).outputs[0];sc=n.n('TexVoronoi',i={'Vector':n.co('Object',(1,1.,.5)),'Scale':26.,'Randomness':.25});e=n.ramp(sc.outputs[0],[(.25,0),(.75,1)]);c=n.mix(n.ramp(a,[(.50,0),(.525,1)]),base,patch);c=n.mix(n.math('MULTIPLY',e,.38),c,(.10,.06,.04))
        m=n.pbr(Base_Color=c,Roughness=.25,Coat_Weight=.6,Normal=n.bump(e,.3,.01));obj('b',mesh('b',v,np.array(f)),m,smooth=True)
        n=N('fin');w_=n.n('TexWave',bands_direction='Y',i={'Vector':n.co('Object'),'Scale':9.,'Distortion':2.}).outputs[1];c=n.mix(w_,tuple(q*.75 for q in(patch if k==1 else base)),tuple(min(1,q*1.1) for q in base));d=n.n('BsdfDiffuse',i={0:c});t=n.n('BsdfTransparent');fm=n.surf(n.n('MixShader',i={0:.28,1:d.outputs[0],2:t.outputs[0]}).outputs[0])
        def fin(P,z=0):v=[(x,y,z) for x,y in P];obj('f',mesh('f',v,[tuple(range(len(v)))]),fm)
        for s in(-1,1):
            fin([(.52,s*.17),(.44,s*.33),(.27,s*.47),(.13,s*.50),(.10,s*.42),(.20,s*.29),(.30,s*.18)]);fin([(-.16,s*.12),(-.25,s*.25),(-.38,s*.29),(-.40,s*.22),(-.30,s*.09)])
            fin([(-.55,0),(-.74,s*.10),(-.94,s*.235),(-1.12,s*.28),(-1.10,s*.18),(-.98,s*.07),(-.90,0)]);lathe([(0,-.03),(.026,-.02),(.03,0),(.02,.02),(0,.028)],plain('eye',(.01,.01,.01),.1),(.80,s*.125,.10),seg=16)
            tube([(.95,s*.05,.02),(1.02,s*.10,.02),(1.06,s*.13,.01)],.007,plain('bar',(.6,.4,.2),.5),6)
        tube([(.38,0,.262),(.15,0,.285),(-.10,0,.24)],.018,fm,6);shot(f'koi{k}',300,150)
if 'crane' in W:
    for k in range(8):
        stage(0,0,4.6,(1.2,-5,1.4),(0,0,.02));ph=k/8*6.283;wh=leafy('fw',[(.2,(.66,.65,.62)),(.8,(.88,.87,.84))],.35);bl=leafy('fb',[(.2,(.012,.012,.015)),(.8,(.05,.05,.055))],.1);bo=plain('body',(.84,.83,.80),.8);bk_=plain('bk',(.025,.025,.03),.6)
        bob=-.10*math.sin(ph);pr=[(0,-.72),(.05,-.62),(.13,-.35),(.175,0),(.15,.28),(.07,.50),(.045,.58),(0,.60)]
        lathe(pr,bo,(0,0,bob),(0,math.pi/2,0),40);tube([(.45,0,bob),(.78,0,bob+.05),(1.10,0,bob+.03),(1.32,0,bob+.05)],.048,bk_,12);tube([(.42,0,bob),(.62,0,bob+.03)],.062,bo,12)
        lathe([(0,-.07),(.05,-.04),(.058,.02),(.03,.07),(0,.08)],bo,(1.36,0,bob+.055),(0,math.pi/2,0),20);lathe([(0,0),(.03,0),(.02,.035),(0,.045)],plain('crown',(.60,.02,.01),.6),(1.36,0,bob+.095),seg=16);tube([(1.41,0,bob+.05),(1.62,0,bob+.025)],.014,plain('beak',(.35,.32,.18),.5),8)
        for s in(-1,1):tube([(-.55,s*.05,bob),(-1.05,s*.05,bob-.02),(-1.42,s*.05,bob-.04)],.014,bk_,8)
        up=.62*math.sin(ph)+.10;bend=.55*math.sin(ph-1.0)
        for s in(-1,1):
            root=np.array([.18,s*.10,bob+.09]);d1=np.array([.10,s*math.cos(up),math.sin(up)]);el=root+d1*.72;a2=up-.25+bend*.5;d2=np.array([-.12,s*math.cos(a2),math.sin(a2)]);d2/=np.linalg.norm(d2);tip=el+d2*.78
            tube([tuple(root),tuple((root+el)/2+np.array([.05,0,.02])),tuple(el),tuple((el+tip)/2),tuple(tip)],.030,bo,8)
            for i in range(30):
                t=i/29;p=(root+(el-root)*(t/.5)) if t<.5 else el+(tip-el)*((t-.5)/.5);pri=t>.62;L=.50+.10*math.sin(t*3.1) if not pri else .50+.22*(t-.62)/.38;out=max(0,(t-.55)/.45);d=np.array([-1.,0,0])*(1-.80*out)+(d2*1.0)*out*.95;d/=np.linalg.norm(d);sdv=np.cross(d,np.cross(d2,d));sdv=(d2 if t<.6 else np.array([1.,0,0]));sdv=sdv-d*(sdv@d);sdv/=np.linalg.norm(sdv);w=.040;o=np.array([0,0,-.004*i]);mt=bl if(t<.40) else wh
                for lay,(ln,mm,z) in enumerate(((L,bl if t<.42 or 0 else wh,-.01),(L*.55,wh,.012))):
                    P=[p+o+np.array([0,0,z])-sdv*w*.7,p+o+np.array([0,0,z])+sdv*w*.7,p+o+d*ln*.75+sdv*w+np.array([0,0,z]),p+o+d*ln+np.array([0,0,z-.02]),p+o+d*ln*.75-sdv*w+np.array([0,0,z])];obj('fe',mesh('fe',[tuple(q) for q in P],[(0,1,2,3,4)]),mm)
        shot(f'crane{k}',240,168,30)
if 'lan' in W:
    from scenes import HOT
    def pp(st,base,c):return paper('lp',c,st,base)
    # sky lantern, seen a little from below, lit from the fire inside
    stage(0,0,2.1,(0,-5,-1.0),(0,0,.02));world((.05,.06,.10),(.05,.05,.08),.4);n=N('sky');z=n.n('SeparateXYZ',i={0:n.co('Object')}).outputs[2];rb=n.n('TexWave',bands_direction='X',i={'Vector':n.co('Object'),'Scale':1.2,'Distortion':1.5}).outputs[1];g=n.ramp(n.math('ADD',n.math('MULTIPLY',z,.55),.42),[(0,(1,.62,.22)),(.35,(1,.40,.10)),(.8,(.80,.16,.03)),(1,(.45,.07,.015))]);m=n.surf(n.n('Emission',i={0:g,1:n.math('MULTIPLY_ADD',rb,.5,1.5)}).outputs[0])
    lathe([(.36,-.72),(.42,-.55),(.52,-.10),(.56,.30),(.50,.58),(.30,.72),(0,.76)],m,seg=64,fn=lambda a,r,z,t:r*(1+.025*abs(math.cos(a*3))));lathe([(.35,-.75),(.38,-.75),(.38,-.70),(.35,-.70)],plain('rim',(.12,.05,.02),.7));lathe([(0,-.70),(.05,-.66),(.09,-.60),(.05,-.48),(0,-.40)],emit('fl',(1,.72,.32),9),seg=20)
    for a in(0,1.57):tube([(-.36*math.cos(a),-.36*math.sin(a),-.73),(.36*math.cos(a),.36*math.sin(a),-.73)],.008,plain('w',(.05,.03,.02)),6)
    shot('sky',120,120,40)
    # floating lantern: a paper box on a little raft
    stage(0,0,1.9,(.0,-5,1.7),(0,0,.36));world((.05,.06,.10),(.05,.05,.08),.5);wd=wood('rf',(.05,.026,.015),(.18,.10,.055));fr=wood('fr',(.02,.01,.007),(.08,.04,.02));pa=paper('fp',(1,.46,.14),2.6,(.85,.76,.62));grp=[]
    for i in range(5):box((.17,.98,.06),wd,(-.36+i*.18,0,0),(0,0,.0),.012)
    box((.60,.60,.78),pa,(0,0,.46),(0,0,.42),.0)
    for a in range(4):q=.42+math.pi/4+a*math.pi/2;box((.045,.045,.86),fr,(.43*math.cos(q),.43*math.sin(q),.46),(0,0,.42),.004)
    for z in(.07,.86):
        for a in range(4):q=.42+a*math.pi/2;box((.045,.62,.04),fr,(.305*math.cos(q),.305*math.sin(q),z),(0,0,q),.004)
    lathe([(0,.80),(.07,.81),(.10,.88),(.05,1.0),(0,1.08)],emit('fl',(1,.62,.22),7),seg=20);shot('float',120,120,40)
