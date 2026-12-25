// "Jingle Bells" (domínio público) em rave, 150 bpm. Cada toque cai numa nota da melodia.
export const TUT_END=13, DROP=16, PEAK=48, CARD=81, END=94;
const E=64,F=65,G=67,C=60,D=62;
const a=[[E,1],[E,1],[E,2]],b=[[E,1],[G,1],[C,1.5],[D,.5]],c=[[E,4]],d=[[F,1],[F,1],[F,1.5],[F,.5]],e=[[F,1],[E,1],[E,1],[E,.5],[E,.5]];
export const melody=[];{let t=DROP;for(const bar of[a,a,b,c,d,e,[[E,1],[D,1],[D,1],[E,1]],[[D,2],[G,2]],a,a,b,c,d,e,[[G,1],[G,1],[F,1],[D,1]],[[C,4]]])for(const[m,l]of bar){melody.push({b:t,m,l});t+=l}}
const n=(b,lane,h,d=0)=>({b,lane,h,d});
export const notes=[n(4,1,'L'),n(6,2,'R'),n(8,1,'L'),n(9,2,'R'),n(10,1,'L'),n(12,0,'L'),n(12,3,'R')];
const dbl=[[0,3],[1,2],[0,2],[1,3]];let k=0,q=0,h=0;const seq={L:[1,0],R:[2,3]},ix={L:0,R:0};
const tap=b=>{const s=h++%2?'R':'L';notes.push(n(b,seq[s][ix[s]++%2],s))};
for(const{b,l}of melody){
 if(l===4){if(b>76){notes.push(n(b,0,'L'),n(b,3,'R'));continue}
  const L=q++%2===0;notes.push(n(b,L?1:2,L?'L':'R',2.5));[1,1.5,2].forEach((x,i)=>notes.push(n(b+x,(L?[3,2,3]:[0,1,0])[i],L?'R':'L')));}
 else if(l===2){const[x,y]=dbl[k++%4];notes.push(n(b,x,'L'),n(b,y,'R'));if(b>=PEAK)tap(b+1)}
 else tap(b);}
notes.sort((x,y)=>x.b-y.b);
const m=(b,en,pt,len)=>({b,en,pt,len});
export const messages=[m(13,'3','Prepara-te',1),m(14,'2','Prepara-te',1),m(15,'1','Prepara-te',1),m(16,'GO!','Já!',2),
 m(20.1,'Nice!','Boa!',2.5),m(26.1,'Perfect!','Perfeito!',2.5),m(31.1,'Nailed it!','Acertaste em cheio!',3),m(36.1,'Keep trying!','Continua a tentar!',3),
 m(41.1,"Let's go, champ!",'Força, campeão!',3.5),m(48,'Faster!','Mais rápido!',2.5),m(53.1,"Don't give up!",'Não desistas!',3),m(59.1,'On fire!','Estás imparável!',3),
 m(65.1,'Stay strong!','Aguenta firme!',3),m(70.1,'Almost there!','Estás quase!',4),m(76.1,'You did it!','Conseguiste!',18)];
