// Polegar modelado por secções: unidade = largura de uma coluna. s = distância à ponta (articulação a 1.35, base a 2.95)
import * as THREE from 'three';
const IP=1.35,MCP=2.95;
const curve=(pts)=>{const n=pts.length,d=[],m=[];for(let i=0;i<n-1;i++)d.push((pts[i+1][1]-pts[i][1])/(pts[i+1][0]-pts[i][0]));m[0]=d[0];m[n-1]=d[n-2];for(let i=1;i<n-1;i++)m[i]=d[i-1]*d[i]<=0?0:2*d[i-1]*d[i]/(d[i-1]+d[i]);
 return x=>{let i=0;while(i<n-2&&x>pts[i+1][0])i++;const h=pts[i+1][0]-pts[i][0],t=(x-pts[i][0])/h,u=1-t;return (1+2*t)*u*u*pts[i][1]+t*u*u*h*m[i]+t*t*(3-2*t)*pts[i+1][1]-t*t*u*h*m[i+1]}};
const width=curve([[0,.36],[.3,.415],[.62,.445],[1,.415],[1.35,.425],[1.85,.375],[2.35,.40],[2.95,.52],[3.7,.72],[5,1.0],[8,1.2]]);
const dorsal=curve([[0,.20],[.3,.235],[.62,.275],[1,.305],[1.35,.35],[1.85,.31],[2.4,.345],[2.95,.45],[3.7,.52],[5,.65],[8,.8]]);
const palmar=curve([[0,.24],[.3,.36],[.62,.40],[1,.345],[1.35,.30],[1.85,.35],[2.4,.42],[2.95,.52],[3.7,.8],[5,1.0],[8,1.1]]);
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},g=(x,w)=>Math.exp(-(x*x)/(w*w));
const h=(a,b)=>{const s=Math.sin(a*127.1+b*311.7)*43758.5453;return s-Math.floor(s)};
const ns=(x,y)=>{const i=Math.floor(x),j=Math.floor(y);let u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return (h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v};
const mix=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
export const skins={media:['#a8755c','#92503f','#d9a594'],clara:['#dca183','#c96a55','#f0bcab'],escura:['#5d3323','#45201a','#b98273']};
const lin=c=>new THREE.Color(c).toArray();

export function thumbGeometry(skin){
 const [base,red,nailC]=skins[skin].map(lin),R=330,M=224,pos=[],col=[],nl=[],idx=[];
 for(let i=0;i<=R;i++){const q=i/R,s=q<.72?1.95*Math.pow(q/.72,1.25):1.95+(q-.72)/.28*5.6;
  const cap=Math.pow(Math.max(0,1-Math.pow(1-Math.min(s/.42,1),2.25)),.5),W=width(s)*cap,T=dorsal(s)*cap,P=palmar(s)*cap;
  for(let j=0;j<=M;j++){const a=j/M*Math.PI*2+Math.PI/2*3,c=Math.cos(a),n=Math.sin(a),e=.90;
   let x=Math.sign(c)*Math.pow(Math.abs(c),e)*W,y=(n>0?Math.pow(n,.94)*T:-Math.pow(-n,.9)*P);
   const up=ss(.18,.75,n),side=Math.abs(x);let d=0,nail=0;
   // unha: placa, sulco à volta, pregas laterais e cutícula
   const nw=.285,s0=.10,s1=.80,u=x/nw,v=(s-(s0+s1)/2)/((s1-s0)/2);
   const f=Math.pow(Math.pow(Math.abs(u),3.6)+Math.pow(Math.abs(v),v>0?2.6:5),1/3.2)-1;
   nail=n>0?ss(.035,-.03,f):0;
   if(n>0){const prox=ss(-.9,-.2,v);d+=nail*.012;d-=g(f-.03,.05)*.026*(.35+.65*prox);d+=g(f-.20,.13)*.020*prox;
    if(nail>.5)d+=(.25-u*u)*.012+Math.sin(u*46)*.0005;}
   // rugas da articulação
   const kn=[[1.13,.007,.016],[1.20,.012,.015],[1.275,.016,.017],[1.345,.019,.018],[1.42,.016,.017],[1.49,.012,.015],[1.57,.008,.016]];
   for(const[k,A,w]of kn){const bend=(s>0?(k-IP)*1.1*(1-side*side*6)*.35:0)+(.022*(ns(x*9+k*30,k*7)-.5)*2);d-=up*A*g(s-k-bend,w)*ss(.42,.2,side)*(.55+.7*ns(x*7+k*50,3))}
   d+=up*.012*g(s-IP,.24);d-=(1-ss(-.5,0,n))*.022*g(s-IP-.02,.035);
   for(const k of[2.72,2.83,2.93,3.04])d-=up*.007*g(s-k-.05*(ns(x*4,k)-.5),.022);
   d+=(ns(x*13+7,s*11)-.5)*.004*(1-nail)+(ns(x*38,s*30+j*.0)-.5)*.0018*(1-nail);
   const L=Math.hypot(x,y)||1;x+=x/L*d;y+=y/L*d;
   const cx=.10*Math.pow(Math.max(0,s-.9),1.35)*.5;
   pos.push(x+cx,y,s);
   const blush=Math.min(1,.55*g(s-.25,.5)+.42*up*g(s-IP,.22)+.25*(1-up)*ss(1.4,.2,s)+.28*ss(.25,.05,Math.abs(f))*(n>0?1:0));
   let c0=mix(base,red,blush*.45);c0=c0.map(v=>v*(.90+.2*ns(x*5+3,s*4)));
   let crease=0;for(const[k,A]of kn)crease+=up*A*14*g(s-k,.016);c0=c0.map(v=>v*(1-Math.min(.35,crease)*.55));
   if(n>0)c0=c0.map(v=>v*(1-.38*g(f-.03,.05)));
   if(nail>0){let nc=nailC;const lun=ss(.20,.05,Math.hypot(u*.5,(v-1.02)*.85)-.28);nc=mix(nc,[.93,.80,.74],lun*.55);nc=mix(nc,[.93,.88,.80],ss(-.80,-.88,v)*.85);c0=mix(c0,nc,nail)}
   col.push(...c0);nl.push(nail);}}
 for(let i=0;i<R;i++)for(let j=0;j<M;j++){const a=i*(M+1)+j,b=a+M+1;idx.push(a,a+1,b,b,a+1,b+1)}
 const G=new THREE.BufferGeometry();G.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));G.setAttribute('color',new THREE.Float32BufferAttribute(col,3));G.setAttribute('nail',new THREE.Float32BufferAttribute(nl,1));G.setIndex(idx);G.computeVertexNormals();
 // costura do tubo: iguala as normais da primeira e última coluna
 const N=G.attributes.normal;for(let i=0;i<=R;i++){const a=i*(M+1),b=a+M,v=new THREE.Vector3(N.getX(a)+N.getX(b),N.getY(a)+N.getY(b),N.getZ(a)+N.getZ(b)).normalize();N.setXYZ(a,...v);N.setXYZ(b,...v)}
 return G;}

// dobra das duas juntas (a mesma conta no shader e em JS, para a ponta acertar sempre no alvo)
const rot=(y,z,py,pz,a)=>{const c=Math.cos(a),s=Math.sin(a),Y=y-py,Z=z-pz;return[py+Y*c+Z*s,pz-Y*s+Z*c]};
export function tipAt(q1,q2){let y=-.36,z=.44;[y,z]=rot(y,z,-.02,IP,q1);[y,z]=rot(y,z,0,MCP,q2);return new THREE.Vector3(0,y,z)}
export function thumbMaterial(env,rim,mirror){
 const U={q1:{value:0},q2:{value:0},rim:{value:rim},hit:{value:0},press:{value:0}};
 const m=new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.5,metalness:0,envMap:env,envMapIntensity:1.3,clearcoat:.0,sheen:.0,sheenRoughness:.5,sheenColor:new THREE.Color('#ff9a78'),side:mirror?THREE.BackSide:THREE.FrontSide});
 m.side=THREE.FrontSide;
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,U);
  s.vertexShader=`uniform float q1,q2;attribute float nail;varying float vNail;varying vec3 vP;
  void rj(inout vec2 p,vec2 c,float a){float C=cos(a),S=sin(a);p-=c;p=vec2(p.x*C+p.y*S,-p.x*S+p.y*C)+c;}\n`+s.vertexShader
  .replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
   float w1=smoothstep(${IP}+.34,${IP}-.34,position.z)*q1,w2=smoothstep(${MCP}+.6,${MCP}-.6,position.z)*q2;{vec2 a=objectNormal.yz;rj(a,vec2(0.),w1+w2);objectNormal.yz=a;}`)
  .replace('#include <begin_vertex>',`#include <begin_vertex>\nvNail=nail;vP=position;{vec2 a=transformed.yz;rj(a,vec2(-.02,${IP}),w1);rj(a,vec2(0.,${MCP}),w2);transformed.yz=a;}`);
  s.fragmentShader=`uniform vec3 rim;uniform float hit,press;varying float vNail;varying vec3 vP;
  float h3(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
  float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
  float skinH(vec3 p){return n3(p*22.)*.6+n3(p*41.)*.4;}\n`+s.fragmentShader
  .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>\nroughnessFactor=mix(.46+.14*n3(vP*20.),.17,vNail);`)
  .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
   {float H=skinH(vP);vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);vec3 r1=cross(dy,normal),r2=cross(normal,dx);float D=dot(dx,r1);vec3 gr=sign(D)*(dFdx(H)*r1+dFdy(H)*r2);normal=normalize(abs(D)*normal-gr*.0026*(1.-vNail));}`)
  .replace('#include <opaque_fragment>',`{vec3 V=normalize(vViewPosition);float fr=pow(1.-clamp(dot(normal,V),0.,1.),2.6);
   outgoingLight+=diffuseColor.rgb*vec3(1.,.42,.30)*fr*.22*(1.-vNail);
   float fe=pow(fr,1.9),nearTip=exp(-vP.z*.9);outgoingLight+=rim*fe*(.22+.55*hit*nearTip)*(1.-.5*vNail);
   float under=smoothstep(.1,-.8,normal.y)*smoothstep(1.4,0.,vP.z);outgoingLight+=rim*under*(.02+.16*hit);
   float pale=vNail*press*smoothstep(.35,.7,vP.z);outgoingLight=mix(outgoingLight,outgoingLight*vec3(1.05,.88,.86),pale);}
   if(any(isnan(outgoingLight))||any(isinf(outgoingLight)))outgoingLight=vec3(0.);outgoingLight=clamp(outgoingLight,0.,2.5);
#include <opaque_fragment>`)};
 m.userData.U=U;return m;}
