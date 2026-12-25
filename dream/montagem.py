# junta tudo: reprojeta as imagens-chave para cada fotograma, sombras, pó, mãos, cor de filme
import numpy as np,cv2,json,os,sys,math
from cenas import *
cv2.setNumThreads(1)
B=os.environ['BASE'];KD,PD,LD=B+'/'+os.environ.get('KD','key'),B+'/'+os.environ.get('PD','pos'),B+'/'+os.environ.get('LD','dyn')
_c={}
def lin(a):return (a/255.)**2.2
def key(n):
    if n not in _c:
        if len(_c)>5:_c.pop(next(iter(_c)))
        j=json.load(open(f'{KD}/{n}.json'));_c[n]=(lin(cv2.imread(f'{KD}/{n}.png')[...,:3].astype(np.float32)),np.load(f'{KD}/{n}.npy'),np.array(j['p']),np.array(j['R']),j['l'],j['t'])
    return _c[n]
def campose(sh,t):
    p,q,r,l=cam(sh,t);p=np.array(p,float);z=p-q;z/=np.linalg.norm(z);x=np.cross([0,0,1.],z);x/=np.linalg.norm(x);y=np.cross(z,x);M=np.stack([x,y,z],1);c,s=math.cos(r),math.sin(r);return p,M@np.array([[c,-s,0],[s,c,0],[0,0,1]]),float(l)
def proj(P,p,R,l,w,h):
    q=(P-p)@R;z=np.maximum(-q[...,2],1e-4);f=l/36*h;return w/2+f*q[...,0]/z-.5,h/2-f*q[...,1]/z-.5,-q[...,2]
def base(sh,t,P,cp):
    h,w=P.shape[:2];p,R,l=cp;miss=np.abs(P).sum(2)==0;f=l/36*h;v,u=np.mgrid[0:h,0:w];d=np.stack([(u+.5-w/2)/f,-(v+.5-h/2)/f,-np.ones((h,w))],2)@R.T;X=np.where(miss[...,None],p+d*3000,P);dep=np.linalg.norm(X-p,axis=2)
    ks=sorted(range(len(KEYS[sh])),key=lambda i:abs(KEYS[sh][i]-t))[:4];T=KEYS[sh];lo=max([i for i in range(len(T)) if T[i]<=t+1e-6],default=0);hi=min(lo+1,len(T)-1);ks=[lo,hi]+[k for k in ks if k not in(lo,hi)][:2]
    acc=np.zeros((h,w,3),np.float32);W=np.zeros((h,w),np.float32);bE=np.full((h,w),9e9,np.float32);bC=acc.copy();a=0 if hi==lo else (t-T[lo])/(T[hi]-T[lo])
    for n,k in enumerate(ks):
        if n==1 and hi==lo:continue
        C,KP,kp,kR,kl,_=key(f'{sh}{k:02d}');x,y,z=proj(X,kp,kR,kl,w,h);x=x.astype(np.float32);y=y.astype(np.float32);c=cv2.remap(C,x,y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);kpv=cv2.remap(KP,x,y,cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT,borderValue=(9e5,)*3);km=np.abs(kpv).sum(2)==0
        e=np.linalg.norm(kpv-X,axis=2);e=np.where(miss,np.where(km,0,5e3),np.where(km,5e3,e));e=np.where(z<.01,9e8,e);tol=.012+.014*dep;g=np.clip(1.6-e/tol,0,1)*(z>.01);wt=(max(1-a,.02) if n==0 else max(a,.02) if n==1 else .012)*g;inb=(x>-1)&(x<w)&(y>-1)&(y<h);wt=wt*inb
        acc+=np.maximum(c,0)*wt[...,None];W+=wt;e2=np.where(inb,e,8e8+np.abs(x-w/2)+np.abs(y-h/2));b=e2<bE;bE=np.where(b,e2,bE);bC=np.where(b[...,None],np.maximum(c,0),bC)
    ok=np.clip(W/.01,0,1)[...,None];hole=cv2.GaussianBlur(bC,(0,0),1.2);return acc/np.maximum(W,1e-6)[...,None]*ok+hole*(1-ok),X,dep,miss
def shadow(X,miss,J):
    h,w=X.shape[:2];s=3;Q=X[::s,::s].astype(np.float32);L=np.array(J['light'],np.float32);d=L-Q;occ=np.zeros(Q.shape[:2],np.float32)
    for c in J['caps']:
        a,b,r=np.array(c[:3],np.float32),np.array(c[3:6],np.float32),(c[6]+c[7])/2;v=b-a;w0=Q-a;A=(d*d).sum(2);Bb=d@v;Cc=float(v@v)+1e-9;D=(d*w0).sum(2);E=w0@v;den=np.maximum(A*Cc-Bb*Bb,1e-9);sc=np.clip((Bb*E-Cc*D)/den,0,1);tc=np.clip((E+sc*Bb)/Cc,0,1);sc=np.clip((tc*Bb-D)/np.maximum(A,1e-9),0.0,1);dist=np.linalg.norm(w0+sc[...,None]*d-tc[...,None]*v,axis=2)
        pen=J['size']*np.clip(sc,0,1)*.5+.006;o=np.clip(.5+(r-dist)/(2*pen),0,1)*np.clip(r/(pen),0,1)*(sc>.0015);occ=np.maximum(occ,o)
    occ=cv2.GaussianBlur(cv2.resize(occ,(w,h),interpolation=cv2.INTER_LINEAR),(0,0),1.5);return occ*J['st']*(~miss)
RG=np.random.default_rng(5);DU=RG.random((420,3));DV=RG.normal(0,1,(420,3))
def dust(img,sh,t,tt,cp,dep):
    h,w=img.shape[:2];p,R,l=cp;out=sh in'EHIJ';box=np.array([3.2,3.2,2.4]) if not out else np.array([5.,5.,3.]);c=p-R[:,2]*1.5;Q=(DU*box+DV*.02*tt+np.array([.05*tt,.0,-.03*tt])+.05*np.sin(tt*.6+DU*20));Q=(Q-c+box/2)%box+c-box/2;x,y,z=proj(Q,p,R,l,w,h);col=np.array((.35,.62,1.) if out else (.30,.45,.75))*(1. if sh not in'FG' else .5)
    lay=np.zeros((h,w,3),np.float32)
    for i in range(len(Q)):
        if z[i]<.25 or not(0<=x[i]<w-1 and 0<=y[i]<h-1) or dep[int(y[i]),int(x[i])]<z[i]:continue
        r=max(.6,h*.0011/z[i]*(1+DU[i,0]));coc=min(6,abs(1/z[i]-1/1.6)*h*.0035);rr=r+coc;am=(.30 if out else .13)*(r/rr)**1.6*(.55+.45*math.sin(tt*2+i));m=int(rr*2+2);X0,Y0=int(x[i]),int(y[i]);x0,x1,y0,y1=max(0,X0-m),min(w,X0+m+1),max(0,Y0-m),min(h,Y0+m+1);yy,xx=np.mgrid[y0:y1,x0:x1];lay[y0:y1,x0:x1]+=(np.clip(rr-np.hypot(xx-x[i],yy-y[i])+.7,0,1)*am)[...,None]*col
    return img+lay
def flies(img,sh,tt,cp,dep):
    h,w=img.shape[:2];p,R,l=cp;ce=np.array([(.40,.99,.50),(-.95,2.05,.12),(.05,2.45,.2)]) if sh in'ABCD' else np.array([(.1,5.6,.6),(-.4,5.5,.9),(.3,5.2,.7)])
    for i in range(8):
        def P(q):return ce[i%3]+np.array([math.sin(q*5.1+i*2)*.12+math.sin(q*13+i)*.05,math.cos(q*4.3+i*3)*.12+math.sin(q*11+i*5)*.05,.10+.08*math.sin(q*6.7+i)+.03*math.sin(q*17+i)])
        a=P(tt);b=P(tt-.018);x,y,z=proj(np.array([a,b]),p,R,l,w,h)
        if z.min()<.15 or not(0<x[0]<w-1 and 0<y[0]<h-1) or dep[int(y[0]),int(x[0])]<z[0]:continue
        m=np.zeros((h,w),np.uint8);cv2.line(m,(int(x[0]*16),int(y[0]*16)),(int(x[1]*16),int(y[1]*16)),255,max(1,int(round(h*.0022/z[0]))),cv2.LINE_AA,4);img=img*(1-m[...,None]/255.*.85)
    return img
FOC=dict(A=(1.6,.6),B=(.78,2.2),C=(.35,1.0),D=(2.,.5),E=(5.,.35),F=(3.5,.4),G=(.75,.9),H=(.85,1.5),I=(7.2,.6),J=(5,.35),K=(.72,1.7))
def frame(i):
    tt=i/FPS;sh=[s for s in SH if s[2]<=tt+1e-6<s[3]][0][0];t=tt-SHOT[sh][2];P=np.load(f'{PD}/{i:05d}.npy');cp=campose(sh,t);img,X,dep,miss=base(sh,t,P,cp);h,w=P.shape[:2]
    lf=f'{LD}/{i:05d}'
    has=os.path.exists(lf+'.png')
    if has:
        J=json.load(open(lf+'.json'))
        if J['caps'] and J['st']>0:img=img*(1-shadow(X,miss,J))[...,None]
    fd,fs=FOC[sh];coc=np.clip(np.abs(1/np.maximum(dep,.05)-1/fd)*fs*h*.0042,0,h*.011);coc=cv2.GaussianBlur(coc.astype(np.float32),(0,0),2);sg=[0,h*.0022,h*.005,h*.0105];lv=[img]+[cv2.GaussianBlur(img,(0,0),s) for s in sg[1:]];o=img.copy()
    for a in range(3):k=np.clip((coc-sg[a])/(sg[a+1]-sg[a]),0,1)[...,None];o=o*(1-k)+lv[a+1]*k
    img=dust(o,sh,t,tt,cp,dep)
    if has:
        L=cv2.imread(lf+'.png',cv2.IMREAD_UNCHANGED).astype(np.float32);al=L[...,3:]/255;c=lin(L[...,:3])
        # a neblina do campo também cobre as figuras ao longe
        if sh=='I':c=c*.80+np.array((.10,.22,.55),np.float32)*.13
        img=img*(1-al)+c*al
    if sh in'ABCDFGK':img=flies(img,sh,tt,cp,dep) if sh in'ABCDG' else img
    if os.environ.get('RAW'):return np.clip(img,0,1)**(1/2.2)*255
    return look(img.astype(np.float32),sh,t,tt,i)
def look(img,sh,t,tt,i):
    W,H=1080,1920;img=cv2.resize(img,(W,H),interpolation=cv2.INTER_LANCZOS4);img=np.maximum(img,0);mem=sh in'EHIJ'
    s=cv2.GaussianBlur(img,(0,0),1.6);img=np.maximum(img+(img-s)*.55,0)
    # visão turva do álcool
    dr=dict(A=max(0,1-t/2.2)*.8,C=.5*min(1,max(0,t-1.4)),D=.8*max(0,1-abs(t-.8)/1.6),F=.55,G=.75,K=.35).get(sh,0)
    if dr:
        a=dr*(16+12*math.sin(tt*2.3));M=np.float32([[1+.012*dr,0,a*math.cos(tt*1.3)-6*dr],[0,1+.012*dr,a*.6*math.sin(tt*1.7)-11*dr]]);g=cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REFLECT);img=img*(1-.42*min(1,dr*1.2))+cv2.GaussianBlur(g,(0,0),3)*.42*min(1,dr*1.2)
    # brilho e halo de película
    sm=cv2.resize(img,(W//4,H//4),interpolation=cv2.INTER_AREA);br=np.maximum(sm-(.42 if mem else .30),0);bl=sum(cv2.GaussianBlur(br,(0,0),q)*k for q,k in((4,.30),(14,.30),(45,.32)))*(1.25 if mem else .85);bl*=np.array((.72,.88,1.12),np.float32);img=img+cv2.resize(bl,(W,H),interpolation=cv2.INTER_LINEAR)
    if mem:img=img*.86+cv2.resize(cv2.GaussianBlur(sm,(0,0),5),(W,H))*.20
    # cor: viva mas melancólica
    y=img@np.array((.07,.72,.21),np.float32);sat=dict(E=1.42,H=1.45,I=1.30,J=1.32,F=1.12,G=1.10).get(sh,1.28);img=np.maximum(y[...,None]+(img-y[...,None])*sat,0);ex=dict(A=1.12,B=1.25,C=1.15,D=1.15,E=1.18,F=1.55,G=1.02,H=1.38,I=1.12,J=1.15,K=1.55)[sh];img=img*ex
    x=np.clip(img,0,None);x=x*(1+x/3.2)/(1+x*.86);v=np.clip(x,0,1)**(1/2.2);v=v+(.055 if not mem else .035)*np.sin((v-.5)*2*math.pi)*(1. )*np.minimum(1,1)
    lum=v.mean(2,keepdims=True);v=v+(1-lum)**3*np.array((.020,.012,.0) if not mem else (.040,.012,.028),np.float32)
    # aberração, vinheta, grão
    for c,k in((0,1.0014),(2,.9986)):
        M=np.float32([[k,0,W/2*(1-k)],[0,k,H/2*(1-k)]]);v[...,c]=cv2.warpAffine(v[...,c],M,(W,H),borderMode=cv2.BORDER_REPLICATE)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32);rr=((xx/W-.5)**2*.9+(yy/H-.5)**2*1.0);v*=(1-np.clip(rr*(.75 if mem else 1.25),0,.6))[...,None]
    r=np.random.default_rng(i);g=cv2.GaussianBlur(r.standard_normal((H//2,W//2)).astype(np.float32),(0,0),.7);g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR);v+=(g*.030*(1-.55*v.mean(2)))[...,None]
    v*=1+.012*math.sin(tt*31)+.010*math.sin(tt*47.3)
    # pálpebras
    def lid(o):
        # o: 0 fechado, 1 aberto
        if o>=1:return 1.
        q=np.abs(yy/H-.5)*2+.22*((xx/W-.5)*2)**2;e=o*1.35;return (1-np.clip((q-e+.10)/.22,0,1))[...,None]
    o=1.
    if sh=='A':o=min(1.,float(K(t,[(0,0),(.35,.0),(.8,.32),(1.02,.10),(1.6,1.),(3.05,1),(3.17,.0),(3.32,1)])))
    if sh=='D':o=float(K(t,[(0,1),(1.0,1),(1.18,.12),(1.45,1.)]))
    if sh=='G':o=float(K(t,[(0,1),(4.2,1),(4.6,0)]))
    if sh=='K':o=float(K(t,[(0,0),(.55,1),(2.0,1),(2.12,.05),(2.3,1),(3.7,1),(4.0,.25),(4.35,.8),(5.35,0)]))
    v=v*lid(o)
    # luz a rebentar na memória, no compasso
    fl=0.
    if sh=='D':fl=max(0,(t-2.45)/.55)**2.2
    if sh=='E':fl=math.exp(-t/.22);
    if sh=='H':fl=math.exp(-t/.30)
    if sh in'IJ':fl=.55*math.exp(-t/.16)
    v=v+(np.array((.80,.93,1.),np.float32)-v)*min(1,fl*.96)
    if sh=='J':v=v*(1-max(0,(t-3.95)/.62)**1.4)
    if sh=='F':v=v*min(1,t/.10+.0)
    return np.clip(v*255,0,255).astype(np.uint8)
if __name__=='__main__':
    out=sys.argv[1];part,parts=int(sys.argv[2]),int(sys.argv[3]);os.makedirs(out,exist_ok=True);L=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else range(int(END*FPS))
    for q,i in enumerate(L):
        f=f'{out}/{i:05d}.jpg'
        if q%parts==part and not os.path.exists(f):cv2.imwrite(f,frame(i),[cv2.IMWRITE_JPEG_QUALITY,96])
