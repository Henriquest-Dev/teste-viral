# junta batida rave a um excerto já acelerado: python3 tools/remix.py excerto.wav saida.wav mapa.json
import sys,json,numpy as np,librosa
from scipy.io import wavfile
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt
BPM=142;B=60/BPM;D0,P1,P2,STOP,CARD,END=16,48,80,104,106,116
sr,x=wavfile.read(sys.argv[1]);x=x.astype(np.float32)/32768;assert sr==48000
N=int(END*B*sr);rng=np.random.default_rng(3)
flt=lambda v,c,k,ax=0:sosfilt(butter(2,np.array(c)/(sr/2),k,output='sos'),v,axis=ax)
# alinhamento fino: ataque real dos bombos nos tempos fortes
lead=1.0/float(sys.argv[4]);low=np.abs(sosfiltfilt(butter(3,110/(sr/2),output='sos'),x.mean(1)));w=int(.006*sr);low=np.convolve(low,np.ones(w)/w,'same')
off=[]
for b in range(16,100,4):
    c=int((lead+b*B)*sr);s=low[c-int(.09*sr):c+int(.12*sr)];d=np.diff(s[::48]);off.append(np.argmax(d)/1000-.09)
k=np.arange(16,100,4);ok=abs(np.array(off)-np.median(off))<.035;fit=np.polyfit(k[ok],np.array(off)[ok],1);o=float(np.median(off));print('tempo a corrigir x',round(1+fit[0]/B,6));print('desvio dos bombos ms',np.round(np.array(off)*1000).astype(int).tolist(),'mediana',round(o*1000))
i0=int((lead+o)*sr);x=x[i0:i0+N];x=np.pad(x,((0,N-len(x)),(0,0)))
tun=librosa.estimate_tuning(y=librosa.resample(x.mean(1),orig_sr=sr,target_sr=22050),sr=22050);print('afinação (semitons)',tun)
h=[];p=[]
for c in(0,1):
    a,b=librosa.effects.hpss(x[:,c],margin=(1,1.5));h.append(x[:,c]-b);p.append(b)
h=np.stack(h,1);p=np.stack(p,1)
if len(sys.argv)>3:
    # mapa: força de ataque da voz (meio do estéreo, 250-4500 Hz) em cada meia batida
    v=flt(x.mean(1),[250,4500],'band');v22=librosa.resample(v,orig_sr=sr,target_sr=22050);oe=librosa.onset.onset_strength(y=v22,sr=22050,hop_length=128)
    e=[];r=[];vr=librosa.feature.rms(y=v22,hop_length=128)[0]
    for q in range(int(END*2)):
        c=int(q*.5*B*22050/128)+2;e.append(float(oe[max(0,c-7):c+9].max()));r.append(float(vr[c:c+18].mean()))
    json.dump(dict(on=e,rms=r),open(sys.argv[3],'w'))
Z=lambda:np.zeros(N+sr*3);dr,ba,fx=Z(),Z(),Z();pad=[Z(),Z()]
def add(buf,b,v,g):
    i=int(round(b*B*sr));e=min(len(buf),i+len(v));buf[i:e]+=v[:max(0,e-i)]*g
T=lambda s:np.arange(int(s*sr))/sr
f=lambda m:440*2**((m-69+tun)/12)
noise=lambda n:rng.normal(size=n)
t=T(.36);kick=np.tanh(3.2*np.sin(2*np.pi*(49*t+5.2*(1-np.exp(-t*38))))*np.exp(-t*7.5))+flt(noise(len(t)),3000,'high')*np.exp(-t*300)*.3
t=T(.25);clap=flt(noise(len(t)),[900,7000],'band')*(np.exp(-t*18)+.6*np.exp(-abs(t-.012)*400))
t=T(.15);hat=flt(noise(len(t)),8000,'high')*np.exp(-t*22)
t=T(.13);sle=sum(np.sin(2*np.pi*q*t+q) for q in(4310,5230,6170,7420,8890))*np.exp(-t*32)*.25+flt(noise(len(t)),6000,'high')*np.exp(-t*45)*.4
t=T(.12);sn=flt(noise(len(t)),[400,9000],'band')*np.exp(-t*28)+np.sin(2*np.pi*210*t)*np.exp(-t*35)
def sup(m,l,side,n=7):
    t=T(l+.1);env=np.minimum(1,t/.004)*np.where(t<l,.7+.3*np.exp(-t*9),.7*np.exp(-(t-l)*35))
    y=0
    for i in range(n):
        ph=rng.random();fr=f(m)*2**(((i-n//2)*8+side*3)/1200);K=int(min(24,9000/fr));y=y+sum(np.sin(2*np.pi*k*(fr*t+ph))/k for k in range(1,K+1))
    return y/n*env*.6
def bell(m):
    t=T(.9);return np.exp(-t*6)*np.sin(2*np.pi*f(m)*t+1.2*np.exp(-t*12)*np.sin(4*np.pi*f(m)*t))+.3*np.exp(-t*9)*np.sin(8*np.pi*f(m)*t)
# acordes por 2 batidas (baixo, notas) lidos na análise do refrão em si maior
Bm=(35,[59,63,66]);As=(34,[58,61,66]);Gs=(32,[59,63,68]);Fs=(30,[58,61,66]);Ee=(28,[59,64,68]);Ds=(27,[59,63,66]);D7=(27,[58,61,67]);Cs=(37,[59,61,68]);Fq=(30,[59,61,66]);B7=(35,[59,63,66])
A=[Bm,Bm,As,As,Gs,Gs,Fs,Fs,Ee,Ee,Ds,Gs,Cs,Cs,Fq,Fq];C=[Bm,Bm,As,D7,Gs,Cs,Fs,B7,Ee,Ee,Ds,Gs,Cs,Cs,Fq,Fs];prog=A+C+C[:12]
for b in range(D0,STOP):
    r,ns=prog[int((b-D0)//2)];big=b>=P1
    add(dr,b,kick,1);add(dr,b+.5,hat,.34)
    if b%2:add(dr,b,clap,.42)
    for q in(0,.5):add(dr,b+q,sle,.42 if q else .26)
    for q in(.25,.5,.75):
        t=T(B*.24);m=r+12 if r<30 else r;s=2*np.pi*f(m)*t;v=np.tanh(1.8*(np.sin(s)+.5*np.sin(2*s)+.3*np.sin(3*s)))*np.minimum(1,t/.003)*np.minimum(1,(B*.24-t)/.01);add(ba,b+q,v,.36)
    if (b-D0)%2==0:
        for q,l in((.5,.3),(1.25,.2),(1.5,.35)) if big else((.5,.35),(1.5,.35)):
            for s in(0,1):
                for m in ns:add(pad[s],b+q,sup(m,l*B,s*2-1,5 if not big else 7),.085)
    for j,q in enumerate((0,.25,.5,.75) if big else (0,.5)):add(fx,b+q,bell(ns[(b*2+j)%3]+24),.06 if big else .075)
for b in range(0,13):
    add(dr,b,kick,.35+.4*b/13)
    for q in(0,.5):add(dr,b+q,sle,.36)
for b in np.arange(8,13,.5):add(dr,b,sn,.08+.03*(b-8))
for b in np.arange(13,16,.25):add(dr,b,sn,.22+.13*(b-13))
for b in np.arange(4,16):add(fx,b,bell([75,82,80,82][int(b)%4]+0),.10)
for a,e in((8,16),(44,48),(76,80)):
    t=T((e-a)*B);u=t/t[-1];add(fx,a,flt(noise(len(t)),2500,'high')*u**2*.20+np.sin(2*np.pi*np.cumsum(180+900*u**2)/sr)*u**2*.07,1)
for b in(D0,P1,P2,STOP):
    t=T(2.2);add(fx,b,flt(noise(len(t)),3500,'high')*np.exp(-t*2.4)*.8+np.sin(2*np.pi*45*t)*np.exp(-t*4),.3)
for b in np.arange(STOP,END-1,.5):add(fx,b,bell([73,80,83,78][int(b*2)%4]),.09);add(dr,b,sle,.22)
sc=np.ones(N+sr*3)
for b in range(D0,STOP):
    t=T(B);i=int(round(b*B*sr));sc[i:i+len(t)]=np.minimum(sc[i:i+len(t)],1-.8*np.exp(-t*11))
hp=flt(h,140,'high');g=np.ones(N);a,b=int(D0*B*sr),int(STOP*B*sr)
g=np.zeros(N);g[a:b]=1;g=np.convolve(g,np.ones(480)/480,'same')[:,None]
orig=(h+p)*(1-g)+(hp*(.35+.65*sc[:N,None])+.25*flt(p,200,'high'))*g
lv=np.sqrt((orig[a:b]**2).mean());orig*=.17/lv
t=T(1.4);o2=[]
for s in(0,1):
    ir=flt(np.random.default_rng(s).normal(size=len(t))*np.exp(-t*5),[300,7000],'band');ir/=np.sqrt((ir**2).sum());we=pad[s]*sc+fx
    o2.append((dr*.55+ba*sc*.9+we+.22*fftconvolve(we,ir)[:len(we)])[:N])
o2=np.stack(o2,1)*.56;print('voz/original rms .17, batida rms',round(float(np.sqrt((o2[a:b]**2).mean())),3))
m=np.tanh((orig*1.85+o2)*1.05);k=int(1.6*sr);m[-k:]*=(np.linspace(1,0,k)**1.3)[:,None];m*=.9/abs(m).max();wavfile.write(sys.argv[2],sr,(m*32767).astype(np.int16))
