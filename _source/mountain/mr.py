import sys,os,math;sys.path.insert(0,'/tmp/ft');os.chdir('/tmp/ft')
import numpy as np
from lib import *
import bpy,json
from mathutils import Vector
LT,pct,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);reset() if 0 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
h=np.load('/tmp/mtn/h.npy');N=h.shape[0];S=280.;st=1 if pct>50 else 2;H=h[::st,::st];n=H.shape[0];c=np.linspace(-S/2,S/2,n);X,Y=np.meshgrid(c,c);v=np.stack([X,Y,H],2).reshape(-1,3).astype(np.float32)
i=np.arange(n*n).reshape(n,n);f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],2).reshape(-1,4)
me=bpy.data.meshes.new('m');me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel().astype(np.int32));me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32));me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
m=N_=None
import lib;mt=lib.N('mtn');ge=mt.n('NewGeometry');P=ge.outputs['Position'];z=mt.n('SeparateXYZ',i={0:P}).outputs[2];up=mt.n('SeparateXYZ',i={0:ge.outputs['Normal']}).outputs[2]
def ns(s,d,r=.7,sc=(1,1,1)):return mt.noise(s,d,r,mt.n('Mapping',i={'Vector':P,'Scale':sc}).outputs[0])
a=ns(.10,10);b=ns(.9,12,.75);strat=ns(.5,8,.7,(.25,.25,3.4));fine=ns(4,8,.75)
rock=mt.mix(mt.math('MULTIPLY_ADD',strat,.6,mt.math('MULTIPLY',b,.4)),(.022,.020,.024),(.175,.150,.135));rock=mt.mix(mt.ramp(fine,[(.45,0),(.7,.55)]),rock,(.045,.042,.046))
snw=mt.math('MULTIPLY',mt.ramp(mt.math('DIVIDE',mt.math('MULTIPLY_ADD',a,34,z),100.),[(.26,0),(.42,1)]),mt.ramp(mt.math('MULTIPLY_ADD',b,.30,mt.math('SUBTRACT',up,.15)),[(.58,0),(.68,1)]))
low=mt.mix(mt.ramp(b,[(.40,0),(.62,1)]),(.012,.017,.010),(.060,.050,.028));col=mt.mix(mt.ramp(mt.math('DIVIDE',mt.math('MULTIPLY_ADD',a,18,z),100.),[(.12,0),(.26,1)]),low,rock);bump=mt.bump(mt.math('ADD',b,mt.math('MULTIPLY',fine,.4)),.7,.35)
mat=mt.pbr(Base_Color=mt.mix(snw,col,(.82,.85,.90)),Roughness=.86,Normal=bump);me.materials.append(mat);ter=bpy.data.objects.new('ter',me);link(ter)
# trees on the lower slopes
r=np.random.default_rng(3);gy,gx=np.gradient(h,S/N);sl=np.hypot(gx,gy);ex='conifer' in dir(lib)
nd=lib.plain('needle',(.010,.024,.013),.8);bk=lib.plain('bark',(.03,.02,.014),.9);kinds=[conifer(k,3.0,nd,bk,.5) for k in range(3)]
tr=np.load('/tmp/mtn/tr.npy');Q=[[],[],[]]
for _ in range(60000):
    i_,j_=r.integers(20,int(N*.62)),r.integers(20,N-20);hz=h[i_,j_];x_,y_=j_*S/N-S/2,i_*S/N-S/2
    if hz>27+r.normal(0,5) or sl[i_,j_]>1.25 or r.random()<.35:continue
    if np.min(np.hypot(tr[:,0]-x_,tr[:,1]-y_))<1.5:continue
    Q[r.integers(3)].append((x_,y_,hz-.1,r.uniform(.45,1.05),r.uniform(0,6.28)))
print('TREES',[len(q) for q in Q])
for k,q in zip(kinds,Q):
    me_=k if isinstance(k,bpy.types.Mesh) else (k.data if hasattr(k,'data') else k)
    for x_,y_,z_,s_,a_ in q[:9000]:o=bpy.data.objects.new('t',me_);o.location=(x_,y_,z_);o.scale=(s_,)*3;o.rotation_euler=(0,0,a_);link(o)
s=bpy.context.scene;L=dict(day=((1.,.93,.84),5.6,(27,-60),((.16,.33,.62),(.62,.74,.86)),1.0,-.2),gold=((1.,.50,.22),6.2,(11,-62),((.17,.21,.40),(.98,.50,.33)),.6,.55),night=((.50,.64,1.),1.15,(34,-40),((.010,.017,.045),(.045,.065,.125)),.8,1.35))[LT]
el,az=[math.radians(q) for q in L[2]];sun=light('SUN',(0,0,0),L[1],L[0],.012 if LT!='night' else .02);d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el)*.55,math.sin(el)));sun.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
bpy.context.scene.world=bpy.data.worlds.new('w') if not bpy.context.scene.world else bpy.context.scene.world
world(L[3][0],L[3][1],L[4]);fg=fog((420,420,60),(0,0,14),{'day':.0006,'gold':.0009,'night':.0008}[LT],{'day':(.75,.85,1),'gold':(1,.72,.55),'night':(.55,.68,1)}[LT],.4)
C,T,l=(-10,-205,34),(4,20,47),39
cam(C,T,l);s.render.resolution_x,s.render.resolution_y=1600,900;bpy.context.view_layer.update()
from bpy_extras.object_utils import world_to_camera_view as wc
dg=bpy.context.evaluated_depsgraph_get();out=[]
for p in tr:
    q=Vector((p[0],p[1],p[2]+.6));u=wc(s,s.camera,q);d_=(q-Vector(C));hit,loc,*_=s.ray_cast(dg,Vector(C),d_.normalized(),distance=d_.length-1.2);out.append([round(u.x,4),round(1-u.y,4),0 if hit else 1])
json.dump(out,open('/tmp/mtn/trail.json','w'));print('VIS',sum(q[2] for q in out),len(out),out[0],out[-1])
render(f'/tmp/mtn/m_{LT}.png',1600,900,pct,spp,L[5],bounce=4)
