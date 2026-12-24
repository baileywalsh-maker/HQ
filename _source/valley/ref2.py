s=open('ronin.py').read()
c=open('cloth.py').read()
# cloth half mask in place of the hard mask
i=s.index("    oni=lacquer('oni'");j=s.index("    ct=er+np.array([0,.055,-.115])")
a=c.index("    # ---- cloth face wrap");b=c.index("    # brow band:")
s=s[:i]+c[a:b]+s[j:]
# no hood: hair on the head, loose strands falling from under the hat
i=s.index("    hp=dens(V,[q for q in Fa if (head[q]&((hr[q][:,2]>er[2]+.016)");j=s.index("    # ---- black woven hat")
s=s[:i]+"""    hairm=plain('hair',(.008,.006,.005),.32)
    hz_=hr[:,2]-er[2];hy_=hr[:,1]-er[1];hm=head&(((hz_>.040)&(hy_>.012))|((hy_>.070)&(hz_>-.070)))
    hp=dens(V,[q for q in Fa if hm[q].all()]);v,f=shell(hp,.0075,.0055,1.0);tris2(smooth(v,f,4),f,'hairbase',hairm)
    hg=np.random.default_rng(11)
    for s_ in(-1,1):
        for k_ in range(130):
            x0=s_*hg.uniform(.058,.092);y0=hg.uniform(.004,.085);L_=hg.uniform(.11,.27);ph_=hg.uniform(0,6.28);fw=hg.uniform(-.030,.010);out=hg.uniform(.004,.050)
            pts=[hw(x0+s_*(out*t**1.4+.006*math.sin(t*7+ph_)),er[1]+y0+fw*t+.020*t*t,er[2]+.040-L_*t) for t in np.linspace(0,1,14)]
            tube(pts,hg.uniform(.00045,.0010),hairm,3)
"""+s[j:]
# a flat, smooth, rain-wet hat pulled low
i=s.index("    HR=.300;HH=.205");j=s.index("    he=D.objects.new('hat',None)")
s=s[:i]+"""    HR=.335;HH=.118;hz=lambda r:HH*max(0,1-r/HR)**1.08
    wet=plain('hatwet',(.010,.011,.013),.24,.35);hat=[lathe([(r,hz(r)) for r in np.linspace(.001,HR,48)],wet,seg=140),lathe([(r,hz(r)-.008) for r in np.linspace(.001,HR*.995,32)],drk,seg=140)]
    for a in np.linspace(0,2*np.pi,97)[:-1]:hat.append(tube([(r*math.cos(a),r*math.sin(a),hz(r)+.0012) for r in np.linspace(.03,HR,20)],.0016,wet,5))
    for r_ in(HR,HR*.985,.045):hat.append(tube([(r_*math.cos(a),r_*math.sin(a),hz(r_)-.001) for a in np.linspace(0,2*np.pi,140)],.0042 if r_==HR else .0022,wet,6))
    hat.append(lathe([(0,.028),(.010,.024),(.016,.012),(.026,-.008)],wet,(0,0,HH-.004),seg=24))
"""+s[j:]
for a_,b_ in(("top=hw(0,er[1]+.075,er[2]+.040)","top=hw(0,er[1]+.070,er[2]+.012)"),("Matrix.Rotation(math.radians(9),4,'X')","Matrix.Rotation(math.radians(7),4,'X')"),("filepath='/home/claude/ren/monk.blend'","filepath=os.environ.get('OUT','/home/claude/ren/monk.blend')"),("from lib import *","import os\nfrom lib import *")):
    assert a_ in s,a_;s=s.replace(a_,b_,1)
def sub(a_,b_):
    global s
    assert s.count(a_)==1,a_;s=s.replace(a_,b_)
# no face at all: flat black under the hat
sub("B.data.materials.append(D.materials['dark'])","B.data.materials.append(plain('void',(.0015,.0012,.0012),1.))")
sub("""    for s in 'LR':
        c=J('eye.'+s);lathe([(0,-.012),(.0085,-.0085),(.012,0),(.0085,.0085),(0,.012)],plain('eyeb',(.02,.015,.012),.15),tuple(c),seg=24)
""","")
# the cape gets its own material so it can be rendered on its own layer
sub("CP=obj('cape',mesh('cape',v2[:,:3],f2.astype(np.int32)),cape,smooth=True)","capefly=cape.copy();capefly.name='capefly';CP=obj('cape',mesh('cape',v2[:,:3],f2.astype(np.int32)),capefly,smooth=True)")
open('ronin_final.py','w').write(s)
