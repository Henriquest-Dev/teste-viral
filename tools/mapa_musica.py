# mapa de toques para música com som original: python3 tools/mapa_musica.py voz.json src/songs/xmasrave.js
import sys,json
o=json.load(open(sys.argv[1]));fx=[a[0] for a in o];lv=[a[2] for a in o];N=[];BPM=146.99815
n=lambda b,l,h,d=0:N.append((round(b,3),l,h,round(d,3)))
# introdução sem batida: toques nas notas cantadas; os dois dedos seguram o "you" até à explosão
for b,l,h in((3.6,1,'L'),(5.05,2,'R'),(6.0,1,'L'),(6.9,2,'R'),(8.2,0,'L'),(10.55,0,'L'),(10.55,3,'R')):n(b,l,h)
n(13.85,1,'L',1.6);n(13.85,2,'R',1.6)
seq=dict(L=[1,0,0,1],R=[2,3,2,3]);ix=dict(L=0,R=0);last='R';dbl=[(0,3),(1,2),(0,2),(1,3)];k=0;q=0;SEM=[63]
def tap(b,h=None):
    global last
    h=h or('L' if last=='R' else 'R');n(b,seq[h][ix[h]%4],h);ix[h]+=1;last=h
for g in range(12):              # grupos de 8 batidas
    b=16+g*8;ls=0 if g<2 else 1 if g<8 else 2
    c=[x for x in(2,3,4,5) if not any(b+x+i in SEM for i in range(3))]
    hb=max(c,key=lambda x:sum(lv[(b+x)*2+i] for i in range(1,5))) if g and g<11 else None
    r=range((b)*2,(b+8)*2)
    off=sorted((h for h in r if h%2 and fx[h]>=.38),key=lambda h:-fx[h])
    ok=[]
    for h in off:
        x=h/2-b
        if x==.5 and True or (hb is not None and hb-.5<=x<=hb+3) or any(abs(h-j)<=2 for j in ok):continue
        ok.append(h)
    ok=ok[:[1,2,3][ls]]
    x=0
    while x<8:
        t=b+x
        if hb is not None and x==hb:
            H='LR'[q%2];O='RL'[q%2];q+=1;n(t,1 if H=='L' else 2,H,1.5);l3=[3,2] if O=='R' else [0,1];n(t+1,l3[0],O)
            if t*2+3<len(fx) and fx[t*2+3]>=.38 and ls:n(t+1.5,l3[1],O)
            last=O;tap(t+2,H);x+=3
            if x<=8 and (t+2)*2+1 in ok:tap(t+2.5)
            continue
        if t not in SEM:
            if x==0 or(ls==2 and x==6 and g%2):l,r2=dbl[k%4];k+=1;n(t,l,'L');n(t,r2,'R')
            else:tap(t)
        if t*2+1 in ok:tap(t+.5)
        x+=1
n(112,0,'L',1.5);n(112,3,'R',1.5);N.sort()
m=[(13,'3','Prepara-te',1),(14,'2','Prepara-te',1),(15,'1','Prepara-te',1),(16,'GO!','Já!',2),(21.1,'Nice!','Boa!',2.5),(27.1,'Get ready!','Vem aí a batida!',3.5),(32,"Let's go!",'Agora é a sério!',2.5),(38.1,'Perfect!','Perfeito!',2.5),(43.1,"Don't stop!",'Não pares!',3),(48,'Nailed it!','Acertaste em cheio!',3),(54.1,'Keep trying!','Continua a tentar!',3),(60.1,"Let's go, champ!",'Força, campeão!',3.5),
(67.1,'On fire!','Estás imparável!',3),(73.1,"Don't give up!",'Não desistas!',3),(80,'Final push!','Último esforço!',3),(86.1,'Stay strong!','Aguenta firme!',3),(92.1,'You got this!','Tu consegues!',3),(98.1,'Almost there!','Estás quase!',3.5),(105.1,'Go, champ!','Força, campeão!',3.5),(112.1,'You did it!','Conseguiste!',12)]
J=lambda r,K:'[\n '+',\n '.join('{'+','.join(f'{a}:{json.dumps(v,ensure_ascii=False)}' for a,v in zip(K,x))+'}' for x in r)+']'
open(sys.argv[2],'w').write(f'// gerado por tools/mapa_musica.py; batida 0 = 45,774 s da música original\nexport const TUT_END=11.4, DROP=16, PEAK=32, PEAK2=48, PEAK3=80, CARD=113.8, END=122, QUIET=16;\nexport const notes='+J(N,'b lane h d'.split())+';\nexport const messages='+J(m,'b en pt len'.split())+';\n')
print(len(N),'toques, fora da batida:',sum(1 for x in N if x[0]>16 and x[0]%1),'seguradas:',sum(1 for x in N if x[3]))
for h in'LR':
    s=[(x[0],x[0]+x[3]) for x in N if x[2]==h];z=[(round((b[0]-a[1])*60/BPM,3),b[0]) for a,b in zip(s,s[1:])];print(h,'intervalo mínimo',min(z))
