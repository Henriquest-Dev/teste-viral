# passado: fim de tarde, a goiabeira, a bola e a porta para o presente
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
out=sys.argv[1];w,h,spp=[int(a) for a in sys.argv[2:5]] if len(sys.argv)>4 else (0,0,0);S=reset();DUSK=os.environ.get('DUSK')
def gz(x,y):return .10*noise.noise((x*.35,y*.35,1))+.03*noise.noise((x*1.7,y*1.7,4))+1.6*max(0,(y-22)/30)**1.6*(1+.6*noise.noise((x*.05,y*.05,7)))
path=lambda x,y:abs(x-.25-.5*math.sin(y*.35))
# céu
wt=NT(S.world);wt.b=None;d=wt.co('Generated');sx=wt.n('SeparateXYZ',{0:d});z=sx.outputs[2]
sky=wt.ramp(z,[(0,(1.,.62,.38)),(.06,(1.,.50,.42)),(.18,(.70,.42,.72)),(.36,(.14,.42,.85)),(1,(.02,.12,.50))])
zz=wt.n('Math',{0:z,1:.16},operation='ADD').outputs[0];pr=wt.n('CombineXYZ',{0:wt.n('Math',{0:sx.outputs[0],1:zz},operation='DIVIDE').outputs[0],1:wt.n('Math',{0:sx.outputs[1],1:zz},operation='DIVIDE').outputs[0],2:3.4}).outputs[0]
def cl(off):return wt.noise(wt.n('VectorMath',{0:pr,1:off},operation='ADD').outputs[0],1.15,11,.56,.15)
a=cl((0,0,0));b=cl((-.10,.05,0));cov=wt.ramp(a,[(.47,(0,0,0)),(.58,(1,1,1))]);sh=wt.n('MapRange',{0:wt.n('Math',{0:a,1:b},operation='SUBTRACT').outputs[0],1:-.07,2:.07}).outputs[0]

if DUSK:sky=wt.ramp(z,[(0,(1.5,.50,.12)),(.05,(1.3,.32,.12)),(.16,(.85,.20,.30)),(.38,(.25,.13,.45)),(1,(.03,.05,.25))])
cc=wt.ramp(sh,[(0,(.22,.10,.30)),(.45,(.85,.25,.28)),(1,(1.5,.72,.35))] if DUSK else [(0,(.42,.30,.60)),(.45,(.95,.52,.55)),(1,(1.35,1.0,.78))]);sky=wt.mix(cov,sky,cc);
if DUSK:
    sd=Vector((-3,14,1.55)).normalized();dt=wt.n('VectorMath',{0:d,1:tuple(sd)},operation='DOT_PRODUCT').outputs['Value'];gl=wt.n('Math',{0:wt.n('Math',{0:wt.n('Math',{0:dt,1:0.},operation='MAXIMUM').outputs[0],1:900.},operation='POWER').outputs[0],1:14.},operation='MULTIPLY').outputs[0];g2=wt.n('Math',{0:wt.n('Math',{0:wt.n('Math',{0:dt,1:0.},operation='MAXIMUM').outputs[0],1:22.},operation='POWER').outputs[0],1:.9},operation='MULTIPLY').outputs[0]
    sky=wt.mix(1,sky,wt.n('VectorMath',{0:(1.,.45,.13),'Scale':wt.n('Math',{0:gl,1:g2},operation='ADD').outputs[0]},operation='SCALE').outputs[0],'ADD')
bg=S.world.node_tree.nodes['Background'];wt.t.links.new(sky,bg.inputs[0]);bg.inputs[1].default_value=.9
sun=bpy.data.lights.new('sol','SUN');sun.energy=5.2;sun.angle=.02;sun.color=(1.,.42,.13) if DUSK else (1.,.60,.28);so=bpy.data.objects.new('sol',sun);S.collection.objects.link(so);so.rotation_euler=(Vector((0,0,0))-Vector((-3,14,1.55) if DUSK else (-6,5.5,3.3))).to_track_quat('-Z','Y').to_euler()
# chão
gm=mat('terra',(.2,.1,.05),.95);t=NT(gm);v=t.co('Object');n=t.noise(v,1.7,9,.65);at=t.n('Attribute',attribute_name='cam').outputs[0] if 0 else None
sp=t.n('SeparateXYZ',{0:v});c=t.ramp(n,[(.3,(.20,.075,.028)),(.55,(.36,.155,.062)),(.75,(.46,.24,.11))]);t.out(col=c,nrm=t.bump(t.noise(v,26,8,.7),.7,.03))
def warp(u):return u*(.25+.75*u*u)
V=[];nx,ny=220,260
for j in range(ny+1):
    y=-2+72*(j/ny)**2
    for i in range(nx+1):
        x=70*warp(2*i/nx-1);V.append((x,y,gz(x,y)))
obj('chao',V,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)],gm,True)
# relva
def leafmat(name,a,b,tr,rough=.45):
    m=mat(name,a,rough);t=NT(m);o=t.n('ObjectInfo').outputs['Random'];c=t.mix(o,a,b);t.out(col=c);tt=t.n('BsdfTranslucent',{0:(*tr,1)});mx=t.n('MixShader',{0:.42,1:t.b.outputs[0],2:tt.outputs[0]});t.t.links.new(mx.outputs[0],t.t.nodes['Material Output'].inputs[0]);return m
gr=leafmat('relva',(.055,.17,.018),(.17,.23,.035),(.42,.62,.06),.5);meshes=[]
for k in range(7):
    V=[];F=[]
    for b in range(46):
        a=R.random()*6.28;r=.13*math.sqrt(R.random());x0,y0=r*math.cos(a),r*math.sin(a);ht=R.uniform(.05,.17)*(1+(k>4)*.7);ln=R.uniform(.2,.9)*ht;dr=R.random()*6.28;wd=R.uniform(.0016,.0032);px,py=-math.sin(dr)*wd,math.cos(dr)*wd;s0=len(V)
        for q in range(5):
            u=q/4;ww=1-u**1.6;cx=x0+math.cos(dr)*ln*u*u;cy=y0+math.sin(dr)*ln*u*u;cz=ht*(u-.28*u*u*ln/ht);V+=[(cx+px*ww,cy+py*ww,cz),(cx-px*ww,cy-py*ww,cz)]
        F+=[(s0+2*q,s0+2*q+1,s0+2*q+3,s0+2*q+2) for q in range(4)]
    me=bpy.data.meshes.new('tufo');me.from_pydata(V,[],F);me.materials.append(gr);me.polygons.foreach_set('use_smooth',[True]*len(F));meshes.append(me)
n=0
while n<15000:
    y=-.6+34*R.random()**1.9;x=(R.random()*2-1)*(1.4+y*.62);p=path(x,y);q=noise.noise((x*.8,y*.8,3))
    if p<.55+.25*q and y<20 or q<-.42:continue
    o=bpy.data.objects.new('t',meshes[int(R.random()*7)]);S.collection.objects.link(o);o.location=(x,y,gz(x,y)-.004);o.rotation_euler=(R.uniform(-.15,.15),R.uniform(-.15,.15),R.random()*6.28);k=R.uniform(.7,1.25)*(1+y*.035)*(.62 if p<.9 else 1);o.scale=(k*1.1,k*1.1,k);n+=1
# flores
fw=mat('flor',(.8,.78,.7),.7);fy=mat('florc',(.9,.45,.02),.7);V=[];F=[]
for i in range(9):
    a=i*6.283/9;s0=len(V);d1=Vector((math.cos(a),math.sin(a),0));e=Vector((-d1.y,d1.x,0));V+=[tuple(d1*.003-e*.0015),tuple(d1*.003+e*.0015),tuple(d1*.013+e*.0038+Vector((0,0,.003))),tuple(d1*.017+Vector((0,0,.002))),tuple(d1*.013-e*.0038+Vector((0,0,.003)))];F.append((s0,s0+1,s0+2,s0+3,s0+4))
fm=bpy.data.meshes.new('flor');fm.from_pydata([(x,y,z+.15) for x,y,z in V],[],F);fm.materials.append(fw);cm=lathe('cm',[(.0045,.149),(.004,.1525),(0,.154)],fy,n=10).data
for i in range(420):
    y=.5+13*R.random()**1.4;x=(R.random()*2-1)*(.8+y*.55)
    if path(x,y)<.75 or noise.noise((x*.6,y*.6,9))<0:continue
    k=R.uniform(.8,1.5);ro=(R.uniform(-.4,.4),R.uniform(-.4,.4),R.random()*6)
    for me in(fm,cm):o=bpy.data.objects.new('f',me);S.collection.objects.link(o);o.location=(x,y,gz(x,y));o.scale=(k,)*3;o.rotation_euler=ro
# goiabeira
bk=mat('casca',(.3,.15,.08),.6);t=NT(bk);v=t.co('Object',(1,1,.45));pz=t.noise(v,7,7,.6,.8);t.out(col=t.ramp(pz,[(.36,(.085,.038,.02)),(.48,(.24,.105,.05)),(.56,(.42,.25,.14)),(.7,(.36,.33,.20))]),nrm=t.bump(t.ramp(pz,[(.45,(0,0,0)),(.5,(1,1,1))]),.5,.006,t.bump(t.noise(v,40,6),.3,.004)),rough=t.ramp(pz,[(.4,(.75,)*3),(.6,(.42,)*3)]))
lf=leafmat('folha',(.030,.105,.022),(.075,.17,.03),(.36,.58,.05),.33);LV=[];LF=[];nu,nv=9,4
for i in range(nu+1):
    u=i/nu;wd=.021*math.sin(math.pi*min(1,u*.97+.015))**.75
    for j in range(-nv,nv+1):q=j/nv;LV.append((wd*q,.085*u,.010*abs(q)-.020*u*u+.0022*math.sin(u*34-abs(q)*3)*abs(q)))
LF=[(i*(2*nv+1)+j,i*(2*nv+1)+j+1,(i+1)*(2*nv+1)+j+1,(i+1)*(2*nv+1)+j) for i in range(nu) for j in range(2*nv)]
tw=[]
for k in range(5):
    V=[];F=[]
    for q in range(5):
        for sd in(-1,1):
            M=Matrix.Translation((0,.032*q,0))@Matrix.Rotation(R.uniform(-.5,.5)+(q%2)*1.2,4,'Y')@Matrix.Rotation(-sd*R.uniform(.75,1.15),4,'Z')@Matrix.Rotation(R.uniform(-.55,.15),4,'X')@Matrix.Scale(R.uniform(.7,1.25),4);s0=len(V);V+=[tuple(M@Vector(p)) for p in LV];F+=[tuple(s0+i for i in f) for f in LF]
    me=bpy.data.meshes.new('ramo');me.from_pydata(V,[],F);me.materials.append(lf);me.polygons.foreach_set('use_smooth',[True]*len(F));tw.append(me)
st=[];tips=[]
def grow(p,dr,ln,r,lv):
    pts=[(p.copy(),r)];N=7
    for i in range(N):
        dr=(dr+Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-.6,.8)))*(.17+.05*lv)).normalized();p=p+dr*ln/N;rr=r*(1-.42*(i+1)/N);pts.append((p.copy(),rr))
        if lv>=2:tips.append((p.copy(),dr.copy()))
        if lv<4 and i>=2 and R.random()<(.62 if lv else .35):
            ax=dr.cross(Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-1,1)))).normalized();grow(p,Matrix.Rotation(R.uniform(.5,1.05),3,ax)@dr,ln*R.uniform(.55,.75),rr*.62,lv+1)
    st.append(pts)
    if lv<4:
        for s in(-1,1):ax=dr.cross(Vector((R.uniform(-1,1),R.uniform(-1,1),.2))).normalized();grow(p,Matrix.Rotation(s*R.uniform(.3,.6),3,ax)@dr,ln*.68,r*.5,lv+1)
base=Vector((-1.35,2.7,gz(-1.35,2.7)-.05));grow(base,Vector((.12,-.05,1)),1.25,.085,0);grow(base+Vector((.03,.05,.1)),Vector((.75,-.35,.95)),1.2,.062,1);grow(base+Vector((-.03,.05,.1)),Vector((-.6,.2,1)),1.2,.06,1)
# ramo em primeiro plano
G=Vector((-.42,1.50,1.60));grow(Vector((-1.15,2.0,1.78)),Vector((.85,-.5,.16)),.80,.013,3);zone=lambda q,r:(q.x>-.25 and q.y<6 and q.z<1.75 and r<.03) or (q-Vector((-.16,.96,1.25))).length<.48
st=[s_ for s_ in st if not any(zone(q,r) for q,r in s_)];tube('arvore',st,bk,3);print('pontas',len(tips))
def twig(p,dr,k):
    o=bpy.data.objects.new('r',tw[int(R.random()*5)]);S.collection.objects.link(o);dd=(dr+Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-.9,.5)))*.8);o.rotation_euler=(dd.to_track_quat('Y','Z').to_matrix()@Matrix.Rotation(R.uniform(-.6,.6),3,'Y')).to_euler();o.location=p;o.scale=(k,)*3
C=Vector((.10,-.35,1.12))
for p,dr in tips:
    if p.x>-.25 and p.y<6 and p.z<1.75:continue
    K=Vector((-.16,.96,1.25));q=max(0,min(1,(p-K).dot(G-K)/(G-K).length_squared))
    if (p-(K+(G-K)*q)).length<.17 or (p-K).length<.42:continue
    if R.random()<.62:twig(p,dr,R.uniform(.75,1.2))
# goiabas
gu=mat('goiaba',(.5,.55,.1),.38,sss=.12);t=NT(gu);v=t.co('Object');rn=t.n('ObjectInfo').outputs['Random'];t.out(col=t.mix(t.ramp(t.noise(v,45,5,.7),[(.55,(0,0,0)),(.7,(.55,)*3)]),t.mix(rn,(.34,.50,.07),(.78,.60,.10)),(.40,.30,.05)),nrm=t.bump(t.noise(v,70,4),.25,.003));stm=mat('pe',(.12,.13,.03),.7)
prof=smoothprof([(0,.0),(.007,.0005),(.0085,-.003),(.016,.001),(.028,.018),(.031,.036),(.024,.056),(.012,.067),(.004,.070),(0,.0702)],5)
def guava(p,k):
    M=Matrix.Translation(p)@Matrix.Rotation(R.uniform(-.3,.3),4,'X')@Matrix.Rotation(R.uniform(-.3,.3),4,'Y')@Matrix.Scale(k,4)@Matrix.Translation((0,0,-.095))
    o=lathe('goiaba',prof,gu,n=40,shape=lambda a,z:1+.03*math.cos(a*5));o.matrix_world=M;o=tube('pe',[[((0,0,.068),.0018),((.002,0,.085),.0015),((0,0,.097),.002)]],stm);o.matrix_world=M
fg=[G+Vector(q) for q in((-.16,.10,.05),(.13,.16,.10),(-.05,.22,-.02))];S['G']=G[:]
for p in R.sample(fg,min(5,len(fg))):guava(p,1.15)
for p,_ in R.sample([q for q in tips if q[0].z>1.3 and (q[0]-G).length>.25 and q[0].y<3.2 and (q[0].x<-.3 or q[0].z>1.8)],34):guava(p,R.uniform(.9,1.2))
for i in range(6):
    x,y=-1.1+R.uniform(-.7,.9),2.4+R.uniform(-.7,.9);o=lathe('gc',prof,gu,(x,y,gz(x,y)+.03),(1.5,R.random()*6,R.random()*6),40)
# bola
bm=mat('bola',(.7,.66,.58),.5);t=NT(bm);v=t.co('Object');nv_=t.n('VectorMath',{0:v},operation='NORMALIZE').outputs[0];vo=t.n('TexVoronoi',{'Vector':nv_,'Scale':2.1},feature='DISTANCE_TO_EDGE').outputs[0];vc=t.n('TexVoronoi',{'Vector':nv_,'Scale':2.1}).outputs[1];cc=t.ramp(vc,[(0,(.025,.025,.03)),(.36,(.72,.68,.58))]);cc.node.color_ramp.interpolation='CONSTANT';cc=t.mix(1,cc,t.ramp(t.noise(v,14,8,.7),[(.45,(1,1,1)),(.72,(.62,.40,.24))]),'MULTIPLY');sm=t.ramp(vo,[(0,(0,)*3),(.035,(1,)*3)]);t.out(col=t.mix(sm,(.03,.02,.015),cc),nrm=t.bump(sm,.7,.005))
bx,by=.38,2.55;S['nada']=0;BL=lathe('bola',[(.112*math.sin(math.pi*i/48),-.112*math.cos(math.pi*i/48)) for i in range(49)],bm,(bx,by,gz(bx,by)+.108),(.7,.4,.9),72);BL['hero']=1
# baliza de paus
wd=mat('pau',(.27,.17,.10),.85);t=NT(wd);v=t.co('Object',(8,8,1));t.out(col=t.ramp(t.noise(v,5,7),[(.3,(.11,.065,.04)),(.7,(.42,.29,.18))]),nrm=t.bump(t.noise(v,12,6),.6,.01))
def stick(a,b,r):a,b=Vector(a),Vector(b);tube('pau',[[(a.lerp(b,i/12)+Vector((noise.noise((i*.5,a.x,1)),noise.noise((i*.5,a.x,5)),0))*.035,r*(1-.2*i/12)) for i in range(13)]],wd)
GY=15.5;g0,g1=-1.9,1.5;stick((g0,GY,-.1),(g0+.05,GY,1.95),.055);stick((g1,GY,-.1),(g1-.04,GY,1.9),.05);stick((g0-.2,GY,1.93),(g1+.22,GY,1.88),.045)
# a porta para o apartamento
dx,dy=1.75,8.2;dz=gz(dx,dy);dw=mat('porta',(.46,.44,.38),.45);t=NT(dw);v=t.co();t.out(col=t.mix(t.ramp(t.noise(v,8,8,.7),[(.52,(0,0,0)),(.72,(.8,)*3)]),(.50,.50,.45),(.17,.11,.07)))
dg=bpy.data.objects.new('D',None);S.collection.objects.link(dg);dg.location=(dx,dy,dz);dg.rotation_euler=(0,0,-.22)
def D(o):o.parent=dg;return o
for x in(-.47,.47):D(box('ar',(.07,.12,2.12),(x,0,1.04),dw))
D(box('ar',(1.01,.12,.07),(0,0,2.10),dw));dk=mat('dentro',(.01,.03,.04),1,emit=1);t=NT(dk);zz=t.n('SeparateXYZ',{0:t.co('Object')}).outputs[2];
xx=t.n('SeparateXYZ',{0:t.co('Object')}).outputs[0];ti=t.n('TexImage',{0:t.n('CombineXYZ',{0:t.n('MapRange',{0:xx,1:-.435,2:.435}).outputs[0],1:t.n('MapRange',{0:zz,1:-1.035,2:1.035}).outputs[0]}).outputs[0]});ti.image=bpy.data.images.load(TEX+'/porta.png');t.out(ecol=ti.outputs[0],emit=.55)
D(box('dentro',(.87,.004,2.07),(0,.05,1.03),dk,0));lp=D(box('folha',(.87,.045,2.05),(0,0,1.03),dw));a=-1.95;lp.location=(-.435+.435*math.cos(a),-.06+.435*math.sin(a),1.03);lp.rotation_euler=(0,0,a)
# árvores ao longe
fl=leafmat('longe',(.05,.12,.03),(.10,.17,.04),(.25,.35,.05));cr=[]
for k in range(3):
    V=[];F=[]
    for i in range(2600):
        dr=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized();rr=(.62+.38*R.random())*(1+.5*noise.noise(dr*1.8+Vector((k*5,0,0))));p=Vector((dr.x*1.25,dr.y*1.25,dr.z*.85))*rr;M=Matrix.Translation(p)@Matrix.Rotation(R.random()*6,4,'Z')@Matrix.Rotation(R.random()*3,4,'X');s0=len(V);V+=[tuple(M@Vector(q)) for q in((-.055,0,0),(0,-.03,0),(.055,0,0),(0,.03,0))];F.append((s0,s0+1,s0+2,s0+3))
    me=bpy.data.meshes.new('copa');me.from_pydata(V,[],F);me.materials.append(fl);cr.append(me)
for i in range(75):
    y=R.uniform(30,62);x=R.uniform(-1,1)*y*.75;k=R.uniform(1.6,3.6);z=gz(x,y);o=bpy.data.objects.new('l',cr[i%3]);S.collection.objects.link(o);o.location=(x,y,z+k*1.35);o.scale=(k,k,k*R.uniform(.8,1.3));o.rotation_euler=(0,0,R.random()*6)
# neblina quente
for y,q in((20,.10),(28,.20),(44,.28)):
    m=mat('nev');t=NT(m);f=t.ramp(t.n('MapRange',{0:t.n('SeparateXYZ',{0:t.co('Object')}).outputs[2],1:0,2:9}).outputs[0],[(0,(q,)*3),(1,(0,)*3)]);mx=t.n('MixShader',{0:f,1:t.n('BsdfTransparent').outputs[0],2:t.n('Emission',{0:((1.,.34,.10,1) if DUSK else (1.,.58,.36,1)),1:(.8 if DUSK else .95)}).outputs[0]});t.t.links.new(mx.outputs[0],t.t.nodes['Material Output'].inputs[0]);o=obj('nev',[(-80,y,-2),(80,y,-2),(80,y,9),(-80,y,9)],[(0,1,2,3)],m);o.visible_shadow=False
S.view_settings.exposure=(.0 if DUSK else .15);S.cycles.max_bounces=6
camera((.2,.6,1.02) if not DUSK else (-.2,3.0,.75),(.3,9,.9),23 if not DUSK else 30)
finish(out,(w,h,spp))
