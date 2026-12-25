# "Jingle Bells" rave, sincronizado com src/songs/xmas.js: python3 tools/rave.py song.json saida.wav
import sys,json,numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve,butter,sosfilt
d=json.load(open(sys.argv[1]));B=60/150;sr=48000;N=int(d['END']*B*sr);rng=np.random.default_rng(3)
Z=lambda:np.zeros(N+sr*3)
drums,bass,lead,pad,fx=Z(),Z(),[Z(),Z()],[Z(),Z()],Z()
def add(buf,b,x,g):
    i=int(round(b*B*sr));e=min(len(buf),i+len(x));buf[i:e]+=x[:max(0,e-i)]*g
T=lambda s:np.arange(int(s*sr))/sr
f=lambda m:440*2**((m-69)/12)
flt=lambda x,c,k:sosfilt(butter(2,np.array(c)/(sr/2),k,output='sos'),x)
noise=lambda n:rng.normal(size=n)
t=T(.36);kick=np.tanh(3.2*np.sin(2*np.pi*(50*t+5.2*(1-np.exp(-t*38))))*np.exp(-t*7.5))+flt(noise(len(t)),3000,'high')*np.exp(-t*300)*.3
t=T(.25);clap=flt(noise(len(t)),[900,7000],'band')*(np.exp(-t*18)+.6*np.exp(-abs(t-.012)*400))
t=T(.16);ohat=flt(noise(len(t)),8000,'high')*np.exp(-t*20)
t=T(.13);bell=sum(np.sin(2*np.pi*q*t+q) for q in(4310,5230,6170,7420,8890))*np.exp(-t*32)*.25+flt(noise(len(t)),6000,'high')*np.exp(-t*45)*.4
t=T(.12);snare=flt(noise(len(t)),[400,9000],'band')*np.exp(-t*28)+np.sin(2*np.pi*210*t)*np.exp(-t*35)
def saw(fr,t,ph):
    x=(fr*t+ph)%1;dt=fr/sr;y=2*x-1
    a=x<dt;u=x[a]/dt;y[a]-=u+u-u*u-1;a=x>1-dt;u=(x[a]-1)/dt;y[a]-=u*u+u+u+1;return y
def sup(m,l,side,rel=.12,n=7):
    t=T(l+rel);env=np.minimum(1,t/.004)*np.where(t<l,.75+.25*np.exp(-t*9),.75*np.exp(-(t-l)*30))
    x=sum(saw(f(m)*2**(((i-n//2)*8+side*3)/1200),t,rng.random()) for i in range(n))/n;return x*env
def pluck(m,l=.3):
    t=T(l+.5);return np.exp(-t*7)*(np.sin(2*np.pi*f(m)*t+1.5*np.exp(-t*12)*np.sin(4*np.pi*f(m)*t)))+.35*np.exp(-t*9)*np.sin(2*np.pi*f(m)*4*t)
ch=dict(C=[48,52,55],F=[53,57,60],G=[55,59,62],D=[50,53,57]);prog='C C C C F C D G C C C C F C G C'.split()
D0,PK,CARD,END=d['DROP'],d['PEAK'],d['CARD'],d['END']
chord=lambda b:ch[prog[min(15,int((b-D0)//4))]] if b>=D0 else ch['CCCCGGGG'[int(b//2)%8]]
for b in range(int(END)):
    drop=D0<=b<80;out=b>=CARD+1
    if b<13 or drop or out:add(drums,b,kick,(.55 if b<D0 else 1) if not out else .6)
    if (drop or out) and b%2==1:add(drums,b,clap,.42 if drop else .22)
    if drop:add(drums,b+.5,ohat,.34)
    if b<80 or out:
        for q in(0,.5):add(drums,b+q,bell,.42 if q else .26)
    if drop or out:
        for q in(.25,.5,.75):
            t=T(B*.24);m=chord(b)[0]-12;x=np.tanh(2*(saw(f(m),t,0)*.5+np.sin(2*np.pi*f(m)*t)))*np.minimum(1,t/.003)*np.minimum(1,(B*.24-t)/.01);add(bass,b+q,x,.34 if not out else .2)
for b in np.arange(8,16,.5):add(drums,b,snare,.08+.3*(b-8)/8) if b<13 else None
for b in np.arange(13,16,.25):add(drums,b,snare,.25+.13*(b-13))
for a,e in((8,16),(44,48)):
    t=T((e-a)*B);u=t/t[-1];x=noise(len(t));y=flt(x,2500,'high')*u**2*.22+np.sin(2*np.pi*np.cumsum(180+900*u**2)/sr)*u**2*.10;add(fx,a,y,1)
for b in(D0,PK,80):
    t=T(2);add(fx,b,flt(noise(len(t)),3500,'high')*np.exp(-t*2.6)+np.sin(2*np.pi*45*t)*np.exp(-t*4),.3)
for b in range(0,int(END),4):
    if 80<=b<CARD:continue
    c=chord(b);
    for s in(0,1):
        for m in c:add(pad[s],b,sup(m+12,4*B*.98,s*2-1,n=5),.05 if b<D0 else .075)
for n in d['notes']:
    if n['b']<D0:
        for m in((64,) if n['h']=='L' else (67,)):add(fx,n['b'],pluck(m+12),.4)
mel=[(n['b'],n['m'],n['l']) for n in d['melody']]
for b,m,l in mel:
    L=min(l,2.6)*B*.86
    for s in(0,1):
        add(lead[s],b,sup(m+12,L,s*2-1),.34);add(lead[s],b,sup(m,L,s*2-1,n=5),.16)
        if b>=PK:add(lead[s],b,sup(m+24,L,s*2-1,n=5),.15)
    add(fx,b,pluck(m+24),.16)
mb={round(b,2) for b,_,_ in mel}
for n in d['notes']:   # toques extra nas notas longas: sinos do acorde
    if n['b']>=D0 and round(n['b'],2) not in mb:c=chord(n['b']);add(fx,n['b'],pluck(c[n['lane']%3]+24),.34)
for b in np.arange(PK,80,.25):c=chord(b);
for i,b in enumerate(np.concatenate([np.arange(PK,80,.25),np.arange(CARD+1,END-1,.5)])):
    c=chord(b);add(fx,b,pluck(c[i%3]+24+12*(i%2),.1),.055 if b<80 else .12)
sc=np.ones(N+sr*3)
for b in range(D0,int(END)):
    if b<80 or b>CARD:
        t=T(B);i=int(round(b*B*sr));sc[i:i+len(t)]=np.minimum(sc[i:i+len(t)],1-.8*np.exp(-t*11))
t=T(1.6);o=[]
for s in(0,1):
    ir=flt(np.random.default_rng(s).normal(size=len(t))*np.exp(-t*4.5),[300,7000],'band');ir/=np.sqrt((ir**2).sum())
    w=(lead[s]+pad[s])*sc+fx;o.append((drums*.62+bass*sc+w+.24*fftconvolve(lead[s]+.6*fx,ir)[:len(w)]*sc)[:N])
o=np.tanh(np.stack(o,1)*1.05);k=int(.5*sr);o[-k:]*=np.linspace(1,0,k)[:,None];o*=.9/abs(o).max();wavfile.write(sys.argv[2],sr,(o*32767).astype(np.int16))
