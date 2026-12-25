# presente: apartamento ao fim do dia, visto pelos olhos dele
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
out=sys.argv[1];w,h,spp=[int(a) for a in sys.argv[2:5]] if len(sys.argv)>4 else (0,0,0);S=reset()
def wood(name,a,b,scale=(1,9,9),planks=False,rough=.35):
    m=mat(name);t=NT(m);v=t.co('Object')
    if planks:
        br=t.n('TexBrick',{'Vector':t.n('Mapping',{'Vector':v,'Rotation':(0,0,math.pi/2)}).outputs[0],'Color1':(0,0,0,1),'Color2':(1,1,1,1),'Mortar':(.5,.5,.5,1),'Scale':1,'Mortar Size':.0022,'Brick Width':1.3,'Row Height':.115,'Mortar Smooth':.3},offset=.37);off=t.n('VectorMath',{0:v,1:t.n('VectorMath',{0:br.outputs[0],'Scale':17.},operation='SCALE').outputs[0]},operation='ADD').outputs[0]
    else:off=v
    g=t.noise(t.n('Mapping',{'Vector':off,'Scale':scale}).outputs[0],2.2,9,.62,1.1);f=t.noise(t.n('Mapping',{'Vector':off,'Scale':[q*7 for q in scale]}).outputs[0],3,4);c=t.ramp(g,[(.3,a),(.7,b)]);c=t.mix(.35,c,t.ramp(f,[(.35,(.45,.45,.45)),(.6,(1,1,1))]),'MULTIPLY')
    hh=f
    if planks:
        c=t.mix(.45,c,t.ramp(br.outputs[0],[(0,(.55,.55,.55)),(1,(1.,1.,1.))]),'MULTIPLY');c=t.mix(br.outputs[1],c,(.012,.008,.006));hh=t.n('Math',{0:f,1:br.outputs[1]},operation='SUBTRACT').outputs[0]
    dirt=t.noise(v,2.3,8,.7);r=t.ramp(dirt,[(.3,(rough*.7,)*3),(.7,(rough*1.7,)*3)]);
    if planks:
        g1=t.noise(v,1.6,9,.7,.5);g2=t.noise(v,11,7,.7);c=t.mix(t.ramp(g1,[(.30,(0,0,0)),(.55,(.92,)*3)]),c,(.022,.017,.011));c=t.mix(t.ramp(g2,[(.56,(0,0,0)),(.72,(.7,)*3)]),c,(.10,.082,.055));r=t.ramp(g1,[(.30,(.6,)*3),(.50,(.42,)*3),(.62,(.05,)*3)])
    t.out(col=c,rough=r,nrm=t.bump(hh,.4 if planks else .25,.003));return m
def fabric(name,a,b,sc=420,bs=.5,sheen=.4):
    m=mat(name,a,.92,sheen=sheen);t=NT(m);v=t.co('Object');n=t.noise(v,6,6);w1=t.n('TexWave',{'Vector':v,'Scale':sc/6.28},bands_direction='X').outputs[0];w2=t.n('TexWave',{'Vector':v,'Scale':sc/6.28},bands_direction='Z').outputs[0];wv=t.n('Math',{0:w1,1:w2},operation='MULTIPLY').outputs[0]
    c=t.mix(t.ramp(n,[(.35,(0,0,0)),(.65,(1,1,1))]),a,b);t.out(col=c,nrm=t.bump(t.noise(v,240,3),bs,.0015));return m
# paredes com humidade
wall=mat('parede',(.2,.35,.36),.85);t=NT(wall);v=t.co('Object');big=t.noise(v,1.1,9,.68,.4);sp=t.n('SeparateXYZ',{0:v}).outputs[2];c=t.mix(t.ramp(big,[(.42,(0,0,0)),(.68,(1,1,1))]),(.115,.27,.29),(.065,.16,.19));stain=t.ramp(t.n('Math',{0:t.noise(v,2.4,9,.72,.8),1:t.n('Math',{0:sp,1:.12},operation='MULTIPLY').outputs[0]},operation='ADD').outputs[0],[(.60,(0,0,0)),(.74,(.65,.65,.65))]);c=t.mix(stain,c,(.12,.10,.055));t.out(col=c,nrm=t.bump(t.noise(v,90,6,.6),.22,.004,t.bump(t.noise(v,5,3),.3,.02)))
ceil=mat('teto',(.42,.44,.43),.9);white=mat('branco',(.55,.53,.48),.45);t=NT(white);v=t.co();t.out(col=t.mix(t.ramp(t.noise(v,9,8,.7),[(.5,(0,0,0)),(.75,(.7,.7,.7))]),(.55,.53,.48),(.25,.2,.14)),nrm=t.bump(t.noise(v,40,5),.2,.002))
fl=wood('chao',(.095,.040,.018),(.23,.105,.045),(9,.8,9),True,.27);dark=wood('mesa',(.045,.018,.009),(.13,.052,.022),(1,10,10),rough=.2)
X,Y,H=2.15,4.5,2.65
wL=ruinmat('esq',1,2,5.7,2.65,-1.2,0);wR=ruinmat('dir',1,2,5.7,2.65,-1.2,0);wF=ruinmat('fr',0,2,4.3,2.65,-2.15,0);wB=ruinmat('tr',0,2,4.3,2.65,-2.15,0);ceil=ruinmat('teto',0,1,4.3,5.7,-2.15,-1.2,bd=.04)
obj('chao',[(-X,-1.2,0),(X,-1.2,0),(X,Y,0),(-X,Y,0)],[(0,1,2,3)],fl);obj('teto',[(-X,-1.2,H),(X,-1.2,H),(X,Y,H),(-X,Y,H)],[(3,2,1,0)],ceil)
box('pe',(.1,Y+1.2,H),(-X-.05,(Y-1.2)/2,H/2),wL,0);box('pd',(.1,Y+1.2,H),(X+.05,(Y-1.2)/2,H/2),wR,0);box('pt',(2*X,.1,H),(0,-1.25,H/2),wB,0)
wx0,wx1,wz0,wz1=-1.15,1.15,.80,2.32
for a,b,c2,d in((-X,wx0,0,H),(wx1,X,0,H),(wx0,wx1,0,wz0),(wx0,wx1,wz1,H)):box('pf',(b-a,.16,d-c2),((a+b)/2,Y+.08,(c2+d)/2),wF,0)
for x in(-X+.012,X-.012):box('rodape',(.024,Y+1.2,.1),(x,(Y-1.2)/2,.05),white)
box('rodape',(2*X,.024,.1),(0,Y-.012,.05),white)
# janela
for x in(wx0+.03,0,wx1-.03):box('j',(.06,.07,wz1-wz0),(x,Y+.06,(wz0+wz1)/2),white)
for z in(wz0+.03,wz1-.03):box('j',(wx1-wx0,.07,.06),(0,Y+.06,z),white)
box('peitoril',(wx1-wx0+.24,.26,.04),(0,Y-.03,wz0-.01),white)
gl=mat('vidro',(.95,1,.98),.02,trans=1,ior=1.1);
gd=mat('sujo');t=NT(gd);v=t.co();dz_=t.n('SeparateXYZ',{0:v}).outputs[2];ff=t.noise(v,2.2,9,.7,.4);am=t.ramp(ff,[(.40,(.02,)*3),(.72,(.42,)*3)]);ck=t.n('TexVoronoi',{'Vector':t.n('Mapping',{'Vector':v,'Location':(.3,0,.2)}).outputs[0],'Scale':3.4,'Randomness':1.},feature='DISTANCE_TO_EDGE').outputs[0];ck=t.ramp(ck,[(0,(1,)*3),(.012,(0,)*3)]);xs_=t.n('SeparateXYZ',{0:v}).outputs[0];ck=t.n('Math',{0:ck,1:t.n('Math',{0:xs_,1:.02},operation='LESS_THAN').outputs[0]},operation='MULTIPLY').outputs[0]
df=t.n('BsdfDiffuse',{0:(.30,.20,.15,1)});m1=t.n('MixShader',{0:am,1:t.n('BsdfTransparent').outputs[0],2:t.n('BsdfTranslucent',{0:(.5,.32,.24,1)}).outputs[0]});m2=t.n('MixShader',{0:ck,1:m1.outputs[0],2:t.n('BsdfGlossy',{0:(.9,.9,.9,1),'Roughness':.2}).outputs[0]});t.t.links.new(m2.outputs[0],t.t.nodes['Material Output'].inputs[0]);obj('vidro',[(wx0,Y+.06,wz0),(wx1,Y+.06,wz0),(wx1,Y+.06,wz1),(wx0,Y+.06,wz1)],[(0,1,2,3)],gd)
# cortinas
cu=fabric('cortina',(.50,.16,.09),(.38,.10,.07));NT(cu).b.inputs['Transmission Weight'].default_value=.0;t=NT(cu);tr=t.n('BsdfTranslucent',{0:(.9,.27,.10,1)});mx=t.n('MixShader',{0:.42,1:t.b.outputs[0],2:tr.outputs[0]});t.t.links.new(mx.outputs[0],t.t.nodes['Material Output'].inputs[0])
def curtain(x0,x1,seed,top=2.46,bot=.06):
    n,k=260,60;V=[]
    for j in range(k+1):
        q=j/k
        for i in range(n+1):
            u=i/n;ph=u*(x1-x0)*52+1.6*noise.noise((u*5,seed,q*.8));pinch=1-.18*math.sin(q*math.pi)*(1 if x0<0 else 1);xc=x0 if x0<0 else x1;x=x0+(x1-x0)*u;x=xc+(x-xc)*pinch
            V.append((x+.012*noise.noise((u*20,q*4,seed)),Y-.13+(.030+.022*q)*math.sin(ph)+.03*noise.noise((u*9,q*3,seed+4)),bot+(top-bot)*(1-q)))
    F=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(k) for i in range(n)];return obj('cortina',V,F,cu,True)
curtain(-1.62,-.80,1)
tt=NT(cu);vv=tt.co();hol=tt.ramp(tt.n('Math',{0:tt.noise(vv,3.1,7,.62,1.2),1:tt.n('Math',{0:tt.n('SeparateXYZ',{0:vv}).outputs[2],1:-.045},operation='MULTIPLY').outputs[0]},operation='ADD').outputs[0],[(.30,(1,1,1)),(.305,(0,0,0))]);o0=tt.t.nodes['Material Output'];old=o0.inputs[0].links[0].from_socket;mm=tt.n('MixShader',{0:hol,1:tt.n('BsdfTransparent').outputs[0],2:old});tt.t.links.new(mm.outputs[0],o0.inputs[0])
hh_=tt.n('Math',{0:1.,1:hol},operation='SUBTRACT').outputs[0];tt.set(mm,0,hh_)
c2=curtain(.70,1.62,2,2.46,.30)
for v_ in c2.data.vertices:
    u=(v_.co.x-.70)/.92;q=(v_.co.z-.3)/2.16;v_.co.z-=max(0,.75-u)**1.6*1.25*(.35+.65*q);v_.co.y-=.10*max(0,.7-u)*math.sin(q*9)
metal=mat('latao',(.5,.33,.14),.28,metal=1);tube('varao',[[((-1.75,Y-.13,2.49),.013),((1.75,Y-.13,2.49),.013)]],metal)
# cidade de betão
def bld(x,y,w0,d0,h0,seed):
    m=mat('betao',(.2,.2,.22),.9);t=NT(m);v=t.co('Object');br=t.n('TexBrick',{'Vector':t.n('CombineXYZ',{0:t.n('Math',{0:t.n('SeparateXYZ',{0:v}).outputs[0],1:t.n('SeparateXYZ',{0:v}).outputs[1]},operation='ADD').outputs[0],1:t.n('SeparateXYZ',{0:v}).outputs[2]}).outputs[0],'Color1':(0,0,0,1),'Color2':(1,1,1,1),'Mortar':(0,0,0,1),'Scale':1,'Brick Width':2.1,'Row Height':2.7,'Mortar Size':.66,'Mortar Smooth':0,'Bias':-.1},offset=0)
    win=t.n('Math',{0:1.,1:br.outputs[1]},operation='SUBTRACT').outputs[0];lit=t.n('Math',{0:br.outputs[0],1:.80},operation='GREATER_THAN').outputs[0]
    tone=.10+.09*R.random();c=t.mix(t.ramp(t.noise(t.n('Mapping',{'Vector':v,'Scale':(.5,.5,.07)}).outputs[0],1.6,9,.7),[(.35,(0,0,0)),(.7,(1,1,1))]),(tone*1.1,tone,tone*1.05),(tone*.4,tone*.38,tone*.42));c=t.mix(win,c,(.015,.02,.035));t.out(col=c,rough=t.ramp(win,[(0,(.9,)*3),(1,(.12,)*3)]),ecol=t.ramp(br.outputs[0],[(.7,(1.,.40,.11)),(.86,(1.,.62,.28)),(.97,(.35,.75,1.))]),emit=t.n('Math',{0:t.n('Math',{0:win,1:lit},operation='MULTIPLY').outputs[0],1:.75},operation='MULTIPLY').outputs[0])
    box('predio',(w0,d0,h0),(x,y,h0/2-34),m,0)
    for k in range(3):box('topo',(w0*.2,d0*.25,2+R.random()*3),(x+(R.random()-.5)*w0*.6,y,h0-33+.5),m,0)
    tube('antena',[[((x+w0*.2,y,h0-34),.08),((x+w0*.2,y,h0-26),.04)]],m)
for x,y,ww,h0 in((-15,60,13,37),(2.5,78,11,33.5),(18,70,13,41),(-34,100,18,46),(-8,120,17,44),(15,135,14,52),(38,120,22,45),(-24,165,20,57),(3,200,20,50),(34,210,18,64),(-52,190,24,55),(60,190,22,56)):bld(x,y,ww,12,h0,x)
# céu dreamcore
wt=NT(S.world);wt.b=None;d=wt.co('Generated');z=wt.n('SeparateXYZ',{0:d}).outputs[2];sky=wt.ramp(z,[(0,(1.,.30,.10)),(.05,(1.,.22,.20)),(.15,(.62,.13,.42)),(.36,(.12,.09,.42)),(1,(.03,.05,.22))]);cl=wt.noise(wt.n('Mapping',{'Vector':d,'Scale':(1.2,1.2,7)}).outputs[0],2.6,9,.6,.4);sky=wt.mix(wt.ramp(cl,[(.50,(0,0,0)),(.68,(.75,.75,.75))]),sky,(1.,.45,.36));bg=S.world.node_tree.nodes['Background'];wt.t.links.new(sky,bg.inputs[0]);bg.inputs[1].default_value=.85
vol=mat('nevoa');t=NT(vol)
haze=obj('haze',[(-400,140,-40),(400,140,-40),(400,140,60),(-400,140,60)],[(0,1,2,3)],None);hm=mat('hz');t=NT(hm);tr=t.n('BsdfTransparent');em=t.n('Emission',{0:(1.,.28,.17,1),1:.55});zz=t.n('SeparateXYZ',{0:t.co('Object')}).outputs[2];f=t.ramp(t.n('MapRange',{0:zz,1:-30,2:40}).outputs[0],[(0,(.7,)*3),(1,(0,)*3)]);mx=t.n('MixShader',{0:f,1:tr.outputs[0],2:em.outputs[0]});t.t.links.new(mx.outputs[0],t.t.nodes['Material Output'].inputs[0]);haze.data.materials.append(hm)
for yy in(75,):
    h2=haze.copy();bpy.context.scene.collection.objects.link(h2);h2.location=(0,yy-140,-8)
# mesa de centro
TZ=.43;box('tampo',(1.25,.66,.045),(0,1.12,TZ-.0225),dark,.008)
for x in(-.56,.56):
    for y in(.86,1.38):box('perna',(.055,.055,TZ-.045),(x,y,(TZ-.045)/2),dark,.004)
glass=mat('cristal',(1,1,1),.0,trans=1,ior=1.5);liq=mat('whisky',(.95,.42,.07),0,trans=1,ior=1.36)
def tumbler(x,y,lvl,rz=0,lie=False):
    r=.041;ht=.092;fac=lambda a,z:1+(.018*math.cos(a*10) if .012<z<.05 else 0);P=[(0,0),(.034,0),(.0365,.003),(.038,.014),(.040,.05),(r,ht-.002),(r-.001,ht),(r-.0022,ht),(r-.003,ht-.002),(.0365,.05),(.034,.021),(.030,.017),(0,.016)]
    o=lathe('copo',P,glass,(x,y,TZ),(0,0,rz),90,fac)
    if lie:o.rotation_euler=(math.pi/2-.05,0,rz);o.location.z=TZ+.041
    if lvl:lathe('liq',[(0,.0162),(.0302,.0172),(.0343,.0212),(.0343+(.0367-.0343)*(lvl-.02)/.03,lvl),(.033,lvl-.0006),(0,lvl-.0007)],liq,(x,y,TZ),n=90)
    return o
ice=mat('gelo',(1,1,1),.08,trans=1,ior=1.31);H0=set(bpy.data.objects);tumbler(.075,.90,.046)
for p,r in(((.066,.892,TZ+.040),(.3,.2,.5)),((.088,.912,TZ+.045),(.1,.6,1.2))):box('gelo',(.024,.024,.022),p,ice,.004,r)
HERO=set(bpy.data.objects)-H0;tumbler(-.36,1.30,0,.8,True)
lab=mat('rotulo',(.72,.62,.42),.7);t=NT(lab);v=t.co('Object');zz=t.n('SeparateXYZ',{0:v}).outputs[2];t.out(col=t.mix(t.ramp(t.n('Math',{0:t.n('MapRange',{0:zz,1:.05,2:.14}).outputs[0],1:0},operation='ADD').outputs[0],[(0,(1,1,1)),(.06,(0,0,0)),(.5,(0,0,0)),(.55,(1,1,1)),(.70,(1,1,1)),(.74,(0,0,0)),(.94,(0,0,0)),(1,(1,1,1))]),(.62,.52,.34),(.10,.022,.015)))
def bottle(x,y,lvl,loc=None,rot=(0,0,0)):
    P=[(0,.006),(.030,.0),(.0385,.003),(.0405,.012),(.0405,.165),(.0385,.185),(.028,.205),(.0165,.222),(.0145,.24),(.0142,.275),(.0165,.277),(.0165,.287),(.0145,.289)];o=smoothprof(P,5);inn=[(max(r-.0028,0),min(z+(.004 if z<.02 else 0),.287)) for r,z in o][::-1]
    q=[lathe('garrafa',o+inn,glass),lathe('rot',[(.0408,.05),(.0408,.14)],lab)]
    if lvl:q.append(lathe('l',[(0,.0105),(.030,.0095),(.0372,.013),(.0372,lvl),(0,lvl-.0005)],liq))
    else:q.append(lathe('l',[(0,.0105),(.030,.0095),(.0372,.013),(.0372,.017),(0,.0168)],liq))
    M=Matrix.Translation(loc or (x,y,TZ))@(Matrix.Rotation(rot[2],4,'Z')@Matrix.Rotation(rot[0],4,'X'))
    for a in q:a.matrix_world=M@Matrix.Rotation(.5,4,'Z') if not loc else M
H0=set(bpy.data.objects);bottle(-.10,1.06,.088);HERO|=set(bpy.data.objects)-H0;bottle(0,0,0,(.52,1.95,.041),(math.pi/2,0,.9));bottle(0,0,0,(-.62,1.62,.041),(math.pi/2,0,-2.0))
# cinzeiro, beatas, papéis, comprimidos
cer=mat('cinzeiro',(.03,.10,.12),.15,coat=.6);lathe('cinz',[(0,.004),(.05,.0),(.058,.006),(.062,.03),(.057,.032),(.050,.012),(0,.010)],cer,(.33,1.14,TZ));ash=mat('cinza',(.2,.19,.18),1);t=NT(ash);t.out(nrm=t.bump(t.noise(t.co(),260,5),1,.004));lathe('ash',[(0,.017),(.02,.0165),(.045,.0125),(.049,.0121)],ash,(.33,1.14,TZ))
fil=mat('filtro',(.55,.25,.07),.8);let=mat('carta',(.62,.58,.50),.85);t=NT(let);v=t.co('Object');xy=t.n('SeparateXYZ',{0:v});ln=t.n('TexWave',{'Vector':v,'Scale':27.},bands_direction='Y').outputs[0];wd=t.noise(t.n('Mapping',{'Vector':v,'Scale':(95,17.2,1)}).outputs[0],1.6,2);ink=t.n('Math',{0:t.n('Math',{0:ln,1:.72},operation='GREATER_THAN').outputs[0],1:t.n('Math',{0:wd,1:.47},operation='GREATER_THAN').outputs[0]},operation='MULTIPLY').outputs[0];mg=t.n('Math',{0:t.n('Math',{0:t.n('Math',{0:xy.outputs[0]},operation='ABSOLUTE').outputs[0],1:.082},operation='LESS_THAN').outputs[0],1:t.n('Math',{0:t.n('Math',{0:xy.outputs[1],1:.012},operation='ADD').outputs[0],2:0,1:.11},operation='LESS_THAN').outputs[0]},operation='MULTIPLY').outputs[0];rg=t.n('TexNoise',{'Vector':v,'Scale':9}).outputs[0];ink=t.n('Math',{0:ink,1:mg},operation='MULTIPLY').outputs[0];t.out(col=t.mix(ink,t.mix(t.ramp(rg,[(.55,(0,0,0)),(.62,(.6,)*3)]),(.60,.56,.48),(.33,.21,.10)),(.03,.03,.06)),nrm=t.bump(t.noise(v,11,5),.7,.006))
pap=mat('papel',(.72,.70,.66),.85);t=NT(pap);t.out(nrm=t.bump(t.noise(t.co(),14,4),.4,.004))
for i in range(9):
    a=R.random()*6.28;r=R.random()*.026;tl=.25+R.random()*.4;b=R.random()*6.28;p=Vector((.33+r*math.cos(a),1.14+r*math.sin(a),TZ+.02+R.random()*.006));dd=Vector((math.cos(b),math.sin(b),tl*.5)).normalized();tube('be',[[(p,.0036),(p+dd*.021,.0036)]],fil);tube('be',[[(p+dd*.0211,.0036),(p+dd*(.027+.006*R.random()),.0035)]],pap)
for x,y,a in((-.40,1.02,.35),(-.33,.98,-.25),(.40,.93,.7)):
    V,F=grid(20,28,.21,.297,lambda X1,Y1:.0025+.010*max(0,noise.noise((X1*7+x*9,Y1*7,a)))+.09*max(0,abs(X1)+abs(Y1)-.17)**1.5);obj('folha',V,F,let,True,(x,y,TZ+.001+abs(a)*.002),(0,0,a))
# TV antiga ligada, com a memória
tvx,tvy=1.36,3.72;box('movel',(.95,.45,.50),(tvx-.02,tvy+.1,.25),dark,.01);pl=mat('plastico',(.018,.017,.018),.42);t=NT(pl);t.out(nrm=t.bump(t.noise(t.co(),400,2),.2,.001));RZ=.33
T=Matrix.Translation((tvx-.05,tvy,.50))@Matrix.Rotation(-RZ,4,'Z')
def tv(o):o.matrix_world=T@Matrix.Translation(o.location);return o
tv(box('tv',(.66,.36,.54),(0,.2,.285),pl,.03,seg=5));tv(box('tvb',(.44,.3,.38),(0,.45,.26),pl,.05))
V,F=grid(40,30,.53,.40,lambda x,y:0);V=[(x,-.0-.028*(1-(x/.265)**2)*(1-(y/.2)**2)+.012,y+.30) for x,y,_ in V];uv=[(i/40,j/30) for j in range(31) for i in range(41)]
scr=mat('ecra',(.01,.01,.01),.08,coat=1);t=NT(scr);u=t.co('UV');uy=t.n('SeparateXYZ',{0:u});ux,uyy=uy.outputs[0],uy.outputs[1]
hill=t.n('Math',{0:uyy,1:t.n('Math',{0:t.noise(t.n('Mapping',{'Vector':u,'Scale':(3,0,0)}).outputs[0],1.4,4),1:.22},operation='MULTIPLY').outputs[0]},operation='SUBTRACT').outputs[0]
ti=t.n('TexImage',{0:u});ti.image=bpy.data.images.load(TEX+'/tv.png');pic=ti.outputs[0];scan=t.n('TexWave',{'Vector':u,'Scale':38},bands_direction='Y').outputs[0];pic=t.mix(.5,pic,t.ramp(scan,[(0,(.35,)*3),(1,(1.,)*3)]),'MULTIPLY');sn=t.noise(u,300,2);pic=t.mix(.18,pic,t.ramp(sn,[(.4,(0,0,0)),(.6,(1,1,1))]));t.out(ecol=pic,emit=1.0)
tv(obj('ecra',V,F,scr,True,uv=uv));fr=mat('moldura',(.03,.03,.032),.35)
for p,s in(((0,.004,.085),(.60,.05,.035)),((0,.004,.515),(.60,.05,.035)),((-.283,.004,.30),(.035,.05,.46)),((.283,.004,.30),(.035,.05,.46))):tv(box('m',s,p,fr,.012))
tv(lathe('bt',[(0,.012),(.012,.012),(.014,0)],metal,(.23,-.02,.045)))
# poltrona com roupa
so=fabric('poltrona',(.13,.032,.024),(.028,.017,.012));ax,ay,ar=-1.32,2.72,.55;A=Matrix.Translation((ax,ay,0))@Matrix.Rotation(ar,4,'Z');chair=[]
def pt(size,p,b=.07,rx=0):o=box('polt',size,(0,0,0),so,b,seg=8);o.matrix_world=A@Matrix.Translation(p)@Matrix.Rotation(rx,4,'X');chair.append(o);return o
pt((.60,.62,.20),(0,-.02,.36),.07);pt((.84,.74,.22),(0,0,.19),.04);pt((.17,.78,.34),(-.37,0,.44),.08);pt((.17,.78,.34),(.37,0,.44),.08);pt((.66,.20,.66),(0,.32,.70),.09,-.16)
floorc=obj('col',*grid(1,1,5,7),None,loc=(0,1.5,.0));
sh=fabric('camisa',(.62,.58,.50),(.52,.49,.43),bs=.25);jn=fabric('ganga',(.035,.065,.14),(.05,.095,.20),bs=.7);tw=fabric('toalha',(.58,.33,.05),(.50,.25,.03),bs=.9);rd=fabric('tshirt',(.045,.19,.22),(.035,.15,.18),bs=.3)
def shirt(n=54,s=.74):
    V,F=grid(n,n,s*1.35,s);keep=[]
    for f in F:
        x=sum(V[i][0] for i in f)/4/s;y=sum(V[i][1] for i in f)/4/s
        if (abs(x)<.30 or (y>.12+ (abs(x)-.30)*-.35 and y<.47-(abs(x)-.3)*.55)) and not (abs(x)<.09 and y>.44):keep.append(f)
    ids=sorted({i for f in keep for i in f});mp={i:k for k,i in enumerate(ids)};return [(V[i][0]+.01*R.random(),V[i][1],.05*noise.noise((V[i][0]*5,V[i][1]*5,s))) for i in ids],[tuple(mp[i] for i in f) for f in keep]
def pants(n=44):
    V,F=grid(n,n*2,.50,1.02);keep=[f for f in F if not(abs(sum(V[i][0] for i in f)/4)<.03+.03*0 and sum(V[i][1] for i in f)/4<.2)];ids=sorted({i for f in keep for i in f});mp={i:k for k,i in enumerate(ids)};return [(V[i][0],V[i][1],.05*noise.noise((V[i][0]*6,V[i][1]*4,2))) for i in ids],[tuple(mp[i] for i in f) for f in keep]
cs=[cloth('camisa',*shirt(),sh,(ax+.0,ay-.02,1.18),(.7,.1,ar+.3),0),cloth('tsh',*shirt(50,.66),rd,(-.62,2.35,.35),(.9,.5,1.1),0),cloth('calca',*pants(),jn,(.42,2.62,.40),(.8,.35,.9),0),cloth('toalha',*grid(46,46,.6,.6,lambda x,y:.04*noise.noise((x*6,y*6,8))),tw,(-.75,3.55,.42),(1.0,.4,.2),0)]
cs+=[cloth('r1',*shirt(46,.7),jn,(-1.05,1.55,.4),(.9,.3,2.2),0),cloth('r2',*grid(44,44,.8,.6,lambda x,y:.06*noise.noise((x*6,y*6,3))),sh,(.85,2.55,.45),(1.1,.5,.7),0),cloth('r3',*shirt(46,.68),tw,(.05,3.35,.45),(1.0,.2,2.6),0),cloth('r4',*pants(),rd,(-1.25,2.72,1.25),(1.0,.2,.9),0)]
simulate(cs,chair+[floorc],60);bpy.data.objects.remove(floorc)
# bola velha ao canto
bm=mat('bola',(.6,.55,.45),.6);t=NT(bm);v=t.co('Object',(1,1,1));vo=t.n('TexVoronoi',{'Vector':t.n('VectorMath',{0:v},operation='NORMALIZE').outputs[0],'Scale':2.1},feature='DISTANCE_TO_EDGE').outputs[0];vc=t.n('TexVoronoi',{'Vector':t.n('VectorMath',{0:v},operation='NORMALIZE').outputs[0],'Scale':2.1}).outputs[1];cc=t.ramp(vc,[(.0,(.02,.02,.022)),(.36,(.55,.48,.36))]);cc.node.color_ramp.interpolation='CONSTANT';dt=t.ramp(t.noise(v,14,8,.7),[(.4,(1,1,1)),(.7,(.45,.30,.17))]);cc=t.mix(1,cc,dt,'MULTIPLY');sm=t.ramp(vo,[(0,(0,)*3),(.03,(1,)*3)]);t.out(col=t.mix(sm,(.02,.015,.01),cc),nrm=t.bump(sm,.6,.004))
V=[];n=48
P=[(.11*math.sin(math.pi*i/40),-.11*math.cos(math.pi*i/40)) for i in range(41)];lathe('bola',P,bm,(.42,3.92,.11),(.5,.3,.2),64)
can=mat('lata',(.55,.56,.58),.25,metal=1);cr=mat('latav',(.45,.02,.015),.25,metal=.7)
for x,y,rx,rz in((-.28,2.05,1,.5),(.95,2.2,1,2.1),(.52,1.31,0,0)):
    o=lathe('lata',smoothprof([(0,.004),(.024,.002),(.031,.010),(.0325,.02),(.0325,.10),(.031,.108),(.026,.117),(.0255,.1185),(.0245,.1165),(0,.1155)],4),cr);o.location=(x,y,.033 if rx else TZ);o.rotation_euler=(math.pi/2 if rx else 0,0,rz)
for i in range(7):
    a=R.uniform(-1.3,1.2);b=R.uniform(1.7,3.4);me=lathe('amass',[(max(.001,.030*math.sin(math.pi*k/16)),-.03*math.cos(math.pi*k/16)) for k in range(17)],let,(a,b,.028),(R.random()*6,R.random()*6,0),24)
    for v in me.data.vertices:v.co*=1+.45*noise.noise(v.co*55+Vector((i*9,0,0)))+.2*noise.noise(v.co*140)
    me.data.polygons.foreach_set('use_smooth',[False]*len(me.data.polygons))
# luzes
flakes('esq',1,2,5.7,2.65,-1.2,0,0,-X,1,(.12,.27,.28),420);flakes('dir',1,2,5.7,2.65,-1.2,0,0,X,-1,(.12,.27,.28),420);flakes('fr',0,2,4.3,2.65,-2.15,0,1,Y,-1,(.12,.27,.28),380);flakes('teto',0,1,4.3,5.7,-2.15,-1.2,2,H,-1,(.42,.40,.34),700)
# lascas e estuque no chão
deb=mat('entulho',(.33,.30,.25),.95);V=[];F=[]
for i in range(1500):
    sd=R.random();x=R.choice((-1,1))*(X-abs(R.gauss(0,.35))) if sd<.55 else R.uniform(-X,X);y=R.uniform(-.2,Y) if sd<.7 else Y-abs(R.gauss(0,.3));s=R.uniform(.004,.012) if i%9 else R.uniform(.015,.045)
    if abs(x)>X-.02 or y>Y-.02:continue
    s0=len(V);a=R.random()*6;k=5
    for z in(0,1):
        for q in range(k):an=a+q*6.283/k+.3*R.random();V.append((x+s*(1-.25*z)*math.cos(an),y+s*(1-.25*z)*math.sin(an),.001+z*s*.45*(.6+.5*R.random())))
    F+=[tuple(s0+k+q for q in range(k))]+[(s0+q,s0+(q+1)%k,s0+k+(q+1)%k,s0+k+q) for q in range(k)]
obj('entulho',V,F,deb)
# sacos de lixo, garrafas, loiça, caixas
sk=mat('saco',(.006,.006,.008),.22,coat=.3);t=NT(sk);t.out(nrm=t.bump(t.noise(t.co(),9,6,.65,.8),.7,.03))
for x,y,sz in((-1.72,3.95,.27),(-1.28,4.12,.21),(-1.80,1.75,.24),(1.75,2.75,.25),(1.45,2.35,.18),(-.35,4.22,.17)):bag((x,y,0),sz,x+y,sk)
for i in range(13):
    x,y=R.uniform(-1.5,1.6),R.uniform(1.75,4.2)
    if i<5:bottle(0,0,0,(R.choice((-1,1))*R.uniform(.75,1.2) if i<3 else R.uniform(.55,.8),R.uniform(1.75,3.9),0.0),(0,0,R.random()*6))
    else:bottle(0,0,0,(x,y,.041),(math.pi/2,0,R.random()*6.28))
bottle(-.50,1.18,0);bottle(-.57,1.30,.03);bottle(.47,1.36,0)
for i in range(12):
    x,y=R.uniform(-1.6,1.6),R.uniform(1.7,4.1);o=lathe('lata',smoothprof([(0,.004),(.024,.002),(.031,.010),(.0325,.02),(.0325,.10),(.031,.108),(.026,.117),(.0255,.1185),(.0245,.1165),(0,.1155)],4),cr if i%2 else can,(x,y,.031),(math.pi/2,0,R.random()*6))
    for v in o.data.vertices:v.co.x*=1-.25*math.exp(-((v.co.z-.06)/.022)**2)*(1+noise.noise((i,v.co.y*40,0)))
cb=mat('cartao',(.27,.165,.085),.9);t=NT(cb);v=t.co();t.out(col=t.mix(t.ramp(t.noise(v,8,7,.7),[(.5,(0,0,0)),(.66,(.85,)*3)]),(.30,.19,.10),(.075,.040,.018)))
for x,y,z,a in((-.15,2.45,0,.4),(.98,3.15,0,-.5),(-.12,2.47,.042,.75)):
    box('pizza',(.36,.36,.036),(x,y,z+.02),cb,.003,(0,0,a))
box('tampa',(.36,.36,.004),(1.10,3.40,.17),cb,.001,(-1.15,0,-.5))
food=mat('comida',(.2,.1,.03),.6);t=NT(food);v=t.co();t.out(col=t.ramp(t.noise(v,45,7,.7),[(.35,(.045,.02,.008)),(.5,(.28,.10,.03)),(.6,(.12,.15,.07)),(.68,(.42,.45,.38))]),nrm=t.bump(t.noise(v,90,5),1,.01));lou=mat('loica',(.45,.43,.36),.2,coat=.5)
def plate(x,y,z,k=1):
    lathe('prato',[(0,.004),(.06*k,.003),(.075*k,.006),(.115*k,.020),(.117*k,.022),(.113*k,.023),(.075*k,.010),(0,.008)],lou,(x,y,z),n=60)
    V,F=grid(30,30,.15*k,.15*k);V=[(a,b,.008+max(0,.022*k*(1-(math.hypot(a,b)/.068/k)**2)+.012*noise.noise((a*50,b*50,x)))) for a,b,_ in V];obj('resto',V,F,food,True,(x,y,z))
plate(.40,.99,TZ,.95);plate(-.95,2.05,0);plate(1.2,3.62,.505,.8);plate(1.18,3.60,.53,.75)
# fio e lâmpada morta, tábuas soltas
wi=mat('fio',(.02,.02,.02),.5);tube('fio',[[((.25+.05*math.sin(i*.5),2.3+.03*i/3,H-.09*i),.0035) for i in range(9)],[((-.4+.1*i,3.0,H-.25*math.sin(i*.35)),.003) for i in range(10)]],wi)
box('tabua',(.115,1.1,.02),(1.25,1.85,.09),dark,.003,(.12,.1,.5));box('tabua',(.115,.8,.02),(-1.25,3.55,.03),dark,.003,(.04,0,-.7))
area('copo',(.55,2.3,1.5),(.05,.95,.45),.25,7,(1.,.55,.25))
area('janela',(0,Y+.4,1.7),(0,1.0,.4),2.2,75,(1.,.36,.22),1.5);area('cand',(-1.5,.2,2.3),(-.3,1.4,.4),.5,9,(.25,.75,1.));area('tv',(tvx-.18,tvy-.12,.8),(-.2,1.6,.4),.5,9,(.45,.85,1.),.4)
S.view_settings.exposure=.6
S.cycles.max_bounces=7
for o in HERO:o['hero']=1

camera((.04,-.12,1.22),(.02,2.2,.70),25,1.12,3.2)
finish(out,(w,h,spp))
