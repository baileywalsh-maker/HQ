import sys
from lib import *
bpy.ops.wm.open_mainfile(filepath='/home/claude/ren/monk.blend')
def refine(o,n=3):
    """split every triangle in four and relax: a smooth cloth surface without Blender's subdivision"""
    me=o.data;me.calc_loop_triangles();f=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3);v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype(float)
    e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);u,ix=np.unique(e,axis=0,return_inverse=True);ix=ix.ravel();k=len(f);m=len(v)+ix;a,b,c=m[:k],m[k:2*k],m[2*k:];F=np.concatenate([np.stack([f[:,0],a,c],1),np.stack([f[:,1],b,a],1),np.stack([f[:,2],c,b],1),np.stack([a,b,c],1)]);v=np.concatenate([v,(v[u[:,0]]+v[u[:,1]])/2])
    e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1);u,ct=np.unique(e,axis=0,return_counts=True);bd=np.zeros(len(v),bool);bd[u[ct==1].ravel()]=True
    for _ in range(n):
        s_=np.zeros_like(v);d=np.zeros(len(v));np.add.at(s_,u[:,0],v[u[:,1]]);np.add.at(s_,u[:,1],v[u[:,0]]);np.add.at(d,u.ravel(),1);w=v+.45*(s_/d[:,None]-v);w[bd]=v[bd];v=w
    mt=me.materials[0];o.modifiers.clear();n_=mesh('r',v,F.astype(np.int32));n_.materials.append(mt);n_.polygons.foreach_set('use_smooth',[True]*len(F));o.data=n_
for q in('kimono','hakama'):refine(D.objects[q])
dg=bpy.context.evaluated_depsgraph_get();G={};R=[]
for o in list(D.objects):
    if o.type not in('MESH','CURVE'):continue
    me=D.meshes.new_from_object(o.evaluated_get(dg));n=len(me.vertices)
    if not n or not me.materials:continue
    c=np.empty(n*3,np.float32);me.vertices.foreach_get('co',c);c=c.reshape(-1,3);bad=~np.isfinite(c).all(1);M=np.array(o.matrix_world);c=c@M[:3,:3].T+M[:3,3];R.append((n,o.name,int(bad.sum()),np.round(np.nanmin(c,0),2).tolist(),np.round(np.nanmax(c,0),2).tolist()))
    me.calc_loop_triangles();f=np.empty(len(me.loop_triangles)*3,np.int32);me.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3);sm=np.empty(len(me.polygons),bool);me.polygons.foreach_get('use_smooth',sm);f=f[~bad[f].any(1)];c[bad]=0
    if len(me.materials)>1:
        mi=np.empty(len(me.loop_triangles),np.int32);me.loop_triangles.foreach_get('material_index',mi)
        for k in range(len(me.materials)):G.setdefault((me.materials[k].name,True),[]).append((c,f[mi==k]))
    else:G.setdefault((me.materials[0].name,bool(sm.any())),[]).append((c,f))
R.sort(reverse=True);print(*R[:14],sep='\n');print('total',sum(r[0] for r in R),'bad',[r for r in R if r[2]][:5])
mats={m.name:m for m in D.materials}
for o in list(D.objects):D.objects.remove(o)
for (m,s),L in G.items():
    v=[];f=[];b=0
    for c,t in L:v.append(c);f.append(t+b);b+=len(c)
    obj('monk_'+m,mesh('monk_'+m,np.concatenate(v),np.concatenate(f).astype(np.int32)),mats[m],smooth=s)
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath='/home/claude/ren/monk_j.blend',compress=True);print('JOINED',len(D.objects))
