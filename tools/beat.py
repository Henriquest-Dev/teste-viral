# batida de demonstração sincronizada com src/chart.js: python3 tools/beat.py notas.json bpm estilo saida.wav
import sys,json,numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve,butter,lfilter
d=json.load(open(sys.argv[1]));bpm=float(sys.argv[2]);soft=sys.argv[3]=='smooth';B=60/bpm;sr=48000
N=int(d['END']*B*sr);rng=np.random.default_rng(1);mix=np.zeros(N+sr*3);wet=np.zeros_like(mix)
def add(buf,t,x,g):
    i=int(round(t*sr));e=min(len(buf),i+len(x));buf[i:e]+=x[:e-i]*g
T=lambda s:np.arange(int(s*sr))/sr
f=lambda m:440*2**((m-69)/12)
def kick():
    t=T(.4);return np.sin(2*np.pi*(48*t+ (4.2 if not soft else 2)*(1-np.exp(-t*32))))*np.exp(-t*(8 if not soft else 11))
def hat():
    t=T(.07);b,a=butter(2,7000/(sr/2),'high');return lfilter(b,a,rng.normal(size=len(t)))*np.exp(-t*70)
def clap():
    t=T(.22);b,a=butter(2,[900/(sr/2),5500/(sr/2)],'band');return lfilter(b,a,rng.normal(size=len(t)))*np.exp(-t*20)
def key(m,l):
    t=T(l+.9);w=2*np.pi*f(m)*t;env=np.minimum(1,t/.004)*np.exp(-t*(2.2 if l>.3 else 4.2))
    if soft:return env*(np.sin(w+.9*np.exp(-t*5)*np.sin(w*2))+.25*np.sin(2*w)*np.exp(-t*6))
    return env*sum(np.sin(k*w*(1+dt))/k*np.exp(-t*k*1.6) for k in range(1,7) for dt in(-.0015,.0015))*.6
ch=[[57,60,64],[53,57,60],[60,64,67],[55,59,62]]
scale=[[69,72,76,81],[69,72,77,81],[67,72,76,79],[67,71,74,79]]
for b in range(int(d['END'])):
    bar=(b//4)%4;last=b>=30
    if not last and (not soft or b%2==0):add(mix,b*B,kick(),.75 if not soft else .5)
    if b%2==1 and b>=9 and not last:add(mix,b*B,clap(),.5 if not soft else .16)
    if b>=9 and not last:
        for s in([.5] if soft else [.25,.5,.75]):add(mix,(b+s)*B,hat(),.10 if soft else .16)
    if not last:
        t=T(B*.9);bs=np.tanh(1.6*np.sin(2*np.pi*f(ch[bar][0]-24)*t))*np.minimum(1,t/.01)*np.exp(-t*2.5)
        add(mix,(b+(0 if soft else .5))*B,bs,.32)
    if b%4==0:
        t=T(4*B);env=np.minimum(1,t/.25)*np.minimum(1,(4*B-t)/.25)
        add(wet,b*B,sum(np.sin(2*np.pi*f(m+x)*t*(1+y)) for m in ch[bar] for x in(0,12) for y in(-.002,.002))*env,.018)
for n in d['notes']:
    bar=(int(n['b'])//4)%4;x=key(scale[bar][n['lane']],max(.15,n['d']*B));add(mix,n['b']*B,x,.26);add(wet,n['b']*B,x,.2)
t=T(2.2);out=[]
for s in(2,3):
    ir=np.random.default_rng(s).normal(size=len(t))*np.exp(-t*3.2);b,a=butter(1,4500/(sr/2));ir=lfilter(b,a,ir);ir/=np.sqrt((ir**2).sum());out.append((mix+fftconvolve(wet,ir)[:len(mix)]*(.9 if soft else .55))[:N])
o=np.tanh(np.stack(out,1)*.95);fade=np.ones(N);k=int(.25*sr);fade[-k:]=np.linspace(1,0,k);o*=fade[:,None];o*=.89/abs(o).max()
wavfile.write(sys.argv[4],sr,(o*32767).astype(np.int16))
