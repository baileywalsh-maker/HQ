"""MakeHuman CC0 base mesh -> posed seated body (metres, z up, faces -y)"""
import json,numpy as np
def nrm(v):return v/np.linalg.norm(v)
def perp(a,b):b=nrm(b);return nrm(a-(a@b)*b)
def fr(d,u):d=nrm(d);u=perp(u,d);return np.stack([d,u,np.cross(d,u)],1)
def load():
    V=[];F=[];g=''
    for l in open('/home/claude/ren/mh/base.obj'):
        if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '):g=l.split()[1]
        elif l.startswith('f '):
            if g=='body':F.append([int(x.split('/')[0])-1 for x in l.split()[1:]])
    V=np.array(V)
    for t,w in(('universal-male-young-maxmuscle-averageweight',.75),('caucasian-male-young',.8)):
        for l in open(f'/home/claude/ren/mh/{t}.target'):
            q=l.split()
            if len(q)==4 and q[0].isdigit():V[int(q[0])]+=w*np.array([float(x) for x in q[1:]])
    V=np.stack([V[:,0],-V[:,2],V[:,1]],1)/10
    sk=json.load(open('/home/claude/ren/mh/default.mhskel'));W=json.load(open('/home/claude/ren/mh/default_weights.mhw'))['weights'];J={k:V[v].mean(0) for k,v in sk['joints'].items()}
    B={k:dict(h=J[b['head']],t=J[b['tail']],p=b['parent']) for k,b in sk['bones'].items()};return V,F,B,W
class Pose:
    def __init__(s,V,B,W):
        s.V=V;s.B=B;s.W=W;s.R={k:np.eye(3) for k in B};s.T={k:np.zeros(3) for k in B};s.kids={k:[] for k in B}
        for k,b in B.items():
            if b['p']:s.kids[b['p']].append(k)
    def at(s,k,e='h'):return s.R[k]@s.B[k][e]+s.T[k]
    def desc(s,k):
        o=[k]
        for c in s.kids[k]:o+=s.desc(c)
        return o
    def rot(s,k,M):
        c=s.at(k)
        for q in s.desc(k):s.R[q]=M@s.R[q];s.T[q]=M@(s.T[q]-c)+c
    def move(s,k,d):
        for q in s.desc(k):s.T[q]=s.T[q]+d
    def skin(s):
        out=np.zeros_like(s.V);w=np.zeros(len(s.V))
        for k,l in s.W.items():
            if not l:continue
            a=np.array(l);i=a[:,0].astype(int);ww=a[:,1];out[i]+=ww[:,None]*(s.V[i]@s.R[k].T+s.T[k]);w[i]+=ww
        out[w>0]/=w[w>0][:,None];return out
def rx(a):c,s_=np.cos(a),np.sin(a);return np.array([[1,0,0],[0,c,-s_],[0,s_,c]])
def seated():
    V,F,B,W=load();P=Pose(V,B,W);d=np.pi/180
    P.rot('root',rx(-3*d));P.rot('spine01',rx(2*d)) if 'spine01' in B else 0
    P.rot('neck01',rx(6*d));P.rot('head',rx(9*d))
    for s,sg in(('L',1),('R',-1)):
        m=lambda x,y,z:np.array([sg*x,y,z],float)
        # legs: thigh out and forward, shin folded back across
        th,sh=('upperleg01.'+s,'lowerleg01.'+s);ft='foot.'+s;h=P.at(th);k=P.at(sh);a=P.at(ft);p0,q0=k-h,a-k
        p1=m(.80,-.58,-.13);q1=m(-.93,-.33,-.06) if s=='L' else m(-.95,-.20,-.10);fwd=np.array([0,-1.,0])
        P.rot(th,fr(p1,-perp(q1,p1))@fr(p0,fwd).T);R0=P.R[sh]@np.linalg.inv(np.eye(3));cur=fr(P.at(ft)-P.at(sh),P.R[sh]@fwd);P.rot(sh,fr(q1,perp(p1,q1))@cur.T)
        toe=[b for b in P.kids[ft]][0] if P.kids[ft] else None
        P.rot(ft,fr(m(-.80,-.62,-.12),m(0,-.2,1))@fr(P.at(ft,'t')-P.at(ft),P.R[ft]@np.array([0,0,1.])).T)
        # arms: elbows a little out, hands resting together in the lap
        ua,la,ha='upperarm01.'+s,'lowerarm01.'+s,'wrist.'+s;P.rot('clavicle.'+s,np.eye(3))
        h=P.at(ua);k=P.at(la);a=P.at(ha);L1=np.linalg.norm(k-h);L2=np.linalg.norm(a-k);p0,q0=k-h,a-k
        root=P.at('upperleg01.L')*.5+P.at('upperleg01.R')*.5;wr=np.array([sg*.088,root[1]-.235,root[2]+(.085 if s=='L' else .065)]);v=wr-h;D=np.linalg.norm(v);D2=min(D,(L1+L2)*.995);ca=(L1**2+D2**2-L2**2)/(2*L1*D2);pole=perp(m(1.0,.50,-.25),v);e=h+nrm(v)*L1*ca+pole*L1*np.sqrt(max(0,1-ca*ca));p1=e-h;q1=wr-e
        P.rot(ua,fr(p1,perp(q1,p1))@fr(p0,perp(q0,p0)).T);cur=fr(P.at(ha)-P.at(la),perp(P.at(la)-P.at(ua),P.at(ha)-P.at(la)));P.rot(la,fr(q1,perp(p1,q1))@cur.T)
        mf='finger3-1.'+s;i_='finger2-1.'+s;l_='finger5-1.'+s;hd=P.at(mf)-P.at(ha);ac=P.at(i_)-P.at(l_) # knuckle line: index-little
        P.rot(ha,fr(m(-.96,-.16,-.04),m(-.05,-1,.18))@fr(hd,ac).T)
        for f_ in('2','3','4','5'):
            for q in('1','2','3'):
                k_=f'finger{f_}-{q}.{s}';ax=nrm(P.at(i_)-P.at(l_))*(1 if s=='L' else -1);a_=(10 if q=='1' else 14)*d;K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);P.rot(k_,np.eye(3)+np.sin(a_)*K+(1-np.cos(a_))*K@K)
    return P.skin(),F,P
def standing():
    """on his feet, arms relaxed, head turned a little to his left"""
    V,F,B,W=load();P=Pose(V,B,W);d=np.pi/180;rz=lambda a:np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]])
    P.rot('neck01',rx(5*d));P.rot('head',rz(16*d)@rx(7*d))
    for s,sg in(('L',1),('R',-1)):
        m=lambda x,y,z:np.array([sg*x,y,z],float)
        P.rot('upperleg01.'+s,rx((-7 if s=='L' else 7)*d));P.rot('lowerleg01.'+s,rx(5*d));P.rot('foot.'+s,rx((2 if s=='L' else -12)*d))
        ua,la,ha='upperarm01.'+s,'lowerarm01.'+s,'wrist.'+s;h=P.at(ua);k=P.at(la);a=P.at(ha);p0,q0=k-h,a-k
        p1,q1=(m(.30,.06,-.95),m(.12,-.30,-.94)) if s=='L' else (m(.30,.10,-.95),m(.14,-.22,-.96))
        P.rot(ua,fr(p1,perp(q1,p1))@fr(p0,perp(q0,p0)).T);cur=fr(P.at(ha)-P.at(la),perp(P.at(la)-P.at(ua),P.at(ha)-P.at(la)));P.rot(la,fr(q1,perp(p1,q1))@cur.T)
        i_='finger2-1.'+s;l_='finger5-1.'+s # palm to the thigh, fingers gently curled
        hd=P.at('finger3-1.'+s)-P.at(ha);ac=P.at(i_)-P.at(l_);P.rot(ha,fr(m(.06,-.20,-.97),m(.0,-1,.18))@fr(hd,ac).T);ax=nrm(P.at(i_)-P.at(l_))
        n_=nrm(np.cross(P.at('finger3-1.'+s)-P.at(ha),ax));sgn=1 if (n_@m(-1,0,0))>0 else -1
        for f_ in '2345':
            for q in '123':
                a_=(9+5*(int(f_)-2)+4*int(q))*d*sgn*(1);ax=nrm(P.at(i_)-P.at(l_));K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);M=np.eye(3)+np.sin(a_)*K+(1-np.cos(a_))*K@K
                v0=P.at(f'finger{f_}-{q}.{s}','t')-P.at(f'finger{f_}-{q}.{s}')
                if (M@v0-v0)@m(-1,0,0)<0:M=M.T
                P.rot(f'finger{f_}-{q}.{s}',M)
    return P.skin(),F,P
if __name__=='__main__':
    from lib import *
    v,F,P=seated();reset();world((.5,.55,.6),(.5,.5,.5),1);u=sorted({i for f in F for i in f});ix={a:i for i,a in enumerate(u)};bm=v[u];print('z',bm.min(0),bm.max(0),len(u))
    obj('b',mesh('b',bm,[tuple(ix[i] for i in f) for f in F]),plain('s',(.5,.3,.2)),smooth=True);light('SUN',(0,0,0),3,(1,1,1),.1,(.6,.3,0));c=(bm.min(0)+bm.max(0))/2
    from PIL import Image
    for i,p in enumerate(((0,-3.2,.5),(2.2,-2.2,.9),(.0,-1.6,2.6))):cam((c[0]+p[0],c[1]+p[1],c[2]+p[2]),tuple(c),50);render(f'/tmp/b{i}.png',600,600,100,12,0)
    s=Image.new('RGB',(1800,600));[s.paste(Image.open(f'/tmp/b{i}.png').convert('RGB'),(i*600,0)) for i in range(3)];s.save('/tmp/b.png')
