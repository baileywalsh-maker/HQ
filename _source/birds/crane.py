# red-crowned crane, one full wingbeat -> frames for art/x/sp_crane.webp.  python3 crane.py <outdir> <frames> <width> <spp> [only]
import bpy,sys,math
from mathutils import Vector as V,Matrix
out,N,W,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);only=[int(q) for q in sys.argv[5].split(',')] if len(sys.argv)>5 else range(N)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;D=bpy.data
def mat(n,c,r=.75,t=0):
    m=D.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r
    if t:
        nt=m.node_tree;tr=nt.nodes.new('ShaderNodeBsdfTranslucent');tr.inputs[0].default_value=(*c,1);mx=nt.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=t;o=nt.nodes['Material Output'];nt.links.new(b.outputs[0],mx.inputs[1]);nt.links.new(tr.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o.inputs[0])
    return m
WH=mat('w',(.86,.86,.84),.8,.35);BD=mat('b',(.88,.88,.86),.85);BK=mat('k',(.018,.018,.022),.55);RD=mat('r',(.62,.03,.02),.6);BI=mat('i',(.33,.30,.20),.5)
def mesh(n,vs,fs,m,sm=True):
    me=D.meshes.new(n);me.from_pydata(vs,[],fs);me.materials.append(m);o=D.objects.new(n,me);s.collection.objects.link(o)
    if sm:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def tube(n,P,R,m,k=14,sq=1):
    vs=[];fs=[]
    for i,(p,r) in enumerate(zip(P,R)):
        d=(V(P[min(i+1,len(P)-1)])-V(P[max(i-1,0)])).normalized();a=d.cross(V((0,1,0))).normalized();b=V((0,1,0))
        for j in range(k):
            t=j/k*6.28318;vs.append(tuple(V(p)+a*math.cos(t)*r+b*math.sin(t)*r*sq))
    for i in range(len(P)-1):
        for j in range(k):fs.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    fs+=[tuple(range(k)),tuple(range((len(P)-1)*k,len(P)*k))];return mesh(n,vs,fs,m)
def sp(P,n):
    o=[]
    for i in range(n):
        u=i/(n-1)*(len(P)-1);a=min(int(u),len(P)-2);f=u-a;g=lambda q:P[max(0,min(len(P)-1,q))]
        o.append(tuple(.5*((2*g(a)[c])+(-g(a-1)[c]+g(a+1)[c])*f+(2*g(a-1)[c]-5*g(a)[c]+4*g(a+1)[c]-g(a+2)[c])*f*f+(-g(a-1)[c]+3*g(a)[c]-3*g(a+1)[c]+g(a+2)[c])*f**3) for c in range(len(P[0]))))
    return o
B=sp([(-.50,0,.03,.008),(-.40,0,.02,.055),(-.20,0,0,.105),(.02,0,-.012,.125),(.22,0,0,.10),(.36,0,.02,.056),(.44,0,.03,.040)],36);tube('body',[q[:3] for q in B],[max(.004,q[3]) for q in B],BD,20,.86)
K=sp([(.40,0,.026,.044),(.55,0,.030,.031),(.72,0,.028,.026),(.88,0,.036,.024),(.95,0,.040,.026)],24);tube('neck',[q[:3] for q in K],[q[3] for q in K],BK)
H=sp([(.93,0,.040,.024),(.975,0,.044,.034),(1.02,0,.040,.026),(1.05,0,.036,.013)],14);tube('head',[q[:3] for q in H],[q[3] for q in H],BD);C=sp([(.955,0,.062,.010),(.985,0,.068,.014),(1.015,0,.058,.008)],8);tube('crown',[q[:3] for q in C],[q[3] for q in C],RD)
tube('bill',[(1.04,0,.036),(1.19,0,.024)],[.011,.002],BI)
for y in(-.025,.025):tube('leg',[(-.42,y,.012),(-.72,y,-.004),(-1.02,y,-.012)],[.011,.009,.007],BK,8);tube('toe',[(-1.02,y,-.012),(-1.13,y,-.016)],[.010,.003],BK,8)
T=[mesh('tail%d'%i,[(-.40,.03*i*.5,.03),(-.40,.03*i*.5+.03,.03),(-.60,.055*i+.02,.022),(-.62,.055*i,.022),(-.60,.055*i-.02,.022),(-.40,.03*i*.5-.03,.03)],[(0,1,2,3,4,5)],WH) for i in range(-2,3)]
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(max(0,min(1,(x-a)/(b-a))))
wings=[]
def wing(sd,ph):
    for o in [q for q in wings if q['sd']==sd]:wings.remove(o);D.objects.remove(o,do_unlink=True)
    # shoulder leads, elbow and wrist follow; the down stroke is a little slower and the wing folds on the way up
    a=.17+.62*math.cos(ph);fo=max(0,math.sin(ph))  # ph 0 = top, down to pi
    up=max(0,-math.sin(ph));e=-.16+.36*math.cos(ph-.75)-.25*up;w=-.06+.32*math.cos(ph-1.35)-.20*up;L=(.34,.36,.40);sw=(.10+.10*up,-.04-.30*up,-.16-.42*up)
    P=[V((.17,sd*.075,.045))];A=0;fr=[]
    for l,an,x in zip(L,(a,e,w),sw):
        A+=an;d=V((x,sd*math.cos(A),math.sin(A))).normalized();P.append(P[-1]+d*l);fr.append((A,d))
    def at(u):
        q=u*3;i=min(2,int(q));f=q-i;p=P[i].lerp(P[i+1],f);j=min(2,i+1) if f>.5 else max(0,i-1);k=abs(f-.5);d=fr[i][1].lerp(fr[j][1],k).normalized();return p,d
    tw=.16*math.cos(ph+1.57) # the wing pitches with the stroke
    nf=30;TB=[]
    for lay in(0,1):
        for i in range(nf):
            u=(i+.5)/nf
            if lay and u>.93:continue
            p,d=at(u);nrm=d.cross(V((-1,0,0))).normalized();nrm=nrm if nrm.z*math.cos(0)>-9 else -nrm
            fan=sm(.60,1,u);back=V((-1,0,0)).lerp(d,fan*.90).normalized();back=(back+nrm*(-.10-tw)*(1-fan)).normalized();ln=(.36+.10*sm(0,.4,u)-.02*sm(.5,.7,u)+.10*sm(.72,.95,u))*(1 if not lay else .50)*(1-.10*up)
            side=back.cross(nrm).normalized();wd=(.030 if u>.72 else .036)*(1 if not lay else 1.25);z=nrm*(.0045*(i%2)+.012*lay)
            bend=nrm*(.05*math.sin(ph)*(.4+.6*fan))*(-1);vs=[];n=9
            for j in range(n):
                f=j/(n-1);c=p+back*(ln*f)+bend*f*f+z;r=wd*(1.0 if f<.55 else math.sqrt(max(0,1-((f-.55)/.45)**2)))*(.75+.25*f)
                if fan>.3 and not lay:r*=1-.42*sm(.35,.75,f)*fan
                vs+=[tuple(c-side*r),tuple(c+nrm*r*.22),tuple(c+side*r)]
            fs=[q for j in range(n-1) for q in((j*3,j*3+1,j*3+4,j*3+3),(j*3+1,j*3+2,j*3+5,j*3+4))]
            o=mesh('f',vs,fs,BK if(not lay and u<.62) else WH);o['sd']=sd;wings.append(o)
    # arm under the feathers
    Q=[at(min(.999,i/24))[0] for i in range(25)];o=tube('arm',[tuple(q) for q in Q],[.034*(1-i/24*.72) for i in range(25)],BD,10,1);o['sd']=sd;wings.append(o)
c=D.cameras.new('c');co=D.objects.new('c',c);s.collection.objects.link(co);s.camera=co;c.type='ORTHO';c.ortho_scale=3.05
az,elv=math.radians(24),math.radians(-9);d=V((math.sin(az)*math.cos(elv),-math.cos(az)*math.cos(elv),math.sin(elv)));co.location=V((.03,0,.03))+d*8;co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
l=D.lights.new('s','SUN');l.energy=2.7;l.angle=.06;l.color=(1,.95,.88);lo=D.objects.new('s',l);lo.rotation_euler=(.55,.35,0);s.collection.objects.link(lo)
s.world=D.worlds.new('w');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.50,.62,.82,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.75
r=s.render;r.engine='CYCLES';s.cycles.samples=spp;s.cycles.use_denoising=False;r.film_transparent=True;r.resolution_x=W;r.resolution_y=int(W*.95);r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';s.view_settings.view_transform='Standard'
for f in only:
    ph=f/N*6.28318;ph=ph-.10*math.sin(ph)
    for sd in(-1,1):wing(sd,ph)
    r.filepath=f'{out}/c_{f:03d}.png';bpy.ops.render.render(write_still=True)
