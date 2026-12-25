# pinta paredes, tectos e azulejos em ruína (cor + relevo), só com ruído gerado
import numpy as np,cv2,os
D=os.environ.get('TEX','/tmp/tex')
def fbm(h,w,base,seed,oct=7,pers=.55,ax=1.):
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1;tot=0;m=min(h,w)
    for i in range(oct):
        gy=max(2,int(base*h/m*2**i));gx=max(2,int(base*w/m*2**i*ax))
        if gy>h or gx>w:break
        o+=a*cv2.resize(r.random((gy+3,gx+3)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);tot+=a;a*=pers
    o/=tot;return (o-o.mean())/o.std()
ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def bricks(h,w,ppm,bw=.215,bh=.07,g=.011,seed=1):
    y,x=np.mgrid[0:h,0:w].astype(np.float32)/ppm;row=np.floor(y/bh);xx=x+(row%2)*bw/2;c=np.floor(xx/bw);u=xx-c*bw;v=y-row*bh;d=np.minimum(np.minimum(u,bw-u),np.minimum(v,bh-v));m=ss(g*.35,g*.8,d+.0018*fbm(h,w,60,seed,4));r=np.random.default_rng(seed).random((int(row.max())+1,int(c.max())+2))[row.astype(int),c.astype(int)];return m,r
def comp(c,m,col):return c*(1-m[...,None])+np.asarray(col,np.float32)*m[...,None] if not hasattr(col,'shape') or np.ndim(col)==1 else c*(1-m[...,None])+col*m[...,None]
def ruin(name,wm,hm,seed,paint=(.115,.29,.31),kind='wall',decay=0.,ppm=420):
    w,h=int(wm*ppm),int(hm*ppm);y=np.linspace(0,1,h,dtype=np.float32)[:,None]*np.ones((1,w),np.float32);x=np.linspace(0,1,w,dtype=np.float32)[None]*np.ones((h,1),np.float32)
    A=fbm(h,w,2,seed);B=fbm(h,w,5,seed+1);C=fbm(h,w,14,seed+2);F=fbm(h,w,70,seed+3,4);M=fbm(h,w,3,seed+4,8,.68)
    top=np.exp(-y*4.5) if kind!='ceil' else np.full_like(y,.35);bot=np.exp(-(1-y)*5);edge=np.exp(-x*7)+np.exp(-(1-x)*7)
    c=np.ones((h,w,3),np.float32)*np.array(paint,np.float32)*(1+.16*B+.07*C)[...,None];hgt=np.full((h,w),1.,np.float32)+.02*F
    if kind=='tile':
        q=.15;yy,xx=np.mgrid[0:h,0:w].astype(np.float32)/ppm;u=xx%q;v=yy%q;d=np.minimum(np.minimum(u,q-u),np.minimum(v,q-v));t=ss(.0012,.0032,d);iy,ix=(yy//q).astype(int),(xx//q).astype(int);r=np.random.default_rng(seed).random((iy.max()+1,ix.max()+1))[iy,ix];c=np.ones((h,w,3),np.float32)*np.array(paint)*(.88+.2*r)[...,None];c=comp(c,(1-t),(.05,.042,.025));hgt=.8+.2*t;hgt+=.02*F*.1
        miss=(np.random.default_rng(seed+9).random((iy.max()+1,ix.max()+1))<.10+.06*decay)[iy,ix]*(d>.0015);c=comp(c,miss.astype(np.float32),np.stack([(.24+.05*C),(.21+.05*C),(.17+.04*C)],-1));hgt=np.where(miss,.35+.06*C+.03*F,hgt)
    # estuque à vista e tijolo
    P=A*.75+B*.45+C*.22+F*.05+1.1*top+1.*bot+.55*edge-1.55+decay
    pl=ss(-.02,.05,P);rim=np.exp(-(P-.0)**2/.006)
    if kind!='tile':
        plc=np.stack([.33+.045*C+.03*F,.29+.04*C+.03*F,.23+.035*C+.025*F],-1);c=comp(c,rim*.55*(P<0),np.array(paint)*1.8+.05);c=comp(c,pl,plc);sh=np.roll(pl,(-5,3),(0,1));c*=(1-.55*np.clip(sh-pl,0,1)*0-.5*np.clip(np.roll(1-pl,(6,-3),(0,1))*pl,0,1))[...,None];hgt-=pl*.35;hgt+=rim*(P<0)*.3
        Q=P-.95-.25*decay+.3*M;hb=ss(0,.05,Q);bm,br=bricks(h,w,ppm,seed=seed);bc=np.stack([(.27+.12*br+.04*C),(.10+.05*br+.02*C),(.06+.03*br+.01*C)],-1);bc=bc*bm[...,None]+(1-bm[...,None])*np.array([.21,.19,.16]);bc*=(.75+.12*F)[...,None]
        if kind!='ceil':c=comp(c,hb,bc);c*=(1-.65*np.roll(1-hb,(9,-5),(0,1))*hb)[...,None];hgt=hgt*(1-hb)+hb*(.12+.25*bm+.03*F)
    # fendas
    W=fbm(h,w,3,seed+6,8,.62);cr=np.exp(-(W/.016)**2)*ss(.0,.5,A+.4*M);c=comp(c,np.clip(cr,0,1)*.9,(.012,.010,.008));hgt-=.35*cr
    # escorridos de água
    r=np.random.default_rng(seed+7);st=np.zeros((h,w),np.float32)
    if kind!='ceil':
        n=cv2.resize(np.maximum(0,r.standard_normal((1,w//9))-.65).astype(np.float32),(w,1),interpolation=cv2.INTER_LINEAR);ln=.25+.6*cv2.resize(r.random((1,w//60+2)).astype(np.float32),(w,1));wob=(fbm(h,w,3,seed+8,3)*7).astype(np.float32);st=np.repeat(n,h,0)*np.exp(-(y/ln)**2*1.5);gx=(np.arange(w,dtype=np.float32)[None]+wob);st=cv2.remap(st,gx.astype(np.float32),(np.arange(h,dtype=np.float32)[:,None]*np.ones((1,w),np.float32)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);c=c*(1-np.clip(st*.75,0,.85)[...,None]*np.array([.62,.78,.93]))
    else:
        for k in range(4):
            Z=fbm(h,w,2,seed+20+k,6,.5);ring=np.exp(-((Z-.8)/.05)**2);ins=ss(.75,.95,Z);c=c*(1-ins[...,None]*np.array([.22,.38,.58]));c=c*(1-ring[...,None]*np.array([.45,.62,.8]))
    # bolor preto
    G=M*.8+C*.35+F*.28+1.7*top+1.2*bot+.8*edge-2.05+decay*.8;mo=ss(0,1.1,G)*(.55+.45*ss(-.6,.4,F));sp=ss(1.0,1.5,F+.5*C)*ss(-.9,.4,G);mo=np.clip(mo+.8*sp,0,.97);c=comp(c,mo,np.stack([.013+.008*(B>0),.018+.010*(B>0),.011+0*B],-1))
    c*=(1-.35*bot-.18*top*(kind!='ceil'))[...,None];c=np.clip(c,.002,1);hgt=np.clip(hgt/1.5,0,1)
    sr=np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055);cv2.imwrite(f'{D}/{name}_c.png',(sr[...,::-1]*255).astype(np.uint8));cv2.imwrite(f'{D}/{name}_h.png',(cv2.GaussianBlur(hgt,(0,0),.8)*65535).astype(np.uint16))
    np.save(f'{D}/{name}_p.npy',cv2.resize(np.where(np.abs(P)<.06,1,0).astype(np.float32),(w//8,h//8),interpolation=cv2.INTER_AREA))
if __name__=='__main__':
    from multiprocessing import Pool
    J=[('esq',5.7,2.65,11),('dir',5.7,2.65,23),('fr',4.3,2.65,37),('tr',4.3,2.65,41),('cor1',4.4,2.65,53,(.33,.30,.17)),('cor2',4.4,2.65,61,(.33,.30,.17)),('corf',2.4,2.65,67,(.33,.30,.17))]
    with Pool(4) as p:
        a=[p.apply_async(ruin,j,dict(decay=.35)) for j in J]
        a+=[p.apply_async(ruin,('teto',4.3,5.7,71),dict(paint=(.42,.41,.36),kind='ceil',decay=.45)),p.apply_async(ruin,('az1',2.4,2.65,83),dict(paint=(.42,.50,.42),kind='tile',decay=.35)),p.apply_async(ruin,('az2',2.4,2.65,97),dict(paint=(.42,.50,.42),kind='tile',decay=.35)),p.apply_async(ruin,('azc',2.4,2.4,101),dict(paint=(.24,.25,.20),kind='tile',decay=.45))]
        [q.get() for q in a]
