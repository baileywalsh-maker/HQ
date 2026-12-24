"""The masked swordsman, seated. python monk2.py [frames] -> monk.blend (all parts, ground at z=0, faces -y)"""
import sys,time
from lib import *
from mhbody import *
from skimage import measure
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
FR=int(sys.argv[1]) if len(sys.argv)>1 else 60
rg=np.random.default_rng(4)
def fabric(nm,c1,c2,sh=.25,scale=2600,wear=(.10,.095,.09)):
    n=N(nm);g=n.co('Object');w=n.n('TexWave',bands_direction='X',i={'Vector':g,'Scale':scale/6.28/1.6,'Distortion':.4}).outputs[1];w2=n.n('TexWave',bands_direction='Z',i={'Vector':g,'Scale':scale/6.28/1.6,'Distortion':.4}).outputs[1];b=n.noise(6,10,.72);b2=n.noise(160,6,.8);pt=n.n('NewGeometry').outputs['Pointiness'];edge=n.ramp(pt,[(.515,0),(.58,.55)])
    col=n.mix(b,c1,c2);col=n.mix(n.math('MULTIPLY',b2,.35),col,tuple(x*.35 for x in c1));col=n.mix(edge,col,wear);return n.pbr(Base_Color=col,Roughness=.93,Specular_IOR_Level=.22,Sheen_Weight=sh,Sheen_Roughness=.35,Normal=n.bump(n.math('ADD',n.math('ADD',w,w2),n.math('MULTIPLY',b2,1.4)),.40,.0005))
def shell(P,r,h=.0105,sm=1.1):
    """outer skin at distance r round a cloud of points"""
    lo=P.min(0)-r*2.2-.02;hi=P.max(0)+r*2.2+.02;ax=[np.arange(a,b,h) for a,b in zip(lo,hi)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1);d,_=cKDTree(P).query(G.reshape(-1,3),distance_upper_bound=r*2.5);d=np.where(np.isfinite(d),d,r*2.5).reshape(G.shape[:3]);v,f,_,_=measure.marching_cubes(gaussian_filter(d,sm)-r,0,spacing=(h,)*3);v=v+lo
    # keep the biggest piece (drops the inner shell)
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    e=np.concatenate([f[:,:2],f[:,1:]]);_,L=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2),directed=False);ext=[np.ptp(v[L==k],axis=0).prod() if (L==k).sum()>50 else 0 for k in range(L.max()+1)];k=int(np.argmax(ext));return keep(v,f[:,::-1],L==k)
def keep(v,f,m):
    f=f[m[f].all(1)];u=np.unique(f);ix=-np.ones(len(v),int);ix[u]=np.arange(len(u));return v[u],ix[f]
def dens(V,F,vs=None):
    """points spread over the body faces"""
    o=[V[u_] for u_ in [np.unique(np.concatenate([np.array(q) for q in F]))]]
    for q in F:
        a=V[list(q)];c=a.mean(0);o.append(np.stack([c]+[(a[i]+a[(i+1)%len(q)])/2 for i in range(len(q))]))
    return np.concatenate(o)
def tris2(v,f,nm,mat):return obj(nm,mesh(nm,v,f.astype(np.int32)),mat,smooth=True)
def sim(o,pin,grow,bend=.35,mass=.25,fric=9,tens=14,self_=False):
    vg=o.vertex_groups.new(name='p');vg.add([int(i) for i in np.nonzero(pin)[0]],1,'REPLACE');m=o.modifiers.new('cl','CLOTH');s=m.settings;s.quality=6;s.mass=mass;s.tension_stiffness=s.compression_stiffness=tens;s.shear_stiffness=5;s.bending_stiffness=bend;s.tension_damping=s.compression_damping=6;s.air_damping=2.2;s.vertex_group_mass='p';s.shrink_min=-grow;c=m.collision_settings;c.collision_quality=3;c.distance_min=.005;c.friction=fric
    if self_:c.use_self_collision=True;c.self_distance_min=.004
    m.point_cache.frame_end=FR
def bake(o):
    dg=bpy.context.evaluated_depsgraph_get();me=D.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me;return o
def fin(o,th=.003,sub=1):
    if th:q=o.modifiers.new('t','SOLIDIFY');q.thickness=th;q.offset=1
    if sub:q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
    return o
def co(o):a=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
def tris(o):
    me=o.data;me.calc_loop_triangles();a=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',a);return a.reshape(-1,3)
def smooth(v,f,n=8,k=.5):
    from scipy.sparse import coo_matrix
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2).tocsr();A.data[:]=1;d=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    for _ in range(n):v=v+k*(A@v/d[:,None]-v)
    return v
def edge(v,f,n=30):
    """tidy a ragged cut edge"""
    e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);u,c=np.unique(e,axis=0,return_counts=True);b=u[c==1];v=v.copy()
    for _ in range(n):
        s_=np.zeros_like(v);d=np.zeros(len(v));np.add.at(s_,b[:,0],v[b[:,1]]);np.add.at(s_,b[:,1],v[b[:,0]]);np.add.at(d,b.ravel(),1);m=d>0;v[m]+=.5*(s_[m]/d[m][:,None]-v[m])
    return v
def split(v,f):
    e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);u,ix=np.unique(e,axis=0,return_inverse=True);k=len(f);m=len(v)+ix.ravel();a,b,c=m[:k],m[k:2*k],m[2*k:];return np.concatenate([v,(v[u[:,0]]+v[u[:,1]])/2]),np.concatenate([np.stack([f[:,0],a,c],1),np.stack([f[:,1],b,a],1),np.stack([f[:,2],c,b],1),np.stack([a,b,c],1)])
def vnorm(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);o=np.zeros_like(v)
    for i in range(3):np.add.at(o,f[:,i],n)
    return o/np.maximum(np.linalg.norm(o,axis=1),1e-12)[:,None]
def cur(P,n=28):
    """smooth curve through points"""
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);t=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);return [tuple(q) for q in CubicSpline(t,P)(np.linspace(0,t[-1],n))]
def ribbon(C,Wd,w,th,mat,nm,sub=2,conf=None):
    """flat band along centre points C with width directions Wd"""
    C=np.array(C);Wd=np.array(Wd);Wd=Wd/np.linalg.norm(Wd,axis=1)[:,None];v=[];K=5
    for c,d in zip(C,Wd):
        for j in range(K):v.append(conf(c+d*w*(j/(K-1)-.5)) if conf else c+d*w*(j/(K-1)-.5))
    f=np.array([(i*K+j,i*K+j+1,(i+1)*K+j+1,(i+1)*K+j) for i in range(len(C)-1) for j in range(K-1)],np.int32);o=obj(nm,mesh(nm,v,f),mat,smooth=True);fin(o,th,sub);return o
def fan(o,strength,seed=3,flow=.3,turb=.0,loc=(0,-3,1),rot=(math.radians(90),0,0)):
    pass
def big(v,f):
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]]]);_,L=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2),directed=False);return keep(v,f,L==np.bincount(L).argmax())
def blackplate():
    """black lacquered steel: satin, faint scratches, bare metal on the edges"""
    n=N('armour');a=n.noise(9,9,.65);b=n.noise(70,8,.75);sc_=n.noise(1,6,.8,n.co('Object',(240,240,26)));pt=n.n('NewGeometry').outputs['Pointiness'];edge=n.math('MULTIPLY',n.ramp(pt,[(.62,0),(.80,.30)]),n.ramp(b,[(.50,0),(.66,1)]));isl=n.n('NewGeometry').outputs['Random Per Island'];base=n.mix(isl,(.0075,.0075,.0085),(.017,.0165,.018));col=n.mix(edge,base,(.12,.118,.12));col=n.mix(n.ramp(sc_,[(.66,0),(.74,.35)]),col,(.09,.088,.088))
    return n.pbr(Base_Color=col,Roughness=n.math('MULTIPLY_ADD',a,.30,.20),Metallic=n.math('MULTIPLY',edge,.8),Coat_Weight=.35,Coat_Roughness=.22,Normal=n.bump(n.math('ADD',n.math('MULTIPLY',b,.35),sc_),.22,.0008))
def tatter(v,f,uv,amp,seed):
    """ragged hem and a few holes: uv = (around, down 0..1)"""
    r=np.random.default_rng(seed);a,t=uv[:,0],uv[:,1];ph=r.uniform(0,6.28,8);lim=1-amp*(.5+.22*np.sin(a*9+ph[0])+.20*np.sin(a*23+ph[1])+.24*np.abs(np.sin(a*41+ph[2]))**3*1.6+.18*np.sin(a*71+ph[3]));ok=t<lim
    for _ in range(16):c=(r.uniform(a.min(),a.max()),r.uniform(.74,.95));ok&=~((((a-c[0])/r.uniform(.012,.05))**2+((t-c[1])/r.uniform(.02,.07))**2)<1)
    v,f=keep(v,f,ok);from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,3]],f[:,[3,0]]]);_,L=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(v),)*2),directed=False);return keep(v,f,L==np.bincount(L).argmax())
def build():
    reset();sc=bpy.context.scene;sc.frame_end=FR;t0=time.time()
    V,F,P=standing();gz=V[np.unique(np.concatenate([np.array(q) for q in F]))][:,2].min()-.012;V=V-np.array([0,0,gz]);J=lambda k,e='h':P.at(k,e)-np.array([0,0,gz]);W0=P.V
    skin=plain('skin',(.011,.0102,.0102),.5);kim=fabric('kimono',(.006,.006,.0075),(.016,.0155,.0185),.35,2600,(.060,.057,.060));hak=fabric('hakama',(.005,.005,.006),(.014,.0135,.0155),.30,2600,(.050,.048,.050));cape=fabric('cape',(.0055,.0055,.0065),(.019,.018,.020),.4,2200,(.075,.070,.070));obi=fabric('obi',(.006,.006,.007),(.018,.0172,.0195),.3,2600,(.07,.066,.068));drk=fabric('dark',(.004,.004,.005),(.013,.012,.014));cre=obi;redc=cape
    lq=blackplate();cord=plain('cord',(.012,.0115,.012),.85);gold=plain('steel',(.20,.19,.185),.30,1);iron=plain('iron',(.050,.049,.050),.34,1);lea=plain('leather',(.0125,.0115,.0115),.42)
    u=np.unique(np.concatenate([np.array(q) for q in F]));ix=-np.ones(len(V),int);ix[u]=np.arange(len(u));B=obj('body',mesh('body',V[u],[tuple(int(ix[i]) for i in q) for q in F]),skin,smooth=True)
    gr=obj('ground',mesh('ground',[(-2,-2,0),(2,-2,0),(2,2,0),(-2,2,0)],[(0,1,2,3)]))
    own={}
    for k,l in P.W.items():
        for i,w in l:
            if w>own.get(int(i),(0,''))[0]:own[int(i)]=(w,k)
    part=np.array([own.get(i,(0,''))[1] for i in range(len(V))]);isin=lambda *t:np.array([any(q in p for q in t) for p in part]);hip=J('upperleg01.L')*.5+J('upperleg01.R')*.5
    head=isin('head','neck','jaw','eye','oris','tongue','levator','special','risorius','temporal','orbicul');hand=isin('finger','wrist','metacarpal','thumb');foot=isin('foot','toe');leg=isin('leg')&~foot;arm=isin('upperarm','lowerarm','shoulder01','clavicle')&~hand
    Fa=[np.array(q) for q in F];sel=lambda m:[q for q in Fa if m[q].all()];torso=~(head|hand|foot|leg|arm);wz=hip[2]+.115 # waist

    band=lambda s_,*t:np.array([any(q in p for q in t) and p.endswith('.'+s_) for p in part]);sd={'L':1,'R':-1}
    # ---- jacket: torso and loose sleeves to just past the elbow
    pts=dens(V,sel((torso|arm)&(V[:,2]>hip[2]-.10)));ex=[];wr=[]
    for s,sg in sd.items():
        e=J('lowerarm01.'+s);w=J('wrist.'+s);sh=J('upperarm01.'+s);wr.append((s,e,w))
        for t in np.linspace(.25,1.30,26):
            c=sh+(e-sh)*t if t<1 else e+(w-e)*(t-1)
            for a in np.linspace(0,6.28,14):ex.append(c+np.array([math.cos(a)*(.020+.042*t),math.sin(a)*(.022+.050*t),0]))
    C=np.concatenate([pts,ex]);cut=np.ones(len(C),bool)
    for s,e,w in wr:cut&=~(((C-e)@(w-e)/((w-e)@(w-e))>.34)&(np.linalg.norm(C-(e+w)/2,axis=1)<.30)&(np.abs(C[:,0])>abs(e[0])*.62)&(np.linalg.norm(np.cross(C-e,nrm(w-e)),axis=1)<.115))
    v,f=shell(C[cut],.022,.0095);nk=J('neck01');m=(v[:,2]>hip[2]-.13)&~((v[:,2]>nk[2]+.018)&(np.hypot(v[:,0],v[:,1]-nk[1])<.13))
    for s,e,w in wr:m&=~(((v-e)@(w-e)/((w-e)@(w-e))>.32)&(np.linalg.norm(np.cross(v-e,nrm(w-e)),axis=1)<.135)&(np.abs(v[:,0])>abs(e[0])*.55))
    v,f=big(*keep(v,f,m));v=edge(smooth(v,f,6),f);K=tris2(v,f,'kimono',kim);pin=((v[:,2]<wz+.05)&(v[:,2]>wz-.04)&(np.abs(v[:,0])<.2))|((v[:,2]>nk[2]-.004)&(np.hypot(v[:,0],v[:,1]-nk[1])<.115))|((v[:,2]>J('upperarm01.L')[2]-.03)&(np.abs(v[:,0])<abs(J('upperarm01.L')[0])+.05));print('jacket',len(v))
    # ---- long pleated robe to the ankles, one step open in the wind
    nu,nv=300,92;v=[];cy0=hip[1]-.005
    for j in range(nv):
        t=j/(nv-1);z=wz+.02-(wz-.035)*t
        for i in range(nu):
            a=2*np.pi*i/nu;R_=.128+.155*t**.85+.050*t*max(0,math.sin(a))+.030*t*max(0,-math.sin(a));p_=abs(((a*20/2/np.pi+.12*math.sin(3*a))%1)-.5)*2;R_*=1+.17*t**.6*(p_-.5);v.append((R_*math.cos(a)*1.10,cy0+R_*math.sin(a)*.92,z))
    f=np.array([(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu)],np.int32);H=obj('hakama',mesh('hakama',v,f),hak,smooth=True);pinh=np.arange(len(v))<nu*3
    # ---- torn cape off the shoulders
    mu,mv=200,120;v=[];uv=[];f=[]
    for j in range(mv):
        t=j/(mv-1)
        for i in range(mu):
            u_=i/(mu-1);q_=2*u_-1;w_=.205+.47*t**.8;v.append((w_*q_+.010*math.sin(u_*40)*min(1,t*4),nk[1]+.105-.075*q_*q_+.62*t+.018*math.cos(u_*40)*min(1,t*4),nk[2]-.012-.045*q_*q_-.80*t));uv.append((u_*3,t))
    f=np.array([(j*mu+i,j*mu+i+1,(j+1)*mu+i+1,(j+1)*mu+i) for j in range(mv-1) for i in range(mu-1)],np.int32);v=np.array(v);uv=np.array(uv);pinned=np.arange(len(v))<mu*3;ids=np.arange(len(v));v2,f2=tatter(np.concatenate([v,ids[:,None]],1),f,uv,.13,8);CP=obj('cape',mesh('cape',v2[:,:3],f2.astype(np.int32)),cape,smooth=True);pinc=pinned[v2[:,3].astype(int)]
    for o in(B,):o.modifiers.new('c','COLLISION');o.collision.thickness_outer=.012;o.collision.cloth_friction=10
    sim(K,pin,.045,.20,.16,9,45);sim(H,pinh,.015,.25,.30,6);CP.hide_viewport=True
    for ty,st_,dr,loc_ in(('WIND',WIND,(math.radians(-90),0,math.radians(0)),(0,-3,1)),('TURBULENCE',9.,(0,0,0),(.3,.6,.7))):
        e=D.objects.new('fx',None);link(e);bpy.context.view_layer.objects.active=e;e.select_set(True);bpy.ops.object.forcefield_toggle();e.field.type=ty;e.field.strength=st_;e.field.flow=.35;e.field.seed=7;e.rotation_euler=dr;e.location=loc_;e.select_set(False)
        if ty=='TURBULENCE':e.field.size=.45
    H.modifiers['cl'].settings.effector_weights.wind=.22;K.modifiers['cl'].settings.effector_weights.wind=.12;K.modifiers['cl'].settings.effector_weights.turbulence=.1;H.modifiers['cl'].settings.effector_weights.turbulence=.25
    for fr_ in range(1,FR+1):sc.frame_set(fr_)
    for o in(K,H):bake(o)
    # the cape alone, in a stiff wind from the front: gravity is tilted so it streams out behind him
    for o in list(D.objects):
        if o.name.startswith('fx') and o.field.type=='WIND':D.objects.remove(o)
    CP.hide_viewport=False;H.hide_viewport=K.hide_viewport=True;sim(CP,pinc,.012,.05,.14,8,22);CP.modifiers['cl'].settings.air_damping=1.4;CP.modifiers['cl'].settings.effector_weights.turbulence=1.
    for q in D.objects:
        if q.name.startswith('fx'):q.field.strength=20;q.field.size=.40;q.location=(.1,.9,.9)
    sc.frame_set(1)
    for fr_ in range(1,FR+1):
        g_=min(1,fr_/8);sc.gravity=(1.6*math.sin(fr_*.35),7.0*g_,-8.0);sc.frame_set(fr_)
    bake(CP);H.hide_viewport=K.hide_viewport=False
    for q in list(B.modifiers):B.modifiers.remove(q)
    for o in list(D.objects):
        if o.name.startswith('fx'):D.objects.remove(o)
    D.objects.remove(gr);print('SIM',round(time.time()-t0),flush=True);fin(H,.003,1);fin(CP,.0025,1)
    from mathutils.bvhtree import BVHTree
    kv=co(K);bvh=BVHTree.FromPolygons([Vector(q) for q in kv],[tuple(map(int,q)) for q in tris(K)])
    def hit(o,d,b=None):
        q=(b or bvh).ray_cast(Vector(o),Vector(d).normalized());return (np.array(q[0]),np.array(q[1])) if q[0] else (None,None)
    TB=BVHTree.FromPolygons([Vector(q) for q in V],[tuple(int(a) for a in q) for q in Fa if (torso|arm|leg)[q].all()])
    cyc=hip[1]
    def rad_(z,a,b=None,lim=.30,ex_=0):
        d=np.array([math.cos(a),math.sin(a),0]);h_,_=hit(np.array([0,cyc,z])+d*.9,-d,b);r_=(h_-np.array([0,cyc,z]))@d if h_ is not None else .13;return min(r_,lim)
    def ringR(z,n=96,b=TB,lim=.22,k=4):
        o=np.array([rad_(z,2*np.pi*i/n,b,lim) for i in range(n)])
        for _ in range(k):o=(np.roll(o,1)+2*o+np.roll(o,-1))/4
        return o
    ang=np.linspace(0,2*np.pi,97)[:-1]
    # ---- lamellar cuirass: rows of small laced plates round the chest
    rows=7;zt=nk[2]-.135;zb=wz+.085;RR=[ringR(zt+(zb-zt)*r/(rows-1),lim=.185)+.046 for r in range(rows)];SV=[];SF=[]
    def plate(M,p,w,h,t,sv=SV,sf=SF,arch=.0006):
        """one lacquered scale: rounded top, slightly bowed"""
        x=w/2;y=h/2;P2=[(-x,-y),(-x*.0,-y*1.06),(x,-y),(x,y*.70),(x*.62,y),(-x*.62,y),(-x,y*.70)];b0=len(sv);n_=len(P2)
        for zz,k in((0,1),(t,.86)):
            for a,b in P2:sv.append(p+M@np.array([a*k,b*k,zz+arch*(1-(a/x)**2)]))
        sf.append(tuple(range(b0+n_,b0+2*n_)));sf.extend([(b0+i,b0+(i+1)%n_,b0+n_+(i+1)%n_,b0+n_+i) for i in range(n_)])
    LC=[]
    for r in range(rows):
        z=zt+(zb-zt)*r/(rows-1);R_=RR[r];n_=42
        for i in range(n_):
            a=2*np.pi*(i+.5*(r%2))/n_;ra=np.interp(a%(2*np.pi),np.append(ang,2*np.pi),np.append(R_,R_[0]));d=np.array([math.cos(a),math.sin(a),0.])
            if r<2 and abs(math.cos(a))>.80:continue # arm holes
            tn=np.array([-math.sin(a),math.cos(a),0.]);up_=np.array([0,0,1.]);M=np.stack([tn,up_*.985+d*-.17,d],1);c=np.array([0,cyc,z])+d*(ra+(.0011 if i%2 else 0));plate(M,c,.0246,.0480,.0030)
            if r<rows-1:
                for q in(-.0075,-.0040,.0040,.0075):
                    a0=c+tn*q+d*.0040+up_*-.004;LC.append([tuple(a0),tuple(a0-up_*.010+d*.0018),tuple(a0-up_*.020+d*.0006)])
        for rr,dz,mt in((.0022,.0195,gold),) if r==0 else ():
            tube([tuple(np.array([0,cyc,z+dz-.001])+np.array([math.cos(a),math.sin(a),0])*(np.interp(a%(2*np.pi),np.append(ang,2*np.pi),np.append(R_,R_[0]))+.001)) for a in np.linspace(.70,2.44,40)],rr,mt,8);tube([tuple(np.array([0,cyc,z+dz-.001])+np.array([math.cos(a),math.sin(a),0])*(np.interp(a%(2*np.pi),np.append(ang,2*np.pi),np.append(R_,R_[0]))+.001)) for a in np.linspace(3.84,5.58,40)],rr,mt,8)
    for s,sg in sd.items(): # shoulder straps
        for x0 in(.078,.100):
            L=[]
            for t in np.linspace(0,1,14):
                y_=-.155+.30*t;h_,_=hit((sg*x0,cyc+y_,2.2),(0,0,-1));z=min(h_[2] if h_ is not None else nk[2],nk[2]-.01) if .22<t<.85 else zt+.02;L.append((sg*x0,cyc+(y_ if .1<t<.9 else y_*.98),z+.010))
            tube(cur(L[1:-1]),.0060,lea,8)
    # ---- skirt plates hanging from the waist
    for k_,a0 in enumerate(np.linspace(0,2*np.pi,8)[:-1]+.22):
        for r in range(5):
            z=wz-.055-.036*r;n_=7
            for i in range(n_):
                a=a0+(i-(n_-1)/2)*.112;d=np.array([math.cos(a),math.sin(a)*.92,0.]);ra=.182+.020*r+(.0011 if i%2 else 0);dn=nrm(d);tn=np.array([-dn[1],dn[0],0.]);up_=nrm(np.array([0,0,1.])-dn*.42);c=np.array([0,cyc,z])+d*ra;plate(np.stack([tn,up_,np.cross(tn,up_)],1),c,.0236,.0440,.0030)
                if r<4:
                    for q in(-.0070,-.0036,.0036,.0070):p0=c+tn*q+dn*.0045-up_*.006;LC.append([tuple(p0),tuple(p0-up_*.009+dn*.0012),tuple(p0-up_*.018)])
        for q in(-.24,0,.24):LC.append([(math.cos(a0+q)*.172,cyc+math.sin(a0+q)*.92*.172,wz-.012),(math.cos(a0+q)*.180,cyc+math.sin(a0+q)*.92*.180,wz-.036)])
    # ---- laced shoulder guards
    for s,sg in sd.items():
        a=J('upperarm01.'+s);e=J('lowerarm01.'+s);ax=nrm(e-a);o_=perp(np.array([sg*1.,-.10,.20]),ax);bk=np.cross(ax,o_);top=a-ax*.052+o_*.004;Rw=7;rad=lambda r:.074+.0052*r
        for r in range(Rw):
            c=top+ax*(.020+.0290*r);n_=10
            for i in range(n_):
                th=(i/(n_-1)-.5)*2*1.10;d=o_*math.cos(th)+bk*math.sin(th);p=c+d*(rad(r)+(.0011 if i%2 else 0));tn=np.cross(d,ax);plate(np.stack([tn,-ax,np.cross(tn,-ax)],1) if np.cross(tn,-ax)@d>0 else np.stack([-tn,-ax,np.cross(-tn,-ax)],1),p,.0232,.0400,.0030)
                if r<Rw-1:
                    for q in(-.0070,-.0036,.0036,.0070):p0=p+tn*q+d*.0045+ax*.006;LC.append([tuple(p0),tuple(p0+ax*.0085+d*.0015),tuple(p0+ax*.0165+d*.0022)])
        c=top+ax*-.002;arc=[c+(o_*math.cos(th)+bk*math.sin(th))*rad(0) for th in np.linspace(-1.2,1.2,28)];ribbon(arc,[ax]*28,.030,.0060,lq,'kan',2)
        for dz in(-.0145,.0145):tube([tuple(q+ax*dz+(q-c)*.05) for q in arc],.0024,gold,8)
        for th in np.linspace(-.95,.95,7):q=c+(o_*math.cos(th)+bk*math.sin(th))*(rad(0)+.0068);plate_=lathe([(0,.0035),(.0030,.0028),(.0046,0),(0,0)],gold,(0,0,0),seg=12);plate_.matrix_world=Matrix.Translation(Vector(q))@(Vector(q-c).to_track_quat('Z','Y').to_matrix().to_4x4())
        c=top+ax*(.020+.0290*(Rw-1)+.0185);tube([tuple(c+(o_*math.cos(th)+bk*math.sin(th))*(rad(Rw-1)+.0015)) for th in np.linspace(-1.08,1.08,28)],.0024,gold,8)
    obj('scales',mesh('scales',SV,SF),lq,smooth=False)
    for L in LC:tube(L,.00135,cord,4)
    # ---- wide sash, wound many times
    r0=np.maximum(ringR(wz+.03,b=bvh,lim=.19,k=8),.120)+.004;v=[];nz_=64
    for j in range(nz_):
        t=j/(nz_-1);z=wz-.035+.135*t
        for i,a in enumerate(ang):
            w1=t*7.2+.55*math.sin(a+.6)+.18*math.sin(a*3+1);q=.020*math.sin(math.pi*min(1,max(0,t)))**.30+.0085*abs(math.sin(w1*math.pi))**.42+.0020*math.sin(a*17+t*30);v.append(((r0[i]+q)*math.cos(a),cyc+(r0[i]+q)*math.sin(a),z+.010*math.sin(a+.8)))
    n_=len(ang);f=np.array([(j*n_+i,j*n_+(i+1)%n_,(j+1)*n_+(i+1)%n_,(j+1)*n_+i) for j in range(nz_-1) for i in range(n_)],np.int32);fin(obj('sash',mesh('sash',v,f),obi,smooth=True),0,1)
    sa=math.radians(-62);ds=np.array([math.cos(sa),math.sin(sa),0]);base=np.array([0,cyc,wz+.035])+ds*(np.interp(sa%(2*np.pi),ang,r0)+.030) # knot and hanging ends
    v,f=shell(base+rg.normal(0,1,(120,3))*np.array([.0085,.0085,.012]),.016,.0035,1.4);v=smooth(v,f,10);v=v+vnorm(v,f)*(-.0040*np.abs(np.sin(v[:,2]*70+v[:,0]*60))**6)[:,None];tris2(v,f,'knot',obi)
    for q in range(3):
        L=[];Wd=[];tn=np.array([-ds[1],ds[0],0])
        for t in np.linspace(0,1,24):L.append(base+ds*(.012+.040*math.sin(t*2.2)+.004*q)+tn*((q-1)*.026*t+.012*math.sin(t*5+q*2))+np.array([0,.05*t*t,-(.30+.07*q)*t]));Wd.append(tn+ds*.55*math.sin(t*6+q))
        ribbon(L,Wd,.034,.0016,obi,'obiend',2)
    # ---- braided arm guards and armoured gloves
    for s,sg in sd.items():
        e=J('lowerarm01.'+s);w=J('wrist.'+s);d0=nrm(w-e);Lf=np.linalg.norm(w-e);ap=dens(V,sel(band(s,'lowerarm','wrist')|(hand&np.array([p.endswith('.'+s) for p in part]))));v,f=shell(ap,.0050,.0050,.8);tt=(v-e)@d0/Lf;v,f=keep(v,f,(tt>.16)&(tt<1.0));tris2(smooth(v,f,5),f,'sleeve',lea);ob=BVHTree.FromPolygons([Vector(q) for q in v],[tuple(map(int,q)) for q in f]);tp=perp(np.array([sg*1.,-.2,.2]),d0);sd_=np.cross(d0,tp)
        def surf(t,th,off):
            c=e+(w-e)*t;d=tp*math.cos(th)+sd_*math.sin(th);h_,_=hit(c+d*.12,-d,ob);r_=(h_-c)@d if h_ is not None else .032;return c+d*(min(r_,.062)+off),d
        for sg2 in(-1,1):
            for k_ in range(9):
                L=[];Wd=[]
                for t in np.linspace(.26,.94,46):
                    th=sg2*(t-.26)*7.4+k_*2*np.pi/9;ov=math.sin((th*sg2-(k_*2*np.pi/9))*0+(t-.26)/.68*np.pi*8.0+k_*np.pi+(0 if sg2>0 else np.pi));p,d=surf(t,th,.0032+.0018*ov);L.append(p);Wd.append(d0*1.0+np.cross(d,d0)*-sg2*.45)
                for _ in range(2):L=[L[0]]+[(L[i-1]+2*L[i]+L[i+1])/4 for i in range(1,len(L)-1)]+[L[-1]]
                ribbon(L,Wd,.0118,.0022,lea,'braid',1)
        for t,rr in((.245,.0055),(.285,.0032),(.935,.0032),(.965,.0052)):tube([tuple(surf(t,b,.0052)[0]) for b in np.linspace(0,2*np.pi,34)],rr,lea if rr>.004 else gold,8)
        for i in range(5): # steel splints along the outside
            th=(i-2)*.40;L=[surf(t,th,.0078)[0] for t in np.linspace(.34,.88,9)];ribbon(L,[np.cross(tp,d0)]*9,.0088,.0028,iron,'splint',1)
            for t in(.36,.61,.86):p,d=surf(t,th,.0112);o=lathe([(0,.0016),(.0020,.0010),(.0027,0)],gold,(0,0,0),seg=10);o.matrix_world=Matrix.Translation(Vector(p))@Vector(d).to_track_quat('Z','Y').to_matrix().to_4x4()
        hp=dens(V,sel(hand&np.array([p.endswith('.'+s) for p in part])));hp=np.concatenate([hp]);v,f=shell(hp,.0036,.0030,.7);v=smooth(v,f,3);gl_=tris2(v,f,'glove',lea);gb=BVHTree.FromPolygons([Vector(q) for q in v],[tuple(map(int,q)) for q in f])
        out=np.array([sg*1.,0.,0.]);SV2=[];SF2=[]
        def onhand(p,lift=.0012):
            h_,n_=hit(p+out*.06,-out,gb);return (h_+out*lift,nrm(n_*(1 if n_@out>0 else -1))) if h_ is not None else (p+out*.012,out)
        for f_ in '2345':
            for q in '123':
                a=J(f'finger{f_}-{q}.{s}');b=J(f'finger{f_}-{q}.{s}','t')
                for t in((.28,.72) if q!='3' else (.35,)):
                    p,n_=onhand(a+(b-a)*t);ax_=nrm(b-a);n_=perp(n_,ax_);plate(np.stack([np.cross(-ax_,n_),-ax_,n_],1),p,.0145-.0012*int(q),np.linalg.norm(b-a)*.56,.0026,SV2,SF2)
            a=J(f'finger{f_}-1.{s}');p,n_=onhand(a);o=lathe([(0,.0060),(.0050,.0046),(.0078,.0014),(.0082,0)],iron,(0,0,0),seg=16);o.matrix_world=Matrix.Translation(Vector(p))@Vector(n_).to_track_quat('Z','Y').to_matrix().to_4x4()
            for t in(.18,.42,.66,.88):p,n_=onhand(w+(a-w)*t);ax_=nrm(a-w);n_=perp(n_,ax_);plate(np.stack([np.cross(-ax_,n_),-ax_,n_],1),p,.0170,.0250,.0028,SV2,SF2)
        obj('handscales',mesh('hs',SV2,SF2),lq)
    # ---- boots
    for s in 'LR':v,f=shell(dens(V,sel((foot|isin('lowerleg'))&np.array([p.endswith('.'+s) for p in part]))),.0060,.0060,.8);fin(tris2(smooth(v,f,6),f,'boot',lea),0,0)
    # ---- cowl: the cape's folded collar
    v=[];nu,nv=180,46
    for j in range(nv):
        t=j/(nv-1)
        for i in range(nu):
            a=2*np.pi*i/nu;fr_=.5-.5*math.sin(a);R_=.066+.105*math.sin(t*math.pi*.62)**1.0+.012*fr_;w1=t*4.4+.45*math.sin(a+1)+.16*math.sin(3*a);R_+=.0100*abs(math.sin(w1*math.pi))**.5+.0025*math.sin(a*13+t*22);z=nk[2]+.075-.018*fr_-.150*t**1.35-.020*fr_*t;v.append((R_*math.cos(a)*1.10,nk[1]+.004+R_*math.sin(a),z))
    f=np.array([(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu)],np.int32);fin(obj('cowl',mesh('cowl',v,f),cape,smooth=True),.003,1)
    # ---- face: lacquered half mask taken from his own face, throat plates, wrapped head
    Rh=P.R['head'];Th=P.T['head'];ez=J('eye.L')if 'eye.L' in P.B else None;er=P.B['eye.L']['h'];hr=W0;chin=hr[(isin('jaw')|head)&(hr[:,1]<er[1]+.02)][:,2];fm=head&(hr[:,2]<er[2]-.013+.020*np.exp(-(hr[:,0]/.012)**2))&(hr[:,1]<er[1]+.062)&(hr[:,2]>er[2]-.118)&(np.abs(hr[:,0])<.09);fs=[q for q in Fa if fm[q].all()];hb=[i for i,q in enumerate(Fa) if head[q].all()];B.data.materials.append(D.materials['dark'])
    for i in hb:B.data.polygons[i].material_index=1
    uu=np.unique(np.concatenate(fs));i2=-np.ones(len(V),int);i2[uu]=np.arange(len(uu));me=mesh('mempo',hr[uu],[tuple(int(i2[i]) for i in q) for q in fs]);nr=np.empty(len(uu)*3,np.float32);me.vertices.foreach_get('normal',nr) if hasattr(me.vertices[0],'normal') else None;nr=nr.reshape(-1,3);q=hr[uu];tf=tris(D.objects.new('x',me));q=q+nr*.0085
    # designed on a smooth shell round his face, not on his own features
    hw=lambda x,y,z:tuple(np.array([x,y,z])@Rh.T+Th-np.array([0,0,gz]));mz=er[2]-.073;ya=er[1]+.075;hu=np.unique(np.concatenate([q_ for q_ in Fa if head[q_].all()]));hi=-np.ones(len(V),int);hi[hu]=np.arange(len(hu));hb_=BVHTree.FromPolygons([Vector(a) for a in hr[hu]],[tuple(int(hi[a]) for a in q_) for q_ in Fa if head[q_].all()])
    NA,NZ=361,261;TH=np.linspace(-1.36,1.36,NA);zg=np.linspace(-.062,.075,70);R0=np.zeros((70,NA))
    for a_,z_ in enumerate(zg):
        for b_,t_ in enumerate(TH):
            d_=(math.sin(t_),-math.cos(t_),0);h_=hb_.ray_cast(Vector((d_[0]*.4,ya+d_[1]*.4,mz+z_)),Vector((-d_[0],-d_[1],0)));R0[a_,b_]=.4-h_[3] if h_[0] else np.nan
    for a_ in range(70):
        g_=np.isfinite(R0[a_]);R0[a_]=np.interp(TH,TH[g_],R0[a_][g_]) if g_.sum()>5 else R0[max(0,a_-1)]
    nose=np.abs(TH)<.33 # cut his nose off the base, the mask has its own
    for a_ in range(70):R0[a_]=np.where(nose,np.interp(TH,TH[~nose],R0[a_][~nose])+.004*np.cos(TH/.33*np.pi/2),R0[a_])
    R0=gaussian_filter(R0,(5,16),mode='nearest')+.007
    from scipy.interpolate import RegularGridInterpolator
    Rf=RegularGridInterpolator((zg,TH),R0,bounds_error=False,fill_value=None);sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));T,Sg=np.meshgrid(TH,np.linspace(0,1,NZ));at=np.abs(T)
    vt=.052+.016*np.exp(-(T/.16)**2)-.006*np.exp(-((at-.42)/.17)**2)+.012*sm(.7,1.3,at);vb=-.050+.034*sm(.45,1.36,at);vv=vb+(vt-vb)*Sg;R_=Rf(np.stack([vv.ravel(),T.ravel()],1)).reshape(T.shape);uu_=T*.092;au=np.abs(uu_)
    h=np.zeros_like(T);nw=.0062+.0085*sm(.062,.014,vv);nh=.021*sm(.068,.020,vv)*sm(.0085,.0125,vv);h+=nh*np.clip(1-(au/nw)**1.7,0,1)**.8
    for c_,r_,a_ in((.0145,.0075,.0085),):dd=np.hypot(au-c_,(vv-.0175)*1.05)/r_;h=np.maximum(h,a_*np.sqrt(np.clip(1-dd**2,0,1)))
    rho=np.hypot(uu_/1.12,vv+.002);ph=np.arctan2(vv+.002,au)
    for k_,(r_,a_,p0,p1) in enumerate(((.0365,.0062,-.35,.95),(.0465,.0070,-.15,1.02),(.0575,.0062,.10,1.0))):dd=np.abs(rho-r_-.004*np.sin(ph*2));h+=a_*np.clip(1-dd/.0052,0,1)**.85*sm(p0,p0+.28,ph)*(1-sm(p1-.25,p1,ph))*sm(.014,.024,au)
    h+=.0105*np.exp(-((au-.046)/.017)**2-((vv-.036)/.0085)**2);br=vv-(.0455-.35*(au-.02));h-=.003*np.exp(-((au-.030)/.012)**2-((vv-.043)/.006)**2)
    mc=-.0035-.0085*(au/.031)**2;hh=.0098*np.sqrt(np.clip(1-(au/.0315)**2,0,1))+1e-5;md=(np.abs(vv-mc)-hh);inm=(md<0)&(au<.0315);lipd=np.where(au<.036,np.abs(np.where(au<.0315,md,np.hypot(au-.0315,vv-mc))),9);h+=.0062*np.exp(-(lipd/.0036)**2)*(~inm);h=np.where(inm,h*0-.013*np.clip(-md/.0022,0,1)+.0045*np.clip(1+md/.0022,0,1),h)
    h+=.0100*np.exp(-(au/.017)**2-((vv+.036)/.0085)**2)-.0035*np.exp(-(au/.020)**2-((vv+.0225)/.0035)**2);h+=.0022*np.clip(1-np.abs(vv-vt+.0045)/.0022,0,1)
    # engraving: fine lines that follow the cheek ridges, a carved flame on each cheek, hammered brow edge
    fl_=np.sin(ph*9+rho*230);h+=.00085*np.sign(fl_)*np.abs(fl_)**.5*sm(.030,.038,rho)*(1-sm(.075,.088,rho))*sm(.016,.026,au)
    sw=np.sin((au*150+4.2*np.sin(vv*85+au*40)));h+=.0011*np.clip(sw-.25,0,1)*sm(.040,.052,au)*(1-sm(.095,.115,au))*sm(-.030,-.010,vv);h+=.0010*np.abs(np.sin(T*46))**3*np.exp(-((vv-vt+.010)/.0035)**2)
    h+=.0012*np.clip(np.sin(uu_*900),0,1)*np.exp(-((vv+.047)/.006)**2)
    R_=R_+h;pts3=np.stack([R_*np.sin(T),ya-R_*np.cos(T),mz+vv],-1);vv3=np.array([hw(*q_) for q_ in pts3.reshape(-1,3)]);id_=np.arange(NA*NZ).reshape(NZ,NA);qf=np.stack([id_[:-1,:-1],id_[:-1,1:],id_[1:,1:],id_[1:,:-1]],-1);im=inm[:-1,:-1]&inm[1:,1:]
    # keep his own nose, lips and chin behind the mask
    pp=hr[hu];th_=np.arctan2(pp[:,0],ya-pp[:,1]);r_=np.hypot(pp[:,0],ya-pp[:,1]);zz_=pp[:,2]-mz;lim=Rf(np.stack([np.clip(zz_,-.062,.070),np.clip(th_,-1.36,1.36)],1))-.016;ok=(np.abs(th_)<1.2)&(zz_>-.060)&(zz_<.074)&(r_>lim);nr_=np.where(ok,lim,r_);pp=np.stack([nr_*np.sin(th_),ya-nr_*np.cos(th_),pp[:,2]],1)
    for a,b in zip(hu[ok],pp[ok]):B.data.vertices[int(ix[a])].co=hw(*b)
    oni=lacquer('oni',(.013,.0125,.0145),.12);pr=[x for x in oni.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]
    for l_ in list(pr.inputs['Roughness'].links)+list(pr.inputs['Normal'].links):oni.node_tree.links.remove(l_)
    pr.inputs['Roughness'].default_value=.27;pr.inputs['Coat Weight'].default_value=.5;pr.inputs['Coat Roughness'].default_value=.12
    obj('mempo',mesh('mempo',vv3,qf[~im].reshape(-1,4).astype(np.int32)),oni,smooth=True);obj('mouth',mesh('mouth',vv3,qf[im].reshape(-1,4).astype(np.int32)),plain('gum',(.004,.0035,.0035),.4),smooth=True)
    rim=[vv3[id_[-1,k_]] for k_ in range(0,NA,3)]+[vv3[id_[k_,-1]] for k_ in range(NZ-1,-1,-6)]+[vv3[id_[0,k_]] for k_ in range(NA-1,-1,-3)]+[vv3[id_[k_,0]] for k_ in range(0,NZ,6)];tube([tuple(a) for a in rim]+[tuple(rim[0])],.0017,gold,10)
    ivory=plain('ivory',(.42,.40,.37),.30,.6)
    for up in(1,-1):
        for i in range(8):
            x=(i-3.5)*.0072;fg=i in(1,6);t_=x/.092;mc_=-.0035-.0085*(x/.031)**2;hh_=.0098*math.sqrt(max(0,1-(x/.0315)**2));L_=min(2*hh_*.92,.0135) if fg else hh_*.80;rb=float(Rf([[mc_,t_]])[0])+.0015
            o=lathe([(0,-.002),(.0031,-.002),(.0033,L_*.4),(.0016 if fg else .0027,L_*.86),(0,L_)],ivory,hw(rb*math.sin(t_),ya-rb*math.cos(t_),mz+mc_+up*hh_),(math.pi if up>0 else 0,0,0),16)
    for s in(-1,1):
        for t_,z_ in((1.22,.030),(1.18,-.006)):rb=float(Rf([[z_,t_]])[0])+.0015;lathe([(0,.004),(.0036,.0035),(.0052,0),(.0036,-.0035),(0,-.004)],gold,hw(s*rb*math.sin(t_),ya-rb*math.cos(t_),mz+z_),seg=18)
    ct=er+np.array([0,.055,-.115]) # throat guard
    for row in range(4):
        R_=.066+.011*row;L=[];
        for th in np.linspace(-1.25,1.25,30):L.append(hw(R_*1.0*np.sin(th),ct[1]-er[1]*0-.012-R_*np.cos(th)*1.12+.0,ct[2]-.0195*row+.010*(1-np.cos(th))))
        ribbon(L,[np.array([0,-.25,1.])]*30,.025,.0035,lq,'yodare',1)
        if row<3:
            for th in np.linspace(-1.08,1.08,13):
                for dt in(-.022,.022):
                    A_=[hw((R_+q_[0])*np.sin(th+dt),ct[1]-.012-(R_+q_[0])*np.cos(th+dt)*1.12,ct[2]-.0195*row+.010*(1-np.cos(th+dt))+q_[1]) for q_ in((.0036,-.0035),(.0046,-.0095),(.0100,-.0135))];tube(A_,.0013,cord,6)
    for s in 'LR':
        c=J('eye.'+s);lathe([(0,-.012),(.0085,-.0085),(.012,0),(.0085,.0085),(0,.012)],plain('eyeb',(.02,.015,.012),.15),tuple(c),seg=24)
    hp=dens(V,[q for q in Fa if (head[q]&((hr[q][:,2]>er[2]+.016)|(hr[q][:,1]>er[1]+.070))&(hr[q][:,2]>er[2]-.13)).all()]);v,f=shell(hp,.010,.0065,1.0);v=smooth(v,f,4);loc_=(v+np.array([0,0,gz])-Th)@Rh;m=~((loc_[:,1]<er[1]+.055)&(loc_[:,2]<er[2]+.010));v,f=keep(v,f,m);l2=loc_[m][:0];v=v+0;w_=np.sin(v[:,2]*210+3*np.sin(v[:,0]*30)+v[:,1]*40);c=v.mean(0);v=v+(v-c)/np.linalg.norm(v-c,axis=1)[:,None]*(.0022*np.abs(w_)**.6)[:,None];fin(tris2(v,f,'wrap',drk),.002,1)
    # ---- black woven hat: thick braided rings laid in steps
    HR=.300;HH=.205;hz=lambda r:HH*max(0,1-r/HR)**.95-.012*(max(0,r)/HR)**5;blk=plain('hatreed',(.022,.020,.019),.62);n=N('hatfibre');g=n.co('Object');b=n.noise(120,8,.75);b2=n.noise(14,8,.7);rd=n.pbr(Base_Color=n.mix(n.math('MULTIPLY',b,b2),(.0055,.0052,.0055),(.036,.033,.032)),Roughness=.68,Normal=n.bump(b,.8,.0015));hat=[]
    rings=30
    for k in range(rings):
        r=.010+(HR-.010)*(k/(rings-1))**.96;m_=max(8,int(r*2*np.pi/.030))
        for ph in(0,np.pi):
            L=[]
            for a in np.linspace(0,2*np.pi,max(40,m_*8)):
                w1=math.sin(a*m_/1.0+ph+k*1.7);L.append(((r+.0030*math.cos(a*m_+ph))*math.cos(a),(r+.0030*math.cos(a*m_+ph))*math.sin(a),hz(r)+.0042*w1+rg.normal(0,.0005)))
            hat.append(tube(L,.0054,rd,6))
    v=[];f=[]
    for i in range(420): # ends of reed poking out of the weave
        a=rg.uniform(0,6.283);k=rg.integers(3,rings);r=.010+(HR-.010)*(k/(rings-1))**.96;L=rg.uniform(.012,.034);w_=rg.uniform(.0018,.0036);d=np.array([math.cos(a),math.sin(a),-.42+rg.uniform(-.25,.30)]);t_=np.array([-math.sin(a),math.cos(a),0])*rg.uniform(-.5,.5);d=nrm(d+t_);c=np.array([r*math.cos(a),r*math.sin(a),hz(r)+.006]);sd_=nrm(np.cross(d,[0,0,1]));b0=len(v);v+=[c-sd_*w_,c+sd_*w_,c+d*L+sd_*w_*.5,c+d*L-sd_*w_*.5];f.append((b0,b0+1,b0+2,b0+3))
    o=obj('hatends',mesh('he',v,f),rd);fin(o,.0012,0);hat.append(o);hat.append(lathe([(r,hz(r)-.0070) for r in np.linspace(.001,HR*.985,24)],drk,seg=90));hat.append(lathe([(0,.030),(.006,.028),(.013,.018),(.017,.004),(.022,-.010)],rd,(0,0,HH-.004),seg=18))
    he=D.objects.new('hat',None);link(he);top=hw(0,er[1]+.075,er[2]+.040)
    for o in hat:o.parent=he
    he.location=top;he.rotation_euler=(Matrix.Rotation(math.radians(16),4,'Z')@Matrix.Rotation(math.radians(9),4,'X')).to_euler()
    # ---- two swords through the sash on his left
    def sword(p0,dr,up_,L,nm):
        """p0 = guard, dr = towards the hilt"""
        dr=nrm(dr);up_=perp(up_,dr);sd_=np.cross(dr,up_);say=lacquer('sayab',(.010,.0095,.0105),.25);Lh=.262 if L>.6 else .175
        def Qp(x):return p0+dr*x+up_*(.055*((x+L*.35)/L)**2-.055*(.35)**2)*(1 if L>.6 else .5)
        def ov(xs,rw,rh,mat,nm_,fn=lambda t,b:1,K_=20):
            v=[]
            for x in xs:
                c=Qp(x);tg=nrm(Qp(x+.01)-Qp(x-.01));u2=perp(up_,tg);s2=np.cross(tg,u2)
                for j in range(K_):b=2*np.pi*j/K_;q=fn(x,b);v.append(c+u2*math.cos(b)*rw*q+s2*math.sin(b)*rh*q)
            n_=len(xs);f=[(i*K_+j,i*K_+(j+1)%K_,(i+1)*K_+(j+1)%K_,(i+1)*K_+j) for i in range(n_-1) for j in range(K_)]+[tuple(range(K_))[::-1],tuple(range((n_-1)*K_,n_*K_))];return obj(nm_,mesh(nm_,v,f),mat,smooth=True)
        ov(np.linspace(-.012,-L,44),.0190,.0125,say,'saya');ov(np.linspace(-L+.018,-L-.012,5),.0202,.0136,iron,'kojiri');ov(np.linspace(-.006,-.026,4),.0204,.0138,iron,'koi');ov(np.linspace(.004,Lh,24),.0152,.0108,plain('same',(.055,.054,.053),.5),'same');ov(np.linspace(Lh-.004,Lh+.014,5),.0172,.0126,iron,'kash');ov(np.linspace(.003,.020,4),.0174,.0128,iron,'fuchi');ov(np.linspace(-.0035,.0035,3),.039,.036,iron,'tsuba',lambda t,b:1+.06*math.cos(4*b)+.012*math.cos(16*b),64)
        for ph in(0,np.pi):
            for sg in(-1,1):
                Lp=[]
                for x in np.linspace(.018,Lh-.006,150):
                    b=sg*(x-.018)/.24*2*np.pi*5.5+ph;c=Qp(x);tg=nrm(Qp(x+.01)-Qp(x-.01));u2=perp(up_,tg);s2=np.cross(tg,u2);k=1.13+(.05 if sg>0 else 0);Lp.append(tuple(c+u2*math.cos(b)*.0152*k+s2*math.sin(b)*.0108*k))
                tube(Lp,.0030,cord,6)
        for x in(-.10,-.112,-.124):
            c=Qp(x);tube([tuple(c+up_*math.cos(b)*.0215+sd_*math.sin(b)*.0150) for b in np.linspace(0,2*np.pi,20)],.0030,cord,8)
        pass
    hx_=float(np.interp(0.0,ang,r0))
    sword(np.array([hx_+.036,cyc-.135,wz+.070]),np.array([-.14,-.90,.36]),np.array([0,-.3,1.]),.70,'katana')
    sword(np.array([hx_+.028,cyc-.120,wz+.012]),np.array([-.22,-.94,.20]),np.array([0,-.2,1.]),.44,'waki')
    print('BUILT',round(time.time()-t0),flush=True)
WIND=float(sys.argv[2]) if len(sys.argv)>2 else 900
if __name__=='__main__':
    build();bpy.ops.wm.save_as_mainfile(filepath='/home/claude/ren/monk.blend',compress=True)
