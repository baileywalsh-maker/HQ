import sys,os,math
import numpy as np
A=sys.argv[:]
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
from lib import *
import scenes as SC,lib
from mathutils import Vector,Matrix
D=bpy.data;s=bpy.context.scene;s.world=D.worlds.new('w')
with D.libraries.load('./monk_j.blend') as (a,b):b.objects=[n for n in a.objects if n.startswith('monk_')]
for o in b.objects:link(o)
bpy.context.view_layer.update()
def ax(name):
    o=D.objects[name];P=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices]);c=P.mean(0);u,_,vt=np.linalg.svd(P-c,full_matrices=False);d=vt[0];d=d if d[1]<0 else -d;t=(P-c)@d;return c,d,t.min(),t.max(),P
c,d,t0,t1,_=ax('monk_same');cs,ds,s0,s1,PS=ax('monk_sayab');print('AX',c,d,t0,t1,'saya',cs,ds,s0,s1)
tip=PS[np.argsort((PS-cs)@ds)[-40:]].mean(0);print('MOUTH',tip)
if os.environ.get('INFO'):sys.exit()
mouth=Vector(tip);dv=Vector(d).normalized()
# everything on the handle side of the scabbard's mouth, close to the handle's line, belongs to the sword
MV=[]
for n in('monk_same','monk_cord','monk_iron','monk_steel','monk_leather'):
    o=D.objects[n];M=o.matrix_world;Mi=M.inverted();P=np.array([tuple(M@v.co) for v in o.data.vertices]);h0=c+d*t0;q=P-h0;al=q@d;r=np.linalg.norm(q-np.outer(al,d),axis=1);k=np.nonzero((al>-.035)&(al<(t1-t0)+.03)&(r<(.030 if n!='monk_iron' else .05)))[0]
    if n=='monk_same':k=np.arange(len(P))
    if n!='monk_same':
        import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc
        me=o.data;e=np.empty(len(me.edges)*2,np.int32);me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);_,lab=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2),directed=False);sel=np.zeros(len(P),bool);sel[k]=1
        tot=np.bincount(lab);hit=np.bincount(lab,sel);good=hit/tot>.8;k=np.nonzero(good[lab])[0]
        for q_ in np.nonzero((hit>0)&~good)[0]:print('  leave',n,tot[q_],int(hit[q_]))
        for q_ in np.nonzero(good)[0]:pp=P[lab==q_];print('  move',n,len(pp),((pp-c)@d).min().round(3),((pp-c)@d).max().round(3)) if n=='monk_iron' else 0
    print('PART',n,len(k));MV.append((o,k,P[k],Mi))
bl=SC.katana_parts(0,.7);keep=None
for o in list(D.objects):
    if o.parent==bl and not o.name.startswith('blade'):o.hide_render=True
hb=[o for o in D.objects if o.parent==bl and o.name.startswith('blade')][0]
X=-Vector(ds).normalized();up=Vector((0,0,1));Yv=up.cross(X).normalized();Zv=X.cross(Yv)
base=Vector(c+d*t0)
def pose(m):
    for o,k,P,Mi in MV:
        for i,p in zip(k,P):o.data.vertices[int(i)].co=Mi@Vector(p+np.array(dv)*m)
        o.data.update()
    bl.matrix_world=Matrix.Translation(base+dv*m)@Matrix((X,Yv,Zv)).transposed().to_4x4()
W=lib.world((.004,.006,.016),(.008,.012,.028),.5)
mo=light('AREA',(1.6,.4,2.6),42,(.55,.70,1.),size=.7);aim(mo,mouth);wa=light('AREA',(-.5,-1.9,.9),13,(1.,.42,.14),size=.35);aim(wa,mouth);ed=light('AREA',(1.3,-1.2,1.0),13,(1.,.74,.52),size=.22);aim(ed,mouth)
r=np.random.default_rng(4);em=emit('bok',(1.,.34,.08),9);E1=Vector((1.02,-.62,1.30));vd=(mouth-E1).normalized();sd=vd.cross(Vector((0,0,1))).normalized()
for _ in range(46):
    q=E1+vd*r.uniform(3.2,9)+sd*r.uniform(-3.4,3.4)+Vector((0,0,r.uniform(-1.1,1.0)));lathe([(0,-.05),(.035,-.04),(.04,.04),(0,.05)],em,tuple(q),seg=10,name='bk')
E0=Vector((1.02,-.62,1.30));cam(tuple(E0),tuple(mouth),75,2.0,tuple(mouth))
if __name__=='__main__':
    out=A[1];pct=int(A[2]);spp=int(A[3]);F=[int(q) for q in A[4].split(',')]
    N=54
    def ease(f):
        t=f/24;a=0
        if t>.35:u=min(1,(t-.35)/.13);a=.052*(1-(1-u)**3)
        if t>1.05:u=min(1,(t-1.05)/.85);a+=.115*u*u*(3-2*u)
        return a
    for f in F:
        pose(ease(f));k=f/(N-1);co=s.camera;co.location=E0+Vector((-.10*k,.05*k,-.03*k));co.rotation_euler=(mouth+dv*(.02+.05*k)-co.location).to_track_quat('-Z','Y').to_euler();co.data.dof.focus_distance=(mouth-co.location).length
        ed.location=(1.3,-1.5+1.3*k,1.0+.35*k);aim(ed,mouth);render(f'{out}_{f:03d}.png',1600,900,pct,spp,1.1,bounce=5)
