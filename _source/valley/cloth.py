s=open('ronin.py').read()
i=s.index("    oni=lacquer('oni'");j=s.index("    ct=er+np.array([0,.055,-.115])")
s=s[:i]+"""    # ---- cloth face wrap: over the nose, falling in folds into the cowl
    NC,MC=241,120;tc=np.linspace(-1.55,1.55,NC);sg_=np.linspace(0,1,MC);T,Sg=np.meshgrid(tc,sg_);at=np.abs(T);au=np.abs(T*.092)
    top_=.0600+.0050*np.exp(-(T/.17)**2)+.010*sm(.45,1.2,at);bot=-.088;vv=bot+(top_-bot)*Sg
    R_=Rf(np.stack([np.clip(vv,-.050,.070).ravel(),np.clip(T,-1.36,1.36).ravel()],1)).reshape(T.shape)
    nose_=.0145*sm(.066,.030,vv)*sm(-.004,.022,vv)*np.clip(1-(au/(.008+.016*sm(.060,.015,vv)))**2,0,1)
    drop=top_-vv;fold=.0030*np.abs(np.sin(drop*150+2.6*np.cos(T*1.7)+.5*np.sin(T*5)))**.6+.0016*np.abs(np.sin(drop*310+T*9+2*np.sin(T*3)))**.7
    R_=R_+.0050+nose_+fold*sm(.004,.020,drop)+.0022*np.clip(1-np.abs(drop-.004)/.004,0,1)+.016*sm(-.030,-.088,vv)
    pc=np.stack([R_*np.sin(T),ya-R_*np.cos(T),mz+vv],-1);vc=np.array([hw(*q_) for q_ in pc.reshape(-1,3)]);id_=np.arange(NC*MC).reshape(MC,NC);qc=np.stack([id_[:-1,:-1],id_[:-1,1:],id_[1:,1:],id_[1:,:-1]],-1).reshape(-1,4).astype(np.int32)
    fin(obj('facecloth',mesh('facecloth',vc,qc),cape,smooth=True),.0022,1)
    # brow band: a clean, slightly angry lower edge gives the eyes one narrow slit
    vb=.0825+.0070*sm(.002,.035,au)-.004*sm(.6,1.3,at);vt_=.128;vv=vb+(vt_-vb)*Sg
    R2=Rf(np.stack([np.clip(vv,-.050,.070).ravel(),np.clip(T,-1.36,1.36).ravel()],1)).reshape(T.shape)+.0150+.0018*np.abs(np.sin((vv-vb)*260+np.sin(T*3)))**.6+.0020*np.clip(1-np.abs(vv-vb-.004)/.004,0,1)-.012*sm(.100,.128,vv)
    pb=np.stack([R2*np.sin(T),ya-R2*np.cos(T),mz+vv],-1);fin(obj('browcloth',mesh('browcloth',np.array([hw(*q_) for q_ in pb.reshape(-1,3)]),qc),cape,smooth=True),.0022,1)
    face_=plain('face',(.085,.042,.026),.62);B.data.materials.append(face_);z0=hw(0,er[1],er[2]-.02)[2];z1=hw(0,er[1],er[2]+.022)[2];yf=hw(0,er[1]+.035,er[2])[1]
    for p_ in B.data.polygons:
        c_=p_.center
        if p_.material_index==1 and z0<c_.z<z1 and c_.y<yf and abs(c_.x)<.065:p_.material_index=2
    for sx in(-1,1): # eyes with a small catch of light
        lathe([(0,-.0095),(.0068,-.0068),(.0095,0),(.0068,.0068),(0,.0095)],plain('iris',(.014,.008,.005),.06),hw(sx*.0315,er[1]-.0075,mz+.0728),seg=28)
        g_=plain('glint',(.5,.5,.5),.2);q_=[x for x in g_.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0];q_.inputs['Emission Color'].default_value=(.9,.75,.6,1);q_.inputs['Emission Strength'].default_value=.9
        lathe([(0,-.0012),(.0012,0),(0,.0012)],g_,hw(sx*.0315-.0028,er[1]-.0170,mz+.0748),seg=12)
"""+s[j:]
for a,b in(("top=hw(0,er[1]+.075,er[2]+.040)","top=hw(0,er[1]+.078,er[2]+.050)"),("Matrix.Rotation(math.radians(9),4,'X')","Matrix.Rotation(math.radians(6),4,'X')"),("filepath='/home/claude/ren/monk.blend'","filepath=os.environ.get('OUT','/home/claude/ren/monk.blend')"),("from lib import *","import os\nfrom lib import *")):
    assert a in s,a;s=s.replace(a,b,1)
open('ronin2.py','w').write(s)
