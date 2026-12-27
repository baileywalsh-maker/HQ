"""mist, glow and grain on every frame (post.go), then one mp4 per layout. An autumn render also gives spring and summer: the same frames repainted
with HQ's own season rule (SEAGL in index.html, keep the two the same)."""
import sys,glob,os,re,subprocess,numpy as np;import post
from PIL import Image
lay,W,H=sys.argv[1],sys.argv[2],sys.argv[3];n=0
SE=os.environ.get('SEASON') or re.search(r'^SEASON=(\w+)',open('go.txt').read(),re.M).group(1);LT=os.environ.get('LIGHT') or (re.search(r'^LIGHT=(\w+)',open('go.txt').read(),re.M) or [0,'night'])[1];L=[SE]+(['spring','summer'] if SE=='autumn' else [])
os.makedirs('done',exist_ok=True)
for s in L:os.makedirs('d_'+s,exist_ok=True)
MI=np.linalg.inv(np.array([[222,55,33],[110,200,85],[60,70,215]],np.float32)/255).astype(np.float32)
def st(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def mix(a,b,t):return np.asarray(a,np.float32)*(1-t[...,None])+np.asarray(b,np.float32)*t[...,None]
def sea(a,m,U):
    mx=a.max(2)+1e-4;sat=1-a.min(2)/mx;q=np.clip(a[...,1]/(a[...,0]+.001),0,1.4);lt=mix((1,1,1),(.80,.90,1.30),st(0,.35,a[...,2]/mx)*.55)
    if U==1:mp,gr,gk=mix((.93,.47,.60),(1,.86,.90),st(.14,.62,q)),mix((.24,.42,.10),(.62,.76,.28),st(.62,1.02,q)),mix((.38,.56,.13),(.78,.88,.36),st(.45,.95,q))
    else:mp,gr,gk=mix((.13,.27,.06),(.50,.68,.17),st(.10,.66,q)),mix((.15,.32,.07),(.46,.60,.17),st(.62,1.02,q)),mix((.17,.36,.07),(.52,.70,.20),st(.45,.95,q))
    # lamplight is baked into the film (HQ adds it after): lit stone and lit lanterns keep their own colour, and lamp-warmed ground only half turns
    keep=1-np.clip(st(.40,.68,mx)*.95+st(.55,.90,1-a[...,2]/mx)*st(.24,.5,mx)*.5,0,1)
    if LT!='night':keep=1-st(.78,.95,mx)*st(.25,.5,1-a[...,2]/mx)
    k1=m[...,0]*st(.12,.40,sat);k2=m[...,1]*.86*keep;k3=m[...,2]*st(.10,.35,sat)*keep;l1=(mx**(.80 if U==1 else .95)*(1.08 if U==1 else 1.02))[...,None];lg=(mx*(1.10 if U==1 else .98))[...,None]
    o=a*(1-k1[...,None])+mp*lt*l1*k1[...,None];g=(k2*(1-k1))[...,None];o=o*(1-g)+gr*lt*lg*g;g=k3[...,None];return np.clip(o*(1-g)+gk*lt*lg*1.05*g,0,1)
for f in sorted(glob.glob(f'fr/{lay}_[0-9][0-9][0-9][0-9].png')):
    i=f[-8:-4];os.replace(f,f'fr/{lay}{i}_x_{LT}.png');m=f'fr/{lay}_{i}_mask.png';os.replace(m,f'fr/{lay}{i}_x_mask.png');im=post.go(f'fr/{lay}{i}','x',LT).convert('RGB');im.save(f'done/{lay}_{n:04d}.png');im.save(f'd_{SE}/{lay}_{n:04d}.png')
    if len(L)>1:
        a=np.asarray(im,np.float32)/255;k=np.asarray(Image.open(f'fr/{lay}_{i}_season.png').convert('RGB').resize(im.size,Image.BICUBIC),np.float32)/255;k=np.clip(k@MI,0,1);k[k.sum(2)<.06]=0
        for U,s in((1,'spring'),(2,'summer')):Image.fromarray((sea(a,k,U)*255+.5).astype('uint8')).save(f'd_{s}/{lay}_{n:04d}.png')
    n+=1
print(lay,n,'frames',L,flush=True);os.makedirs('out',exist_ok=True)
for s in L:
    o=('open' if s=='winter' else s) if LT=='night' else s+'_'+LT
    subprocess.run(f'ffmpeg -y -loglevel error -framerate 24 -i d_{s}/{lay}_%04d.png -vf "scale={W}:{H}:flags=lanczos,format=yuv420p" -c:v libx264 -preset veryslow -crf 21 -profile:v high -movflags +faststart -colorspace bt709 -color_primaries bt709 -color_trc bt709 out/{o}_{lay}.mp4',shell=True,check=True)
