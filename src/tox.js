// Cenário "tóxico": concerto pesado no meio de uma cidade de betão. Desenho próprio, sem logótipos nem imagens da banda.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';

// fundo: céu de poluição, sol negro, prédios, chaminés e fumo
export const bgFrag=`
 float tower(vec2 p,float n,float s,float hb,float hv,out float win){float x=p.x*n+s*17.;float i=floor(x),f=fract(x);float h=hb+hv*hash(vec2(i,s));float w=.5-.12*hash(vec2(i,s+2.));
  float top=h+.012*step(.5,hash(vec2(i,s+4.)))*step(abs(f-.5),.12)*2.;float m=step(abs(f-.5),w)*step(p.y,top);m=max(m,step(abs(f-.5-.2*(hash(vec2(i,s+7.))-.5)),.02)*step(p.y,h+.05*hash(vec2(i,s+8.))));
  vec2 g=vec2(f*7.,p.y*n*9.);vec2 k=floor(g);vec2 q=abs(fract(g)-.5);win=step(max(q.x*1.2,q.y),.30)*step(.80,hash(k+i*3.+s))*step(p.y,h-.012)*step(abs(f-.5),w-.06)*smoothstep(-.03,.03,p.y);return m;}
 void main(){vec2 p=(v-vec2(.5,.835))*vec2(1.,1.7778);float r=length(p);float side=smoothstep(-.3,.3,p.x);float an=atan(p.x,p.y);float E=en*en;
  float hz=v.y-.60;float n=fbm(p*2.6+vec2(t*.05,-t*.10)+1.6*fbm(p*1.7+vec2(-t*.03,-t*.05)));float n2=fbm(p*5.+vec2(t*.09,-t*.2)+n);
  vec3 smog=mix(vec3(.085,.014,.007),vec3(.070,.046,.012),side);vec3 hot=mix(vec3(.85,.09,.015),vec3(.72,.40,.03),side);
  vec3 c=smog*(.35+.9*n)*(.6+1.1*E);c+=hot*pow(n,2.2)*exp(-abs(hz)*4.5)*(.25+.75*E);c+=hot*exp(-r*3.4)*(.07+.34*E+.22*E*beat);
  // raios de sol negro, a rodar devagar
  float ry=pow(.5+.5*sin(an*16.+t*.35),7.)+.5*pow(.5+.5*sin(an*9.-t*.5),14.);c+=hot*ry*exp(-r*2.)*E*(.10+.26*beat);
  // relâmpagos dentro do fumo
  c+=vec3(1.,.85,.6)*pow(n2,2.5)*flash*.9;
  // cidade em três camadas
  vec2 q=vec2(p.x,hz);float w;float a=tower(q,7.,1.,.10,.16,w);vec3 b=mix(c*.55+hot*.03,vec3(.012,.008,.007),.55);c=mix(c,b+w*vec3(1.,.55,.16)*.22,a);
  a=tower(q+vec2(.03,0.),4.6,2.,.05,.17,w);c=mix(c,mix(hot*.05,vec3(.006,.005,.005),.6)+w*mix(vec3(1.,.45,.12),vec3(1.,.75,.2),side)*(.35+.25*beat*E),a);
  c+=hot*.20*smoothstep(.14,-.02,hz)*(.3+n)*(.4+.6*E);
  c*=mix(.10+.10*n,1.,smoothstep(-.30,.0,hz));
  gl_FragColor=vec4(c*smoothstep(1.35,.35,abs(p.x)*1.6+.15),1.);}`;

// estrada de betão rachado, com o verde e o vermelho a sair das fendas
export const roadFrag=(SPEED,FAR)=>`
 float crack(vec2 p){vec2 g=floor(p),f=fract(p);float a=9.,b=9.;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){vec2 o=vec2(float(i),float(j));vec2 h=vec2(hash(g+o),hash(g+o+31.));float d=length(o+h-f);if(d<a){b=a;a=d;}else if(d<b)b=d;}return b-a;}
 void main(){float x=w.x;vec2 q=vec2(x,w.z-t*${SPEED.toFixed(3)});vec3 c=mix(cL,cR,smoothstep(-.12,.12,x));
  float big=fbm(q*1.1),gr=ns(q*38.)*.5+ns(q*90.)*.5;vec2 wq=q+.35*vec2(fbm(q*1.8),fbm(q*1.8+9.));float k=crack(wq*.62);float k2=crack(wq*2.3+7.);
  vec3 o=vec3(.050,.046,.043)*(.35+1.1*big)*(.65+.6*gr);o*=.75+.25*smoothstep(.0,.06,k2);
  float cr=smoothstep(.045,.0,k)*smoothstep(.36,.62,big+.10);float gl=exp(-k*13.)*smoothstep(.36,.62,big+.10);
  o=mix(o,vec3(.004),cr*.9);o+=c*(cr*.62+gl*.085)*(.10+en*(.22+.95*beat));
  o+=mix(vec3(.8,.75,.6),c,.4)*exp(-w.z*w.z*.10)*.03;
  // separador central e bermas gastas
  float wear=smoothstep(.30,.62,ns(q*vec2(9.,2.5))+.25*gr);float dash=step(.45,fract(q.y/2.4));o=mix(o,vec3(.62,.56,.42)*(.55+.45*gr),step(abs(x),.045)*dash*wear*.85);
  float hzd=step(.5,fract((q.y+x*1.0)*1.5));float eb=smoothstep(1.90,1.905,abs(x))*step(abs(x),2.08);o=mix(o,mix(vec3(.015),c*.55,hzd)*(.5+.5*wear),eb);
  o+=c*exp(-abs(abs(x)-2.10)/.016)*(.6+1.2*beat*en);
  float hit=exp(-abs(w.z)/.022)*step(abs(x),2.08);o+=mix(c,vec3(1.),.45)*hit*1.4+c*exp(-abs(w.z)/.16)*.10;
  float A=smoothstep(${FAR.toFixed(2)},${(FAR+4).toFixed(2)},w.z)*smoothstep(5.6,3.,w.z)*step(abs(x),2.16);gl_FragColor=vec4(o,A);}`;

export const haloFrag=`
 void main(){vec2 p=(v-.5)*2.;float r=length(p),a=atan(p.x,p.y);vec3 c=mix(cL,cR,smoothstep(-.18,.18,p.x));float N=56.;float x=(a/6.28318+.5)*N;float k=floor(x);float f=abs(fract(x)-.5)*2.;float m=abs(k+.5-N*.5)/(N*.5);
  float h=.045+.27*texture2D(spec,vec2(1.-m*.97,.5)).r*(.55+.45*en)+.02*hash(vec2(k,1.));float y=(r-.635)/h;float sp=smoothstep(.05,-.05,f-(1.-y))*step(0.,y);
  float gr=.55+.6*ns(p*42.);float rg=(ns(vec2(a*14.,3.))-.5)*.010;float ring=smoothstep(.012,.004,abs(r-.622+rg));float disc=smoothstep(.628,.612,r+rg);
  float ex=exp(-max(0.,r-.63)*11.)*step(.62,r)*.30*(.5+beat*en);
  vec3 o=c*(sp*1.25*gr+ring*1.7)+c*ex;o+=c*disc*.05*(.4+fbm(p*4.+t*.1));float A=max(max(sp*gr,ring),max(disc*.80,ex));gl_FragColor=vec4(o/max(A,.02)*min(A,1.),clamp(A,0.,1.));}`;

// desgaste do metal das teclas
export const tileWear=`{vec2 sp=p*vec2(1.,1.)+c.rg*7.;float g=fbm(sp*5.),sc=smoothstep(.72,.78,ns(vec2(p.x*46.+p.y*7.,p.y*2.6)));fill*=.55+.95*g;edge*=.60+.75*ns(sp*17.);
  float hz=step(.5,fract((p.x+p.y)*3.4))*smoothstep(.085,.075,abs(p.y+len*.5-.16))*in_;fill=mix(fill,1.15*(.5+.5*ns(sp*24.)),hz*(1.-hold));fill+=sc*in_*.22;
  vec2 rv=abs(p)-vec2(W*.5-.13,len*.5-.13);float rr=length(rv);edge+=smoothstep(.040,.026,rr)*.65;tx*=.62+.24*smoothstep(.20,.42,ns(sp*26.)*.6+g*.7);}`;

export function build({S,T,sh,col,SPEED,bendY,clock,beat,en,flash,rnd,cl,movers,ADD}){
 const wrap=(x,L)=>((x%L)+L)%L,U=o=>({t:clock,beat,en,flash,cL:{value:col('L')},cR:{value:col('R')},...o});
 const N=`float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}`;
 // colunas de som: caixas de 4x12 com cones que saltam com a batida
 const VS=`varying vec2 v;varying vec3 n,nw,e;void main(){v=uv;n=normalize(normalMatrix*normal);nw=normal;vec4 m=modelViewMatrix*vec4(position,1.);e=normalize(-m.xyz);gl_Position=projectionMatrix*m;}`;
 const amp=(c,head)=>new THREE.ShaderMaterial({transparent:true,uniforms:U({c:{value:c},o:{value:1},hd:{value:head?1:0},sd:{value:rnd(c.r*9,c.g*7+(head?1:0))}}),vertexShader:VS,fragmentShader:`uniform float t,beat,en,o,hd,sd,flash;uniform vec3 c;varying vec2 v;varying vec3 n,nw,e;${N}
  void main(){float g=ns(v*60.)*.5+ns(v*9.+sd)*.5;vec3 k=vec3(.020,.018,.017)*(.6+g);vec2 b=abs(v-.5);float fr=step(.455,max(b.x,b.y));
   if(nw.z>.5){if(hd<.5){float gl=.55+.45*step(.5,fract(v.x*44.))*step(.5,fract(v.y*44.));vec2 q=fract(v*2.)-.5;float r=length(q);float P=beat*en;float R=r*(1.-.10*P);
     float cone=smoothstep(.44,.43,R);vec3 cc=vec3(.030)*(1.3-R*2.);cc+=vec3(.16,.14,.12)*exp(-abs(R-.42)/.012)+vec3(.10)*exp(-abs(R-.30)/.012)*(.4+P)+vec3(.09,.08,.07)*smoothstep(.15,.10,R)*(.6+.6*q.y+.4);
     cc+=c*exp(-abs(R-.42)/.03)*(.05+.85*P);cc+=c*smoothstep(.16,.02,R)*P*.55;k=mix(k*1.3,cc,cone)*mix(gl,1.,.35);}
    else{k*=1.5;float pn=step(b.y,.26)*step(b.x,.44);k=mix(k,vec3(.06,.052,.042)*(.6+g),pn);for(int i=0;i<6;i++){vec2 q=(v-vec2(.16+.105*float(i),.5))*vec2(1.,.38);float r=length(q);k=mix(k,vec3(.18,.16,.13)*(.6+g),smoothstep(.034,.030,r));k=mix(k,vec3(.01),smoothstep(.005,.003,abs(q.x))*step(0.,q.y)*step(r,.03));}
     float led=smoothstep(.026,.018,length((v-vec2(.87,.5))*vec2(1.,.38)));k+=c*led*(1.5+2.*beat);}
    k=mix(k,vec3(.034,.030,.027)*(.5+g),fr);vec2 cr=b-vec2(.47);k+=vec3(.13,.11,.09)*smoothstep(.05,.03,length(cr))*g;}
   else k*=.7;
   float rim=pow(1.-clamp(dot(normalize(n),e),0.,1.),2.5);k+=c*rim*(.10+.30*beat*en)+c*max(0.,nw.y)*.05;k*=.55+.75*en+flash*1.2;gl_FragColor=vec4(k,o);}`});
 // público: silhuetas a saltar de punho no ar, recortadas pela luz do palco
 const crowd=(c,s)=>new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:U({c:{value:c},o:{value:1},s:{value:s},ph:{value:0}}),vertexShader:VS,fragmentShader:`uniform float t,beat,en,o,s,ph,flash;uniform vec3 c;varying vec2 v;${N}
  float cap(vec2 p,vec2 a,vec2 b,float ra,float rb){vec2 q=p-a,d=b-a;float h=clamp(dot(q,d)/dot(d,d),0.,1.);return length(q-d*h)-mix(ra,rb,h);}
  void main(){vec2 p=v*vec2(3.6,2.);float d=9.;for(int i=0;i<9;i++){float f=float(i),h=hash(vec2(f,s)),h2=hash(vec2(f,s+3.)),h3=hash(vec2(f,s+5.));float j=en*(.10+.13*h2)*abs(sin(3.14159*(ph+.12*h)));float hd=.35*en*sin(6.2832*(ph+.1*h));
    vec2 b=vec2(.25+f*.39+.12*(h-.5),.60+.20*h2+j);vec2 hc=b+vec2(.05*hd,.27-.03*abs(hd));float q=cap(p,b+vec2(0.,-.9),b,.22,.17);q=min(q,length((p-hc)*vec2(1.12,.92))-.105);
    q=min(q,cap(p,hc+vec2(0.,.03),hc+vec2(-.05+.10*(h3-.5),-.18),.112,.06+.05*h3));
    if(h3>.34){float z=h>.5?1.:-1.;vec2 el=b+vec2(z*.24,.17+.05*h2),ha=b+vec2(z*(.17+.08*h3),.53+.13*h2+.06*beat*en);q=min(q,cap(p,b+vec2(z*.15,-.02),el,.062,.052));q=min(q,cap(p,el,ha,.052,.038));q=min(q,length((p-ha)*vec2(1.,.85))-.062);
      if(h2>.55){q=min(q,cap(p,ha+vec2(-.04,.03),ha+vec2(-.055,.145),.017,.015));q=min(q,cap(p,ha+vec2(.04,.03),ha+vec2(.055,.14),.017,.015));}}
    d=min(d,q);}
   float a=smoothstep(.010,-.006,d);float rim=smoothstep(-.050,-.002,d)*smoothstep(.2,1.3,p.y);vec3 k=vec3(.006,.005,.005)+c*rim*(.16+en*(.42+.95*beat))+vec3(1.,.8,.6)*rim*flash*.8;float w=smoothstep(0.,.10,v.x)*smoothstep(1.,.90,v.x)*smoothstep(0.,.16,v.y);gl_FragColor=vec4(k,a*o*w);}`});
 // chaminés com fumo
 const chim=c=>new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:U({c:{value:c},o:{value:1},s:{value:0}}),vertexShader:VS,fragmentShader:`uniform float t,beat,en,o,s,flash;uniform vec3 c;varying vec2 v;${N}
  float fb(vec2 p){float a=.5,k=0.;for(int i=0;i<5;i++){k+=a*ns(p);p=p*2.1+3.;a*=.5;}return k;}
  void main(){vec2 p=vec2((v.x-.5)*4.,v.y*8.);float w=.42-.028*p.y+.02*smoothstep(4.6,5.,p.y);float m=smoothstep(w,w-.015,abs(p.x))*step(p.y,5.);float g=fb(p*vec2(6.,2.));vec3 k=vec3(.040,.030,.026)*(.4+g)*(1.-.75*abs(p.x)/w);
   k=mix(k,mix(vec3(.02),c*.35,.8)*(.5+g),step(.5,fract(p.y*.9))*step(3.2,p.y));k+=c*smoothstep(w-.09,w,abs(p.x))*(.10+.25*en);k+=c*exp(-length((p-vec2(0.,4.93))*vec2(1.,2.5))*4.)*(.6+beat*en);
   float y=p.y-4.95;float sw=.38+y*.42;float x=p.x-.22*y*sin(s*5.)-.15*sin(y*1.6-t*.8+s);float sm=smoothstep(sw,sw*.15,abs(x))*step(0.,y)*smoothstep(3.05,1.2,y);float f=fb(vec2(x*1.5+s,y*1.2-t*1.1)+fb(vec2(x,y-t)));sm*=smoothstep(.30,.72,f);
   vec3 sk=mix(vec3(.05,.035,.03),c*.55,.45*exp(-y*.8)+.15*en)*(.5+f)+flash*.12;float a=max(m,sm*.85);gl_FragColor=vec4(mix(sk,k,m),a*o);}`});
 const G=3.2,NT=8,L=G*NT,quad=new THREE.PlaneGeometry(3.6,2);quad.translate(0,1,0);const cq=new THREE.PlaneGeometry(4,8);cq.translate(0,4,0);
 for(let i=0;i<NT;i++)for(const s of[-1,1]){const g=new THREE.Group(),mats=[],c=col(s<0?'L':'R'),isAmp=(i+(s>0?1:0))%2===0;let cones=[];
  if(isAmp){for(let j=0;j<2;j++){const m=amp(c,0),b=new THREE.Mesh(new RoundedBoxGeometry(1.5,1.5,.8,3,.05),m);{const u=b.geometry.attributes.uv,p=b.geometry.attributes.position;for(let q=0;q<u.count;q++)u.setXY(q,p.getX(q)/1.5+.5,p.getY(q)/1.5+.5)}b.position.y=.75+j*1.53;b.rotation.y=(rnd(i,j)-.5)*.10;mats.push(m);g.add(b)}
   const m=amp(c,1),b=new THREE.Mesh(new RoundedBoxGeometry(1.42,.46,.6,3,.05),m);{const u=b.geometry.attributes.uv,p=b.geometry.attributes.position;for(let q=0;q<u.count;q++)u.setXY(q,p.getX(q)/1.42+.5,p.getY(q)/.46+.5)}b.position.y=3.30;mats.push(m);g.add(b);g.rotation.y=-s*.34}
  else for(let j=0;j<2;j++){const m=crowd(c,i*2+j*11+(s>0?5:0)),b=new THREE.Mesh(quad,m);b.position.set(s*(.10+.55*j),.30*j-.25,-.9*j+.5);b.renderOrder=2-j;b.scale.setScalar(1.32);mats.push(m);g.add(b)}
  S.add(g);movers.push((t,bn)=>{const z=wrap(t*SPEED*.42+i*G,L)-L+4.8;const hop=isAmp?beat.value*en.value*.05:0;g.position.set(s*(isAmp?3.35:3.95),bendY(z)-.40+hop,z);g.renderOrder=z;
   const o=cl((z+L-4.8)/5)*cl((4.4-z)/1.6);mats.forEach(m=>{m.uniforms.o.value=o;if(m.uniforms.ph)m.uniforms.ph.value=bn});g.visible=o>.01})}
 for(let i=0;i<6;i++){const s=i%2?1:-1,m=chim(col(s<0?'L':'R'));m.uniforms.s.value=i*1.7;const b=new THREE.Mesh(cq,m);b.renderOrder=-3;S.add(b);movers.push(t=>{const LL=30,z=wrap(t*SPEED*.22+i*5,LL)-LL+1;b.position.set(s*(6.1+.5*rnd(i,2)),bendY(z)-1.5,z-2);m.uniforms.o.value=cl((z+LL-1)/7)*cl((-1-z)/4)})}
 // brasas a subir e cinza a cair
 const K=850,g=new THREE.BufferGeometry(),a=new Float32Array(K*3),q=new Float32Array(K);for(let i=0;i<K;i++){a.set([(rnd(i,1)-.5)*20,rnd(i,2)*12-1,rnd(i,3)*28],i*3);q[i]=rnd(i,4)}
 g.setAttribute('position',new THREE.BufferAttribute(a,3));g.setAttribute('q',new THREE.BufferAttribute(q,1));
 const em=new THREE.Points(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:ADD,uniforms:U({}),vertexShader:`uniform float t,beat;attribute float q;varying float k,a;void main(){k=q;vec3 p=position;p.z=mod(p.z+t*(2.+3.*q),28.)-21.;p.y=mod(p.y+t*(.6+1.9*q),12.)-1.;p.x+=sin(t*1.7+q*50.)*.5+.25*sin(t*4.1+q*90.);vec4 m=modelViewMatrix*vec4(p,1.);a=smoothstep(-21.,-14.,p.z)*smoothstep(2.6,5.,-m.z)*(.55+.45*sin(t*(7.+9.*q)+q*70.));gl_Position=projectionMatrix*m;gl_PointSize=min((26.+70.*q*q)/max(.5,-m.z),11.)*1.7;}`,
  fragmentShader:`uniform float en,beat;varying float k,a;void main(){float r=length(gl_PointCoord-.5)*2.;vec3 c=mix(vec3(1.,.16,.02),vec3(1.,.62,.16),k);gl_FragColor=vec4(c*1.5,a*(.10+.95*en*en)*(exp(-r*r*7.)+.4*smoothstep(.4,.1,r))*(.35+.65*k));}`}));em.frustumCulled=false;em.renderOrder=3;S.add(em);
}
// acabamento: tremor de imagem, cores separadas nas pancadas, grão e cantos escuros
export const post={uniforms:{tDiffuse:{value:null},k:{value:0},s:{value:1},t:{value:0},fl:{value:0}},vertexShader:`varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`uniform sampler2D tDiffuse;uniform float k,s,t,fl;varying vec2 v;float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
 void main(){vec2 d=v-.5;float q=k*.0036*dot(d,d)*3.;vec3 c=vec3(texture2D(tDiffuse,v-d*q*2.).r,texture2D(tDiffuse,v).g,texture2D(tDiffuse,v+d*q*2.).b);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,s);c=mix(c,smoothstep(0.,1.,c),.35);
 c*=1.+fl*.25;c*=1.-.55*smoothstep(.35,.95,length(d*vec2(.95,1.05)));float g=h(floor(v*vec2(720.,1280.))+floor(mod(t*24.,97.))*7.);c+=(g-.5)*.055*(1.-l*.6);gl_FragColor=vec4(c,1.);}`};
