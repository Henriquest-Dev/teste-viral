# mão realista por campos de distância: ossos -> pele contínua com nós, tendões, veias, pregas e unhas
import numpy as np,math
from skimage.measure import marching_cubes
def rot(ax,a):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
MCP=np.array([(-.0315,.092,-.002),(-.0085,.0975,.001),(.0135,.0935,-.0005),(.0335,.083,-.005)]);LEN=[(.048,.029,.023),(.054,.033,.024),(.050,.031,.024),(.039,.023,.021)]
RAD=[(.0106,.0094,.0084,.0070),(.0108,.0096,.0085,.0071),(.0102,.0091,.0081,.0067),(.0090,.0080,.0072,.0060)];SPL=[.10,.02,-.06,-.16]
def fingers(fl,spread=1.):
    # fl[4][3]: flexão de cada articulação
    J=[]
    for i in range(4):
        d=np.array([-math.sin(SPL[i]*spread),math.cos(SPL[i]*spread),0.]);ax=np.array([-d[1],d[0],0.]);p=MCP[i].copy();L=[p];U=[];a=0
        for j in range(3):a+=fl[i][j];e=rot(ax,a)@d;p=p+e*LEN[i][j];L.append(p);U.append((e,np.cross(ax,e) if 0 else rot(ax,a)@np.array([0,0,1.])))
        J.append((L,U))
    return J
def grasp(R,cy,cz,add=0,lim=(1.25,1.6,1.05)):
    # fecha os dedos até tocarem num cilindro ao longo de x (raio R, centro cy,cz)
    out=[]
    for i in range(4):
        f=[0,0,0]
        for j in range(3):
            best=lim[j]
            for a in np.arange(-.25,lim[j],.02):
                f[j]=a;L,_=fingers([f if k==i else (0,0,0) for k in range(4)])[i];P=np.linspace(L[j],L[j+1],9);d=np.hypot(P[:,1]-cy,P[:,2]-cz)-R-RAD[i][j+1]*.93
                if d.min()<0:best=a-.02;break
            f[j]=best
        out.append([q*(1-add) for q in f])
    return out
def thumb(tip,mc=(-.043,.043,-.026),L2=(.036,.029),bend=(-1,.2,.2)):
    A=np.array((-.021,.016,-.010));B=np.array(mc);T=np.array(tip,float);v=T-B;D=min(np.linalg.norm(v),sum(L2)*.999);v/=np.linalg.norm(v);a=(L2[0]**2-L2[1]**2+D*D)/(2*D);h=math.sqrt(max(0,L2[0]**2-a*a));b=np.array(bend,float);b-=v*(b@v);b/=np.linalg.norm(b);C=B+v*a+b*h;return [A,B,C,B+v*D],b
def sdcap(P,a,b,ra,rb,flat=None):
    ba=b-a;l=float(ba@ba);h=np.clip(((P-a)@ba)/l,0,1);q=P-a-h[:,None]*ba
    if flat is not None:n,k=flat;w=q@n;return np.sqrt(np.maximum((q*q).sum(1)+w*w*(1/k**2-1),0))-(ra+(rb-ra)*h),h
    return np.sqrt((q*q).sum(1))-(ra+(rb-ra)*h),h
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def build(fl,tb,child=False,vox=.0011,forearm=.20,veins=True):
    fat=1.16 if child else 1.;J=fingers(fl);T,tbend=thumb(**tb) if isinstance(tb,dict) else thumb(tb)
    pts=np.vstack([np.array(L) for L,_ in J]+[np.array(T),[(0,-forearm,0),(.05,.02,.02),(-.05,.02,-.03)]]);lo=pts.min(0)-.034;hi=pts.max(0)+.024;lo[1]=-forearm
    c=vox*3;n=np.ceil((hi-lo)/c).astype(int)+1
    def field(P):
        # palma: metacarpos fundidos
        d=None
        for i in range(4):
            a=np.array((-.0165+.0115*i,.004,-.004+(.002 if i in(1,2) else 0)));e,h=sdcap(P,a,MCP[i]+np.array((0,-.004,-.004)),.0135*fat,.0118*fat);d=e if d is None else smin(d,e,.011)
        e,_=sdcap(P,np.array((.021,.018,-.011)),np.array((.031,.064,-.012)),.0125*fat,.0105*fat);d=smin(d,e,.012)
        e,_=sdcap(P,np.array((-.020,.074,-.013)),np.array((.026,.069,-.013)),.0085*fat,.0085*fat);d=smin(d,e,.010)
        for i in range(3):
            m_=(MCP[i]+MCP[i+1])/2;e,_=sdcap(P,m_+np.array((0,-.012,-.005)),m_+np.array((0,.006,-.0065)),.0085*fat,.0058*fat);d=smin(d,e,.008)
        # antebraço
        e,_=sdcap(P,np.array((0,.012,-.002)),np.array((0,-.065,0)),.0245*fat,.0238*fat,(np.array((0,0,1.)),.70));d=smin(d,e,.020)
        e,_=sdcap(P,np.array((0,-.05,0)),np.array((.004,-forearm-.05,0)),.0236*fat,(.0255 if child else .039)*fat,(np.array((0,0,1.)),.84));d=smin(d,e,.03)
        e,_=sdcap(P,np.array((.020,-.012,.006)),np.array((.020,-.016,.006)),.0075,.0075);d=smin(d,e,.010)
        # dedos
        for i,(L,U) in enumerate(J):
            f=None;R=[r*fat for r in RAD[i]]
            for j in range(3):
                e,h=sdcap(P,L[j],L[j+1],R[j],R[j+1]);
                e=e+.00045*fat*np.sin(np.pi*h)*(1 if j<2 else -1.2)
                f=e if f is None else smin(f,e,.0035)
            for j,rr in((1,.0024),(2,.0018)):
                c0=L[j]+U[j][1]*R[j]*.20;q=P-c0;e=np.sqrt((q*q).sum(1))-R[j]*.86;f=smin(f,e,.005)
            c0=L[0]+np.array((0,0,.0035));q=P-c0;e=np.sqrt((q*q).sum(1))-R[0]*.86;f=smin(f,e,.006)
            d=smin(d,f,.0085)
        # polegar
        A,B,C,D=T;f,_=sdcap(P,A,B,.0165*fat,.0135*fat);e,h=sdcap(P,B,C,.0122*fat,.0104*fat);f=smin(f,e+.0008*np.sin(np.pi*h),.006);e,h=sdcap(P,C,D,.0106*fat,.0086*fat);f=smin(f,e-.0008*np.sin(np.pi*h),.004);d=smin(d,f,.014)
        if not child:
            for i in range(4):
                e,_=sdcap(P,np.array((-.008+.005*i,.012,.0125)),MCP[i]+np.array((0,-.004,.0095)),.0008,.0016);d=smin(d,e,.0075)
        return d
    g=[lo[k]+np.arange(n[k])*c for k in range(3)];G=np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3).astype(np.float32);d0=field(G).reshape(n)
    # refina só junto à pele
    from scipy.ndimage import map_coordinates,zoom
    m=(n-1)*3+1;fine=zoom(d0,[(q)/w for q,w in zip(m,n)],order=1,grid_mode=False).astype(np.float32);near=np.abs(fine)<c*1.3;ix=np.argwhere(near);fine[near]=field((lo+ix*vox).astype(np.float32))
    V,F,_,_=marching_cubes(fine,0.,spacing=(vox,)*3);V=V+lo;F=F[:,::-1]
    # normais e pormenores finos por vértice
    def norm():
        N=np.zeros_like(V);a,b,c_=V[F[:,0]],V[F[:,1]],V[F[:,2]];k=np.cross(b-a,c_-a)
        for q in range(3):np.add.at(N,F[:,q],k)
        return N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
    N=norm();flip=np.sign((N*(V-np.array((0,.03,-.004)))).sum(1).mean());
    if flip<0:F=F[:,::-1];N=-N
    disp=np.zeros(len(V));red=np.zeros(len(V));crease=np.zeros(len(V));nails=[]
    chains=[(L,[u for _,u in U],[r*fat for r in RAD[i]]) for i,(L,U) in enumerate(J)]
    td=[(T[k+1]-T[k])/np.linalg.norm(T[k+1]-T[k]) for k in range(3)];tu=[tbend-t*(tbend@t) for t in td];tu=[u/np.linalg.norm(u) for u in tu];chains.append(([T[1],T[2],T[3]],[tu[1],tu[2]],[.0122*fat,.0104*fat,.0086*fat]))
    for L,U,R in chains:
        m_=len(L)-1
        for j in range(1,m_):
            e=(L[j+1]-L[j-1]);e/=np.linalg.norm(e);q=V-L[j];s=q@e;rad=np.linalg.norm(q-s[:,None]*e,axis=1);near=np.exp(-(np.maximum(0,rad-R[j]*1.25)/.002)**2);dor=q@U[j]/np.maximum(rad,1e-6)
            for o,w,am in((-.0034,.0007,.8),(-.0014,.0008,1.),(.0009,.0008,1.),(.0032,.0007,.75)):
                k=np.exp(-((s-o-.0006*np.sin(q@np.cross(e,U[j])*900+o*3e3))/w)**2)*near*np.clip(dor*1.6,0,1)*am;disp-=.00042*k*(.4 if child else 1);crease+=k*.8
            k=np.exp(-((s)/.0009)**2)*near*np.clip(-dor*1.5,0,1);disp-=.0007*k;crease+=k
            red+=.7*np.exp(-(s/.006)**2)*near*np.clip(dor*1.3,0,1)
        tip=L[-1];red+=.55*np.exp(-(np.linalg.norm(V-tip,axis=1)/.010)**2)
        # unha: superfície que segue a própria pele, um pouco levantada
        e=(L[-1]-L[-2]);ln=np.linalg.norm(e);e/=ln;u=U[-1]-e*(U[-1]@e);u/=np.linalg.norm(u);sd=np.cross(e,u);nails.append((L[-1],e,u,sd,R[-1],R[-2]))
    # nós
    for i in range(4):red+=.4*np.exp(-(np.linalg.norm(V-(MCP[i]+np.array((0,0,.010))),axis=1)/.009)**2)
    if veins and not child:
        r=np.random.default_rng(4)
        for i in range(5):
            p=np.array((-.018+.010*i,.075-.006*abs(i-2),.014));Q=[p.copy()];dr=np.array((0,-1.,0))
            for k in range(26):dr=dr+np.array((r.normal(0,.35),0,0));dr[0]-=.12*(p[0]+.002*i)/.02;dr/=np.linalg.norm(dr);p=p+dr*.006;Q.append(p.copy())
            Q=np.array(Q)[:,:2];top=N[:,2]>.15;idx=np.nonzero(top&(V[:,1]<.085)&(V[:,1]>-.09))[0];dm=np.full(len(idx),9.)
            for a,b in zip(Q[:-1],Q[1:]):ba=b-a;h=np.clip(((V[idx,:2]-a)@ba)/(ba@ba),0,1);dm=np.minimum(dm,np.linalg.norm(V[idx,:2]-a-h[:,None]*ba,axis=1))
            disp[idx]+=.00042*np.exp(-(dm/.0021)**2)*(.6+.4*np.sin(V[idx,1]*90+V[idx,0]*60))
    # sulco à volta das unhas + placa
    NV=[];NF=[]
    for tip,e,u,sd,r1,r2 in nails:
        w=r1*1.02;l0=-.0095*(r1/.0064)**.6;l1=.0052*(r1/.0064)**.6;q=V-tip;a=q@e;b=q@sd;c_=q@u;sel=c_>0;z=np.maximum(np.abs(b)/w,np.abs((a-(l0+l1)/2)/((l1-l0)/2)));f=np.exp(-((z-1.06)/.10)**2)*sel;disp-=.00045*f*(a<l1*.8);disp-=.00055*(z<1.)*sel;red+=.25*f
        nx,ny=14,20;s0=len(NV);P=[]
        for j in range(ny+1):
            t=j/ny
            for i in range(nx+1):
                x=(i/nx*2-1);ta=t;edge=(1-abs(x)**2.6)
                along=l0+(l1-l0)*ta;along+=(-.0014*(1-edge)*(1) if ta>.7 else 0)*(ta-.7)/.3+(.0018*(1-edge) if ta<.3 else 0)*(.3-ta)/.3
                rr=r2+(r1-r2)*np.clip(1+along/.021,0,1);ang=x*.98;tipd=max(0,along);h=math.sqrt(max(rr**2-tipd**2*.55,1e-9))
                NV.append(tip+e*along+sd*h*math.sin(ang)*1.0+u*(h*math.cos(ang)*1.0+.00035+(-.0005 if j==0 else 0)));
        W=nx+1;NF+=[(s0+j*W+i,s0+j*W+i+1,s0+(j+1)*W+i+1,s0+(j+1)*W+i) for j in range(ny) for i in range(nx)]
    V=V+N*disp[:,None]
    return dict(V=V,F=F,red=np.clip(red,0,1),crease=np.clip(crease,0,1),NV=np.array(NV),NF=NF,J=J,T=T)
