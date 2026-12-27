"""The opening film: one drone move, from behind the samurai up to exactly the valley's own view, so it can melt into the live picture.
python shot.py out layout total_frames first last pct spp   (LAYOUT env must match layout: wide|tall)"""
import sys,os,math
SRC=open('world.py').read().split("if __name__=='__main__':")[0]
SRC=SRC.replace("on=v in('lamps',)","on=True").replace("o.data.energy=o['e'] if on else 0","o.data.energy=o['e']*LK if on else 0").replace("else:s_.default_value=val\n","else:s_.default_value=val*LK\n")
out,lay,N_,A,B,pct,spp=sys.argv[1],sys.argv[2],*[int(x) for x in sys.argv[3:8]]
LK=2**(.8-2.3) # lamps were exposed on their own before; here they burn in the same picture as the moonlight
exec(SRC)
from mathutils import Vector
import random as _r
def lerp(a,b,t):return Vector(a).lerp(Vector(b),t)
def ss(t):t=max(0,min(1,t));return t*t*t*(t*(6*t-15)+10)
def bez(P,t):
    P=[Vector(p) for p in P]
    while len(P)>1:P=[P[i].lerp(P[i+1],t) for i in range(len(P)-1)]
    return P[0]
c1,t1,l1,(W,H)=CAMS[lay];sx,sy=SM;z0=H1(sx,sy)
if lay=='wide':
    P=[(sx-1.95,sy-3.7,z0+1.75),(sx-2.4,sy-6.4,z0+1.9),(2.6,-30.5,3.0),(.4,-34.,6.2),c1];T0=(sx+1.9,sy+16,z0+3.0);l0=30
else:
    P=[(sx-.9,sy-4.2,z0+2.0),(sx-1.6,sy-8.5,z0+2.2),(1.6,-32,5.5),(.2,-46,15),c1];T0=(sx+2.2,sy+18,z0+3.4);l0=36
def pose(f):
    t=f/(N_-1);u=ss(.04+.96*t) if t<1 else 1.;u=max(u,t*.05);p=bez(P,u);g=lerp(T0,t1,ss(min(1,u*1.12)));return p,g,l0+(l1-l0)*ss(u)
LT=os.environ.get('LIGHT') or 'night' # night | gold (sunrise)
valley(1.);sky(LT)
s=bpy.context.scene;cam(*pose(A)[:2],l0);co=s.camera
# in the air: winter = falling snow, otherwise maple leaves on the wind (they are named maple, so spring turns them into petals and summer into green leaves)
_r.seed(5);WINTER=os.environ.get('SEASON','winter')=='winter';import bmesh
ico=D.meshes.new('fk');bm=bmesh.new()
if WINTER:fl=plain('flake',(.9,.93,1),.6);bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1)
else:
    fl=plain('maple',(.62,.10,.025),.55);bm.faces.new([bm.verts.new(p) for p in((0,-1,0),(.62,-.25,.12),(.45,.45,.05),(0,1,-.05),(-.45,.45,.05),(-.62,-.25,.12))])
bm.to_mesh(ico);ico.materials.append(fl)
FL=[]
for i in range(2600 if WINTER else 420):
    o=link(D.objects.new('fk',ico));o.scale=(_r.uniform(.008,.017) if WINTER else _r.uniform(.022,.042),)*3;FL.append((o,_r.uniform(-14,16),_r.uniform(-52 if lay=='tall' else -35,4),_r.uniform(0,16 if WINTER else 9),_r.uniform(.55,1.1),_r.uniform(0,6.28)))
def flakes(f):
    t=f/24
    if not WINTER:
        for o,x,y,z,v,q in FL:o.location=(x+t*(.9+.5*v)+math.sin(t*.9+q)*.35,y+math.cos(t*.7+q)*.3,(z-t*v*.55+math.sin(t*1.3+q)*.16)%9+(-.2));o.rotation_euler=(q+t*2.1*v,q*2+t*1.4,q*3+t*.9)
        return
    for o,x,y,z,v,q in FL:o.location=(x+t*.45+math.sin(t*.9+q)*.18,y+math.cos(t*.7+q)*.15,(z-t*v)%16+(-.2))
s.render.fps=24;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.45
def setf(f):
    p,g,l=pose(f);co.location=p;co.rotation_euler=(g-p).to_track_quat('-Z','Y').to_euler();co.data.lens=l
    k=1-ss((f/(N_-1))*2.4);co.data.dof.use_dof=k>.02
    if k>.02:co.data.dof.focus_distance=(Vector((sx,sy,z0+2))-p).length;co.data.dof.aperture_fstop=2.8/max(k,.06);co.data.dof.aperture_blades=8
    flakes(f)
def key(f):
    # three keys so the blur follows the real move
    co.animation_data_clear();co.data.animation_data_clear()
    for g in(f-1,f,f+1):setf(max(0,min(N_-1,g))) ;co.keyframe_insert('location',frame=g);co.keyframe_insert('rotation_euler',frame=g)
    setf(f);s.frame_set(f);setf(f)
if __name__=='__main__':
    os.makedirs(os.path.dirname(out) or '.',exist_ok=True)
    for f in range(A,B+1,int(os.environ.get('STEP','1'))):key(f);render(f'{out}_{f:04d}.png',W,H,pct,spp,EXPO[LT],bounce=6)
    if os.environ.get('NOMASK') is None:
        s.render.use_motion_blur=False;co.data.dof.use_dof=False
        for o,*_ in FL:o.hide_render=True
        for f in range(A,B+1,int(os.environ.get('STEP','1'))):key(f);co.data.dof.use_dof=False;passes(f'{out}_{f:04d}_mask.png',W*pct//200,H*pct//200)
    if not WINTER:
        # what spring and summer repaint, frame by frame (finish.py does the painting)
        s.render.use_motion_blur=True
        for o,*_ in FL:o.hide_render=False
        for k,f in enumerate(range(A,B+1,int(os.environ.get('STEP','1')))):
            key(f);p_=f'{out}_{f:04d}_season.png'
            if k==0:
                season(p_,32,32,100) # turns every material into its season colour; the loose leaves belong with the maples
                for x in ico.materials[0].node_tree.nodes:
                    if x.type=='EMISSION':x.inputs[0].default_value=(1,0,0,1)
            render(p_,W,H,pct//2,12,0,'None',0)
    print('DONE',flush=True)
