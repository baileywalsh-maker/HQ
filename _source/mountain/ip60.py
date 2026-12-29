# 24 -> 60 pictures a second. python3 ip60.py in out
import cv2,numpy as np,subprocess,sys
a,b=sys.argv[1:3];c=cv2.VideoCapture(a);W,H=int(c.get(3)),int(c.get(4));F=[]
while True:
    k,f=c.read()
    if not k:break
    F.append(f)
P=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-','-an','-c:v','libx264','-crf','23','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',b],stdin=subprocess.PIPE)
d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setFinestScale(0);gy,gx=np.mgrid[0:H,0:W].astype(np.float32);ce=cv2.createCLAHE(3,(8,8));G=[ce.apply(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)) for f in F];last=-1
for n in range(int((len(F)-1)*2.5)+1):
    t=n/2.5;i=int(t+1e-6);u=t-i
    if u<.01 or i+1>=len(F):P.stdin.write(F[i].tobytes());continue
    if i!=last:f=d.calc(G[i],G[i+1],None);g=d.calc(G[i+1],G[i],None);last=i
    p=cv2.remap(F[i],gx-f[...,0]*u,gy-f[...,1]*u,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);q=cv2.remap(F[i+1],gx-g[...,0]*(1-u),gy-g[...,1]*(1-u),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    P.stdin.write(cv2.addWeighted(p,1-u,q,u,0).tobytes())
P.stdin.close();P.wait()
