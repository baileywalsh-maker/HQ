"""where each place sits in the valley pictures and in its own close-up (centre x, y, size of one metre), so the camera can fly from one into the other"""
import os,json,math,numpy as np
src=open('world_x.py').read();blk=src[src.index('HQ=('):src.index('rise=lambda')]+src[src.index('rise=lambda'):src.index('def hf')];cams=src[src.index('CAMS=dict('):src.index('\ndef setcam')];xt=src[src.index('XT=dict('):src.index('\ndef extras')]
H=['hq','today','habits','goals','journal','library','settings'];out={}
for nm in('wide','tall'):
    os.environ['LAYOUT']=nm;n={'math':math,'np':np};exec(blk,n);exec(xt,n);exec(cams,n)
    def cam(k):
        c,t,l,(W,Ht)=n['CAMS'][k][:4];c=np.array(c,float);t=np.array(t,float);f=(t-c)/np.linalg.norm(t-c);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f);F=l/36*max(W,Ht)
        return lambda q:(lambda v:[round(float((W/2+v@r/(v@f)*F)/W),4),round(float((Ht/2-v@u/(v@f)*F)/Ht),4),round(float(F/(v@f)/W),5)])(np.array(q,float)-c)
    A=dict(hq=(n['HQ'][0],n['HQ'][1]+.7,2.62),today=(float(n['px'](-13)),-13,.9),habits=(*n['SM'],2.0),goals=(*n['GO'],4.5),journal=(*n['JR'],1.7),library=(*n['LIB'],3.4),settings=(*n['BL'],2.7));e=dict(anc=[cam(nm)(A[k]) for k in H])
    X=n['XT'];b=X['boat'];G=n['GO'];g=n['GR'];e['boat']=cam(nm)((b[0]+1.45,b[1]+.9,1.2));e['fire']=[cam(nm)((G[0]+s*6.6*math.cos(g)+2*math.sin(g),G[1]+s*6.6*math.sin(g)-2*math.cos(g),2.9)) for s in(-1,1)]
    P=n['PO'];q=[cam(nm)((P[0]+a*P[2]*.8,P[1]+d*P[3]*.75,-.5)) for a in(-1,0,1) for d in(-1,0,1)];e['pond']=[round((min(v[0] for v in q)+max(v[0] for v in q))/2,3),round((min(v[1] for v in q)+max(v[1] for v in q))/2,3),round((max(v[0] for v in q)-min(v[0] for v in q))/2,3),round((max(v[1] for v in q)-min(v[1] for v in q))/2,3)];out[nm]=e
    if nm=='wide':
        out['cl']=[cam(k)(A[k]) for k in H];lan=[]
        for y in n['LY']:
            for s in(-1,1):
                q=(float(n['px'](y))+s*1.95,y,.6);v=cam('today')(q);d=1 if 0<v[0]<1 and v[2]>0 else 0;lan.append(v)
        out['lan']=lan
out['cl'][5][0]=round(1-out['cl'][5][0],4)  # the library picture is mirrored so the shelves sit clear of the title
json.dump(out,open('anc.json','w'));print(json.dumps(out))
