# in-between frames by optical flow, a glint running down the edge, light grain -> art/film/sword.mp4
import cv2,numpy as np,glob,subprocess,re
F={int(re.findall(r'_(\d+)\.png',f)[0]):cv2.imread(f) for f in glob.glob('/tmp/ft/swf/s_*.png')};K=sorted(F);O={}
d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);gy,gx=np.mgrid[0:540,0:960].astype(np.float32)
for a,b in zip(K,K[1:]):
    O[a]=F[a]
    if b-a>1:
        A,B=[cv2.cvtColor(F[k],cv2.COLOR_BGR2GRAY) for k in(a,b)];f=d.calc(A,B,None);g=d.calc(B,A,None)
        for k in range(a+1,b):
            u=(k-a)/(b-a);p=cv2.remap(F[a],gx-f[...,0]*u,gy-f[...,1]*u,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);q=cv2.remap(F[b],gx-g[...,0]*(1-u),gy-g[...,1]*(1-u),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);O[k]=cv2.addWeighted(p,1-u,q,u,0)
O[53]=F[53];N=66;r=np.random.default_rng(1)
P=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1280x720','-r','24','-i','-','-an','-c:v','libx264','-crf','25','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart','/home/claude/hq/art/film/sword.mp4'],stdin=subprocess.PIPE)
for k in range(N):
    im=O[min(k,53)]
    if k>53:im=cv2.warpAffine(im,cv2.getRotationMatrix2D((450,280),0,1+.0011*(k-53)),(960,540),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    im=cv2.resize(im,(1280,720),interpolation=cv2.INTER_LANCZOS4)
    if 45<=k<62:
        u=(k-45)/16;x,y=(285+(603-285)*u)*4/3,(216+(343-216)*u)*4/3;e=np.sin(np.pi*min(1,u*1.02))**.7;Y,X=np.mgrid[0:720,0:1280].astype(np.float32);dx,dy=X-x,Y-y;an=np.arctan2(343-216,603-285);l=dx*np.cos(an)+dy*np.sin(an);w=-dx*np.sin(an)+dy*np.cos(an)
        g=np.exp(-(l/70)**2-(w/3.2)**2)*1.1+np.exp(-(dx/2.6)**2-(np.abs(dy)/46)**1.3)*.8+np.exp(-(dx*dx+dy*dy)/60**2)*.32+np.exp(-(dx*dx+dy*dy)/8**2)
        im=np.clip(im+(g*e)[...,None]*np.array([235,240,255]),0,255).astype(np.uint8)
    gr=cv2.resize(r.normal(0,2.0,(360,640)).astype(np.float32),(1280,720));im=np.clip(im+gr[...,None],0,255).astype(np.uint8);P.stdin.write(im.tobytes())
P.stdin.close();P.wait()
