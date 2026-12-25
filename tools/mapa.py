# cria o mapa de toques a partir do ataque real da voz/instrumentos: python3 tools/mapa.py ataques.json src/songs/rain.js
import sys,json
on=json.load(open(sys.argv[1]))['on'];N=[]
n=lambda b,l,h,d=0:N.append((b,l,h,d))
for b,l,h in((4,1,'L'),(6,2,'R'),(8,1,'L'),(9,2,'R'),(10,1,'L'),(12,0,'L'),(12,3,'R')):n(b,l,h)
seq=dict(L=[1,0,0,1],R=[2,3,2,3]);ix=dict(L=0,R=0);last='R';dbl=[(0,3),(1,2),(0,2),(1,3)];k=0;q=0
def tap(b,h=None):
    global last
    h=h or('L' if last=='R' else 'R');n(b,seq[h][ix[h]%4],h);ix[h]+=1;last=h
for bar in range(22):
    b=16+bar*4;lv=0 if b<48 else 1 if b<80 else 2
    if bar%4==3 and bar<21:   # segurar + a outra mão continua
        H='LR'[q%2];O='RL'[q%2];q+=1;n(b,1 if H=='L' else 2,H,2.5);ls=[3,2,3] if O=='R' else [0,1,0]
        for i,x in enumerate((1,2) if lv==0 else (1,1.5,2)):n(b+x,ls[i],O)
        last=H;tap(b+3);continue
    off=sorted((x for x in(.5,1.5,2.5,3.5) if not(x==.5 and bar%2==0)),key=lambda x:-on[int((b+x)*2)])[:[1,1,2][lv]]
    off=[x for x in off if on[int((b+x)*2)]>=(.85,.6,.5)[lv]]
    if len(off)==2 and abs(off[0]-off[1])<=1:off=off[:1]
    for x in sorted([0,1,2,3]+off):
        if x==0 and bar%2==0 or x==2 and lv==2 and bar%4==1:l,r=dbl[k%4];k+=1;n(b+x,l,'L');n(b+x,r,'R')
        else:tap(b+x)
n(104,0,'L',1.5);n(104,3,'R',1.5)
N.sort();m=[(13,'3','Prepara-te',1),(14,'2','Prepara-te',1),(15,'1','Prepara-te',1),(16,'GO!','Já!',2),(20.1,'Nice!','Boa!',2.5),(26.1,'Perfect!','Perfeito!',2.5),(32.1,'Keep trying!','Continua a tentar!',3),(38.1,'Nailed it!','Acertaste em cheio!',3),(43.1,"Let's go, champ!",'Força, campeão!',3.5),
(48,'Faster!','Mais rápido!',2.5),(54.1,"Don't give up!",'Não desistas!',3),(60.1,'On fire!','Estás imparável!',3),(66.1,'Stay strong!','Aguenta firme!',3),(72.1,'You got this!','Tu consegues!',3),(80,'Final push!','Último esforço!',3),(86.1,'Almost there!','Estás quase!',3.5),(94.1,'Go, champ!','Força, campeão!',3.5),(104.1,'You did it!','Conseguiste!',12)]
J=lambda r,K:'[\n '+',\n '.join('{'+','.join(f'{k}:{json.dumps(v,ensure_ascii=False)}' for k,v in zip(K,x))+'}' for x in r)+']'
open(sys.argv[2],'w').write('// gerado por tools/mapa.py (142 bpm; batida 16 = subida de tom do refrão final)\nexport const TUT_END=13, DROP=16, PEAK=48, PEAK2=80, CARD=106, END=116;\nexport const notes='+J(N,'b lane h d'.split())+';\nexport const messages='+J(m,'b en pt len'.split())+';\n')
print(len(N),'toques')
for h in'LR':
    s=[(x[0],x[0]+x[3]) for x in N if x[2]==h];print(h,'intervalo mínimo s',round(min(b[0]-a[1] for a,b in zip(s,s[1:]))*60/142,3))
