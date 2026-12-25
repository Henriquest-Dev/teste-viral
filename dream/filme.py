# executa: python3 filme.py cena.blend modo pasta parte partes [cenas] [w h spp]   modo: key | pos | dyn
import sys,os,json,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from corpo import *
from cenas import *
import mao,bmesh
from mathutils import Quaternion
blend,mode,out,part,parts,which=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),sys.argv[6];w,h,spp=[int(a) for a in sys.argv[7:10]];os.makedirs(out,exist_ok=True)
SCN=os.path.basename(blend)[:-6];bpy.ops.wm.open_mainfile(filepath=blend);S=bpy.context.scene;S.render.use_persistent_data=True;S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=100;S.cycles.samples=spp;S.cycles.use_denoising=True;S.cycles.adaptive_threshold=.04;S.render.use_motion_blur=False
S.render.threads_mode='FIXED';S.render.threads=int(os.environ.get('TH','4'))
C=S.camera;C.data.dof.use_dof=False;C.data.clip_start=.02;static=list(S.objects);SS=set(static)
def setcam(sh,t):
    p,q,r,l=cam(sh,t);C.location=p;d=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_matrix()@Matrix.Rotation(r,3,'Z');C.rotation_euler=d.to_euler();C.data.lens=l;bpy.context.view_layer.update();return p,np.array(d),l
hero=[o for o in static if o.get('hero')]
NOHERO='BCDEK'
def hide(sh):
    for o in hero:
        v=sh in(NOHERO if SCN=='sala' else 'EHIJ')
        if o.hide_render!=v:o.hide_render=v
# ---------- animação ----------
class Dyn:
    def __init__(s):s.cache={};s.live=[];s.caps=[]
    def clear(s):
        for o in s.live:
            d=o.data;bpy.data.objects.remove(o,do_unlink=True)
            if d is not None and d.users==0:(bpy.data.meshes if isinstance(d,bpy.types.Mesh) else bpy.data.curves).remove(d)
        s.live=[];s.caps=[]
    def hand(s,key,f,M,sleeve_=None,child=False,mirror=False,sc=1.):
        if key not in s.cache:
            H=f();sk,nl=s.skin(child);a=handobj(H,sk,nl);L=[a]+list(a.children)
            if sleeve_:L.append(sleeve(s.shirt(),parent=a,**sleeve_))
            s.cache[key]=(H,L)
            for o in L:o.visible_camera=True
        H,L=s.cache[key]
        for o in L:o.hide_render=False
        X=M@Matrix.Diagonal((-sc if mirror else sc,sc,sc,1));L[0].matrix_world=X;s.used.append(key);R=mao.RAD
        for i,(P,_) in enumerate(H['J']):
            for j in range(3):s.cap(X,P[j],P[j+1],R[i][j]*sc)
        for a,b in zip(H['T'],H['T'][1:]):s.cap(X,a,b,.011*sc)
        s.cap(X,(0,.06,-.004),(0,.02,-.004),.030*sc);s.cap(X,(0,0,0),(0,-.3,0),.034*sc);return L[0]
    def cap(s,X,a,b,r):s.caps.append((list(X@Vector(a)),list(X@Vector(b)),r,r))
    def skin(s,child):
        n='pc' if child else 'pa'
        if n not in s.cache:s.cache[n]=(skinmat(n,(.40,.21,.115) if child else (.36,.185,.105),.55 if child else .42),nailmat(.5 if child else .38))
        return s.cache[n]
    def shirt(s):
        if 'sh' not in s.cache:
            m=mat('camisaP',(.30,.28,.23),.92,sheen=.3);t=NT(m);v=t.co();t.out(col=t.mix(t.ramp(t.noise(v,13,7,.7),[(.42,(0,0,0)),(.66,(.85,)*3)]),(.33,.31,.26),(.10,.07,.04)),nrm=t.bump(t.noise(v,420,3),.5,.0012));s.cache['sh']=m
        return s.cache['sh']
    def begin(s):
        s.clear();s.used=[]
        for k,v in s.cache.items():
            if isinstance(v,tuple) and isinstance(v[1],list):
                for o in v[1]:o.hide_render=True
D=Dyn()
def keep(o):
    if not o.users_collection:S.collection.objects.link(o)
    D.live.append(o);return o
TZ=.43
def M_(name):return bpy.data.materials[name]
BP=smoothprof([(0,.006),(.030,.0),(.0385,.003),(.0405,.012),(.0405,.165),(.0385,.185),(.028,.205),(.0165,.222),(.0145,.24),(.0142,.275),(.0165,.277),(.0165,.287),(.0145,.289)],5) if 1 else 0
IN=[(max(r-.0028,0),min(z+(.004 if z<.02 else 0),.287)) for r,z in BP]
def liquid(prof,M,vol_level,mat_,name):
    # corta o interior do recipiente por um plano horizontal: o líquido fica sempre nivelado
    o=lathe(name,[(max(r-.0004,0),z) for r,z in prof],mat_,n=64);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.transform(bm,matrix=M,verts=bm.verts);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);zs=[v.co.z for v in bm.verts]
    # volume constante: procura a altura do plano
    P=np.array([v.co[:] for v in bm.verts]);r=np.random.default_rng(1);pr=np.array([(q[0],q[1]) for q in prof]);zz=r.uniform(pr[0,1],pr[-1,1],6000);R0=np.interp(zz,pr[:,1],pr[:,0]);u=r.random(6000);an=r.random(6000)*6.283;rr=np.sqrt(u)*R0.max();ok=rr<R0;Q=np.stack([rr*np.cos(an),rr*np.sin(an),zz,np.ones(6000)],1)[ok];z0=Q[:,2];W=(np.array(M)@Q.T)[2];n=int((z0<vol_level).sum());lvl=np.sort(W)[max(1,min(n,len(W)-1))]
    g=bm.verts[:]+bm.edges[:]+bm.faces[:];e=bmesh.ops.bisect_plane(bm,geom=g,plane_co=(0,0,lvl),plane_no=(0,0,1),clear_outer=True);ed=[x for x in e['geom_cut'] if isinstance(x,bmesh.types.BMEdge)]
    if ed:bmesh.ops.edgeloop_fill(bm,edges=ed,use_smooth=False)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return keep(o)
def bottle(M,lvl):
    for o in(lathe('g',BP+IN[::-1],M_('cristal')),lathe('r',[(.0408,.05),(.0408,.14)],M_('rotulo'))):o.matrix_world=M@Matrix.Rotation(.5,4,'Z');keep(o)
    liquid([p for p in IN if p[1]<.285],M,lvl,M_('whisky'),'lq');D.cap(M,(0,0,.02),(0,0,.17),.04);D.cap(M,(0,0,.2),(0,0,.28),.017)
GI=[(0,.0162),(.030,.0170),(.0338,.0205),(.0362,.05),(.0379,.090)]
def tumbler(M,lvl,ice=True):
    r=.041;ht=.092;fac=lambda a,z:1+(.018*math.cos(a*10) if .012<z<.05 else 0);P=[(0,0),(.034,0),(.0365,.003),(.038,.014),(.040,.05),(r,ht-.002),(r-.001,ht),(r-.0022,ht),(r-.003,ht-.002),(.0365,.05),(.034,.021),(.030,.017),(0,.016)]
    keep(lathe('c',P,M_('cristal'),n=90,shape=fac)).matrix_world=M
    if lvl>.018:liquid(GI,M,lvl,M_('whisky'),'lc')
    if ice:
        for p,q in(((-.010,-.008,max(.029,lvl-.006)),(.3,.2,.5)),((.013,.012,max(.031,lvl-.002)),(.1,.6,1.2))):o=keep(box('ge',(.024,.024,.022),(0,0,0),M_('gelo'),.004));o.matrix_world=M@Matrix.Translation(p)@Matrix.Rotation(q[2],4,'Z')@Matrix.Rotation(q[0],4,'X')
    D.cap(M,(0,0,.03),(0,0,.06),.04)
def lerpM(a,b,u):
    la,ra,_=a.decompose();lb,rb,_=b.decompose();return Matrix.Translation(la.lerp(lb,u))@ra.slerp(rb,u).to_matrix().to_4x4()
def path_(t,pts):
    if t<=pts[0][0]:return pts[0][1]
    for (a,x),(b,y) in zip(pts,pts[1:]):
        if t<=b:u=(t-a)/(b-a);return lerpM(x,y,u*u*(3-2*u))
    return pts[-1][1]
RB=.0412;CY,CZ=.082,-.0175-RB
GRIP=None
def gripf(op):
    # op: 0 fechada na garrafa, 1 aberta
    def f():
        g=mao.grasp(RB,CY,CZ);o=[(.15,.45,.25),(.10,.42,.25),(.12,.45,.25),(.2,.5,.3)];fl=[[a*(1-op)+b*op for a,b in zip(x,y)] for x,y in zip(g,o)];tip=np.array((-.030,CY-.018,CZ-.050))*(1-op)+np.array((-.055,CY-.035,CZ-.062))*op;return mao.build(fl,dict(tip=tuple(tip),mc=(-.036,.040,-.038),bend=(-.6,-1,-.2)))
    return f
# mão -> garrafa: eixo x da mão = -eixo da garrafa
def gripM(zc,phi):return Matrix.Translation((0,0,zc))@Matrix.Rotation(phi,4,'Z')@Matrix(((0,0,1,0),(0,1,0,0),(-1,0,0,0),(0,0,0,1)))@Matrix.Translation((0,-CY,-CZ))
RX=lambda a:Matrix.Rotation(a,4,'X');RY=lambda a:Matrix.Rotation(a,4,'Y');RZ=lambda a:Matrix.Rotation(a,4,'Z');TT=lambda *p:Matrix.Translation(p)
def shotB(t):
    B0=TT(-.10,1.06,TZ);lift=TT(.02,.98,TZ+.10)@RY(-.15);GX,GY=.075,.90
    def pour(a):
        m=RY(-a)@Vector((-.012,0,.287));return TT(GX+.006-m.x,GY-m.y,TZ+.135-m.z)@RY(-a)
    M=path_(t,[(0,B0),(1.35,B0),(2.15,lift),(2.75,pour(1.55)),(3.1,pour(1.82)),(4.5,pour(1.98)),(4.95,pour(1.45)),(5.7,TT(.16,.98,TZ+.04)@RY(-.15))]);rl=float(K(t,[(1.5,0),(2.7,1),(4.9,1),(5.6,.3)]));G=gripM(.125,.42-.98*rl);op=float(K(t,[(0,1),(.95,1),(1.3,0)]));op=round(op*6)/6;H=M@G
    if t<1.35:u=float(K(t,[(0,1),(1.0,0)]));H=TT(.16*u+.018*op,-.30*u-.012*op,-.05*u+.05*math.sin(u*3.1))@H
    H=H@RX(.02*nz(t,7,2));D.hand(('b',op),gripf(op),H,dict(seed=1,y1=-.85,r1=.072))
    fl=float(K(t,[(3.0,0),(4.62,1)]));bottle(M,.088-.028*fl);lv=.0162+.036*fl;tumbler(TT(GX,GY,TZ),lv)
    on=3.02<t<4.62
    if on:
        a=M@Vector((0,0,.288));ax_=(M.to_3x3()@Vector((0,0,1))).normalized();dn=Vector((0,0,-1));dn=(dn-ax_*dn.dot(ax_)).normalized();a=a+dn*.0135;z1=TZ+lv;g0=min(1,(t-3.02)/.10);st=[]
        for i in range(17):
            u=i/16;z=a.z+(z1-a.z)*u
            if u>g0+.01:break
            st.append((Vector((a.x-.004*math.sqrt(u)-.002*u+.0006*math.sin(u*9+t*40),a.y+.0005*math.sin(u*11+t*33),z)),(.0036-.0014*u**.5)*(1+.12*math.sin(u*21-t*60))*(min(1,(4.62-t)/.15))))
        if len(st)>1:keep(tube('fio',[st],M_('whisky'),6))
    return (.35,3.2,1.9),.55,.55
def camM(p,R):M=Matrix(R.tolist()).to_4x4();M.translation=Vector(p);return M
def shotC(t):
    p,R,l=setcam('C',t);X=camM(p,R)
    loc=lambda x,y,z,a,b:TT(x,y,z)@RX(-math.pi/2+math.pi/2)@RX(a)@RZ(b)
    # coordenadas da câmara: x direita, y cima, -z frente. Copo com eixo +y
    Z2Y=RX(-math.pi/2);u=lambda x,y,z,a:TT(x,y,z)@RX(a)@Z2Y
    start=X.inverted()@TT(.075,.90,TZ+.10)
    M=X@path_(t,[(0,u(.06,-.20,-.46,.15)),(.75,u(.028,-.135,-.235,.30)),(1.15,u(-.004,-.100,-.185,.75)),(1.7,u(-.012,-.060,-.175,1.30)),(2.35,u(-.012,-.055,-.170,1.50)),(2.8,u(.02,-.135,-.20,1.05))])
    lv=.052-.034*float(K(t,[(1.1,0),(2.4,1)]));tumbler(M,lv);G=gripM(.050,float(K(t,[(.3,.85),(1.6,.10)])));D.hand(('c',0),gripf(0),M@G,dict(seed=1,y1=-.6));return (0,3.8,1.7),.9,.0
def shotF(t):
    y=1.25+2.35*(t/BAR)**.95;ph=t*2*math.pi*.62+.5;sw=.10*math.sin(t*1.9+.4);P=walk(ph,.21,.15+.05*math.sin(t*2.3),sw,.18,.16,1.,1.)
    if t>.6: # mão a amparar-se na parede
        u=min(1,(t-.6)/.7)*(1 if t<3.3 else max(0,1-(t-3.3)/.6));s_=P['shoL'];wl=np.array((-.545,.34,1.20));e=s_+(wl-s_)*.5+np.array((-.02,-.03,-.10));P['elbL']=P['elbL']*(1-u)+e*u;P['wriL']=P['wriL']*(1-u)+wl*u;P['finL']=P['finL']*(1-u)+(wl+np.array((-.015,.03,.12)))*u
    o,c=figure(P,seed=3);o.location=(0,y,0);keep(o)
    for a,b,ra,rb in c:D.caps.append(((np.array(a)+(0,y,0)).tolist(),(np.array(b)+(0,y,0)).tolist(),ra,rb))
    return (0,5.35,2.35),.35,.80
def rimpose():return mao.build([(.10,.62,.55),(.08,.62,.55),(.10,.62,.55),(.14,.62,.55)],dict(tip=(-.080,.070,-.022),bend=(-.4,-1,.3)))
VT=0.
def jacto(t,q,s0,s1,vo):
    """líquido: superfície implícita ao longo do arco, rasgada por ruído que desce com o jacto"""
    from skimage.measure import marching_cubes
    ns,nx=230,46;W=.040;s=np.linspace(0,1,ns);x=np.linspace(-W,W,nx);G,Xx,Yy=np.meshgrid(s,x,x,indexing='ij');G,Xx,Yy=[v.astype(np.float32) for v in(G,Xx,Yy)]
    r=np.random.default_rng(5);N=np.zeros_like(G);tot=0
    for o,(fs,fx,n) in enumerate(((14,110,8),(20,210,10),(50,420,10))):
        am=.62**o;tot+=am
        for _ in range(n):
            k=r.normal(0,1,3);N+=am/math.sqrt(n/2)*np.sin(k[0]*fs*(G-t*(3.1+.25*o))+k[1]*fx*Xx+k[2]*fx*Yy+r.random()*6.28,dtype=np.float32)
    R=.0080+.0135*G+.004*np.sin(G*7-t*15);f=1-np.sqrt((Xx/R)**2+(Yy/(R*.7))**2)+1.15*N/tot*(.55+.7*G)-.16
    f=np.minimum(f,(q*3.2-G)*14);f=np.minimum(f,(G-(q-1)*4.5)*14);f=np.minimum(f,(W*.94-np.maximum(abs(Xx),abs(Yy)))*150)
    if f.max()<=0 or f.min()>=0:return
    V,F,_,_=marching_cubes(-f,0.);u=V[:,0]/(ns-1);a=np.interp(V[:,1],np.arange(nx),x);b=np.interp(V[:,2],np.arange(nx),x)
    d=np.array(s1-s0);e1=np.cross(d,(0,0,1));e1/=np.linalg.norm(e1);e2=np.cross(e1,d);e2/=np.linalg.norm(e2)
    P=np.array(s0)+u[:,None]*d+a[:,None]*e1+b[:,None]*e2;P[:,2]+=.050*np.sin(u*math.pi)
    me=bpy.data.meshes.new('v');me.from_pydata(P.tolist(),[],F.tolist());me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.materials.append(vo);keep(bpy.data.objects.new('v',me))
def shotG(t):
    hv=sum(math.exp(-((t-c)/.18)**2) for c in(2.05,3.35))
    for sx,k,d in((1,'gr',0),(-1,'gl',.18)):
        u=float(K(t,[(.95+d,1),(1.45+d,0)]))
        if u<1:
            rim=Vector((sx*.196,5.575,.446));yh=Vector((-sx*.86,.48,-.03)).normalized();zh=Vector((sx*.25,.12,.95));zh=(zh-yh*zh.dot(yh)).normalized();xh=yh.cross(zh);R=Matrix((xh,yh,zh)).transposed().to_4x4()
            M=TT(*(rim+Vector((sx*.12*u,-.34*u,.05*u+.10*math.sin(u*3.1)))+Vector((0,0,-.003*hv+.0012*math.sin(t*50)*hv))))@R@TT(0,-.092,0);D.hand((k,0),rimpose,M,dict(seed=2+sx),mirror=sx<0)
    p,R,l=setcam('G',t);X=camM(p,R)
    for c,dur in((2.0,.62),(3.30,.50)):
        if c<t<c+dur+.18:
            q=(t-c)/dur;s0=X@Vector((.0,-.150,-.13));s1=Vector((.010*math.sin(t*9),5.64,.292));vo=M_('vomito');jacto(t+VT,(t+VT-c)/dur,s0,s1,vo)
            r=np.random.default_rng(int(t*FPS));V=[]
            for i in range(26):
                a=r.random()*6.28;d=r.uniform(.02,.12);x=s1+Vector((math.cos(a)*d,math.sin(a)*d,r.uniform(.0,.10)));k=r.uniform(.0015,.005);keep(lathe('g',[(0,-k),(k*.87,-k*.5),(k,0),(k*.87,k*.5),(0,k)],vo,x,n=10))
    return (0,5.35,2.5),.28,.7
GP=None
def guavaobj(M):
    src=[o for o in static if o.name.startswith('goiaba')][0];o=keep(src.copy());o.matrix_world=M;keep_=o;o.data=src.data.copy();return o
def shotH(t):
    G=Vector((-.42,1.42,1.545));tw=float(K(t,[(1.75,0),(2.05,1),(2.3,-.5),(2.6,1.3)]));pl=float(K(t,[(2.3,0),(2.75,1)]));fre=t>2.78;p,R,l=setcam('H',t);X=camM(p,R)
    shake=.012*math.exp(-max(0,t-2.78)*3)*math.sin(max(0,t-2.78)*26) if fre else 0
    base=TT(*(G+Vector((.012*tw,-.030*pl,-.028*pl))))@RZ(tw*.9)
    hold=X@TT(.035,-.085,-.36)@Matrix(R.T.tolist()).to_4x4()@RZ(1.1)@RX(.5)
    M=base if not fre else lerpM(TT(*(G+Vector((.012,-.030,-.028))))@RZ(1.2),hold,float(K(t,[(2.78,0),(3.9,1)])))
    guavaobj(M@TT(0,0,-.036)@Matrix.Scale(1.12,4))
    # mão de criança: agarra por baixo e pela frente
    sc=.74;r=.036/sc;cy,cz=.088,-.0165-r;op=round(float(K(t,[(0,1),(1.35,1),(1.7,0)]))*5)/5
    def f():
        g=mao.grasp(r,cy,cz);o=[(.1,.4,.25),(.05,.36,.25),(.08,.4,.25),(.15,.45,.3)];fl=[[a*(1-op)+b*op for a,b in zip(x,y)] for x,y in zip(g,o)];tip=np.array((-.034,cy-.006,cz-.046))*(1-op)+np.array((-.062,cy-.03,cz-.05))*op;return mao.build(fl,dict(tip=tuple(tip),mc=(-.038,.042,-.036),bend=(-.6,-1,-.1)),child=True,vox=.0013,forearm=.80)
    yh=Vector((-.40,.62,.68)).normalized();zh=Vector((.72,-.28,.62));zh=(zh-yh*zh.dot(yh)).normalized();xh=yh.cross(zh);R1=Matrix((xh,yh,zh)).transposed().to_4x4();c=M.to_translation()
    y2=X.to_3x3()@Vector((-.35,.62,-.70));y2.normalize();z2=X.to_3x3()@Vector((.75,.25,.55));z2=(z2-y2*z2.dot(y2)).normalized();R2=Matrix((y2.cross(z2),y2,z2)).transposed().to_4x4()
    q=float(K(t,[(2.78,0),(3.9,1)]));Q=lerpM(R1,R2,q);u=float(K(t,[(.35,1),(1.45,0)]))
    if t>.35:D.hand(('h',op),f,TT(*(c+Vector((.12,-.42,-.40))*u+Vector((.02,-.02,-.02))*op))@Q@TT(0,-cy*sc,-cz*sc),None,child=True,sc=sc)
    return (-6,5.5,5.),.3,.0
def gz(x,y):return .10*noise.noise((x*.35,y*.35,1))+.03*noise.noise((x*1.7,y*1.7,4))
def ballobj(p,ax,a,r=1.):
    src=[o for o in static if o.name.startswith('bola') and o.type=='MESH'][0];o=keep(src.copy());o.data=src.data.copy();o.hide_render=False;o.matrix_world=TT(*p)@Matrix.Rotation(a,4,Vector(ax))@Matrix.Scale(r,4);D.caps.append((list(p),[p[0],p[1],p[2]+.001],.11*r,.11*r))
def shotE(t):
    y=2.4+(.5+7.0*(max(t-.1,0)/BAR)**1.05)*1.02+.55*math.sin(t*1.5);x=path(y)+.10*math.sin(t*2.1);b=abs(math.sin(t*4.1))*.13*math.exp(-(t%1.55)*1.0);ballobj((x,y,gz(x,y)+.108+b),(-1,.12,0),y/.11);return (-6,8,6.),.12,.62
def shotI(t):
    # três miúdos atrás da bola
    KD=[(-1.55+.42*t,9.6+.10*math.sin(t*2),1.05,0.,0),(.62-.30*t+.25*math.sin(t*1.4),10.9-.16*t,1.10,2.1,1),(-2.7+.36*t,12.4-.1*t,.98,4.0,2)]
    bx=-1.0+.44*t+.10*math.sin(t*3);by=9.55;ballobj((bx,by,gz(bx,by)+.108+.20*abs(math.sin(t*3.2))*math.exp(-(t%2.)*.9)),(0,1,0),bx/.11)
    for x,y,f,ph,s in KD:
        e=.05;x2=x;P=walk(t*2*math.pi*1.35*f+ph,.36,.24,0,.75,.62,.67);hd=(-math.pi/2+.25) if s!=1 else (math.pi/2-.2);o,c=figure(P,child=True,seed=s);X=TT(x,y,gz(x,y)-.01)@RZ(hd);o.matrix_world=X;keep(o)
        for a,b,ra,rb in c:D.caps.append((list(X@Vector(a)),list(X@Vector(b)),ra,rb))
    return (-3*3,14*3,1.55*3+1),.10,.55
def shotK(t):
    b=Vector((.42,3.92,.11));u=float(K(t,[(.7,1),(2.7,0)]));pr=float(K(t,[(2.7,0),(3.2,1)]));sl=float(K(t,[(4.3,0),(5.6,1)]))
    # mão pousa no topo da bola, vista por ele, deitado
    def f():return mao.build([(.42,.30,.22),(.38,.32,.22),(.40,.32,.22),(.45,.34,.25)],dict(tip=(-.074,.088,-.046),bend=(-.4,-1,.3)))
    n=Vector((.30,-.66,.62)).normalized();yh=Vector((-.10,.66,.70));yh=(yh-n*yh.dot(n)).normalized();xh=yh.cross(n);R=Matrix((xh,yh,n)).transposed().to_4x4();c=b+n*(.112+.0195)
    M=TT(*(c+Vector((.10,-.40,-.02))*u+Vector((.03,-.03,.05))*math.sin(u*3.14)+n*.03*min(1,u*3)-n*.002*pr+Vector((0,-.012,-.010))*sl))@R@TT(0,-.082,0);D.hand(('k',0),f,M,dict(seed=1));return (1.2,3.4,1.4),.8,.7
FN=dict(B=shotB,C=shotC,E=shotE,F=shotF,G=shotG,H=shotH,I=shotI,K=shotK)
def frames(sh):
    _,_,a,b=SHOT[sh];return [i for i in range(int(END*FPS)) if a<=i/FPS+1e-6<b]
IM={}
def save_pos(path):
    S.render.filepath=path+'.exr';bpy.ops.render.render(write_still=True);im=IM.get('i')
    if im:im.filepath=path+'.exr';im.reload()
    else:im=IM['i']=bpy.data.images.load(path+'.exr')
    a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);os.remove(path+'.exr');np.save(path+'.npy',a.reshape(h,w,4)[::-1,:,:3].astype(np.float32))
def posmode():
    for im in list(bpy.data.images):bpy.data.images.remove(im)
    vl=bpy.context.view_layer;vl.material_override=posmat();S.cycles.samples=1;S.cycles.use_denoising=False;S.cycles.use_adaptive_sampling=False;S.cycles.pixel_filter_type='BOX';S.cycles.filter_width=.01;S.cycles.max_bounces=0;S.render.image_settings.file_format='OPEN_EXR';S.render.image_settings.color_depth='32';S.world.node_tree.nodes['Background'].inputs[1].default_value=0;S.view_settings.view_transform='Raw' if 0 else 'AgX'
    for n in S.world.node_tree.links[:]:
        if n.to_node.name=='Background':S.world.node_tree.links.remove(n)
    for o in S.objects:
        if o.name.split('.')[0] in('vidro','haze','nev') and not(SCN=='wc'):o.hide_render=True
        if o.type=='LIGHT':o.hide_render=True
if 'vomito' in bpy.data.materials:
    b_=bpy.data.materials['vomito'].node_tree.nodes['Principled BSDF'];b_.inputs['Transmission Weight'].default_value=.5;b_.inputs['Emission Color'].default_value=(.46,.36,.10,1);b_.inputs['Emission Strength'].default_value=.055;b_.inputs['Roughness'].default_value=.12
for n_ in('whisky',):
    if n_ in bpy.data.materials:b_=bpy.data.materials[n_].node_tree.nodes['Principled BSDF'];b_.inputs['Emission Color'].default_value=(1.,.33,.04,1);b_.inputs['Emission Strength'].default_value=.10
t0=time.time()
if mode in('key','kpos'):
    if mode=='kpos':posmode()
    J=[(sh,i,t) for sh in which for i,t in enumerate(KEYS[sh])]
    for q,(sh,i,t) in enumerate(J):
        f=f'{out}/{sh}{i:02d}'
        if q%parts!=part or os.path.exists(f+('.png' if mode=='key' else '.npy')):continue
        hide(sh);p,R,l=setcam(sh,t)
        if mode=='key':json.dump(dict(p=list(map(float,p)),R=R.tolist(),l=l,t=t),open(f+'.json','w'));S.render.image_settings.file_format='PNG';S.render.filepath=f+'.png';bpy.ops.render.render(write_still=True)
        else:save_pos(f)
elif mode=='pos':
    posmode();only=os.environ.get('ONLY')
    for sh in which:
        hide(sh)
        for q,i in enumerate([int(round((SHOT[sh][2]+float(x))*FPS)) for x in only.split(',')] if only else frames(sh)):
            f=f'{out}/{i:05d}'
            if q%parts!=part or os.path.exists(f+'.npy'):continue
            setcam(sh,i/FPS-SHOT[sh][2]);save_pos(f)
else:
    S.render.film_transparent=True;S.cycles.film_transparent_glass=False;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
    for o in static:
        if o.type!='CAMERA':o.visible_camera=False
    for sh in which:
        if sh not in FN:continue
        for o in static:
            if o.name.startswith('bola') and SCN=='sala':o.visible_camera=sh=='K'
        hide(sh);L=frames(sh);only=os.environ.get('ONLY')
        if only:L=[int(round((SHOT[sh][2]+float(x))*FPS)) for x in only.split(',')]
        for q,i in enumerate(L):
            f=f'{out}/{i:05d}'
            if q%parts!=part or os.path.exists(f+'.png'):continue
            t=i/FPS-SHOT[sh][2];D.begin();li,sz,st=FN[sh](t);setcam(sh,t)
            for o in S.objects:
                if o not in SS:o.visible_camera=True
            json.dump(dict(caps=[[*map(float,a),*map(float,b),float(ra),float(rb)] for a,b,ra,rb in D.caps],light=li,size=sz,st=st),open(f+'.json','w'));S.render.filepath=f+'.png'
            if sh=='G' and any(c<t<c+d+.18 for c,d in((2.0,.62),(3.30,.50))):
                # arrasto de movimento: média de 4 instantes
                from PIL import Image
                im=[]
                for z in range(4):
                    VT=z/4*.6/FPS
                    if z:D.begin();FN[sh](t);setcam(sh,t)
                    for o in S.objects:
                        if o not in SS:o.visible_camera=True
                    S.render.filepath=f+'_s.png';bpy.ops.render.render(write_still=True);im.append(np.asarray(Image.open(f+'_s.png').convert('RGBA'),np.float32)/255)
                VT=0.;os.remove(f+'_s.png');al=np.mean([i_[...,3] for i_ in im],0);rgb=np.mean([i_[...,:3]*i_[...,3:] for i_ in im],0)/np.maximum(al,1e-4)[...,None];Image.fromarray((np.dstack([rgb,al]).clip(0,1)*255+.5).astype(np.uint8)).save(f+'.png')
            else:bpy.ops.render.render(write_still=True)
print('feito',mode,which,part,round(time.time()-t0,1))
