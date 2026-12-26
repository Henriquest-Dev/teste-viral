import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {themes} from './themes.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import * as TOX from './tox.js';
import {thumbGeometry,thumbMaterial,tipAt,skins} from './thumb.js';

const q=new URLSearchParams(location.search), T=themes[q.get('theme')]||themes.neon,dream=T.dream;
const {notes,messages,TUT_END,END,DROP,PEAK,PEAK2=1e9,PEAK3=1e9,QUIET=0,CARD,beats}=await import(`./songs/${T.song}.js`);
const bands=await fetch(`src/songs/${T.song}.bands.json`).then(x=>x.ok?x.json():null).catch(()=>null);
const W=1080,H=1920,SPEED=T.speed,FAR=-12.8,BPM=+q.get('bpm')||T.bpm,B=60/BPM;
// músicas tocadas à mão têm o instante real de cada batida; as outras usam andamento fixo
const tb=b=>{if(!beats)return b*B;const i=Math.min(beats.length-2,Math.max(0,Math.floor(b)+1));return beats[i]+(beats[i+1]-beats[i])*(b+1-i)};
const bt=t=>{if(!beats)return t/B;let i=0;while(i<beats.length-2&&beats[i+1]<=t)i++;return i-1+(t-beats[i])/(beats[i+1]-beats[i])};
const chart=notes.map(n=>beats?n:({...n,t:n.b*B,d:n.d*B})),two2=T.lanes===2,W1=two2?1.62:.88,DUR=tb(END);
const col=h=>new THREE.Color(T[h]);
const ADD=dream?THREE.NormalBlending:THREE.AdditiveBlending;
const stage=document.getElementById('stage'); if(dream)stage.classList.add('dream');
const $=i=>document.getElementById(i);

const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});
R.setSize(W,H);R.toneMapping=dream?THREE.NeutralToneMapping:THREE.ACESFilmicToneMapping;R.toneMappingExposure=T.expo;stage.prepend(R.domElement);
const S=new THREE.Scene(),cam=new THREE.PerspectiveCamera(50,W/H,.1,200);
const camBase=new THREE.Vector3(0,6.3,7.9);

// curva da pista: sobe ao longe, para as teclas distantes ficarem viradas para quem joga
const BEND=`float bend(float z){float d=max(0.,-z-3.);return .016*d*d;}`;
const bendY=z=>{const d=Math.max(0,-z-3);return .016*d*d};
const bendMat=m=>{m.onBeforeCompile=s=>{s.vertexShader=BEND+'\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ntransformed.y+=bend((modelMatrix*vec4(transformed,1.)).z)/length(modelMatrix[1].xyz);')};return m};
const clock={value:0},beat={value:0},en={value:0},ph={value:0},flash={value:0};
const NB=42,bandTex=new THREE.DataTexture(new Uint8Array(NB*4),NB,1);bandTex.magFilter=THREE.LinearFilter;const spec={value:bandTex};
const NOISE=`float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*ns(p);p=p*2.03+7.;a*=.5;}return s;}`;
const sh=(u,frag,{noBend,...o}={})=>new THREE.ShaderMaterial({uniforms:{t:clock,beat,en,ph,flash,spec,cL:{value:col('L')},cR:{value:col('R')},...u},transparent:true,depthWrite:false,blending:ADD,...o,
 vertexShader:`${BEND}
 varying vec2 v;varying vec3 w;void main(){v=uv;vec4 p=modelMatrix*vec4(position,1.);${noBend?'':'p.y+=bend(p.z);'}w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,
 fragmentShader:`uniform float t,beat,en,ph,flash;uniform sampler2D spec;uniform vec3 cL,cR;varying vec2 v;varying vec3 w;${NOISE}${frag}`});

const rnd=(a,b)=>{const s=Math.sin(a*127.1+b*311.7)*43758.5453;return s-Math.floor(s)};
const cl=x=>Math.min(1,Math.max(0,x));
// ambiente de reflexos: metade quente, metade fria
{const e=new THREE.Scene();const p=(c,i,x,y,z,sx,sy)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(sx,sy),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)};
 e.background=new THREE.Color(T.env);
 p(T.L,dream?3:7,-7,3,-3,3,6);p(T.R,dream?3:7,7,3,-3,3,6);p('#ffffff',dream?4:5,0,8,-5,7,1.1);p('#ffffff',2,0,5,8,5,.6);
 S.environment=new THREE.PMREMGenerator(R).fromScene(e,.02).texture;}

// fundo
const bg=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{t:clock,beat,en,ph,flash,spec,cL:{value:col('L')},cR:{value:col('R')}},
 vertexShader:`varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,1.,1.);}`,
 fragmentShader:`uniform float t,beat,en,ph,flash;uniform sampler2D spec;uniform vec3 cL,cR;varying vec2 v;${NOISE}
 ${T.tox?TOX.bgFrag:`void main(){vec2 p=(v-vec2(.5,.835))*vec2(1.,1.7778);float r=length(p);float side=smoothstep(-.22,.22,p.x);vec3 sc=mix(cL,cR,side);
 float n=fbm(p*3.2+vec2(t*.05,-t*.03)+fbm(p*2.+t*.04));
 ${dream?`vec3 c=mix(vec3(.30,.50,1.),vec3(1.,.50,.78),smoothstep(.1,.85,v.y+.25*n-.1));c=mix(c,vec3(1.,.82,.88),smoothstep(.45,.85,n)*.75);c+=vec3(.45,.35,.35)*exp(-r*r*9.);
 for(int i=0;i<14;i++){float f=float(i);vec2 o=vec2(hash(vec2(f,1.)),hash(vec2(f,2.)));o.y=fract(o.y+t*.015);float R=.025+.07*hash(vec2(f,3.));float d=length((v-o)*vec2(1.,1.7778));c+=.10*smoothstep(R,R-.012,d);}`
 :`vec3 c=mix(vec3(.004,.007,.018),vec3(.012,.024,.05),v.y);c+=sc*exp(-r*4.2)*(.03+.22*n*n);c+=sc*.02*smoothstep(.45,.8,n);`}
 ${T.rave?`float an=atan(p.x,p.y);float E=en*${T.rave.toFixed(2)};
 float l1=pow(max(0.,sin(an*7.+t*1.3+sin(t*.7)*2.)),40.),l2=pow(max(0.,sin(an*9.-t*1.7+2.)),60.);
 vec3 gold=vec3(1.,.62,.16);c+=E*(cL*l1+cR*l2)*exp(-r*1.1)*(.10+.42*beat);c+=E*gold*pow(max(0.,sin(an*5.+t*.9)),90.)*.35*exp(-r);
 for(int i=0;i<3;i++){float R=(ph+float(i))*.42;c+=E*mix(cL,cR,mod(float(i)+floor(t*2.5),2.))*exp(-abs(r-R)*(26.-R*8.))*.30*exp(-R*1.4);}
 float au=fbm(vec2(p.x*3.+t*.25,t*.2));c+=E*mix(cR,cL,au)*smoothstep(.12,.0,abs(p.y+.12-.25*au+.05*sin(p.x*9.+t*2.)))*.16;c+=flash*mix(sc,vec3(1.),.3)*.2;`:''}
 vec2 g=v*vec2(90.,160.);vec2 id=floor(g);float s=step(.985,hash(id));float tw=.5+.5*sin(t*2.+40.*hash(id+3.));c+=s*tw*smoothstep(.35,0.,length(fract(g)-.5))*${dream?'.7':'.55'};
 ${dream?'c=pow(max(c,0.),vec3(1.75));':''}gl_FragColor=vec4(c,1.);}`}`}));
bg.frustumCulled=false;bg.renderOrder=-10;S.add(bg);

// halo com equalizador radial (a pontuação vive lá dentro)
const halo=new THREE.Mesh(new THREE.PlaneGeometry(1,1),sh({},T.tox?TOX.haloFrag:`
void main(){vec2 p=(v-.5)*2.;float r=length(p),a=atan(p.x,p.y);vec3 c=mix(cL,cR,smoothstep(-.16,.16,p.x));
 float N=84.;float k=floor((a/6.28318+.5)*N);float f=abs(fract((a/6.28318+.5)*N)-.5);float m=abs(k+.5-N*.5);
 float h=.02+${bands?'.17*texture2D(spec,vec2((41.-m+.5)/42.,.5)).r':'.15*pow(ns(vec2(m*.45,t*3.)),2.)*(.7+.6*beat)'};
 float ring=exp(-pow((r-.62)/.006,2.))*1.6+exp(-abs(r-.62)*16.)*.22;
 float bars=smoothstep(.3,.2,f)*smoothstep(.665,.672,r)*smoothstep(.675+h,.668+h,r);
 float A=ring+bars*1.1;gl_FragColor=vec4(c*${dream?'1.':'1.5'},A);if(${dream?'true':'false'}){float d=smoothstep(.62,.61,r)*.5;gl_FragColor=vec4(mix(vec3(1.),c,clamp(A,0.,1.)),max(d,min(A,1.)));}}`,{noBend:true,depthTest:false,...(T.tox?{blending:THREE.NormalBlending}:{})}));
halo.renderOrder=-5;S.add(halo);

// pista
const flat=(w,l,seg=60)=>{const g=new THREE.PlaneGeometry(w,l,1,seg);g.rotateX(-Math.PI/2);return g};
const LEN=-FAR+5.5, MID=(FAR+5.5)/2;
const tg=flat(4.16,LEN);{const p=tg.attributes.position,c=[];for(let i=0;i<p.count;i++){const z=p.getZ(i)+MID;c.push(1,1,1,Math.min(1,Math.max(0,(z-FAR)/2.5)))}tg.setAttribute('color',new THREE.Float32BufferAttribute(c,4));}
const track=new THREE.Mesh(tg,bendMat(new THREE.MeshPhysicalMaterial({vertexColors:true,depthWrite:false,color:T.track,roughness:dream?.22:.2,metalness:dream?0:.5,clearcoat:1,clearcoatRoughness:.08,transparent:true,opacity:dream?.55:.96})));
track.position.set(0,0,MID);S.add(track);
const lines=new THREE.Mesh(flat(4.5,LEN),T.tox?sh({},TOX.roadFrag(SPEED,FAR),{blending:THREE.NormalBlending}):sh({},`void main(){float x=w.x;vec3 c=mix(cL,cR,smoothstep(-.6,.6,x));
 float e=exp(-abs(abs(x)-2.1)/.018)*2.2+exp(-abs(abs(x)-2.1)/.10)*.35;
 float l=0.;for(int i=-1;i<2;i++)l+=exp(-pow((x-float(i))/.009,2.));
 float z=fract((w.z-t*${SPEED}.${''}0)/${(SPEED/2).toFixed(2)});float b=smoothstep(.985,1.,z)*step(abs(x),2.08);
 float fade=smoothstep(${FAR.toFixed(2)},${(FAR+3).toFixed(2)},w.z)*smoothstep(5.4,2.,w.z);
 vec2 cell=vec2(floor(x),floor((w.z-t*${(SPEED).toFixed(2)})/2.));float lit=step(.62,hash(cell+floor(t/${(60/BPM).toFixed(5)})*vec2(3.,7.)))*step(abs(x),2.);
 float hit=exp(-abs(w.z)/.02)*step(abs(x),2.1);
 vec3 o=c*e+vec3(${dream?'1.':'.55,.65,.8'})*(l*.45+b*.14)+mix(c,vec3(1.),.6)*hit*1.5;o+=${dream?'0.':'1.'}*c*lit*(.03+.14*beat)*en*${(T.rave||0).toFixed(2)};float A=max(max(o.r,o.g),o.b);
 gl_FragColor=vec4(${dream?'o/max(A,.001)':'o'},${dream?'min(A,1.)*':''}fade);}`.replace(`${SPEED}.0`,SPEED.toFixed(2))));
lines.position.set(0,.012,MID);lines.renderOrder=2;S.add(lines);

// colunas de luz laterais
const pillars=[];
if(!T.xmas&&!T.tox)for(let i=0;i<13;i++)for(const s of[-1,1]){const h=s<0?'L':'R';
 const m=new THREE.Mesh(new RoundedBoxGeometry(.2,1,.2,3,.06),new THREE.ShaderMaterial({uniforms:{c:{value:col(h)}},transparent:true,vertexShader:`varying vec3 p,n;varying float d;void main(){p=position;n=normal;vec4 m=modelViewMatrix*vec4(position,1.);d=-m.z;gl_Position=projectionMatrix*m;}`,
  fragmentShader:`uniform vec3 c;varying vec3 p,n;varying float d;void main(){float y=p.y+.5;float e=smoothstep(.055,.1,abs(p.x));float cap=smoothstep(.93,1.,y);vec3 k=c*(.05+.75*pow(y,2.6)+e*.25*y)+mix(c,vec3(1.),.35)*cap*.9;k+=vec3(.5)*smoothstep(.02,.0,abs(p.x+.045))*y*.35;gl_FragColor=vec4(${dream?'mix(vec3(1.),c,.35+.6*pow(y,1.5))':'k'},smoothstep(0.,.35,y)*smoothstep(32.,14.,d)*${dream?'.75':'.95'});}`}));
 m.position.set(s*(2.75+.012*i*i),0,-2.4-i*1.35);m.userData={i};S.add(m);pillars.push(m);}

// cenário em movimento: arcos, neve, árvores e prendas, sempre a vir na direção de quem joga
const movers=[],wrap=(x,L)=>((x%L)+L)%L;
if(T.tox)TOX.build({S,T,sh,col,SPEED,bendY,clock,beat,en,flash,rnd,cl,movers,ADD});
if(T.rave&&!T.tox){const GAP=2*B*SPEED,NG=Math.ceil(26/GAP);
 for(let i=0;i<NG;i++){const m=new THREE.Mesh(new THREE.TorusGeometry(3.15,.028,10,90,Math.PI),new THREE.MeshBasicMaterial({color:col(i%2?'L':'R'),transparent:true,blending:ADD,depthWrite:false}));m.renderOrder=3;S.add(m);
  movers.push(t=>{const z=wrap(t*SPEED+i*GAP,NG*GAP)-NG*GAP+7;m.position.set(0,bendY(z)-.1,z);const k=en.value*T.rave;m.visible=z>-16&&k>.02;m.scale.setScalar(1+.05*beat.value);m.material.opacity=k*(.25+.6*beat.value)*cl((z+16)/6)*cl((.5-z)/4)});}
 const N=T.xmas?900:350,g=new THREE.BufferGeometry(),a=new Float32Array(N*3),q=new Float32Array(N);for(let i=0;i<N;i++){a.set([(rnd(i,1)-.5)*22,rnd(i,2)*13-1,rnd(i,3)*30],i*3);q[i]=rnd(i,4)}
 g.setAttribute('position',new THREE.BufferAttribute(a,3));g.setAttribute('q',new THREE.BufferAttribute(q,1));
 const sn=new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:ADD,uniforms:{t:clock,beat,en,cL:{value:col('L')},cR:{value:col('R')}},
  vertexShader:`uniform float t,beat;attribute float q;varying float k,a;void main(){k=q;vec3 p=position;p.z=mod(p.z+t*(3.+4.*q),30.)-23.;p.y=mod(p.y-t*(.7+q),13.)-1.;p.x+=sin(t*1.3+q*40.)*.4;vec4 m=modelViewMatrix*vec4(p,1.);a=smoothstep(-23.,-15.,p.z)*smoothstep(2.5,5.,-m.z);gl_Position=projectionMatrix*m;gl_PointSize=min((40.+90.*q*q)*(1.+.35*beat)/max(.5,-m.z),15.)*1.6;}`,
  fragmentShader:`uniform float en;uniform vec3 cL,cR;varying float k,a;void main(){float r=length(gl_PointCoord-.5)*2.;vec3 c=${T.xmas?'mix(vec3(.85,.93,1.),k>.9?vec3(1.,.7,.25):vec3(1.),.6)':'mix(cL,cR,step(.5,k))'};gl_FragColor=vec4(c,a*(.35+.45*en)*smoothstep(1.,.0,r)*(.4+.6*k));}`}));sn.frustumCulled=false;sn.renderOrder=3;S.add(sn);}
if(T.xmas){
 const vs=`varying vec2 v;varying vec3 n,e;varying float d;void main(){v=uv;vec4 m=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);e=normalize(-m.xyz);d=-m.z;gl_Position=projectionMatrix*m;}`;
 const treeM=k=>new THREE.ShaderMaterial({transparent:true,uniforms:{t:clock,beat,en,s:{value:k},o:{value:1},c:{value:col(k%2?'L':'R')}},vertexShader:vs,fragmentShader:`uniform float t,beat,en,s,o;uniform vec3 c;varying vec2 v;varying vec3 n,e;
  float h(float x){return fract(sin(x*91.7)*4375.5);}void main(){float f=pow(clamp(1.-abs(dot(normalize(n),e)),0.,1.),2.);vec3 k=vec3(.004,.05,.03)*(1.+2.*max(0.,n.x*.3+n.y))+vec3(.05,.9,.45)*f*.5*(.5+beat);
  float edge=exp(-clamp(v.y,0.,1.)/.035);k+=mix(vec3(.6,1.,.8),vec3(1.),beat)*edge*(.5+.6*beat);
  float y=v.y*3.2+v.x*1.;float row=floor(y);vec2 g=vec2(fract(v.x*11.+row*.37)-.5,(fract(y)-.5)*1.1);float id=floor(v.x*11.+row*.37)+row*13.+s*7.;float r=length(g);
  vec3 b=h(id)<.34?vec3(1.,.12,.2):h(id)<.67?vec3(1.,.7,.15):vec3(.25,.75,1.);float on=.35+.9*step(.5,fract(h(id+3.)+floor(t*5.)*.5))*(.5+beat);
  k+=b*(smoothstep(.2,.1,r)*1.5+exp(-r*6.)*.5)*on*(1.-v.y*.6);gl_FragColor=vec4(k,o);}`});
 const starS=new THREE.Shape();for(let i=0;i<10;i++){const a=i*Math.PI/5+Math.PI/2,R=i%2?.13:.31;starS[i?'lineTo':'moveTo'](Math.cos(a)*R,Math.sin(a)*R)}
 const starG=new THREE.ExtrudeGeometry(starS,{depth:.06,bevelSize:.02,bevelThickness:.02,bevelSegments:2});
 const giftM=(a,b)=>new THREE.ShaderMaterial({transparent:true,uniforms:{beat,o:{value:1},a:{value:new THREE.Color(a)},b:{value:new THREE.Color(b)}},vertexShader:vs,fragmentShader:`uniform float beat,o;uniform vec3 a,b;varying vec2 v;varying vec3 n,e;void main(){vec2 p=abs(v-.5);float r=step(min(p.x,p.y),.085);float ed=smoothstep(.44,.5,max(p.x,p.y));float l=.45+.55*max(0.,dot(normalize(n),normalize(vec3(.2,.9,.5))));vec3 k=mix(a*.55,b*1.05,r)*l+mix(a,vec3(1.),.4)*ed*(.35+.6*beat);gl_FragColor=vec4(k,o);}`});
 const G=3.1,NT=8,L=G*NT;
 for(let i=0;i<NT;i++)for(const s of[-1,1]){const g=new THREE.Group(),mats=[],tree=(i+(s>0?1:0))%2===0;
  if(tree){for(let j=0;j<3;j++){const m=treeM(i*3+j);mats.push(m);const c=new THREE.Mesh(new THREE.ConeGeometry(1.05-.24*j,1.25,40,1,true),m);c.position.y=.75+j*.68;g.add(c)}
   const sm=new THREE.MeshBasicMaterial({color:new THREE.Color('#ffc24a').multiplyScalar(1.5),transparent:true});mats.push(sm);const st=new THREE.Mesh(starG,sm);st.position.y=3.05;g.add(st);g.userData.star=st}
  else{const P=[['#ff2440','#ffd27a',1.05,0],['#12c06c','#ffffff',.72,1]];if(i%4>1)P.reverse();let y=0;P.forEach(([a,b,z])=>{const m=giftM(a,b);mats.push(m);const c=new THREE.Mesh(new RoundedBoxGeometry(z,z,z,3,.05),m);c.position.y=y+z/2;y+=z;c.userData={y:c.position.y};g.add(c);
    });const bm=new THREE.MeshBasicMaterial({color:'#ffd27a',transparent:true});mats.push(bm);for(const q of[-1,1]){const w=new THREE.Mesh(new THREE.TorusGeometry(.17,.05,10,30),bm);w.position.set(q*.17,y+.12,0);w.rotation.z=q*.5;g.add(w)}}
  S.add(g);movers.push(t=>{const z=wrap(t*SPEED*.55+i*G,L)-L+4.5;const e=en.value,hop=Math.abs(Math.sin(Math.PI*(t/B+(tree?0:.5))));
   g.position.set(s*(3.75+(tree?.15:0)),bendY(z)-.35+(tree?0:hop*.55*e),z);const q=1-beat.value*.13*e;g.scale.set(1+beat.value*.08*e,tree?q:1,1+beat.value*.08*e);g.rotation.z=(tree?.09:.12)*e*Math.sin(Math.PI*t/B);g.rotation.y=tree?t*.9:Math.sin(t*2+i)*.6;if(g.userData.star)g.userData.star.rotation.y=t*2;
   const o=cl((z+L-4.5)/5)*cl((3.6-z)/2);mats.forEach(m=>{if(m.uniforms)m.uniforms.o.value=o;else m.opacity=o})});}
}

// teclas
const X=l=>two2?(l?1:-1):l-1.5,FONT=T.font||'800 150px Unbounded',canvasTex=(txt)=>{const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.fillStyle='#fff';g.font=FONT;g.textAlign='center';g.textBaseline='middle';g.fillText(txt,128,136);const t=new THREE.CanvasTexture(c);t.anisotropy=16;return t};
await document.fonts.load(FONT);if(T.tox)stage.classList.add('tox');await document.fonts.load('500 20px Unbounded');
const letter={L:canvasTex('L'),R:canvasTex('R')};
const tiles=chart.map(n=>{const len=n.d?n.d*SPEED:two2?1.75:1.55,g=new THREE.Group(),c=col(n.h),near={value:0},prog={value:0},alpha={value:1};
 const geo=n.d?new THREE.BoxGeometry(W1-.02,.2,len-.02,1,1,24):new RoundedBoxGeometry(W1,.2,len,5,.09);
 const body=new THREE.Mesh(geo,bendMat(new THREE.MeshPhysicalMaterial({color:T.body,roughness:.16,metalness:.25,clearcoat:1,clearcoatRoughness:.05,emissive:c,emissiveIntensity:dream?.12:.1})));body.position.y=.13;g.add(body);
 const top=new THREE.Mesh(flat(W1,len,n.d?24:1),sh({c:{value:c},len:{value:len},near,hold:{value:n.d?1:0},map:{value:letter[n.h]}},`uniform vec3 c;uniform float len,near,hold;uniform sampler2D map;const float W=${W1.toFixed(3)};
 float rb(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
 void main(){vec2 p=(v-.5)*vec2(W,len);float d=rb(p,vec2(W*.5-.035,len*.5-.035),.09);
 float edge=exp(-abs(d)/.012)*1.7+exp(-abs(d)/.05)*.4;float in_=smoothstep(.0,-.01,d);float f=1.-v.y;
 float fill=in_*(hold>.5?.35+.25*sin(v.y*len*9.+t*10.):.10+.75*pow(f,2.2));
 vec2 u=(p-vec2(0.,-len*.5+${two2?'.98':'.66'}))/vec2(${two2?'1.25,1.55':'.74,1.12'})+.5;float tx=(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.)?texture2D(map,u).a:0.;
 ${T.tox?TOX.tileWear:''}
 float line=hold*exp(-abs(p.x)/.012)*step(-len*.5+1.05,p.y)*in_;
 vec3 o=c*(edge+fill*(.55+near*.5))*1.25;o=mix(o,vec3(1.),clamp(tx+line,0.,1.));
 float A=clamp(max(edge,fill)+tx+line,0.,1.);gl_FragColor=vec4(o,A);}`,{blending:THREE.NormalBlending}));top.position.y=.25;top.renderOrder=4;g.add(top);
 const glow=new THREE.Mesh(flat(W1+1.22,len+1.2,24),sh({c:{value:c},len:{value:len}},`uniform vec3 c;uniform float len;void main(){vec2 p=(v-.5)*vec2(${(W1+1.22).toFixed(3)},len+1.2);vec2 q=max(abs(p)-vec2(${(W1/2-.06).toFixed(3)},len*.5-.05),0.);float a=exp(-length(q)*4.6)*smoothstep(${(W1/2+.61).toFixed(3)},${(W1/2+.06).toFixed(3)},abs(p.x))*smoothstep(len*.5+.6,len*.5-.05,abs(p.y));gl_FragColor=vec4(${dream?'c*.45':'c'},a*${dream?'.5':'.42'});}`));glow.position.y=.02;glow.renderOrder=1;g.add(glow);
 S.add(g);return{n,len,g,near,mats:[body.material]}});

// ligação das teclas duplas
const pairs=[];chart.forEach((a,i)=>chart.forEach((b,j)=>{if(j>i&&a.t===b.t){const x0=X(Math.min(a.lane,b.lane))+.44,x1=X(Math.max(a.lane,b.lane))-.44,w=x1-x0;if(w<.05)return;
 const m=new THREE.Mesh(flat(w,.7,6),sh({},`void main(){float y=(v.y-.5)*.7;float n=(ns(vec2(w.x*5.,t*14.))-.5)*.10*sin(v.x*3.1416);vec3 c=mix(cL,cR,v.x);
 float a=exp(-abs(y-n)/.02)+exp(-abs(y+n*.8)/.012)*.7+exp(-abs(y)/.11)*.45;gl_FragColor=vec4(mix(c,vec3(1.),exp(-abs(y-n)/.012)*.8)*${dream?'1.':'1.6'},min(a,1.));}`));
 m.position.set((x0+x1)/2,.24,0);m.renderOrder=5;S.add(m);pairs.push({t:a.t,m});}}));

// alvos, anéis de aproximação e impactos
const disc=(frag,u,size,o)=>{const m=new THREE.Mesh(flat(size,size,1),sh(u,frag,o));m.renderOrder=6;S.add(m);return m};
const pads=(two2?[0,1]:[0,1,2,3]).map(l=>{const h=l<(two2?1:2)?'L':'R';const u={c:{value:col(h)},on:{value:0},ap:{value:-1}};
 const m=disc(`uniform vec3 c;uniform float on,ap;void main(){float r=length(v-.5)*3.2;float a=exp(-abs(r-.36)/.012)*(.55+.35*on)+exp(-abs(r-.36)/.06)*(.10+on*.15)+smoothstep(.35,.0,r)*on*.12+smoothstep(.06,.045,r)*(.6+on);
 float R=.36+0.46*ap;float b=ap>=0.?(exp(-abs(r-R)/.02)*1.0+exp(-abs(r-R)/.08)*.16)*smoothstep(1.,.75,ap):0.;gl_FragColor=vec4(mix(c,vec3(1.),${dream?'.15':'.25'})*${dream?'1.':'1.3'},min((a+b)*${dream?'1.9':'1.'},1.));}`,u,3.2);
 m.position.set(X(l),.3,.25);if(two2)m.scale.set(1.5,1,1.5);return{u,m}});
const hits=chart.map(n=>{const u={c:{value:col(n.h)},a:{value:0}};
 const m=disc(`uniform vec3 c;uniform float a;void main(){vec2 p=(v-.5)*5.;float r=length(p);float R=.35+1.1*(1.-pow(1.-a,3.));float k=1.-a;float an=atan(p.y,p.x);
 float ray=pow(ns(vec2(an*7.,3.)),3.)*exp(-r*1.5)*2.;float o=exp(-abs(r-R)/.024)*k*.75+exp(-abs(r-R*.72)/.016)*k*.3+ray*k*.35;o*=smoothstep(2.5,1.9,r);gl_FragColor=vec4(mix(c,vec3(1.),0.)*${dream?'1.':'1.4'},min(o,1.));}`,u,5);
 m.position.set(X(n.lane),.31,.25);
 const beamU={c:{value:col(n.h)},a:u.a};const b=new THREE.Mesh(new THREE.PlaneGeometry(1.1,4.4),sh(beamU,`uniform vec3 c;uniform float a;void main(){float x=abs(v.x-.5)*2.;float o=(exp(-x*x*9.)*.16+exp(-x*x*90.)*.12)*pow(1.-v.y,1.7)*pow(1.-a,1.5);gl_FragColor=vec4(c*1.3,o);}`,{noBend:true,side:2}));b.position.set(X(n.lane),2.4,-.02);b.renderOrder=6;S.add(b);
 return{n,u,m,b}});
// faíscas determinísticas
const PN=70,pg=new THREE.BufferGeometry(),pp=new Float32Array(chart.length*PN*3),pc=new Float32Array(chart.length*PN*4);
pg.setAttribute('position',new THREE.BufferAttribute(pp,3));pg.setAttribute('color',new THREE.BufferAttribute(pc,4));
const sparks=new THREE.Points(pg,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:ADD,vertexColors:true,vertexShader:`varying vec4 k;void main(){k=color;vec4 m=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*m;gl_PointSize=(60.+70.*color.a)*color.a/-m.z*2.;}`,fragmentShader:`varying vec4 k;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(k.rgb*1.5,k.a*(exp(-r*r*6.)+smoothstep(.35,.2,r)));}`}));
sparks.frustumCulled=false;sparks.renderOrder=7;S.add(sparks);

// polegares: ambiente de estúdio próprio (luz principal em cima, recorte colorido de cada lado)
const studio=(()=>{const e=new THREE.Scene();e.background=new THREE.Color(dream?'#8f86a8':'#20212b');const p=(c,i,x,y,z,sx,sy)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(sx,sy),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)};
 p('#fff4ea',13,-1.8,7,-3.8,3.6,2.4);p('#dfe8ff',3,3,6,5,3,3);p('#ffe9d6',2.2,0,4,8,9,2);p(T.L,.7,-8,1.2,-1,2.4,3);p(T.R,.7,8,1.2,-1,2.4,3);return new THREE.PMREMGenerator(R).fromScene(e,.03).texture})();
const skin=skins[q.get('skin')]?q.get('skin'):'media',tg0=thumbGeometry(skin);
const tgL=tg0.clone();{const P=tgL.attributes.position,N=tgL.attributes.normal,I=tgL.index;for(let i=0;i<P.count;i++){P.setX(i,-P.getX(i));N.setX(i,-N.getX(i))}for(let i=0;i<I.count;i+=3){const a=I.getX(i);I.setX(i,I.getX(i+1));I.setX(i+1,a)}}
const thumbs=['L','R'].map(h=>{const m=thumbMaterial(studio,col(h)),o=new THREE.Group(),t=new THREE.Mesh(h==='L'?tgL:tg0,m);t.frustumCulled=false;o.rotation.order='YXZ';o.add(t);S.add(o);
 const sh0=disc(`uniform float k;void main(){vec2 p=(v-.5)*2.;float a=exp(-dot(p,p)*4.5)*smoothstep(1.,.7,length(p));gl_FragColor=vec4(0.,0.,0.,a*k);}`,{k:{value:.6}},1,{blending:THREE.NormalBlending});sh0.renderOrder=7;
 const mine=chart.filter(n=>n.h===h);
 return{h,o,m,sh:sh0,mine,s:h==='L'?-1:1}});
const ease=x=>{x=cl(x);return x*x*(3-2*x)};
function poseThumb(T0,t){
 const {mine,s,o,m,sh}=T0;let i=mine.findIndex(n=>n.t+n.d+.07>t);const end=i<0;if(end)i=mine.length-1;const n=mine[i],p=mine[i-1],a=t-n.t;
 // viagem até à coluna seguinte: chega antes da batida, como um jogador experiente
 const from=p?p.t+p.d+.07:n.t-.6,go=p?ease((t-from)/Math.max(.08,Math.min(.30,(n.t-from)*.75))):1,x=X((p||n).lane)+(X(n.lane)-X((p||n).lane))*go;
 // altura: levanta, desce depressa e toca exatamente em n.t
 const wind=.07,air=cl((n.t-from)/.35),hover=.34+.20*air*Math.sin(Math.PI*ease((t-from)/Math.max(.1,n.t-from)));
 const rel=x=>ease((x-.02)/.14);
 let y,pr;if(end||a>n.d){const k=rel(a-n.d);y=.34*k;pr=1-k}else if(a<0){const k=cl(1+a/wind);y=hover*(1-k*k);pr=k*k*k}else{y=0;pr=1}
 if(!end&&p){const up=t-p.t-p.d;if(up<.17&&a<0){const k=rel(up);y=Math.min(y,hover*k);pr=Math.max(pr,1-k)}}
 const idle=Math.sin(t*2.1+(s>0?1.7:0))*.02,z=.42-.16*pr+idle;
 const q1=.02-.22*pr+.05*Math.sin(Math.PI*bt(t))*(1-pr),q2=.06+.16*pr;
 const bx=s*3.0,bz=6.6,yaw=Math.atan2(bx-x,bz-z),pitch=.30-.05*pr;
 o.rotation.set(-pitch,yaw,-s*.10);o.updateMatrix();
 const tip=tipAt(q1,q2).applyEuler(o.rotation);o.position.set(x-tip.x,.33+y-(pr>.99?.02:0)-tip.y,z-tip.z);
 const U=m.userData.U,since=a>=0?a-n.d:p?t-p.t-p.d:9;U.q1.value=q1;U.q2.value=q2;U.press.value=pr;U.hit.value=a>=0&&a<n.d?.55:since>=0?Math.exp(-since*9):0;
 sh.position.set(x+s*.12,.315,z+.28);sh.scale.setScalar(1.7+y*1.6);sh.material.uniforms.k.value=(dream?.35:.75)*(1-.75*cl(y/.7));}

const comp=new EffectComposer(R,new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:4}));
comp.addPass(new RenderPass(S,cam));comp.addPass(new UnrealBloomPass(new THREE.Vector2(W,H),T.bloom,.75,T.thr));comp.addPass(new OutputPass());
const grade=T.tox?new ShaderPass(TOX.post):null;if(grade)comp.addPass(grade);

// ---- interface (tudo depende só de t, para o vídeo sair igual em cada render)
const back=x=>{x=cl(x);return 1+2.7*Math.pow(x-1,3)+1.7*Math.pow(x-1,2)};
const show=(el,o,sc=1)=>{el.style.opacity=o;el.style.transform=`scale(${sc})`};
const two=(m)=>`<b>${m.en.replace(' ','<br>')}</b><i>${m.pt}</i>`;
function hud(t){
 const b=bt(t),tut=chart.filter(n=>n.b<TUT_END),play=chart.filter(n=>n.b>=TUT_END&&n.t<=t);
 // círculo: abertura -> pontuação, com mensagens por cima
 const go=b<TUT_END?{b:0,en:"Let's go!",pt:'Vamos começar!',len:TUT_END}:null;
 const m=go||messages.find(m=>b>=m.b&&b<m.b+(m.len||1.7)),len=m&&(m.len||1.7);
 const el=$('msg');if(m){const a=(b-m.b)*B;el.innerHTML=two(m);const L=Math.max(...m.en.split(' ').map(x=>x.length));el.firstChild.style.fontSize=Math.min(T.tox?(m.en.length<4?170:92):66,(T.tox?385:370)/(L*(T.tox?.76:.80)))+'px';el.lastChild.style.fontSize=Math.min(T.tox?32:25,330/(m.pt.length*.72))+'px';show(el,cl(a/.08+(go?1:0))*cl((m.b+len-b)*B/.15),(go?1:.6+.4*back(a/.28))*(1+(go?.04:.02)*beat.value))}else show(el,0);
 const so=go?0:m?0:1;show($('num'),so);let sc=0;play.forEach(n=>sc+=50+(n.d?Math.floor(cl((t-n.t)/n.d)*100):0));
 $('score').textContent=sc.toLocaleString('en-US');$('combo').textContent=play.length>1?`${play.length} combo`:'';
 // tutorial: dois indicadores, esquerda e direita, acendem na batida
 for(const h of['L','R']){const e=$('ind'+h),hit=Math.max(0,...tut.filter(n=>n.h===h).map(n=>{const d=t-n.t;return d<0?cl(1+d/.16):Math.exp(-d*5)}));
  const inn=back((t-.12-(h==='R'?.12:0))/.35),out=cl((tb(TUT_END)-t)/.25);show(e,Math.min(cl((t-.1)/.15),out),inn*(1+.10*hit));
  const c=T[h];e.style.background=`color-mix(in srgb, ${c} ${Math.round(14+86*hit)}%, ${dream?'#3a2560':'#080c18'})`;e.style.borderColor=c;e.style.boxShadow=`0 0 ${20+90*hit}px ${c}${dream?'66':'aa'}`;}
 const ca=b>CARD?b-CARD:-1;$('card').style.display=ca<0?'none':'';if(ca>=0){$('card').style.opacity=cl(ca*B/.25);const sc=.75+.25*back(ca*B/.4);$('cardin').style.transform=`scale(${sc*(1+.025*beat.value)})`;$('arrow').style.transform=`translateY(${Math.abs(Math.sin(Math.PI*b))*-26}px)`}
 show($('tip'),cl((tb(TUT_END)-t)/.25));
 // instrução por baixo da linha de toque
 const dbl=pairs.find(p=>p.t-t<.6&&t-p.t<.22),hold=chart.find(n=>n.d&&t>n.t-.4&&t<n.t+n.d),c=dbl?['Together!','As duas juntas!']:hold?['Hold','Segura']:null;
 const cue=$('cue');cue.innerHTML=c?`<b>${c[0]}</b><i>${c[1]}</i>`:'';if(c)show(cue,1,.7+.3*back((t-(dbl?dbl.t-.6:hold.t-.4))/.25));
}
export function render(t){
 clock.value=t;const bn=bt(t),bp=bn%1;beat.value=Math.exp(-bp*5)*(bn<QUIET?.25:1);ph.value=bp;
 en.value=bn<DROP?.3+.3*bn/DROP:bn<CARD?(bn<PEAK?.85:1.1):.7;flash.value=Math.max(...[DROP,PEAK,PEAK2,PEAK3].map(x=>bn>=x?Math.exp(-(bn-x)*1.6):0));
 if(bands){const f=Math.min(bands.length-1.001,t*30),i=Math.floor(f),k=f-i;for(let j=0;j<NB;j++)bandTex.image.data[j*4]=bands[i][j]*(1-k)+bands[i+1][j]*k;bandTex.needsUpdate=true}
 movers.forEach(f=>f(t,bn));
 cam.position.copy(camBase);cam.position.y-=beat.value*T.kick;cam.position.x=Math.sin(t*.6)*.06;
 let hk=0;if(T.tox){for(const n of chart)if(t>=n.t&&t-n.t<.6)hk=Math.exp(-(t-n.t)*9);hk*=bn<DROP?.25:bn<CARD?1:0;const A=.045*hk+.10*flash.value;cam.position.x+=A*Math.sin(t*83.);cam.position.y+=A*.8*Math.sin(t*97.+1.)}
 cam.lookAt(0,1.0,-3.2);{const k=en.value*(T.rave||0)*(T.xmas?1:.4);cam.rotateZ(Math.sin(Math.PI*bn/2)*.02*k);cam.fov=50-beat.value*.9*k-flash.value*4*(T.rave?1:0);cam.updateProjectionMatrix()}
 const hp=new THREE.Vector3(0,.70,.5).unproject(cam).sub(cam.position).normalize();halo.position.copy(cam.position).addScaledVector(hp,30);halo.quaternion.copy(cam.quaternion);halo.scale.setScalar(8.6*(1+beat.value*.02));
 pillars.forEach(m=>{const i=m.userData.i,h=.35+2.3*Math.pow(.5+.5*Math.sin(i*1.9+t*5)*Math.cos(i*.7-t*3),2)*(.65+.5*beat.value);m.scale.y=h;m.position.y=bendY(m.position.z)+h/2-.4;});
 tiles.forEach(o=>{const {n,len,g}=o;let z=-(n.t-t)*SPEED;const after=n.d?-1:t-n.t,gone=n.d?t>n.t+n.d:after>.13;if(after>0)z=0;g.visible=!gone&&z-(n.d?0:len/2)>FAR+.3;const inn=Math.min(1,Math.max(.3,(z-FAR-.6)/2.2));g.scale.x=g.scale.y=inn;const zs=n.d?1:inn;
  if(n.d&&t>n.t){const rem=Math.max(.05,(n.t+n.d-t)/n.d);g.scale.z=rem;g.position.set(X(n.lane),0,-len*rem/2)}else{g.scale.z=zs;g.position.set(X(n.lane),0,z-(n.d?len/2:0));}
  o.near.value=Math.max(0,1-Math.abs(z)/3);if(after>0){g.position.y=-.16*ease(after/.05);g.scale.x=g.scale.z=1-.25*cl(after/.13)}});
 pairs.forEach(p=>{const z=-(p.t-t)*SPEED;p.m.visible=t<p.t&&z>FAR+2;p.m.position.z=z});
 pads.forEach((p,l)=>{let on=0,ap=-1;chart.forEach(n=>{if(n.lane!==l)return;const d=n.t-t;if(d>0&&d<.75&&(ap<0||d/.75<ap))ap=d/.75;if(d<=0)on=Math.max(on,t<n.t+n.d?1:Math.exp((d+n.d)*7))});p.u.on.value=on;p.u.ap.value=ap});
 let k=0;hits.forEach((o,i)=>{let a=(t-o.n.t)/.5;if(o.n.d&&t>o.n.t&&t<o.n.t+o.n.d)a=.12+.35*((t*4)%1);const v=a>=0&&a<1;o.m.visible=o.b.visible=v;o.u.a.value=v?a:0;const c=col(o.n.h);
  for(let j=0;j<PN;j++,k++){let q=(t-o.n.t)/.75;const life=.45+.55*rnd(i,j+.3),x=v||q<1&&q>=0?q/life:2;const al=x>=0&&x<1?(1-x)*(.25+.75*rnd(i+9,j)):0;const an=rnd(i+3,j)*6.283,sp=.5+2.1*rnd(i+5,j),e=1-Math.pow(1-Math.min(Math.max(x,0),1),2);
   pp[k*3]=X(o.n.lane)+Math.cos(an)*sp*e;pp[k*3+1]=.35+(1+2.4*rnd(i+7,j))*e-1.1*e*e;pp[k*3+2]=Math.sin(an)*sp*e*.8;pc[k*4]=c.r;pc[k*4+1]=c.g;pc[k*4+2]=c.b;pc[k*4+3]=al;}});
 pg.attributes.position.needsUpdate=pg.attributes.color.needsUpdate=true;
 thumbs.forEach(o=>poseThumb(o,t));
 hud(t);
 if(grade){const u=grade.uniforms;u.k.value=hk*.9+flash.value*1.1;u.s.value=bn<DROP?.62+.12*cl(bn/DROP):bn<CARD?1.12:.8;u.t.value=t;u.fl.value=flash.value}
 comp.render();
}
const sc=q.get('scale');if(sc)stage.style.transform=`scale(${sc})`;
if(q.has('t'))render(+q.get('t'));else{const t0=performance.now();const L=()=>{render(((performance.now()-t0)/1000)%DUR);requestAnimationFrame(L)};L()}
window.renderAt=render;window.thumbs=thumbs;window.poseThumb=poseThumb;window.duration=DUR;window.ready=true;
