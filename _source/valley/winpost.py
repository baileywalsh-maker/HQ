"""winter pictures: fw/ -> art/x/win/. python winpost.py wide tall habits today goals settings library journal"""
import sys,os,subprocess,numpy as np
from PIL import Image,ImageFilter,ImageOps
import post,move
OUT='/home/claude/hq/art/x/win';os.makedirs(OUT,exist_ok=True);rd=lambda f:Image.open(f).convert('RGB')
def noise(h,w,s,seed=2):
    r=np.random.default_rng(seed);return np.asarray(Image.fromarray((r.random((max(2,h//s),max(2,w//s)))*255).astype('uint8')).resize((w,h),Image.BICUBIC),np.float32)/255
for k in sys.argv[1:]:
    big=k in('wide','tall')
    if not os.path.exists(f'fw/v_{k}_mask.png'):subprocess.run([sys.executable,'exr2mask.py',f'fw/v_{k}_mask.exr'],check=True)
    if big:rd(f'fw/v_{k}_mask.png').save(f'{OUT}/{k}_mask.png',optimize=True)
    for v in('day','night','lamps','gold','over'):
        if not os.path.exists(f'fw/v_{k}_{v}.png'):continue
        im=post.go('fw/v',k,v);im=ImageOps.mirror(im) if k=='library' else im
        if k!='habits' and not big and im.size!=(1440,810):im=im.resize((1440,810),Image.LANCZOS)
        im.save(f'{OUT}/{k}_{v}.webp',quality=85,method=6)
    a=Image.open(f'fw/v_{k}_snow.png').convert('L')
    if big:a.resize((a.width//2,a.height//2),Image.LANCZOS).save(f'{OUT}/{k}_snow.webp',quality=80,method=6)
    else:
        a=a.resize((800,450),Image.LANCZOS);wa=np.asarray(rd(f'fw/v_{k}_mask.png').split()[2].resize((800,450)),np.float32)/255
        u=np.asarray(a,np.float32)/255*(1-wa)+noise(450,800,2)*.16+noise(450,800,7)*.10-.13;t=np.clip((u-.16)/.62,0,1);t=t*t*(3-2*t);im=Image.new('RGBA',(800,450),(255,255,255,0));im.putalpha(Image.fromarray((t*255).astype('uint8')));im=ImageOps.mirror(im) if k=='library' else im;im.save(f'{OUT}/{k}_snow.webp',quality=70,method=6)
    f=f'fw/v_{k}_motion.exr'
    if os.path.exists(f):
        im=Image.fromarray((move.make(*move.load(f))*255+.5).astype('uint8'));im=ImageOps.mirror(im) if k=='library' else im;im.save(f'{OUT}/{k}_move.webp',lossless=True,method=6)
    print(k,'done')
