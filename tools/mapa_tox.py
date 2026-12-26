# mapa fácil (dois polegares, nunca ao mesmo tempo): python3 tools/mapa_tox.py musica.wav colcheias.npy src/songs/tox.js
import sys,json,numpy as np,scipy.io.wavfile as w
from scipy.signal import butter,sosfiltfilt
sr,x=w.read(sys.argv[1]);m=x.astype(float).mean(1)/32768;e=np.load(sys.argv[2]);I0=26;PRE=.30;T0=e[I0]-PRE
en=np.abs(sosfiltfilt(butter(2,900/(sr/2),'high',output='sos'),m))
def att(T,w=.022):
    a=int((T-w)*sr);s=en[a-400:a+int(2*w*sr)+400];s=np.convolve(s,np.ones(64)/64,'same');g=s[128:]/(s[:-128]+.01)*np.sqrt(s[128:]);i=g[336:-400].argmax()+336;return (a-400+i+96)/sr-T
# frases de 12 colcheias; posições das teclas (0 e 6 bombo, 3 e 9 tarola, 5 paragem do refrão)
F=[(26,[0,3,6,9]),(38,[0,3,6,9]),(50,[0,3,6,9]),(62,[0,3,5,9]),(74,[0,3,6,9]),(86,[0,3,5,9]),(98,[0,3,6,9]),(110,[0,3,5,7,9]),(122,[0,3,6,9]),(134,[0,3,5,9])]
N=[];h=0
for a,ps in F:
    for p in ps:
        g=e[a+p];d=att(g);d=d if abs(d)<.015 else .004;N.append([a+p,g+d-T0,0,'LR'[h]]);h^=1
# final: duas notas compridas, na voz
for a,b in((146,151),(152,157.5)):N.append([a,e[a]+.004-T0,float(np.interp(b,range(len(e)),e))-e[a],'LR'[h]]);h^=1
fim=181;beats=[round(float(e[i]-T0),4) for i in range(I0-3,fim+6,3)]
M=[(9,'3','Prepara-te',1),(10,'2','Prepara-te',1),(11,'1','Prepara-te',1),(12,'GO!','Já!',1.7),(14.3,'Loud!','Bem alto!',1.6),(17,'Perfect!','Perfeito!',1.7),(20.2,"Don't stop!",'Não pares!',1.8),(23,'Keep trying!','Continua a tentar!',1.9),(26,'On fire!','Estás imparável!',1.7),(28.2,'Harder!','Com mais força!',1.7),(31.2,"Don't give up!",'Não desistas!',2),(34.2,'Almost there!','Estás quase!',1.8),(36.2,'Final push!','Último esforço!',1.8),(40.1,'Hold it!','Aguenta!',3.4),(44,'You did it!','Conseguiste!',12)]
J=lambda r,K:'[\n '+',\n '.join('{'+','.join(f'{a}:{json.dumps(v,ensure_ascii=False)}' for a,v in zip(K,q))+'}' for q in r)+']'
R=[(round((i-I0)/3,3),round(t,4),round(d,4),0 if h=='L' else 1,h) for i,t,d,h in N]
open(sys.argv[3],'w').write(f'// gerado por tools/mapa_tox.py; t=0 nos {T0:.4f} s da música; 1 batida = 3 colcheias\nexport const TUT_END=8.6, DROP=12, PEAK=20, PEAK2=28, PEAK3=36, CARD=45, END={(fim-I0)/3:.3f}, QUIET=0;\n// instantes reais de cada batida (o andamento varia); beats[0] é a batida -1\nexport const beats={json.dumps(beats)};\nexport const notes='+J(R,'b t d lane h'.split())+';\nexport const messages='+J(M,'b en pt len'.split())+';\n')
t=np.array([r[1] for r in R]);print('início',T0,'duração',e[fim]-T0,'toques',len(R),'intervalo mín',np.diff(t).min())
for q in'LR':
    s=[(r[1],r[1]+r[2]) for r in R if r[4]==q];print(q,'mesmo dedo: mín',min(b[0]-a[1] for a,b in zip(s,s[1:])))
