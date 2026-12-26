"""the two rooms: hq_paper (where the paper wall is), and the garden's shadows that move on it"""
import math,random,numpy as np,cairocffi as C
from PIL import Image,ImageFilter
OUT='/home/claude/hq/art/x/'
m=np.asarray(Image.open('f/v_hq_mask.png').convert('RGB').resize((960,540)),np.float32)/255;l=np.asarray(Image.open('f/v_hq_lamps.png').convert('L').resize((960,540),Image.LANCZOS),np.float32)/255;d=np.asarray(Image.open(OUT+'hq_day.webp').convert('L').resize((960,540),Image.LANCZOS),np.float32)/255
z=m[...,0];print('depth paper',z[60,300],z[200,60],'sword',z[178,200],z[178,500],'stand',z[230,323],'table',z[280,500],'right wall',z[150,935])
yy,xx=np.mgrid[0:540,0:960];pz=np.median(z[40:140,250:800]);reg=(z>z[178,500]+.35*(pz-z[178,500]))&(xx<905)&(yy<338)
lum=np.clip((np.maximum(l,d*1.2)-.05)/.10,0,1);a=reg*lum;a=np.asarray(Image.fromarray((a*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.7)))
im=Image.new('RGBA',(960,540),(0,0,0,0));im.putalpha(Image.fromarray(a));im.save(OUT+'hq_paper.webp',quality=80);im.split()[3].save('/tmp/pp.png')
def surf(w,h):
    s=C.ImageSurface(C.FORMAT_ARGB32,w,h);c=C.Context(s);c.set_source_rgba(0,0,0,1);return s,c
def out(s,n,b):
    w,h=s.get_width(),s.get_height();a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(h,w,4)[...,3];p=Image.fromarray(a).filter(ImageFilter.GaussianBlur(b));i=Image.new('RGBA',(w,h),(0,0,0,0));i.putalpha(p);i.save(OUT+n+'.webp',quality=78)
def leaf(c,x,y,a,L,w):
    c.save();c.translate(x,y);c.rotate(a);c.move_to(0,0);c.curve_to(L*.25,-w,L*.6,-w*.8,L,0);c.curve_to(L*.6,w*.5,L*.25,w*.8,0,0);c.fill();c.restore()
R=random.Random(4);s,c=surf(500,640)
for x0,x1,w in((120,170,13),(235,205,9),(330,400,15),(430,440,7)):
    N=9;c.set_line_cap(1)
    P=[(x0+(x1-x0)*(i/N)**1.5,640-640*i/N) for i in range(N+1)]
    for i in range(N):
        c.set_line_width(w*(1-.5*i/N));c.move_to(*P[i]);c.line_to(*P[i+1]);c.stroke();c.set_line_width(w*(1-.5*i/N)+4);c.move_to(P[i+1][0]-1,P[i+1][1]);c.line_to(P[i+1][0]+1,P[i+1][1]);c.stroke()
        if i>1:
            for sd in(-1,1):
                if R.random()<.75:
                    a=-math.pi/2+sd*R.uniform(.7,1.15);L=R.uniform(45,95);x,y=P[i];ex,ey=x+math.cos(a)*L,y+math.sin(a)*L;c.set_line_width(2.2);c.move_to(x,y);c.line_to(ex,ey);c.stroke()
                    for k in range(R.randint(4,6)):leaf(c,x+(ex-x)*R.uniform(.55,1),y+(ey-y)*R.uniform(.55,1),(0.5 if sd>0 else math.pi-.5)+R.uniform(-.55,.6),R.uniform(48,86),R.uniform(4.5,7.5))
out(s,'sh_bamboo',2.6)
def branch(leafy,seed):
    R=random.Random(seed);s,c=surf(700,420)
    def go(x,y,a,L,w,d):
        c.set_line_cap(1);n=7
        for i in range(n):
            a+=R.uniform(-.17,.17)+.02;nx,ny=x+math.cos(a)*L/n,y+math.sin(a)*L/n;c.set_line_width(max(1.3,w*(1-.55*i/n)));c.move_to(x,y);c.line_to(nx,ny);c.stroke();x,y=nx,ny
            if d<4 and i>0 and R.random()<(.62 if d<3 else .5):go(x,y,a+R.choice((-1,1))*R.uniform(.45,.95),L*R.uniform(.38,.6),w*.5,d+1)
            if leafy and d>=2 and R.random()<.6:
                b=R.uniform(0,6.28);q=R.uniform(9,17)
                for k in range(5):leaf(c,x,y,b+(k-2)*.62,q*(1.25-.22*abs(k-2)),q*.17)
    go(-10,40,.22,560,14,0);go(-10,-10,.42,380,9,1);out(s,'sh_branch' if leafy else 'sh_twig',2.4)
branch(1,11);branch(0,11)
S=Image.new('RGB',(1500,640),(214,190,160));x=0
for n in('sh_bamboo','sh_branch','sh_twig'):
    i=Image.open(OUT+n+'.webp');i=i.resize((int(i.width*.7),int(i.height*.7)));S.paste((70,40,25),(x,0),i.split()[3]);x+=i.width+10
S.paste(Image.open('/tmp/pp.png').resize((480,270)).convert('RGB'),(0,370));S.save('/tmp/q.png')
# no picture ends in a hard line
for n in('sh_bamboo','sh_branch','sh_twig'):
    i=Image.open(OUT+n+'.webp').convert('RGBA');a=np.asarray(i.split()[3],np.float32);h,w=a.shape;y=np.arange(h)[:,None];x=np.arange(w)[None]
    a=a*(np.clip(y/60,0,1)*np.clip((w-1-x)/40,0,1)*np.clip(x/30,0,1) if n=='sh_bamboo' else np.clip((h-1-y)/90,0,1)*np.clip((w-1-x)/40,0,1));i.putalpha(Image.fromarray(a.astype('uint8')));i.save(OUT+n+'.webp',quality=78)
