import numpy as np,ctypes,json,time
from scipy import ndimage as ni
N=1400;rng=np.random.default_rng(11);S=280. # world width
def noise(freq,seed):
    r=np.random.default_rng(seed);g=r.normal(0,1,(int(freq)+4,int(freq)+4));c=np.linspace(0,freq,N)+1;return ni.map_coordinates(g,np.meshgrid(c,c,indexing='ij'),order=3)
def fb(f,o,seed,ridge=False,gain=.5):
    a=1.;t=0;s=0
    for k in range(o):
        n=noise(f*2**k,seed+k)
        n=1-np.abs(n)*1.25 if ridge else n*.6
        t=t+a*n;s+=a;a*=gain
    return t/s
y,x=np.meshgrid(np.linspace(-S/2,S/2,N),np.linspace(-S/2,S/2,N),indexing='ij')
wx=x+26*fb(4,4,1);wy=y+26*fb(4,4,20)
def cone(cx,cy,R,H,p,e=1.):r=np.hypot((wx-cx)*e,wy-cy);return H*np.clip(1-r/R,0,1)**p
rd=fb(5,8,40,True,.52);rd=(rd-rd.min())/(rd.max()-rd.min())
h=cone(8,34,128,84,1.55)
for a in((-66,64,82,46,1.5),(84,58,84,50,1.5),(-104,100,80,40,1.4),(120,110,86,42,1.4),(44,6,62,20,1.5),(-34,-4,62,17,1.5)):h=np.maximum(h,cone(*a)) if a[3]>30 else h+cone(*a)*.8
m=np.clip(h/60,0,1);h=h*(.60+.62*rd)+rd*9*m**.5+fb(3,5,70)*4
sc=N/S;h=(h*sc/5).astype(np.float32);L=ctypes.CDLL('./er.so');P=ctypes.POINTER(ctypes.c_float);t=time.time();h=np.ascontiguousarray(h)
L.erode(h.ctypes.data_as(P),N,2200000,ctypes.c_float(.32),ctypes.c_float(.22));L.thermal(h.ctypes.data_as(P),N,14,ctypes.c_float(.62))
h=h*5/sc;h+=fb(60,4,90)*.22*np.clip(h/20,0,1);print('erode',round(time.time()-t),h.max(),np.unravel_index(h.argmax(),h.shape));np.save('h.npy',h)
# trail: cheapest walk from the front foot to the summit, steep ground costs a lot
from skimage.graph import route_through_array
q=4;H=ni.gaussian_filter(h,3)[::q,::q];gy,gx=np.gradient(H,S/N*q);sl=np.hypot(gx,gy);n=H.shape[0];pk=np.unravel_index(H.argmax(),H.shape);c=1+(sl*2.6)**3
# keep it on the side the camera sees
yy=np.arange(n)[:,None]*np.ones((1,n));c=c+np.where(yy>pk[0]+3,400,0);C=np.array([-10.,-205.,34.]);vis=np.zeros((n,n),bool);co=np.linspace(-S/2,S/2,n);GX,GY=np.meshgrid(co,co);ok=np.ones((n,n),bool);Z=H+1.4
for k in np.linspace(.02,.985,260):
    px=C[0]+(GX-C[0])*k;py=C[1]+(GY-C[1])*k;pz=C[2]+(Z-C[2])*k;g=ni.map_coordinates(H,[(py+S/2)/S*(n-1),(px+S/2)/S*(n-1)],order=1,cval=-99);ok&=~((g>pz)&(k<.985))
c=c+np.where(ok,0,45);c=c+np.where(np.abs(GX-4)>52,30,0)
p,_=route_through_array(c,(int(n*.17),int(n*.47)),pk,fully_connected=True,geometric=True)
p=np.array(p,float);p=np.stack([ni.gaussian_filter1d(p[:,k],3,mode='nearest') for k in(0,1)],1);p[-1]=pk;xy=p*q*S/N-S/2;z=ni.map_coordinates(h,(p*q).T,order=1);np.save('tr.npy',np.c_[xy[:,1],xy[:,0],z]);print('trail',len(p),pk)
