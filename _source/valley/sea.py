"""f/v_<k>_season.png -> <k>_sea.webp: R maple and red flowers, G grass, B ginkgo and red shrubs. The colours are unmixed back into three clean amounts."""
import sys,numpy as np
from PIL import Image,ImageOps
OUT='/home/claude/hq/art/x/';M=np.array([[222,55,33],[110,200,85],[60,70,215]],np.float32)/255
if len(sys.argv)>2 and sys.argv[1]=='-m':pass
for k in sys.argv[1:]:
    a=np.asarray(Image.open(f'f/v_{k}_season.png').convert('RGB'),np.float32)/255
    if '-p' in sys.argv:print(k,[tuple((a.reshape(-1,3)[i]*255).astype(int)) for i in np.argsort(-a.reshape(-1,3)[:,2])[:3]])
    r=np.clip(a@np.linalg.inv(M),0,1);r[r.sum(2)<.06]=0;im=Image.fromarray((r*255+.5).astype('uint8'))
    if k=='library':im=ImageOps.mirror(im)
    im.save(OUT+k+'_sea.webp',quality=82,method=6);print(k,im.size,r.reshape(-1,3).mean(0).round(3))
