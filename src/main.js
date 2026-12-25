import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {notes,messages,TUT_END,END} from './chart.js';
import {themes} from './themes.js';

const q=new URLSearchParams(location.search), T=themes[q.get('theme')]||themes.neon,dream=T.dream;
const W=1080,H=1920,SPEED=T.speed,FAR=-12.8,BPM=+q.get('bpm')||T.bpm,B=60/BPM;
const chart=notes.map(n=>({...n,t:n.b*B,d:n.d*B}));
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
const clock={value:0},beat={value:0};
const NOISE=`float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*ns(p);p=p*2.03+7.;a*=.5;}return s;}`;
const sh=(u,frag,{noBend,...o}={})=>new THREE.ShaderMaterial({uniforms:{t:clock,beat,cL:{value:col('L')},cR:{value:col('R')},...u},transparent:true,depthWrite:false,blending:ADD,...o,
 vertexShader:`${BEND}
 varying vec2 v;varying vec3 w;void main(){v=uv;vec4 p=modelMatrix*vec4(position,1.);${noBend?'':'p.y+=bend(p.z);'}w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}`,
 fragmentShader:`uniform float t,beat;uniform vec3 cL,cR;varying vec2 v;varying vec3 w;${NOISE}${frag}`});

// ambiente de reflexos: metade quente, metade fria
{const e=new THREE.Scene();const p=(c,i,x,y,z,sx,sy)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(sx,sy),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i),side:2}));m.position.set(x,y,z);m.lookAt(0,0,0);e.add(m)};
 e.background=new THREE.Color(T.env);
 p(T.L,dream?3:7,-7,3,-3,3,6);p(T.R,dream?3:7,7,3,-3,3,6);p('#ffffff',dream?4:5,0,8,-5,7,1.1);p('#ffffff',2,0,5,8,5,.6);
 S.environment=new THREE.PMREMGenerator(R).fromScene(e,.02).texture;}

// fundo
const bg=new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({depthTest:false,depthWrite:false,uniforms:{t:clock,beat,cL:{value:col('L')},cR:{value:col('R')}},
 vertexShader:`varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,1.,1.);}`,
 fragmentShader:`uniform float t,beat;uniform vec3 cL,cR;varying vec2 v;${NOISE}
 void main(){vec2 p=(v-vec2(.5,.835))*vec2(1.,1.7778);float r=length(p);float side=smoothstep(-.22,.22,p.x);vec3 sc=mix(cL,cR,side);
 float n=fbm(p*3.2+vec2(t*.05,-t*.03)+fbm(p*2.+t*.04));
 ${dream?`vec3 c=mix(vec3(.30,.50,1.),vec3(1.,.50,.78),smoothstep(.1,.85,v.y+.25*n-.1));c=mix(c,vec3(1.,.82,.88),smoothstep(.45,.85,n)*.75);c+=vec3(.45,.35,.35)*exp(-r*r*9.);
 for(int i=0;i<14;i++){float f=float(i);vec2 o=vec2(hash(vec2(f,1.)),hash(vec2(f,2.)));o.y=fract(o.y+t*.015);float R=.025+.07*hash(vec2(f,3.));float d=length((v-o)*vec2(1.,1.7778));c+=.10*smoothstep(R,R-.012,d);}`
 :`vec3 c=mix(vec3(.004,.007,.018),vec3(.012,.024,.05),v.y);c+=sc*exp(-r*4.2)*(.03+.22*n*n);c+=sc*.02*smoothstep(.45,.8,n);`}
 vec2 g=v*vec2(90.,160.);vec2 id=floor(g);float s=step(.985,hash(id));float tw=.5+.5*sin(t*2.+40.*hash(id+3.));c+=s*tw*smoothstep(.35,0.,length(fract(g)-.5))*${dream?'.7':'.55'};
 ${dream?'c=pow(max(c,0.),vec3(1.75));':''}gl_FragColor=vec4(c,1.);}`}));
bg.frustumCulled=false;bg.renderOrder=-10;S.add(bg);

// halo com equalizador radial (a pontuação vive lá dentro)
const halo=new THREE.Mesh(new THREE.PlaneGeometry(1,1),sh({},`
void main(){vec2 p=(v-.5)*2.;float r=length(p),a=atan(p.x,p.y);vec3 c=mix(cL,cR,smoothstep(-.16,.16,p.x));
 float N=84.;float k=floor((a/6.28318+.5)*N);float f=abs(fract((a/6.28318+.5)*N)-.5);float m=abs(k+.5-N*.5);
 float h=.025+.15*pow(ns(vec2(m*.45,t*3.)),2.)*(.7+.6*beat);
 float ring=exp(-pow((r-.62)/.006,2.))*1.6+exp(-abs(r-.62)*16.)*.22;
 float bars=smoothstep(.3,.2,f)*smoothstep(.665,.672,r)*smoothstep(.675+h,.668+h,r);
 float A=ring+bars*1.1;gl_FragColor=vec4(c*${dream?'1.':'1.5'},A);if(${dream?'true':'false'}){float d=smoothstep(.62,.61,r)*.5;gl_FragColor=vec4(mix(vec3(1.),c,clamp(A,0.,1.)),max(d,min(A,1.)));}}`,{noBend:true,depthTest:false}));
halo.renderOrder=-5;S.add(halo);

// pista
const flat=(w,l,seg=60)=>{const g=new THREE.PlaneGeometry(w,l,1,seg);g.rotateX(-Math.PI/2);return g};
const LEN=-FAR+5.5, MID=(FAR+5.5)/2;
const tg=flat(4.16,LEN);{const p=tg.attributes.position,c=[];for(let i=0;i<p.count;i++){const z=p.getZ(i)+MID;c.push(1,1,1,Math.min(1,Math.max(0,(z-FAR)/2.5)))}tg.setAttribute('color',new THREE.Float32BufferAttribute(c,4));}
const track=new THREE.Mesh(tg,bendMat(new THREE.MeshPhysicalMaterial({vertexColors:true,depthWrite:false,color:T.track,roughness:dream?.22:.2,metalness:dream?0:.5,clearcoat:1,clearcoatRoughness:.08,transparent:true,opacity:dream?.55:.96})));
track.position.set(0,0,MID);S.add(track);
const lines=new THREE.Mesh(flat(4.5,LEN),sh({},`void main(){float x=w.x;vec3 c=mix(cL,cR,smoothstep(-.6,.6,x));
 float e=exp(-abs(abs(x)-2.1)/.018)*2.2+exp(-abs(abs(x)-2.1)/.10)*.35;
 float l=0.;for(int i=-1;i<2;i++)l+=exp(-pow((x-float(i))/.009,2.));
 float z=fract((w.z-t*${SPEED}.${''}0)/${(SPEED/2).toFixed(2)});float b=smoothstep(.985,1.,z)*step(abs(x),2.08);
 float fade=smoothstep(${FAR.toFixed(2)},${(FAR+3).toFixed(2)},w.z)*smoothstep(5.4,2.,w.z);
 float hit=exp(-abs(w.z)/.02)*step(abs(x),2.1);
 vec3 o=c*e+vec3(${dream?'1.':'.55,.65,.8'})*(l*.45+b*.14)+mix(c,vec3(1.),.6)*hit*1.5;float A=max(max(o.r,o.g),o.b);
 gl_FragColor=vec4(${dream?'o/max(A,.001)':'o'},${dream?'min(A,1.)*':''}fade);}`.replace(`${SPEED}.0`,SPEED.toFixed(2))));
lines.position.set(0,.012,MID);lines.renderOrder=2;S.add(lines);

// colunas de luz laterais
const pillars=[];
for(let i=0;i<13;i++)for(const s of[-1,1]){const h=s<0?'L':'R';
 const m=new THREE.Mesh(new RoundedBoxGeometry(.2,1,.2,3,.06),new THREE.ShaderMaterial({uniforms:{c:{value:col(h)}},transparent:true,vertexShader:`varying vec3 p,n;varying float d;void main(){p=position;n=normal;vec4 m=modelViewMatrix*vec4(position,1.);d=-m.z;gl_Position=projectionMatrix*m;}`,
  fragmentShader:`uniform vec3 c;varying vec3 p,n;varying float d;void main(){float y=p.y+.5;float e=smoothstep(.055,.1,abs(p.x));float cap=smoothstep(.93,1.,y);vec3 k=c*(.05+.75*pow(y,2.6)+e*.25*y)+mix(c,vec3(1.),.35)*cap*.9;k+=vec3(.5)*smoothstep(.02,.0,abs(p.x+.045))*y*.35;gl_FragColor=vec4(${dream?'mix(vec3(1.),c,.35+.6*pow(y,1.5))':'k'},smoothstep(0.,.35,y)*smoothstep(32.,14.,d)*${dream?'.75':'.95'});}`}));
 m.position.set(s*(2.75+.012*i*i),0,-2.4-i*1.35);m.userData={i};S.add(m);pillars.push(m);}

// teclas
const X=l=>l-1.5,canvasTex=(txt)=>{const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.fillStyle='#fff';g.font='800 150px Unbounded';g.textAlign='center';g.textBaseline='middle';g.fillText(txt,128,136);const t=new THREE.CanvasTexture(c);t.anisotropy=16;return t};
await document.fonts.load('800 150px Unbounded');await document.fonts.load('500 20px Unbounded');
const letter={L:canvasTex('L'),R:canvasTex('R')};
const tiles=chart.map(n=>{const len=n.d?n.d*SPEED:1.55,g=new THREE.Group(),c=col(n.h),near={value:0},prog={value:0},alpha={value:1};
 const geo=n.d?new THREE.BoxGeometry(.86,.2,len-.02,1,1,24):new RoundedBoxGeometry(.88,.2,len,5,.09);
 const body=new THREE.Mesh(geo,bendMat(new THREE.MeshPhysicalMaterial({color:T.body,roughness:.16,metalness:.25,clearcoat:1,clearcoatRoughness:.05,emissive:c,emissiveIntensity:dream?.12:.1})));body.position.y=.13;g.add(body);
 const top=new THREE.Mesh(flat(.88,len,n.d?24:1),sh({c:{value:c},len:{value:len},near,hold:{value:n.d?1:0},map:{value:letter[n.h]}},`uniform vec3 c;uniform float len,near,hold;uniform sampler2D map;
 float rb(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
 void main(){vec2 p=(v-.5)*vec2(.88,len);float d=rb(p,vec2(.405,len*.5-.035),.09);
 float edge=exp(-abs(d)/.012)*1.7+exp(-abs(d)/.05)*.4;float in_=smoothstep(.0,-.01,d);float f=1.-v.y;
 float fill=in_*(hold>.5?.35+.25*sin(v.y*len*9.+t*10.):.10+.75*pow(f,2.2));
 vec2 u=(p-vec2(0.,-len*.5+.66))/vec2(.74,1.12)+.5;float tx=(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.)?texture2D(map,u).a:0.;
 float line=hold*exp(-abs(p.x)/.012)*step(-len*.5+1.05,p.y)*in_;
 vec3 o=c*(edge+fill*(.55+near*.5))*1.25;o=mix(o,vec3(1.),clamp(tx+line,0.,1.));
 float A=clamp(max(edge,fill)+tx+line,0.,1.);gl_FragColor=vec4(o,A);}`,{blending:THREE.NormalBlending}));top.position.y=.25;top.renderOrder=4;g.add(top);
 const glow=new THREE.Mesh(flat(2.1,len+1.2,24),sh({c:{value:c},len:{value:len}},`uniform vec3 c;uniform float len;void main(){vec2 p=(v-.5)*vec2(2.1,len+1.2);vec2 q=max(abs(p)-vec2(.38,len*.5-.05),0.);float a=exp(-length(q)*4.6)*smoothstep(1.05,.5,abs(p.x))*smoothstep(len*.5+.6,len*.5-.05,abs(p.y));gl_FragColor=vec4(${dream?'c*.45':'c'},a*${dream?'.5':'.42'});}`));glow.position.y=.02;glow.renderOrder=1;g.add(glow);
 S.add(g);return{n,len,g,near,mats:[body.material]}});

// ligação das teclas duplas
const pairs=[];chart.forEach((a,i)=>chart.forEach((b,j)=>{if(j>i&&a.t===b.t){const x0=X(Math.min(a.lane,b.lane))+.44,x1=X(Math.max(a.lane,b.lane))-.44,w=x1-x0;if(w<.05)return;
 const m=new THREE.Mesh(flat(w,.7,6),sh({},`void main(){float y=(v.y-.5)*.7;float n=(ns(vec2(w.x*5.,t*14.))-.5)*.10*sin(v.x*3.1416);vec3 c=mix(cL,cR,v.x);
 float a=exp(-abs(y-n)/.02)+exp(-abs(y+n*.8)/.012)*.7+exp(-abs(y)/.11)*.45;gl_FragColor=vec4(mix(c,vec3(1.),exp(-abs(y-n)/.012)*.8)*${dream?'1.':'1.6'},min(a,1.));}`));
 m.position.set((x0+x1)/2,.24,0);m.renderOrder=5;S.add(m);pairs.push({t:a.t,m});}}));

// alvos, anéis de aproximação e impactos
const disc=(frag,u,size,o)=>{const m=new THREE.Mesh(flat(size,size,1),sh(u,frag,o));m.renderOrder=6;S.add(m);return m};
const pads=[0,1,2,3].map(l=>{const h=l<2?'L':'R';const u={c:{value:col(h)},on:{value:0},ap:{value:-1}};
 const m=disc(`uniform vec3 c;uniform float on,ap;void main(){float r=length(v-.5)*3.2;float a=exp(-abs(r-.36)/.012)*(.55+on)+exp(-abs(r-.36)/.06)*(.12+on*.4)+smoothstep(.35,.0,r)*on*.45+smoothstep(.06,.045,r)*(.6+on);
 float R=.36+0.46*ap;float b=ap>=0.?(exp(-abs(r-R)/.02)*1.4+exp(-abs(r-R)/.08)*.3)*smoothstep(1.,.75,ap):0.;gl_FragColor=vec4(mix(c,vec3(1.),${dream?'.15':'.25'})*${dream?'1.':'1.3'},min((a+b)*${dream?'1.9':'1.'},1.));}`,u,3.2);
 m.position.set(X(l),.3,.25);return{u,m}});
const hits=chart.map(n=>{const u={c:{value:col(n.h)},a:{value:0}};
 const m=disc(`uniform vec3 c;uniform float a;void main(){vec2 p=(v-.5)*5.;float r=length(p);float R=.35+1.1*(1.-pow(1.-a,3.));float k=1.-a;float an=atan(p.y,p.x);
 float ray=pow(ns(vec2(an*7.,3.)),3.)*exp(-r*1.5)*2.;float o=exp(-abs(r-R)/.03)*k+exp(-abs(r-R*.72)/.02)*k*.5+exp(-r*3.6)*k*.8+ray*k*.6;o*=smoothstep(2.5,1.9,r);gl_FragColor=vec4(mix(c,vec3(1.),exp(-r*4.)*k)*${dream?'1.':'1.4'},min(o,1.));}`,u,5);
 m.position.set(X(n.lane),.31,.25);
 const beamU={c:{value:col(n.h)},a:u.a};const b=new THREE.Mesh(new THREE.PlaneGeometry(1.1,4.4),sh(beamU,`uniform vec3 c;uniform float a;void main(){float x=abs(v.x-.5)*2.;float o=(exp(-x*x*9.)*.35+exp(-x*x*90.)*.35)*pow(1.-v.y,1.7)*pow(1.-a,1.5);gl_FragColor=vec4(c*1.3,o);}`,{noBend:true,side:2}));b.position.set(X(n.lane),2.4,-.02);b.renderOrder=6;S.add(b);
 return{n,u,m,b}});
// faíscas determinísticas
const PN=70,pg=new THREE.BufferGeometry(),pp=new Float32Array(chart.length*PN*3),pc=new Float32Array(chart.length*PN*4);
pg.setAttribute('position',new THREE.BufferAttribute(pp,3));pg.setAttribute('color',new THREE.BufferAttribute(pc,4));
const sparks=new THREE.Points(pg,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:ADD,vertexColors:true,vertexShader:`varying vec4 k;void main(){k=color;vec4 m=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*m;gl_PointSize=(60.+70.*color.a)*color.a/-m.z*2.;}`,fragmentShader:`varying vec4 k;void main(){float r=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(k.rgb*1.5,k.a*(exp(-r*r*6.)+smoothstep(.35,.2,r)));}`}));
sparks.frustumCulled=false;sparks.renderOrder=7;S.add(sparks);
const rnd=(a,b)=>{const s=Math.sin(a*127.1+b*311.7)*43758.5453;return s-Math.floor(s)};

// polegares de vidro (só no tutorial)
const thumbGeo=()=>{const N=64,M=40,pos=[],idx=[];const prof=s=>{const tip=Math.sqrt(Math.max(0,1-Math.pow(1-Math.min(s/.12,1),2)));return tip*(.40+.05*Math.exp(-Math.pow((s-.15)/.08,2))-.035*Math.exp(-Math.pow((s-.31)/.06,2))+.05*Math.exp(-Math.pow((s-.42)/.07,2))+.42*Math.pow(Math.max(0,s-.5),1.5))};
 for(let i=0;i<=N;i++){const s=Math.pow(i/N,1.35),r=prof(s),L=s*7,cy=.95*Math.sin(Math.min(s*2.2,1.57))*.8,cx=.5*Math.pow(s,1.6);
  for(let j=0;j<=M;j++){const a=j/M*Math.PI*2;let y=Math.sin(a)*r*.82;pos.push(cx+Math.cos(a)*r,cy+y,L);}}
 for(let i=0;i<N;i++)for(let j=0;j<M;j++){const a=i*(M+1)+j,b=a+M+1;idx.push(a,b,a+1,b,b+1,a+1)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));g.setIndex(idx);g.computeVertexNormals();return g};
const ghost=(c,k)=>new THREE.ShaderMaterial({uniforms:{c:{value:c},o:{value:1}},transparent:true,side:0,vertexShader:`varying vec3 n,e;varying float z;void main(){vec4 m=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);e=normalize(-m.xyz);z=position.z;gl_Position=projectionMatrix*m;}`,
 fragmentShader:`uniform vec3 c;uniform float o;varying vec3 n,e;varying float z;void main(){vec3 N=normalize(n);float f=pow(1.-abs(dot(N,e)),2.2);float l=.5+.5*dot(N,normalize(vec3(-.3,.8,.5)));float s=pow(max(dot(reflect(-e,N),normalize(vec3(-.2,.75,.6))),0.),40.);
 vec3 k=c*(.10+.30*l)*${dream?'2.2':'1.'}+c*f*1.7+vec3(1.)*(f*f*.5+s*.55);gl_FragColor=vec4(k,o*(${k}+f*.4)*smoothstep(6.6,3.2,z));}`});
const thumbs=['L','R'].map(h=>{const g=new THREE.Group(),m=ghost(col(h),'.62');const t=new THREE.Mesh(thumbGeo(),m);
 const nm=ghost(col(h).lerp(new THREE.Color('#fff'),.25),'.6');const nail=new THREE.Mesh(new THREE.SphereGeometry(1,40,24),nm);nail.scale.set(.25,.07,.36);nail.position.set(.0,.36,.5);nail.rotation.x=-.32;
 g.add(t,nail);t.renderOrder=8;nail.renderOrder=9;const o=new THREE.Group();o.add(g);if(h==='L')g.scale.x=-1,m.side=1,nm.side=1;if(h==='L'){m.side=THREE.FrontSide;nm.side=THREE.FrontSide}o.rotation.y=h==='L'?-.62:.62;S.add(o);return{h,o,mats:[m,nm]}});

const comp=new EffectComposer(R,new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType,samples:4}));
comp.addPass(new RenderPass(S,cam));comp.addPass(new UnrealBloomPass(new THREE.Vector2(W,H),T.bloom,.75,T.thr));comp.addPass(new OutputPass());

// ---- interface (tudo depende só de t, para o vídeo sair igual em cada render)
const cl=x=>Math.min(1,Math.max(0,x)),back=x=>{x=cl(x);return 1+2.7*Math.pow(x-1,3)+1.7*Math.pow(x-1,2)};
const show=(el,o,sc=1)=>{el.style.opacity=o;el.style.transform=`scale(${sc})`};
const two=(m)=>`<b>${m.en.replace(' ','<br>')}</b><i>${m.pt}</i>`;
function hud(t){
 const b=t/B,tut=chart.filter(n=>n.b<TUT_END),play=chart.filter(n=>n.b>=TUT_END&&n.t<=t);
 // círculo: abertura -> pontuação, com mensagens por cima
 const go=b<TUT_END+.5?{b:0,en:"Let's go!",pt:'Vamos começar!',len:TUT_END+.5}:null;
 const m=go||messages.find(m=>b>=m.b&&b<m.b+(m.len||1.7)),len=m&&(m.len||1.7);
 const el=$('msg');if(m){const a=(b-m.b)*B;el.innerHTML=two(m);const L=Math.max(...m.en.split(' ').map(x=>x.length));el.firstChild.style.fontSize=Math.min(66,370/(L*.80))+'px';el.lastChild.style.fontSize=Math.min(25,330/(m.pt.length*.72))+'px';show(el,cl(a/.08+(go?1:0))*cl((m.b+len-b)*B/.15),(go?1:.6+.4*back(a/.28))*(1+(go?.04:.02)*beat.value))}else show(el,0);
 const so=go?0:m?0:1;show($('num'),so);let sc=0;play.forEach(n=>sc+=50+(n.d?Math.floor(cl((t-n.t)/n.d)*100):0));
 $('score').textContent=sc.toLocaleString('en-US');$('combo').textContent=play.length>1?`${play.length} combo`:'';
 // tutorial: dois indicadores, esquerda e direita, acendem na batida
 for(const h of['L','R']){const e=$('ind'+h),hit=Math.max(0,...tut.filter(n=>n.h===h).map(n=>{const d=t-n.t;return d<0?cl(1+d/.16):Math.exp(-d*5)}));
  const inn=back((t-.12-(h==='R'?.12:0))/.35),out=cl((TUT_END*B-t)/.25);show(e,Math.min(cl((t-.1)/.15),out),inn*(1+.10*hit));
  const c=T[h];e.style.background=`color-mix(in srgb, ${c} ${Math.round(14+86*hit)}%, ${dream?'#3a2560':'#080c18'})`;e.style.borderColor=c;e.style.boxShadow=`0 0 ${20+90*hit}px ${c}${dream?'66':'aa'}`;}
 show($('tip'),cl((TUT_END*B-t)/.25));
 // instrução por baixo da linha de toque
 const dbl=pairs.find(p=>p.t-t<.6&&t-p.t<.22),hold=chart.find(n=>n.d&&t>n.t-.4&&t<n.t+n.d),c=dbl?['Together!','As duas juntas!']:hold?['Hold','Segura']:null;
 const cue=$('cue');cue.innerHTML=c?`<b>${c[0]}</b><i>${c[1]}</i>`:'';if(c)show(cue,1,.7+.3*back((t-(dbl?dbl.t-.6:hold.t-.4))/.25));
}
export function render(t){
 clock.value=t;const bp=(t*BPM/60)%1;beat.value=Math.exp(-bp*5);
 cam.position.copy(camBase);cam.position.y-=beat.value*T.kick;cam.position.x=Math.sin(t*.6)*.06;cam.lookAt(0,1.0,-3.2);
 const hp=new THREE.Vector3(0,.70,.5).unproject(cam).sub(cam.position).normalize();halo.position.copy(cam.position).addScaledVector(hp,30);halo.quaternion.copy(cam.quaternion);halo.scale.setScalar(8.6*(1+beat.value*.02));
 pillars.forEach(m=>{const i=m.userData.i,h=.35+2.3*Math.pow(.5+.5*Math.sin(i*1.9+t*5)*Math.cos(i*.7-t*3),2)*(.65+.5*beat.value);m.scale.y=h;m.position.y=bendY(m.position.z)+h/2-.4;});
 tiles.forEach(o=>{const {n,len,g}=o;let z=-(n.t-t)*SPEED;const gone=n.d?t>n.t+n.d:t>=n.t;g.visible=!gone&&z-(n.d?0:len/2)>FAR+.3;const inn=Math.min(1,Math.max(.3,(z-FAR-.6)/2.2));g.scale.x=g.scale.y=inn;const zs=n.d?1:inn;
  if(n.d&&t>n.t){const rem=Math.max(.05,(n.t+n.d-t)/n.d);g.scale.z=rem;g.position.set(X(n.lane),0,-len*rem/2)}else{g.scale.z=zs;g.position.set(X(n.lane),0,z-(n.d?len/2:0));}
  o.near.value=Math.max(0,1-Math.abs(z)/3);});
 pairs.forEach(p=>{const z=-(p.t-t)*SPEED;p.m.visible=t<p.t&&z>FAR+2;p.m.position.z=z});
 pads.forEach((p,l)=>{let on=0,ap=-1;chart.forEach(n=>{if(n.lane!==l)return;const d=n.t-t;if(d>0&&d<.75&&(ap<0||d/.75<ap))ap=d/.75;if(d<=0)on=Math.max(on,t<n.t+n.d?1:Math.exp((d+n.d)*7))});p.u.on.value=on;p.u.ap.value=ap});
 let k=0;hits.forEach((o,i)=>{let a=(t-o.n.t)/.5;if(o.n.d&&t>o.n.t&&t<o.n.t+o.n.d)a=.12+.35*((t*4)%1);const v=a>=0&&a<1;o.m.visible=o.b.visible=v;o.u.a.value=v?a:0;const c=col(o.n.h);
  for(let j=0;j<PN;j++,k++){let q=(t-o.n.t)/.75;const life=.45+.55*rnd(i,j+.3),x=v||q<1&&q>=0?q/life:2;const al=x>=0&&x<1?(1-x)*(.25+.75*rnd(i+9,j)):0;const an=rnd(i+3,j)*6.283,sp=.5+2.1*rnd(i+5,j),e=1-Math.pow(1-Math.min(Math.max(x,0),1),2);
   pp[k*3]=X(o.n.lane)+Math.cos(an)*sp*e;pp[k*3+1]=.35+(1+2.4*rnd(i+7,j))*e-1.1*e*e;pp[k*3+2]=Math.sin(an)*sp*e*.8;pc[k*4]=c.r;pc[k*4+1]=c.g;pc[k*4+2]=c.b;pc[k*4+3]=al;}});
 pg.attributes.position.needsUpdate=pg.attributes.color.needsUpdate=true;
 const tut=Math.min(1,Math.max(0,(TUT_END*B-t)/.4));
 thumbs.forEach(o=>{const mine=chart.filter(n=>n.h===o.h&&n.b<TUT_END),nx=mine.find(n=>n.t+n.d+.12>t)||mine.at(-1),pi=mine.indexOf(nx)-1,pv=mine[pi]||nx;const s=Math.min(1,Math.max(0,1-(nx.t-t)/.32)),e=s*s*(3-2*s);
  o.o.visible=tut>0;o.o.position.set(X(pv.lane)+(X(nx.lane)-X(pv.lane))*e,.28+.55*Math.min(1,Math.abs(t-nx.t)/.18),.12);o.mats.forEach(m=>m.uniforms.o.value=tut)});
 hud(t);
 comp.render();
}
const sc=q.get('scale');if(sc)stage.style.transform=`scale(${sc})`;
if(q.has('t'))render(+q.get('t'));else{const t0=performance.now();const L=()=>{render(((performance.now()-t0)/1000)%(END*B));requestAnimationFrame(L)};L()}
window.renderAt=render;window.duration=END*B;window.ready=true;
