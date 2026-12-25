# corredor e casa de banho
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
out=sys.argv[1];w,h,spp=[int(a) for a in sys.argv[2:5]] if len(sys.argv)>4 else (0,0,0);cam_=sys.argv[5] if len(sys.argv)>5 else 'cor';S=reset();H=2.65
# corredor: x -.62.. .62, y -.6..3.8 ; wc: x -1.2..1.2, y 3.9..6.3
c1=ruinmat('cor1',1,2,4.4,H,-.6,0);c2=ruinmat('cor2',1,2,4.4,H,-.6,0);cf=ruinmat('corf',0,2,2.4,H,-1.2,0);a1=ruinmat('az1',1,2,2.4,H,3.9,0,wet=.16,bd=.012);a2=ruinmat('az2',0,2,2.4,H,-1.2,0,wet=.16,bd=.012);ac=ruinmat('azc',0,1,2.4,2.4,-1.2,3.9,wet=.10,bd=.012);tt=ruinmat('teto',0,1,4.3,5.7,-1.2,-.4)
box('l',(.1,4.4,H),(-.67,1.6,H/2),c1,0);box('r',(.1,4.4,H),(.67,1.6,H/2),c2,0);box('t',(1.4,7,.1),(0,2.9,H+.05),tt,0);box('t2',(2.6,2.5,.1),(0,5.1,H+.051),tt,0);box('b',(1.4,.1,H),(0,-.65,H/2),cf,0)
for a,b,z0,z1 in((-1.2,-.40,0,H),(.40,1.2,0,H),(-.40,.40,2.06,H)):box('f',(b-a,.05,z1-z0),((a+b)/2,3.825,(z0+z1)/2),cf,0);box('f2',(b-a,.05,z1-z0),((a+b)/2,3.875,(z0+z1)/2),a2,0)
box('wl',(.1,2.4,H),(-1.25,5.1,H/2),a1,0);box('wr',(.1,2.4,H),(1.25,5.1,H/2),a1,0);box('wf',(2.6,.1,H),(0,6.35,H/2),a2,0);box('wc_chao',(2.6,2.5,.1),(0,5.1,-.05),ac,0)
fl=mat('soalho',(.1,.05,.02),.4);t=NT(fl);v=t.co();g=t.noise(t.n('Mapping',{'Vector':v,'Scale':(9,.8,9)}).outputs[0],2.2,9,.62,1.1);d=t.noise(v,1.9,9,.7);c=t.mix(t.ramp(d,[(.38,(0,0,0)),(.62,(.85,)*3)]),t.ramp(g,[(.3,(.06,.028,.013)),(.7,(.17,.08,.035))]),(.018,.014,.010));fx=t.n('SeparateXYZ',{0:v}).outputs[0];gr=t.n('Math',{0:t.n('Math',{0:fx,1:.115},operation='MODULO').outputs[0]},operation='ABSOLUTE').outputs[0];gg=t.ramp(gr,[(.0,(0,)*3),(.003,(1,)*3)]);t.out(col=t.mix(gg,(.004,.003,.002),c),rough=t.ramp(d,[(.4,(.5,)*3),(.64,(.10,)*3)]),nrm=t.bump(gg,.6,.004,t.bump(g,.3,.004)));box('soalho',(1.4,4.5,.1),(0,1.65,-.05),fl,0)
tr=mat('aro',(.30,.27,.20),.5);t=NT(tr);v=t.co();t.out(col=t.mix(t.ramp(t.noise(v,8,8,.7),[(.47,(0,0,0)),(.6,(.95,)*3)]),(.34,.31,.23),(.075,.045,.025)),nrm=t.bump(t.noise(v,14,7),.5,.004))
for x in(-.43,.43):box('aro',(.07,.16,2.09),(x,3.85,1.045),tr)
box('aro',(.93,.16,.07),(0,3.85,2.085),tr);dr=box('porta',(.78,.04,2.03),(0,0,0),tr);a=1.75;dr.location=(.39-.39*math.cos(a),3.92+.39*math.sin(a),1.02);dr.rotation_euler=(0,0,-a)
flakes('cor1',1,2,4.4,H,-.6,0,0,-.62,1,(.34,.31,.18),420);flakes('cor2',1,2,4.4,H,-.6,0,0,.62,-1,(.34,.31,.18),420)
# sanita imunda
po=mat('porcelana',(.50,.48,.40),.12,coat=.6);t=NT(po);v=t.co();z=t.n('SeparateXYZ',{0:v}).outputs[2];n=t.noise(v,9,8,.7,.5);n2=t.noise(t.n('Mapping',{'Vector':v,'Scale':(16,16,1.5)}).outputs[0],2,6);dk=t.ramp(t.n('Math',{0:n,1:t.n('Math',{0:z,1:.55},operation='MULTIPLY').outputs[0]},operation='SUBTRACT').outputs[0],[(.20,(0,0,0)),(.48,(1,1,1))]);c=t.mix(dk,(.50,.47,.38),(.105,.060,.020));c=t.mix(t.ramp(n2,[(.55,(0,0,0)),(.7,(.75,)*3)]),c,(.12,.065,.02));t.out(col=c,rough=t.ramp(n,[(.4,(.10,)*3),(.7,(.55,)*3)]))
TY=5.62;ov=lambda a,z:(1+.16*max(0,-math.sin(a))**1.0)
P=smoothprof([(.10,0),(.105,.03),(.095,.12),(.10,.20),(.135,.29),(.178,.36),(.190,.392),(.186,.402),(.168,.404),(.150,.396),(.138,.36),(.115,.29),(.075,.235),(.045,.20),(.03,.15),(0,.149)],6);bowl=lathe('sanita',P,po,(0,TY,0),n=110,shape=ov)
st=mat('assento',(.34,.31,.23),.3);t=NT(st);t.out(col=t.mix(t.ramp(t.noise(t.co(),12,7,.7),[(.5,(0,0,0)),(.68,(.9,)*3)]),(.36,.33,.25),(.10,.06,.02)))
s1=lathe('assento',smoothprof([(.128,.408),(.136,.424),(.165,.428),(.192,.420),(.196,.408),(.165,.405),(.128,.408)],5),st,(0,TY,0),n=110,shape=ov)
box('caixa',(.42,.19,.38),(0,6.17,.62),po,.03,seg=6);box('tampa',(.44,.21,.035),(.02,6.17,.825),po,.012,(0,0,.05));box('pesc',(.22,.30,.10),(0,5.92,.35),po,.04,seg=5);box('tampaS',(.36,.03,.42),(0,5.93,.66),st,.012,(-.12,0,0))
wa=mat('agua',(.33,.20,.05),.03);t=NT(wa);v=t.co();t.out(col=t.ramp(t.noise(v,22,7,.65,1.5),[(.35,(.10,.055,.012)),(.55,(.30,.19,.05)),(.7,(.44,.36,.17))]),nrm=t.bump(t.noise(v,14,3),.25,.01));lathe('agua',[(.112,0),(0,0)],wa,(0,TY,.288),n=80,shape=ov)
# respingos
sp=mat('vomito',(.36,.24,.07),.18);t=NT(sp);t.out(col=t.ramp(t.noise(t.co(),60,6),[(.35,(.10,.05,.012)),(.6,(.27,.18,.06))]),nrm=t.bump(t.noise(t.co(),80,5),.8,.006));sp.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.5;V=[];F=[]
for i in range(420):
    a=R.random()*6.28;r=abs(R.gauss(.27,.12)) if i%3 else R.uniform(.17,.2);x,y=r*math.cos(a),TY-.05+r*math.sin(a);q=math.hypot(x,(y-TY));
    if q<.205 and q>.165:zz=.426
    elif q>.23:zz=.0005
    else:continue
    s=R.uniform(.001,.0045)*(3.2 if R.random()<.06 else 1)*(1.6 if zz<.1 else 1);s0=len(V);k=12;V.append((x,y,zz+min(s*.25,.0015)));V+=[(x+s*(1+.35*noise.noise((i,j,0)))*math.cos(j*6.283/k),y+s*(1+.35*noise.noise((i,j,0)))*math.sin(j*6.283/k),zz) for j in range(k)];F+=[(s0,s0+1+j,s0+1+(j+1)%k) for j in range(k)]
obj('resp',V,F,sp,True)
# lavatório, espelho partido, canos, papel, lixo
sk=lathe('lav',smoothprof([(0,.70),(.05,.70),(.17,.76),(.215,.84),(.212,.855),(.19,.852),(.14,.79),(.04,.755),(0,.755)],6),po,(-.93,5.0,0),n=80);lathe('pe',smoothprof([(.09,0),(.07,.1),(.06,.5),(.08,.72)],5),po,(-.95,5.0,0))
mi=mat('espelho',(.75,.78,.74),.04,metal=1);t=NT(mi);v=t.co();ck=t.ramp(t.n('TexVoronoi',{'Vector':v,'Scale':4.2},feature='DISTANCE_TO_EDGE').outputs[0],[(0,(0,)*3),(.014,(1,)*3)]);rs=t.ramp(t.noise(v,6,8,.7),[(.42,(1,)*3),(.62,(.12,.08,.05))]);t.out(col=t.mix(1,t.mix(.0,rs,rs),ck,'MULTIPLY'));box('esp',(.02,.46,.62),(-1.19,5.0,1.45),mi,.003)
ru=mat('cano',(.17,.075,.03),.75,metal=.5);t=NT(ru);t.out(col=t.ramp(t.noise(t.co(),30,7,.7),[(.35,(.06,.025,.012)),(.65,(.28,.12,.045))]));tube('cano',[[((1.12,6.24,z*.3),.022) for z in range(10)],[((-1.1+.25*i,6.27,2.42),.018) for i in range(10)],[((.17,6.27,.75),.010),((.45,6.27,.75),.010),((.45,6.27,2.42),.010)]],ru)
pp=mat('phig',(.55,.52,.45),.9);lathe('rolo',[(.02,-.05),(.05,-.05),(.05,.05),(.02,.05),(.02,-.05)],pp,(.42,5.45,.05),(math.pi/2,0,.5));V,F=grid(8,60,.10,.55);V=[(x,y,.004+.018*abs(noise.noise((x*9,y*8,1)))+.0*y) for x,y,_ in V];obj('tira',V,F,pp,True,(.52,5.12,0),(0,0,.4))
for i in range(11):
    a=lathe('amass',[(max(.001,.032*math.sin(math.pi*k/14)),-.032*math.cos(math.pi*k/14)) for k in range(15)],pp,(R.uniform(-1,1) if i%2 else R.uniform(.35,1),R.uniform(4.6,6.1),.028),(R.random()*6,R.random()*6,0),22)
    if abs(a.location.x)<.3 and a.location.y>5.3:a.location.x+=.5
    for v in a.data.vertices:v.co*=1+.5*noise.noise(v.co*50+Vector((i*9,0,0)))
bk=mat('saco',(.006,.006,.008),.22,coat=.3);t=NT(bk);t.out(nrm=t.bump(t.noise(t.co(),9,6,.65,.8),.7,.03));bag((.88,5.9,0),.22,3,bk);bag((-.42,1.0,0),.17,5,bk);bag((.40,2.45,0),.19,8,bk)
deb=mat('entulho',(.15,.14,.10),.95);V=[];F=[]
for i in range(800):
    if i%4:x=R.choice((-1,1))*(.61-abs(R.gauss(0,.12)));y=R.uniform(-.4,3.7)
    else:x,y=R.uniform(-1.1,1.1),R.uniform(4,6.2)
    if math.hypot(x,y-TY)<.24:continue
    s=R.uniform(.004,.013) if i%8 else R.uniform(.015,.04);s0=len(V);a=R.random()*6;k=5
    for z in(0,1):
        for q in range(k):an=a+q*6.283/k+.3*R.random();V.append((x+s*(1-.25*z)*math.cos(an),y+s*(1-.25*z)*math.sin(an),.001+z*s*.45*(.6+.5*R.random())))
    F+=[tuple(s0+k+q for q in range(k))]+[(s0+q,s0+(q+1)%k,s0+k+(q+1)%k,s0+k+q) for q in range(k)]
obj('entulho',V,F,deb)
gl=mat('vidro',(.9,1,.95),.02,trans=1,ior=1.45);B=smoothprof([(0,.006),(.030,.0),(.0385,.003),(.0405,.012),(.0405,.165),(.0385,.185),(.028,.205),(.0165,.222),(.0145,.24),(.0142,.275),(.0165,.277),(.0165,.287),(.0145,.289)],5);inn=[(max(r-.0028,0),min(z+(.004 if z<.02 else 0),.287)) for r,z in B][::-1]
for x,y,a,up in((-.45,1.55,.7,0),(.36,1.25,2.3,0),(-.50,2.7,0,1),(-.36,2.82,0,1),(.55,5.0,1.1,0),(-.55,5.75,0,1),(.48,.75,0,1)):lathe('g',B+inn,gl,(x,y,0 if up else .041),(0 if up else math.pi/2,0,a))
# luz: fluorescente doente na casa de banho, corredor quase às escuras
em=mat('tubo',(1,1,1),emit=9,ecol=(.62,1.,.72));tube('tubo',[[((-.45,5.35,2.56),.016),((.45,5.35,2.56),.016)]],em);area('wc',(0,5.3,2.5),(0,5.3,0),.9,46,(.66,1.,.72),.15);area('cor',(.0,-.35,2.4),(0,2,.6),.4,2.6,(1.,.38,.16))
S.world.node_tree.nodes['Background'].inputs[1].default_value=0;S.view_settings.exposure=.5;S.cycles.max_bounces=7
if cam_=='cor':camera((.05,-.45,1.35),(0,4.5,1.0),27)
else:camera((.03,5.16,.96),(0,5.68,.32),20,.55,4)
finish(out,(w,h,spp))
