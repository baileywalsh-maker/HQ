import sys,os
os.environ['CAPE']='front'
SRC=open('world.py').read().split("if __name__=='__main__':")[0];sys.argv=['x','o','100','8','habits','night','1'];exec(SRC)
valley(1.);W,H=setcam('habits');capemode();s=bpy.context.scene
for o in list(D.objects):
    if o.get('sky'):D.objects.remove(o)
    elif o.type=='LIGHT':o.hide_render=True
    elif not o.name.startswith('monk_'):o.hide_render=True
s.world.node_tree.nodes.clear()
MAPS=[{'armour':(1,0,0),'hakama':(0,1,0),'kimono':(0,1,0),'hatwet':(0,0,1)},{'obi':(1,0,0),'cord':(1,0,0),'cape':(0,1,0),'sayab':(0,0,1),'same':(0,0,1),'steel':(0,0,1),'leather':(0,0,1),'iron':(0,0,1)}]
print('MATS',{o.name:[m.name for m in o.data.materials] for o in D.objects if o.name.startswith('monk_')})
im=s.render.image_settings
if hasattr(im,'media_type'):im.media_type='IMAGE'
im.file_format='PNG';im.color_depth='8';s.view_layers[0].use_pass_z=False
for k,M_ in enumerate(MAPS):
    for m in list(D.materials):
        if not m.node_tree:continue
        b=m.name.split('.')[0];m.node_tree.nodes.clear();n=N.__new__(N);n.m=m;n.t=m.node_tree;n.out=n.t.nodes.new('ShaderNodeOutputMaterial');e=n.n('Emission',i={'Color':(*M_.get(b,(0,0,0)),1),'Strength':1.});n.surf(e.outputs[0]);m.cycles.emission_sampling='NONE'
    render(f'/tmp/ft/id{k}.png',W,H,100,24,0,'None',0)
