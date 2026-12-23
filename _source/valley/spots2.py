import json,math,re,os,sys,numpy as np
from PIL import Image,ImageDraw
HS=['hq','today','habits','goals','journal','library','settings']
def fbm(*a,**k):raise 0
out={}
src=open('world.py').read()
blk=src[src.index('HQ=('):src.index('rise=lambda')]+src[src.index('rise=lambda'):src.index('def hf')]
cams=src[src.index('CAMS=dict('):src.index('\ndef setcam')]
for nm in('wide','tall'):
    os.environ['LAYOUT']=nm;n={'math':math,'np':np};exec(blk,n);exec(cams,n);c,t,l,(W,H)=n['CAMS'][nm][:4];c=np.array(c,float);t=np.array(t,float);f=(t-c)/np.linalg.norm(t-c);r=np.cross(f,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,f);F=l/36*max(W,H)
    def p(x,y,z):q=np.array([x,y,z])-c;d=q@f;return ((W/2+q@r/d*F)/W,(H/2-q@u/d*F)/H,F/d/W,d)
    loc=lambda o,a,x,y,z=0:(o[0]+x*math.cos(a)-y*math.sin(a),o[1]+x*math.sin(a)+y*math.cos(a),z)
    bx=lambda o,a,w,d,z0,z1:[p(*loc(o,a,i*w/2,j*d/2,z)) for i in(-1,1) for j in(-1,1) for z in(z0,z1)]
    def hull(P):
        P=sorted({(round(a[0],3),round(a[1],3)) for a in P});cr=lambda o,a,b:(a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
        def hf(P):
            h=[]
            for q in P:
                while len(h)>1 and cr(h[-2],h[-1],q)<=0:h.pop()
                h.append(q)
            return h[:-1]
        return hf(P)+hf(P[::-1])
    HQ,LIB,JR,GO,SM,BL,GR,px,LY,rise=[n[k] for k in('HQ','LIB','JR','GO','SM','BL','GR','px','LY','rise')];e={};R=lambda q:[round(float(v),4) for v in q[:3]]
    e['lan']=[R(p(float(px(y))+s*1.95,y,.6)) for y in LY for s in(-1,1)]
    e['gat']=[[R(p(*loc(GO,GR,s*(3.0 if i else 4.6),-3.2+i*4.6,float(rise(-3.2+i*4.6))+1.5))) for s in(-1,1)] for i in range(8)]
    P=dict(hq=hull(bx(HQ,0,12.4,8.4,5.2,5.6)+bx(HQ,0,13.4,9.2,0,.4)+bx(HQ,0,9,.3,10.2,10.6)),
     library=hull(bx(LIB,.34,6.6,5.7,5,5.4)+bx(LIB,.34,5.5,4.7,1.3,1.8)+bx(LIB,.34,4.4,4,11.4,12)+bx(LIB,.34,.1,.1,13.8,14.4)),
     journal=hull(bx(JR,.42,5.4,4.6,2.9,3.4)+bx(JR,.42,4.6,3.8,0,.4)+bx(JR,.42,3.7,.2,5.1,5.4)),
     settings=hull(bx(BL,-.35,4.7,4.7,3.9,4.4)+bx(BL,-.35,3.7,3.7,.5,.9)+bx(BL,-.35,2,.2,6.1,6.5)),
     goals=hull(bx(GO,GR,11.2,.8,5.6,8.4)+bx(GO,GR,9.4,.8,0,.3)+bx(loc(GO,GR,0,33)[:2],GR,7,.5,rise(33),rise(33)+5.3)),
     habits=hull(bx(SM,0,3.8,3.2,.2,.6)+bx(SM,0,1.2,1,2,2.3)),today=hull([p(float(px(y))+s*2.4,y,z) for y in(LY[0]-1.5,LY[-1]+1) for s in(-1,1) for z in(0,1.3)]))
    e['poly']=[[list(map(float,q)) for q in P[h]] for h in HS];Z=dict(hq=p(*HQ,1),library=p(*LIB,1),journal=p(*JR,1),settings=p(*BL,1),goals=p(*GO,1),habits=p(*SM,1),today=p(float(px(LY[1])),LY[1],1));e['z']=[round(float(Z[h][3]),1) for h in HS]
    e['can']=R(p(*JR,2.0));e['house']=[R(p(HQ[0],HQ[1],3.6)),R(p(LIB[0],LIB[1],6)),R(p(BL[0],BL[1],2.4))];e['sam']=R(p(*SM,1));e['peak']=R(p(n['MX'],268,95));e['ar']=round(W/H,4);out[nm]=e
    im=Image.open(f'w_{nm}_day.png').convert('RGB');d=ImageDraw.Draw(im);w,h=im.size
    for P_ in e['poly']:d.polygon([(x*w,y*h) for x,y in P_],outline=(80,255,120))
    for q in e['lan']+[a for g in e['gat'] for a in g]+[e['can']]+e['house']:d.ellipse((q[0]*w-3,q[1]*h-3,q[0]*w+3,q[1]*h+3),outline=(0,200,255))
    im.save(f'/tmp/s_{nm}.png')
json.dump(out,open('spots2.json','w'));a=Image.open('/tmp/s_wide.png');b=Image.open('/tmp/s_tall.png');s=Image.new('RGB',(a.width+b.width+8,max(a.height,b.height)));s.paste(a,(0,0));s.paste(b,(a.width+8,0));s.save('/tmp/s.png')
