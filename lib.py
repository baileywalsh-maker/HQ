import bpy,math,random,numpy as np,time,sys
from mathutils import Vector,Matrix,noise,Euler
D=bpy.data;R=random.Random(7)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;w=D.worlds.new('w');s.world=w;return s
def link(o):bpy.context.scene.collection.objects.link(o);return o
class N:
    """tiny node helper"""
    def __init__(s,name,surf=True):
        s.m=D.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.out=s.t.nodes.new('ShaderNodeOutputMaterial')
    def n(s,ty,**k):
        x=s.t.nodes.new('ShaderNode'+ty)
        ins=k.pop('i',{})
        for a,v in k.items():setattr(x,a,v)
        for a,v in ins.items():
            sock=x.inputs[a]
            if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,sock)
            else:sock.default_value=v
        return x
    def ramp(s,f,stops):
        r=s.n('ValToRGB',i={0:f});e=r.color_ramp.elements
        while len(e)>1:e.remove(e[-1])
        for i,(p,c) in enumerate(stops):
            c=(c,c,c) if not isinstance(c,tuple) else c
            q=e[0] if i==0 else e.new(p);q.position=p;q.color=(*c,1)
        return r.outputs[0]
    def noise(s,scale=5,detail=8,rough=.6,vec=None,dist=0):
        k={'Scale':scale,'Detail':detail,'Roughness':rough,'Distortion':dist}
        if vec is not None:k['Vector']=vec
        return s.n('TexNoise',i=k).outputs[0]
    def co(s,kind='Object',scale=(1,1,1)):
        c=s.n('TexCoord').outputs[kind];return s.n('Mapping',i={'Vector':c,'Scale':scale}).outputs[0]
    def attr(s,a):return s.n('Attribute',attribute_name=a).outputs['Fac']
    def math(s,op,a,b=0,c=0,clamp=False):
        x=s.n('Math',operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b,c)):
            if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,x.inputs[i])
            else:x.inputs[i].default_value=v
        return x.outputs[0]
    def mix(s,f,a,b):
        x=s.n('Mix',data_type='RGBA');
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,x.inputs[i])
            else:x.inputs[i].default_value=v if i==0 else (*v,1)
        return x.outputs[2]
    def bump(s,h,st=.3,d=.02):return s.n('Bump',i={'Height':h,'Strength':st,'Distance':d}).outputs[0]
    def pbr(s,**k):
        p=s.n('BsdfPrincipled')
        for a,v in k.items():
            a=a.replace('_',' ');sock=p.inputs[a]
            if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,sock)
            elif isinstance(v,tuple) and len(v)==3 and sock.type=='RGBA':sock.default_value=(*v,1)
            else:sock.default_value=v
        s.t.links.new(p.outputs[0],s.out.inputs[0]);return s.m
    def surf(s,sh):s.t.links.new(sh,s.out.inputs[0]);return s.m
def wood(name='wood',c1=(.018,.009,.006),c2=(.075,.035,.018),ax=0,rough=.42,gloss=0,sc=1):
    n=N(name);S=[14*sc]*3;S[ax]=.7*sc;v=n.co('Object',tuple(S));g=n.noise(2.2,10,.62,v,1.2);f=n.noise(9,6,.7,n.co('Object',tuple(x*2.5 for x in S)))
    c=n.mix(n.ramp(g,[(.32,0),(.68,1)]),c1,c2);c=n.mix(n.ramp(f,[(.45,0),(.75,.55)]),c,tuple(x*.35 for x in c1))
    return n.pbr(Base_Color=c,Roughness=n.math('MULTIPLY_ADD',f,.35,rough-.15),Normal=n.bump(n.math('ADD',g,f),.35,.006),Coat_Weight=gloss,Coat_Roughness=.12)
def lacquer(name='lac',c=(.42,.022,.008),wear=.5):
    n=N(name);a=n.noise(3.5,9,.65,n.co('Object',(3,3,.5)));b=n.noise(26,8,.7);d=n.ramp(a,[(.36,0),(.64,1)])
    col=n.mix(d,tuple(x*.42 for x in c),c);w=n.ramp(n.math('ADD',n.math('MULTIPLY',a,.6),n.math('MULTIPLY',b,.5)),[(.60,0),(.68,wear)]);col=n.mix(w,col,(.05,.022,.014))
    return n.pbr(Base_Color=col,Roughness=n.math('MULTIPLY_ADD',b,.4,.22),Normal=n.bump(n.math('ADD',a,n.math('MULTIPLY',b,.5)),.4,.012))
def stone(name='stone',c=(.075,.075,.08),moss=.5,sc=1):
    n=N(name);a=n.noise(3*sc,12,.68);b=n.noise(22*sc,10,.7);c0=n.mix(n.ramp(a,[(.3,0),(.7,1)]),tuple(x*.35 for x in c),c)
    up=n.n('SeparateXYZ',i={0:n.n('NewGeometry').outputs['Normal']}).outputs[2];ms=n.math('MULTIPLY',n.ramp(up,[(.45,0),(.85,1)]),n.ramp(n.noise(5*sc,9,.7),[(.42,0),(.58,moss)]))
    return n.pbr(Base_Color=n.mix(ms,c0,(.022,.032,.008)),Roughness=n.math('MULTIPLY_ADD',b,.4,.5),Normal=n.bump(n.math('ADD',a,n.math('MULTIPLY',b,.4)),.7,.03/sc))
def plain(name,c,rough=.5,metal=0,**k):
    n=N(name);b=n.noise(30,8,.65);return n.pbr(Base_Color=c,Roughness=n.math('MULTIPLY_ADD',b,.3,rough-.12),Metallic=metal,Normal=n.bump(b,.15,.004),**k)
def emit(name,c,st):
    n=N(name);return n.surf(n.n('Emission',i={'Color':(*c,1),'Strength':st}).outputs[0])
def paper(name,c=(1,.42,.13),st=6,base=(.85,.72,.52)):
    """glowing washi paper; st 0 = unlit"""
    n=N(name);f=n.noise(60,8,.75);g=n.noise(7,5,.6);z=n.n('SeparateXYZ',i={0:n.n('TexCoord').outputs['Generated']}).outputs[2]
    p=n.n('BsdfPrincipled',i={'Base Color':n.mix(f,tuple(x*.8 for x in base),base),'Roughness':.9,'Normal':n.bump(f,.3,.003)})
    hot=n.math('MULTIPLY',n.ramp(z,[(0,.55),(.38,1),(1,.38)]),n.math('MULTIPLY_ADD',g,.7,.62));e=n.n('Emission',i={'Color':n.mix(hot,(.85,.13,.02),c),'Strength':n.math('MULTIPLY',hot,st)})
    return n.surf(n.n('AddShader',i={0:p.outputs[0],1:e.outputs[0]}).outputs[0])
def obj(name,me,mat=None,loc=(0,0,0),rot=(0,0,0),sc=(1,1,1),smooth=False):
    o=link(D.objects.new(name,me));o.location=loc;o.rotation_euler=rot;o.scale=sc
    if mat and not me.materials:me.materials.append(mat)
    if smooth and len(me.polygons):me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def mesh(name,v,f,attrs={}):
    me=D.meshes.new(name);v=np.asarray(v,np.float32).reshape(-1,3)
    if isinstance(f,np.ndarray):
        k=f.shape[1];me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32));me.update(calc_edges=True)
    else:me.from_pydata([tuple(map(float,x)) for x in v],[],f);me.update()
    for a,d in attrs.items():at=me.attributes.new(a,'FLOAT','POINT');at.data.foreach_set('value',np.asarray(d,np.float32))
    return me
def box(sz,mat,loc=(0,0,0),rot=(0,0,0),bev=.01,name='box'):
    x,y,z=[a/2 for a in sz];me=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    o=obj(name,me,mat,loc,rot)
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3
    return o
def lathe(prof,mat,loc=(0,0,0),rot=(0,0,0),seg=48,fn=None,name='lathe',smooth=True,sc=(1,1,1)):
    v=[];f=[];k=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for j,(r,z) in enumerate(prof):
            q=fn(a,r,z,j/(k-1)) if fn else r;v.append((q*math.cos(a),q*math.sin(a),z))
    for i in range(seg):
        for j in range(k-1):a=i*k+j;b=((i+1)%seg)*k+j;f.append((a,b,b+1,a+1))
    return obj(name,mesh(name,v,f),mat,loc,rot,sc,smooth)
def cyl(r,h,mat,loc=(0,0,0),rot=(0,0,0),r2=None,seg=40,bev=.01):
    r2=r if r2 is None else r2;b=min(bev,r*.4,h*.3) or .0001
    return lathe([(0,0),(r-b,0),(r,b),(r2,h-b),(r2-b,h),(0,h)],mat,loc,rot,seg)
def tube(pts,r,mat,seg=8,name='tube',flat=1):
    c=D.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=max(1,seg//4);s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts):p.co=(*q,1)
    o=link(D.objects.new(name,c));c.materials.append(mat);return o
def fbm(x,y,o=8,s=0,ridge=False):
    a=.5;t=np.zeros_like(x);rng=np.random.default_rng(int(s*10)+3);T=rng.random((256,256))
    def vn(u,w):
        i=np.floor(u).astype(int);j=np.floor(w).astype(int);fu=u-i;fw=w-j;fu=fu*fu*fu*(fu*(fu*6-15)+10);fw=fw*fw*fw*(fw*(fw*6-15)+10);g=lambda p,q:T[p%256,q%256]
        return (g(i,j)*(1-fu)+g(i+1,j)*fu)*(1-fw)+(g(i,j+1)*(1-fu)+g(i+1,j+1)*fu)*fw
    for k in range(o):
        n=vn(x+k*17.3,y+k*9.1)
        if ridge:n=1-abs(2*n-1);n=n*n
        t+=a*n;x,y=x*1.6+y*1.2,y*1.6-x*1.2;a*=.5
    return t
def terrain(w,d,nx,ny,hf,mat,loc=(0,0,0),name='ter'):
    X,Y=np.meshgrid(np.linspace(-w/2,w/2,nx),np.linspace(-d/2,d/2,ny));Z=hf(X+loc[0],Y+loc[1]);v=np.stack([X,Y,Z],-1).reshape(-1,3)
    i=np.arange((ny-1)*nx).reshape(ny-1,nx)[:,:-1].ravel();return obj(name,mesh(name,v,np.stack([i,i+1,i+nx+1,i+nx],1)),mat,loc,smooth=True)
def quads(P,U,V):
    """leaf quads: centres P, half axes U,V -> diamond"""
    n=len(P);v=np.stack([P-U,P-V,P+U,P+V],1).reshape(-1,3);f=np.arange(4*n).reshape(-1,4);return v,f
def conifer(seed,h=9,mat=None,bark=None,dens=1):
    r=np.random.default_rng(seed);P=[];U=[];V=[];z=h*.13
    while z<h*.99:
        k=1-z/h;L=(.30*h*k**.85+.12)*r.uniform(.75,1.15);nb=int(5+5*k)
        for b in range(nb):
            a=r.uniform(0,6.283);l=L*r.uniform(.6,1.1);m=int((26+52*l)*dens);t=r.random(m)**.7;d=np.array([math.cos(a),math.sin(a),0]);side=np.array([-d[1],d[0],0]);dro=-.32*l*t**1.7+.05*l*t
            sp=(1-t)*l*.30+.05;s=r.uniform(-1,1,m)*sp;p=d*(t*l)[:,None]+side*s[:,None];p[:,2]+=z+dro-abs(s)*.25+r.normal(0,.03,m);P.append(p)
            dirn=d+side*np.sign(s)[:,None]*.8+np.array([0,0,-.45])+r.normal(0,.28,(m,3));dirn/=np.linalg.norm(dirn,axis=1)[:,None];w=np.cross(dirn,r.normal(0,1,(m,3)));w/=np.linalg.norm(w,axis=1)[:,None];ln=r.uniform(.07,.17,m)*(h/9)**.5;U.append(dirn*ln[:,None]);V.append(w*(ln*.17)[:,None])
        z+=h*.03*r.uniform(.7,1.2)*(1-.45*z/h)
    v,f=quads(*[np.concatenate(x) for x in(P,U,V)]);me=mesh('con%d'%seed,v,f);me.materials.append(mat);return me
def inst(me,pts):
    for (x,y,z,s,a) in pts:
        o=link(D.objects.new('i',me));o.location=(x,y,z);o.scale=(s,s,s*R.uniform(.9,1.15));o.rotation_euler=(R.uniform(-.03,.03),R.uniform(-.03,.03),a)
def grass(seed,n=260,h=.5,spread=.5,mat=None,plume=None):
    r=np.random.default_rng(seed);v=[];f=[];K=7
    for i in range(n):
        x,y=r.normal(0,spread,2);a=r.uniform(0,6.283);b=r.uniform(.2,.75);L=h*r.uniform(.55,1.25);w=r.uniform(.0025,.006)*(h/.5);d=np.array([math.cos(a),math.sin(a)])*b+np.array([.25,0]);s0=len(v)
        for k in range(K):
            t=k/(K-1);p=(x+d[0]*L*t*t*.8,y+d[1]*L*t*t*.8,L*(t-.22*b*t*t));q=w*(1-t)**.6;v+=[(p[0]-q*math.sin(a),p[1]+q*math.cos(a),p[2]),(p[0]+q*math.sin(a),p[1]-q*math.cos(a),p[2])]
        f+=[(s0+2*k,s0+2*k+1,s0+2*k+3,s0+2*k+2) for k in range(K-1)]
    me=mesh('gr%d'%seed,v,np.array(f));me.materials.append(mat);return me
def leaves(seed,n,vol,size,mat,loc=(0,0,0)):
    r=np.random.default_rng(seed);P=r.uniform(-.5,.5,(n,3))*np.array(vol)+np.array(loc);v=[];f=[]
    for p in P:
        M=np.array(Euler(r.uniform(0,6.28,3)).to_matrix());s=size*r.uniform(.6,1.2);b=len(v);v.append(p)
        for k in range(14):
            a=math.pi*2*k/14;rad=(1 if k%2==0 else .36)*(1-.25*abs(math.sin(a/2-math.pi/2)));q=np.array([math.cos(a)*rad,math.sin(a)*rad,.18*math.sin(a*2)])*s;v.append(p+M@q)
        f+=[(b,b+1+k,b+1+(k+1)%14) for k in range(14)]
    return obj('lv',mesh('lv',v,np.array(f)),mat)
def light(kind,loc,e,c,size=.1,rot=(0,0,0),**k):
    l=D.lights.new('l',kind);l.energy=e;l.color=c
    if kind=='AREA':l.size=size;[setattr(l,a,b) for a,b in k.items()]
    elif kind!='SUN':l.shadow_soft_size=size
    o=link(D.objects.new('l',l));o.location=loc;o.rotation_euler=rot;return o
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler();return o
def fog(sz,loc,dens,c=(1,.9,.85),an=.55,noisy=None):
    n=N('fog');d=dens
    if noisy:d=n.math('MULTIPLY',n.ramp(n.noise(noisy,4,.6,n.co('Object')),[(.35,.25),(.7,1.6)]),dens)
    v=n.n('VolumePrincipled',i={'Color':(*c,1),'Density':d,'Anisotropy':an});n.t.links.new(v.outputs[0],n.out.inputs['Volume']);o=box(sz,n.m,loc,bev=0,name='fog');return o
def moon(loc,r,st=4,c1=(1,.17,.042),c2=(.40,.036,.008)):
    n=N('moon');g=n.co('Object');a=n.noise(1.5,12,.62,g,.6);b=n.noise(5,10,.7,g);x=n.math('ADD',n.math('MULTIPLY',a,.75),n.math('MULTIPLY',b,.3));lw=n.n('LayerWeight',i={0:.35}).outputs['Facing']
    col=n.mix(n.ramp(x,[(.40,0),(.62,1)]),c2,c1);e=n.n('Emission',i={'Color':col,'Strength':n.math('MULTIPLY',n.ramp(lw,[(0,1),(.75,.8),(1,.34)]),st)})
    n.surf(e.outputs[0]);bpy.context.view_layer.update();me=D.meshes.new('moon');import bmesh;bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=96,v_segments=48,radius=1);bm.to_mesh(me);return obj('moon',me,n.m,loc,(.3,.2,.5),(r,r,r),True)
def world(top,hor,st=1):
    w=bpy.context.scene.world;w.use_nodes=True;t=w.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputWorld');b=t.nodes.new('ShaderNodeBackground');r=t.nodes.new('ShaderNodeValToRGB');x=t.nodes.new('ShaderNodeSeparateXYZ');c=t.nodes.new('ShaderNodeTexCoord')
    t.links.new(c.outputs['Generated'],x.inputs[0]);t.links.new(x.outputs[2],r.inputs[0]);e=r.color_ramp.elements;e[0].position=0;e[0].color=(*hor,1);e[1].position=.42;e[1].color=(*top,1);t.links.new(r.outputs[0],b.inputs[0]);b.inputs[1].default_value=st;t.links.new(b.outputs[0],o.inputs[0])
def cam(loc,tgt,lens=35,f=None,focus=None,shift=(0,0)):
    c=D.cameras.new('c');c.lens=lens;c.shift_x,c.shift_y=shift;c.clip_end=4000;o=link(D.objects.new('c',c));o.location=loc;aim(o,tgt);bpy.context.scene.camera=o
    if f:c.dof.use_dof=True;c.dof.aperture_fstop=f;c.dof.focus_distance=(Vector(focus or tgt)-Vector(loc)).length;c.dof.aperture_blades=8
    return o
def render(path,w=1920,h=1080,pct=100,spp=96,exp=0,look='AgX - Medium High Contrast',bounce=8):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.use_denoising=True
    try:c.denoiser='OPENIMAGEDENOISE'
    except Exception as e:print('dn',e)
    try:c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='ACCURATE';c.denoising_quality='HIGH'
    except Exception as e:print('dn',e)
    c.max_bounces=bounce;c.diffuse_bounces=4;c.glossy_bounces=5;c.volume_bounces=1;c.transparent_max_bounces=12;c.sample_clamp_indirect=6;c.caustics_reflective=c.caustics_refractive=False;c.use_light_tree=True
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=pct;s.render.threads_mode='AUTO';s.render.use_persistent_data=True
    v=s.view_settings;v.view_transform='AgX'
    try:v.look=look
    except Exception as e:print(e)
    v.exposure=exp;s.render.image_settings.file_format='PNG';s.render.filepath=path;t=time.time();bpy.ops.render.render(write_still=True);print('RENDER',path,round(time.time()-t),'s',flush=True)
