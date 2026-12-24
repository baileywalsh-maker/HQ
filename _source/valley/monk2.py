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
def build():
    reset();sc=bpy.context.scene;sc.frame_end=FR;t0=time.time()
    V,F,P=seated();gz=V[np.unique(np.concatenate([np.array(q) for q in F]))][:,2].min()+.012;V=V-np.array([0,0,gz]);J=lambda k,e='h':P.at(k,e)-np.array([0,0,gz]);W0=P.V
    print({k:np.round(J(k),3).tolist() for k in('spine05','spine03','spine01','neck01','head','upperarm01.L','lowerarm01.L','wrist.L','upperleg01.L','lowerleg01.L','foot.L')})
    skin=plain('skin',(.34,.18,.11),.5);kim=fabric('kimono',(.016,.020,.034),(.040,.050,.078));hak=fabric('hakama',(.020,.019,.021),(.052,.048,.050));cre=fabric('juban',(.42,.36,.28),(.62,.55,.44),.1);redc=fabric('scarfr',(.20,.014,.008),(.36,.035,.014),.3,2200,(.42,.10,.06));obi=fabric('obi',(.13,.035,.014),(.22,.075,.030),.2);drk=fabric('dark',(.010,.010,.012),(.026,.025,.028))
    lq=lacquer('armour',(.020,.018,.020),.55);cord=plain('cord',(.36,.030,.012),.75);gold=plain('gold',(.60,.34,.11),.32,1);iron=plain('iron',(.07,.065,.06),.42,1)
    u=np.unique(np.concatenate([np.array(q) for q in F]));ix=-np.ones(len(V),int);ix[u]=np.arange(len(u));B=obj('body',mesh('body',V[u],[tuple(int(ix[i]) for i in q) for q in F]),skin,smooth=True)
    gr=obj('ground',mesh('ground',[(-2,-2,0),(2,-2,0),(2,2,0),(-2,2,0)],[(0,1,2,3)]))
    own={}
    for k,l in P.W.items():
        for i,w in l:
            if w>own.get(int(i),(0,''))[0]:own[int(i)]=(w,k)
    part=np.array([own.get(i,(0,''))[1] for i in range(len(V))]);isin=lambda *t:np.array([any(q in p for q in t) for p in part]);hip=J('upperleg01.L')*.5+J('upperleg01.R')*.5
    head=isin('head','neck','jaw','eye','oris','tongue','levator','special','risorius','temporal','orbicul');hand=isin('finger','wrist','metacarpal','thumb');foot=isin('foot','toe');leg=isin('leg')&~foot;arm=isin('upperarm','lowerarm','shoulder01','clavicle')&~hand
    Fa=[np.array(q) for q in F];sel=lambda m:[q for q in Fa if m[q].all()];torso=~(head|hand|foot|leg|arm);wz=hip[2]+.135 # waist
    # ---- kimono: body + arms, sleeves that hang
    pts=dens(V,sel((torso|arm)&(V[:,2]>hip[2]-.02)));ex=[]
    wr=[]
    for s,sg in(('L',1),('R',-1)):
        e=J('lowerarm01.'+s);w=J('wrist.'+s);sh=J('upperarm01.'+s);wr.append((e,w))
        for t in np.linspace(-.25,.66,26):
            c=e+(w-e)*t if t>0 else e+(sh-e)*-t
            for q in np.linspace(0,1,9):ex.append(c+np.array([sg*.012*q,.012*q,-(.030+.085*q*min(1,(t+.25)/.5))]))
    TPt=dens(V,sel(torso&(V[:,2]>hip[2]-.02)));AP=np.concatenate([dens(V,sel(isin('lowerarm','upperarm'))),ex]);C=np.concatenate([pts,ex]);kA=cKDTree(AP);kT=cKDTree(TPt);isA=lambda q:kA.query(q)[0]<kT.query(q)[0]-.002;cut=np.ones(len(C),bool);AC=isA(C)
    for e,w in wr:cut&=~(AC&((C-e)@(w-e)/((w-e)@(w-e))>.70)&(np.linalg.norm(C-(e+w)/2,axis=1)<.3))
    v,f=shell(C[cut],.026,.0095);AC=isA(v);nk=J('neck01');m=(v[:,2]>wz-.10)&~((v[:,2]>nk[2]+.018)&(np.hypot(v[:,0],v[:,1]-nk[1])<.13))
    for e,w in wr:m&=~(AC&((v-e)@(w-e)/((w-e)@(w-e))>.69)&(np.linalg.norm(v-(e+w)/2,axis=1)<.33))
    v,f=keep(v,f,m);v=edge(smooth(v,f,6),f);K=tris2(v,f,'kimono',kim);pin=(v[:,2]<wz-.05)|((v[:,2]>nk[2]-.004)&(np.hypot(v[:,0],v[:,1]-nk[1])<.115));print('kimono',len(v))
    # ---- hakama: thighs, shins and the lap between them
    pts=dens(V,sel((leg|torso)&(V[:,2]<wz+.03)));ex=[]
    for s in 'LR':
        a=J('upperleg01.'+s);k=J('lowerleg01.'+s);q=J('foot.'+s)
        for t in np.linspace(.15,1,26):
            for g in np.linspace(0,1,16):ex.append((a+(k-a)*t)*(1-g)+(k+(q-k)*t)*g+np.array([0,0,-.012]))
    C=np.concatenate([pts,ex]);v,f=shell(C,.036,.0105);v,f=keep(v,f,v[:,2]<wz+.015);v=smooth(v,f,8);an=np.arctan2(v[:,1]-hip[1]-.02,v[:,0]);r=np.hypot(v[:,0],v[:,1]-hip[1]);dirn=np.stack([np.cos(an),np.sin(an),0*an],1);pl=np.abs(((an*9/np.pi*1.7+.1*np.sin(an*7))%1)-.5)*2;amp=.020*np.clip((wz-v[:,2])/.05,0,1)*np.clip((r-.10)/.1,0,1);up=np.clip(v[:,2]/.1,0,1)
    v=v+dirn*(pl*amp)[:,None]*.6+np.array([0,0,1])*(pl*amp*up)[:,None];v[:,2]=np.maximum(v[:,2],.006);H=tris2(v,f,'hakama',hak);pinh=v[:,2]>wz-.012;print('hakama',len(v))
    for o in(B,gr):o.modifiers.new('c','COLLISION');o.collision.thickness_outer=.006;o.collision.cloth_friction=14
    sim(K,pin,.085,.22,.22);sim(H,pinh,.10,.30,.32)
    for fr_ in range(1,FR+1):sc.frame_set(fr_)
    bake(K);bake(H);print('SIM1',round(time.time()-t0),flush=True)
    K.modifiers.clear()
    for o in(B,gr):
        for q in list(o.modifiers):o.modifiers.remove(q)
    D.objects.remove(gr);K.data.validate();H.data.validate();fin(K,0);fin(H,.004);0
    # ---- ray caster on the settled cloth
    from mathutils.bvhtree import BVHTree
    kv=co(K);bvh=BVHTree.FromPolygons([Vector(q) for q in kv],[tuple(map(int,q)) for q in tris(K)]);hv=co(H);bvh2=BVHTree.FromPolygons([Vector(q) for q in hv],[tuple(map(int,q)) for q in tris(H)])
    def hit(o,d,b=None):
        q=(b or bvh).ray_cast(Vector(o),Vector(d).normalized());return (np.array(q[0]),np.array(q[1])) if q[0] else (None,None)
    # ---- crossed collar, three layers
    for lay,(mt,w,off,dx) in enumerate(((cre,.050,.0045,-.014),(redc,.046,.0085,-.004),(drk,.044,.0130,.010))):
        for s in((-1,1) if 1 else(1,)):
            Cn=[];Wd=[];n0=22
            for t in np.linspace(0,1,34):
                if t<.36:
                    a=np.pi/2-s*(-1)*(t/.36)*np.pi*.62;a=np.pi/2+s*(t/.36)*np.pi*.60;p=np.array([(.074+off+.004*lay)*np.cos(a),nk[1]+.004+(.078+off+.004*lay)*np.sin(a),nk[2]+.030-.012*t/.36]);nr=nrm(np.array([np.cos(a),np.sin(a),.25]));tg=nrm(np.array([-np.sin(a)*s,np.cos(a)*s,-.12]))
                else:
                    q=(t-.36)/.64;a=np.pi/2+s*np.pi*.60;x0=(.080)*np.cos(a);x=x0*(1-q)**1.1+(-np.sign(x0))*(.082+dx*-.3)*q;z=(nk[2]+.018)*(1-q)+(wz+.02)*q;h_,nn=hit((x,-1,z),(0,1,0))
                    if h_ is None:continue
                    nr=nn*(-1 if nn[1]>0 else 1);p=h_+nr*(off+(.006 if s>0 else 0));tg=nrm(np.array([-np.sign(x0)*.16-x0,0,wz-nk[2]]))
                Cn.append(p);Wd.append(np.cross(nr,tg))
            Cn=np.array(Cn);W_=np.array(Wd)
            for _ in range(14):Cn[1:-1]=.5*Cn[1:-1]+.25*(Cn[:-2]+Cn[2:]);W_[1:-1]=.5*W_[1:-1]+.25*(W_[:-2]+W_[2:])
            W_/=np.linalg.norm(W_,axis=1)[:,None];sg=np.sign(np.sum(W_*np.array([0,0,1.]),1)+1e-6)[0];Cn[8:]=Cn[8:]+(W_*(dx*sg))[8:]
            def conf(q,off=off,s=s):
                if q[2]>nk[2]+.012 or q[1]>nk[1]-.03:return q
                h_,_=hit((q[0],-1,q[2]),(0,1,0));return q if h_ is None else np.array([q[0],min(q[1],h_[1]-off-(.004 if s>0 else 0)),q[2]])
            ribbon(Cn,W_,w,.0035,mt,'collar',2,conf)
    # ---- sash and hakama cords
    TP=dens(V,sel(torso));zz=(TP[:,2]>wz-.06)&(TP[:,2]<wz+.10);bandpts=TP[zz]
    ang=np.linspace(0,2*np.pi,97)[:-1];cy=bandpts[:,1].mean()
    def around(z,b=None):
        o=[]
        for a in ang:
            d=np.array([np.cos(a),np.sin(a),0]);h_,_=hit(np.array([0,cy,z])+d*1.0,-d);h2,_=hit(np.array([0,cy,z])+d*1.0,-d,bvh2);r_=max([ (q-np.array([0,cy,z]))@d for q in(h_,h2) if q is not None and (q-np.array([0,cy,z]))@d<.24] or [.15]);o.append(r_)
        o=np.array(o);
        for _ in range(3):o=(np.roll(o,1)+o*2+np.roll(o,-1))/4
        return o
    r0=around(wz+.02);r0=np.minimum(r0,np.percentile(r0,85))
    v=[];nz_=30
    for j in range(nz_):
        t=j/(nz_-1);z=wz-.012+.066*t
        for i,a in enumerate(ang):q=.010*np.sin(np.pi*t)**.35+.0028*np.abs(np.sin((t*4+.12*np.sin(a*2)+.05*np.sin(a*5))*np.pi))**.5;v.append(((r0[i]+q)*np.cos(a),cy+(r0[i]+q)*np.sin(a),z+.004*np.sin(a*2+1)))
    n_=len(ang);f=np.array([(j*n_+i,j*n_+(i+1)%n_,(j+1)*n_+(i+1)%n_,(j+1)*n_+i) for j in range(nz_-1) for i in range(n_)],np.int32);fin(obj('sash',mesh('sash',v,f),obi,smooth=True),0,1)
    for z,rr in((wz+.012,.0045),(wz+.028,.0045)):tube([((r0[i%n_]+.0145)*np.cos(ang[i%n_]),cy+(r0[i%n_]+.0145)*np.sin(ang[i%n_]),z+.004*np.sin(ang[i%n_]*2+1)) for i in range(n_+1)],rr,cre,10)
    fy=cy-r0[72]-.018
    for q in range(3):
        a=q*2.1;tube([(.016*np.cos(b)*np.cos(a)-.004*np.sin(b),fy-.004+.010*np.sin(b*1),wz+.02+.013*np.cos(b)*np.sin(a)) for b in np.linspace(0,2*np.pi,20)],.0055,cre,10)
    for s in(-1,1):tube([(s*.006+s*.020*t+.004*np.sin(t*5),fy-.004-.075*t**.8,wz+.016-.055*t-.02*t*t) for t in np.linspace(0,1,16)],.005,cre,10)
    # ---- laced shoulder guards
    for s,sg in(('L',1),('R',-1)):
        a=J('upperarm01.'+s);e=J('lowerarm01.'+s);ax=nrm(e-a);o_=perp(np.array([sg*1.,-.12,.25]),ax);bk=np.cross(ax,o_);Rw=6;top=a-ax*.040-o_*.012
        rad=lambda row:.066+.0042*row
        for row in range(Rw):
            c=top+ax*(.018+.0265*row);n_s=15
            for i in range(n_s):
                th=(i/(n_s-1)-.5)*2*(1.02-.02*row);d=o_*np.cos(th)+bk*np.sin(th)*1.02;p=c+d*(rad(row)+(.0012 if i%2 else 0));M=np.stack([np.cross(d,-ax),d,-ax],1);b=box((.0128,.0030,.0335),lq,p,(0,0,0),.0013,'sode');b.rotation_euler=Matrix(M.tolist()).to_euler()
                if row<Rw-1:
                    for k_ in(-.0028,.0028):q0=c+ax*.009+(o_*np.cos(th)+bk*np.sin(th))*(rad(row)+.0030)+np.cross(d,-ax)*k_;q1=c+ax*.0265+ax*-.006+(o_*np.cos(th)+bk*np.sin(th))*(rad(row+1)+.0030)+np.cross(d,-ax)*k_;tube([tuple(q0),tuple((q0+q1)/2+d*.0022),tuple(q1)],.00125,cord,6)
        c=top+ax*-.004;pts_=[c+(o_*np.cos(th)+bk*np.sin(th))*(rad(0)-.001) for th in np.linspace(-1.12,1.12,26)];ribbon(pts_,[ax]*26,.024,.0055,lq,'kanmuri',2);tube([tuple(q-ax*.012) for q in pts_],.0028,gold,8);c=top+ax*(.018+.0265*(Rw-1)+.018);tube([tuple(c+(o_*np.cos(th)+bk*np.sin(th))*(rad(Rw-1)+.001)) for th in np.linspace(-1.0,1.0,26)],.0024,gold,8)
        for k_ in(-.45,.45):
            p0=top-ax*.012+(o_*np.cos(k_)+bk*np.sin(k_))*rad(0);p1=nk+np.array([sg*.070,.045*k_,.0]);L=[tuple(p0)]
            for t in np.linspace(.12,1,9):
                q=p0*(1-t)+p1*t;h_,_=hit((q[0],q[1],1.4),(0,0,-1));L.append((q[0],q[1],(h_[2] if h_ is not None else q[2])+.0045))
            tube(cur(L),.0036,cord,8)
        # splinted forearm + back-of-hand plate
        w=J('wrist.'+s);d0=nrm(w-e);v,f=shell(dens(V,sel(isin('lowerarm','wrist')&np.array([p.endswith('.'+s) for p in part]))),.0055,.0055,.8);tt=(v-e)@d0/np.linalg.norm(w-e);v,f=keep(v,f,(tt>.45)&(tt<1.06));fin(tris2(smooth(v,f,4),f,'kote',drk),.002,1)
        tp=perp(np.array([sg*.5,-.35,1.]),d0);sd=np.cross(d0,tp)
        for i in range(7):
            th=(i-3)*.36;d=tp*np.cos(th)+sd*np.sin(th);pc=[]
            for t in np.linspace(.60,.98,6):
                q=e+(w-e)*t;pc.append(tuple(q+d*(.0415-.011*(t-.6)/.4)))
            ribbon(pc,[np.cross(d,d0)]*6,.0105,.003,lq,'splint',1)
        for t in(.68,.93):tube([tuple(e+(w-e)*t+(tp*np.cos(b)+sd*np.sin(b))*(.0425-.011*(t-.6)/.4)) for b in np.linspace(0,2*np.pi,30)],.0026,cord,8)
    for sd_ in 'LR': # split-toe socks
        ff=foot&np.array([p.endswith('.'+sd_) for p in part]);v,f=shell(dens(V,sel(ff|(isin('lowerleg02')&np.array([p.endswith('.'+sd_) for p in part])))),.0052,.0045,.8);v=smooth(v,f,5);v=v+vnorm(v,f)*(.0016*np.abs(np.sin(v[:,1]*120+v[:,0]*70+2*np.sin(v[:,2]*60)))**2)[:,None];fin(tris2(v,f,'tabi',cre),0,0)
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
    R_=R_+h;pts3=np.stack([R_*np.sin(T),ya-R_*np.cos(T),mz+vv],-1);vv3=np.array([hw(*q_) for q_ in pts3.reshape(-1,3)]);id_=np.arange(NA*NZ).reshape(NZ,NA);qf=np.stack([id_[:-1,:-1],id_[:-1,1:],id_[1:,1:],id_[1:,:-1]],-1);im=inm[:-1,:-1]&inm[1:,1:]
    # keep his own nose, lips and chin behind the mask
    pp=hr[hu];th_=np.arctan2(pp[:,0],ya-pp[:,1]);r_=np.hypot(pp[:,0],ya-pp[:,1]);zz_=pp[:,2]-mz;lim=Rf(np.stack([np.clip(zz_,-.062,.070),np.clip(th_,-1.36,1.36)],1))-.016;ok=(np.abs(th_)<1.2)&(zz_>-.060)&(zz_<.074)&(r_>lim);nr_=np.where(ok,lim,r_);pp=np.stack([nr_*np.sin(th_),ya-nr_*np.cos(th_),pp[:,2]],1)
    for a,b in zip(hu[ok],pp[ok]):B.data.vertices[int(ix[a])].co=hw(*b)
    oni=lacquer('oni',(.30,.016,.009),.18);pr=[x for x in oni.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]
    for l_ in list(pr.inputs['Roughness'].links)+list(pr.inputs['Normal'].links):oni.node_tree.links.remove(l_)
    pr.inputs['Roughness'].default_value=.27;pr.inputs['Coat Weight'].default_value=.5;pr.inputs['Coat Roughness'].default_value=.12
    obj('mempo',mesh('mempo',vv3,qf[~im].reshape(-1,4).astype(np.int32)),oni,smooth=True);obj('mouth',mesh('mouth',vv3,qf[im].reshape(-1,4).astype(np.int32)),plain('gum',(.012,.004,.004),.4),smooth=True)
    rim=[vv3[id_[-1,k_]] for k_ in range(0,NA,3)]+[vv3[id_[k_,-1]] for k_ in range(NZ-1,-1,-6)]+[vv3[id_[0,k_]] for k_ in range(NA-1,-1,-3)]+[vv3[id_[k_,0]] for k_ in range(0,NZ,6)];tube([tuple(a) for a in rim]+[tuple(rim[0])],.0017,gold,10)
    ivory=plain('ivory',(.70,.56,.30),.28)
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
    # ---- straw hat: hundreds of split reeds stitched to rings
    n=N('reed');g=n.n('NewGeometry').outputs['Random Per Island'];b=n.noise(90,6,.7);reed=n.pbr(Base_Color=n.mix(n.math('MULTIPLY',b,.5),n.mix(g,(.13,.078,.032),(.46,.32,.15)),(.07,.040,.018)),Roughness=.72,Normal=n.bump(b,.3,.001));under=plain('under',(.030,.018,.010),.85)
    HR=.305;hz=lambda r:.150*max(0,1-(r/HR))**.86-.010*(r/HR)**6;v=[];f=[]
    for lay in range(3):
        for i in range(330):
            a=2*np.pi*(i+rg.uniform(-.45,.45))/330;r1=HR*rg.uniform(.955,1.03);r0_=rg.uniform(.004,.05) if i%3==0 else rg.uniform(.05,.16);wd=rg.uniform(.0016,.0028);tw=rg.uniform(-.02,.02);lf=rg.uniform(0,.0035)+lay*.0016;b0=len(v);K_=9
            for k in range(K_):
                t=k/(K_-1);r=r0_+(r1-r0_)*t;aa=a+tw*t;p=np.array([r*np.cos(aa),r*np.sin(aa),hz(min(r,HR*1.02))+lf]);sd=np.array([-np.sin(aa),np.cos(aa),0]);q=wd*(.55+.45*min(1,r/.12));v+=[p-sd*q,p+np.array([0,0,.0011]),p+sd*q]
            for k in range(K_-1):
                for j in(0,1):A=b0+k*3+j;f.append((A,A+3,A+4,A+1))
    hat=[obj('hatreed',mesh('hr',v,np.array(f,np.int32)),reed)];hat.append(lathe([(r,hz(r)-.0035) for r in np.linspace(.001,HR*.985,24)],under,seg=90,name='hatunder'))
    for r in np.concatenate([np.linspace(.05,HR*.93,13)]):hat.append(tube([(r*np.cos(a),r*np.sin(a),hz(r)+.0062+.0012*np.sin(a*60)) for a in np.linspace(0,2*np.pi,241)],.00085,plain('stitch',(.20,.13,.07),.8),6))
    hat.append(tube([(HR*1.0*np.cos(a),HR*np.sin(a),hz(HR)+.001) for a in np.linspace(0,2*np.pi,121)],.0052,reed,10));hat.append(lathe([(0,.012),(.010,.010),(.020,.002),(.026,-.008)],drk,(0,0,hz(0)+.002),seg=30,name='hatcap'))
    he=D.objects.new('hat',None);link(he);top=hw(er[0]*0,er[1]+.075,er[2]+.045)
    for o in hat:o.parent=he
    he.location=(top[0],top[1]-.012,top[2]);he.rotation_euler=(math.radians(13),math.radians(-2),0)
    for s in(-1,1):
        a_=Vector(top)+Vector((s*.088,-.01,.0));b_=Vector(hw(s*.058,er[1]+.030,er[2]-.095));c_=Vector(hw(0,er[1]+.004,er[2]-.128));tube(cur([tuple(a_),tuple((a_+b_)/2+Vector((s*.006,-.004,0))),tuple(b_),tuple(c_)]),.0036,cord,8)
    for q_,(ln,ph,dz) in enumerate(((.40,0,.0),(.31,1.4,.012))):
        b0=np.array(hw(.012*(1-2*q_),er[1]+.170,er[2]+.018-dz));L=[];Wd=[]
        for t in np.linspace(0,1,30):
            L.append(b0+np.array([ln*(.80*t+.05*math.sin(5*t+ph)),ln*(.42*t+.10*math.sin(6.2*t+ph)*t),-ln*(.62*t**1.6)+.028*math.sin(7*t+ph)*t]));Wd.append(np.array([.35*math.sin(4*t+ph),.4*math.cos(5*t+ph),1.0]))
        ribbon(L,Wd,.034-.006*q_,.0012,redc,'wraptail',2)
    lathe([(0,-.012),(.012,-.008),(.016,0),(.012,.008),(0,.012)],redc,hw(0,er[1]+.166,er[2]+.018),seg=20)
    ribbon([np.array(hw(.0965*np.sin(b),er[1]+.070-.104*np.cos(b),er[2]+.024-.004*np.cos(b))) for b in np.linspace(0,2*np.pi,50)],[np.array([0,0,1.])]*50,.030,.0016,redc,'band',1)
    # ---- the sword laid in front
    y0=-.66;Q=lambda t:np.array([-.50+1.0*t,y0+.045*np.sin(np.pi*t),.022+.010*np.sin(np.pi*t)]);say=lacquer('sayal',(.030,.008,.008),.2)
    def oval(ts,rw,rh,mat,nm,fn=lambda t,b:1):
        v=[];K_=20
        for t in ts:
            c=Q(t);tg=nrm(Q(t+.01)-Q(t-.01));sd=nrm(np.cross(tg,[0,0,1]));upv=np.cross(sd,tg)
            for j in range(K_):b=2*np.pi*j/K_;q=fn(t,b);v.append(c+sd*np.cos(b)*rw*q+upv*np.sin(b)*rh*q)
        n_=len(ts);f=[(i*K_+j,i*K_+(j+1)%K_,(i+1)*K_+(j+1)%K_,(i+1)*K_+j) for i in range(n_-1) for j in range(K_)]+[tuple(range(K_))[::-1],tuple(range((n_-1)*K_,n_*K_))];return obj(nm,mesh(nm,v,f),mat,smooth=True)
    oval(np.linspace(.285,1,40),.0195,.0125,say,'saya');oval(np.linspace(.985,1.012,5),.0205,.0135,gold,'kojiri');oval(np.linspace(.278,.292,4),.0208,.0138,gold,'koi');oval(np.linspace(.0,.262,24),.0155,.0110,cre,'same');oval(np.linspace(-.010,.012,5),.0172,.0126,gold,'kashira');oval(np.linspace(.252,.268,4),.0175,.0128,gold,'fuchi');oval(np.linspace(.2675,.2735,3),.041,.038,iron,'tsuba',lambda t,b:1+.05*np.cos(4*b))
    for ph in(0,np.pi):
        for sg in(-1,1):
            L=[]
            for t in np.linspace(.012,.252,150):
                b=sg*(t-.012)/.24*2*np.pi*5.5+ph;c=Q(t);tg=nrm(Q(t+.01)-Q(t-.01));sd=nrm(np.cross(tg,[0,0,1]));upv=np.cross(sd,tg);k=1.12+(.05 if sg>0 else 0);L.append(tuple(c+sd*np.cos(b)*.0155*k+upv*np.sin(b)*.0110*k))
            tube(L,.0030,drk,6)
    tube(cur([tuple(Q(.34)+np.array([.0,-.018,.012])),tuple(Q(.37)+np.array([0,.022,.010])),tuple(Q(.42)+np.array([.0,-.045,-.022])),tuple(Q(.50)+np.array([0,-.07,-.026])),tuple(Q(.56)+np.array([0,-.035,-.026])),tuple(Q(.60)+np.array([0,.03,-.026]))],60),.0032,cord,8)
    for t in(.32,.335,.35):tube([tuple(Q(t)+np.array([0,.0215*np.cos(b),.0145*np.sin(b)])) for b in np.linspace(0,2*np.pi,20)],.0030,cord,8)
    print('BUILT',round(time.time()-t0),flush=True)
if __name__=='__main__':
    build()
    dg=bpy.context.evaluated_depsgraph_get();bpy.ops.wm.save_as_mainfile(filepath='/home/claude/ren/monk.blend',compress=True)
