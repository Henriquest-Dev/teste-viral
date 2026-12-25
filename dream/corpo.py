# materiais e montagem da mão dentro do Blender
from lib import *
import numpy as np,mao
def skinmat(name='pele',base=(.36,.185,.105),dirty=0.):
    m=mat(name,base,.45,sss=.16);t=NT(m);b=t.b;b.inputs['Subsurface Radius'].default_value=(1.,.35,.18);b.inputs['Subsurface Scale'].default_value=.006;v=t.co('Object');rd=t.n('Attribute',attribute_name='red').outputs['Fac'];cr=t.n('Attribute',attribute_name='crease').outputs['Fac']
    mot=t.noise(v,70,5,.6);c=t.mix(t.ramp(mot,[(.35,(0,0,0)),(.7,(1,1,1))]),[q*.86 for q in base],[q*1.12 for q in base]);c=t.mix(t.n('Math',{0:rd,1:.55},operation='MULTIPLY').outputs[0],c,(base[0]*1.10,base[1]*.72,base[2]*.66));c=t.mix(t.n('Math',{0:cr,1:.55},operation='MULTIPLY').outputs[0],c,[q*.45 for q in base])
    pz=t.n('SeparateXYZ',{0:t.n('NewGeometry').outputs['Normal']})
    if dirty:c=t.mix(t.ramp(t.noise(v,38,7,.7),[(.52,(0,0,0)),(.72,(dirty,)*3)]),c,(.10,.055,.03))
    vo=t.n('TexVoronoi',{'Vector':v,'Scale':1150.},feature='DISTANCE_TO_EDGE').outputs[0];vo=t.ramp(vo,[(0,(0,)*3),(.22,(1,)*3)]);fin=t.noise(v,900,3)
    t.out(col=c,rough=t.ramp(t.noise(v,300,3),[(.3,(.36,)*3),(.7,(.52,)*3)]),nrm=t.bump(vo,.28,.0006,t.bump(fin,.3,.0008)));return m
def nailmat(dirty=0.):
    m=mat('unha',(.52,.30,.22),.38,sss=.1,coat=.08);t=NT(m)
    if dirty:t.out(col=t.mix(t.ramp(t.noise(t.co(),120,5),[(.45,(0,0,0)),(.7,(dirty,)*3)]),(.50,.29,.21),(.12,.07,.04)))
    return m
def handobj(H,sk,nl,name='mao'):
    me=bpy.data.meshes.new(name);V,F=H['V'],H['F'];me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel());me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update(calc_edges=True)
    for k in('red','crease'):me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',H[k].astype(np.float32))
    me.materials.append(sk);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    n=obj('unhas',[tuple(p) for p in H['NV']],H['NF'],nl,True);sm=n.modifiers.new('s','SOLIDIFY');sm.thickness=.0004;sm.offset=-1;n.parent=o;return o
def sleeve(m,y0=-.085,y1=-.36,r0=.040,r1=.066,seed=0,parent=None):
    V=[];n=120;k=110
    for j in range(k+1):
        q=j/k;y=y0+(y1-y0)*q;f=math.exp(-q*3.2)
        for i in range(n):
            a=6.2832*i/n;r=r0+(r1-r0)*q**.7;w=noise.noise((math.cos(a)*1.3+seed,math.sin(a)*1.3,q*9+1.2*math.cos(a+seed)))*.55+.5*(1-abs(noise.noise((math.cos(a)*1.1,math.sin(a)*1.1+seed,q*15+2.*math.cos(a))))*2.4);r+=.0085*w*(.35+min(1,q*5));cuff=.0035*(q<.05)*(1) ;V.append(((r+cuff)*math.cos(a)*1.02,y,(r+cuff)*math.sin(a)*.86-.002))
    s0=len(V)
    for i in range(n):a=6.2832*i/n;V.append((.031*math.cos(a),y0-.035,.025*math.sin(a)))
    F=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(k) for i in range(n)]+[(i,(i+1)%n,s0+(i+1)%n,s0+i) for i in range(n)]
    o=obj('manga',V,F,m,True);u=o.modifiers.new('s','SUBSURF');u.levels=u.render_levels=1;o.parent=parent;return o
def figure(P,name='corpo',vox=.011,child=False,seed=0,m=None):
    """P: articulações em coordenadas locais (dict). Roupa, pele e cabelo fundidos num só corpo."""
    from skimage.measure import marching_cubes
    if not child:
        # ombros naturais: mais estreitos e descaídos
        P={q:np.array(v,float) for q,v in P.items()}
        for q in 'LR':
            d=(P['neck']-P['sho'+q])*.13+np.array((0,0,-.030));P['sho'+q]=P['sho'+q]+d;P['elb'+q]=P['elb'+q]+d*.5
    k_=.67 if child else 1.;hs=1.42 if child else 1.
    A=np.array;C=[] # (a,b,ra,rb,k,cor)
    PANT,SH,SK,HR,SO=0,1,2,3,4
    def add(a,b,ra,rb,k,c):C.append((A(P[a],float) if isinstance(a,str) else A(a,float),A(P[b],float) if isinstance(b,str) else A(b,float),ra*k_,rb*k_,k*k_,c))
    for q in'LR':
        h,kn,an,to=[A(P[n+q],float) for n in('hip','knee','ank','toe')]
        if child:add(h,kn,.092,.083,.03,PANT);add(kn,an,.050,.034,.02,SK);add(an,to,.034,.026,.02,SK)
        else:add(h,kn,.088,.070,.03,PANT);add(kn,an,.069,.066,.03,PANT);add(an,to,.045,.037,.02,SO)
        s_,e,w,f=[A(P[n+q],float) for n in('sho','elb','wri','fin')]
        if child:mid=s_+(e-s_)*.8;add(s_,mid,.062,.060,.04,SH);add(mid,e,.035,.030,.01,SK);add(e,w,.031,.023,.015,SK)
        else:add(s_,e,.050,.044,.05,SH);add(e,w,.044,.035,.03,SH);add(A(P['neck'],float)+A((0,-.01,.0)),s_,.050,.046,.06,SH)
        add(w,f,.028,.024,.015,SK)
    if child:add('pel','che',.116,.138,.05,SH);add('hipL','hipR',.100,.100,.05,PANT);add('hipL','hipR',.101,.101,.03,SH);add('shoL','shoR',.058,.058,.07,SH)
    else:
        hl,hr=A(P['hipL'],float),A(P['hipR'],float);hm=(hl+hr)/2;add('pel','che',.132,.142,.06,SH);add(hm+(hl-hm)*.75,hm+(hr-hm)*.75,.092,.092,.05,PANT);add(hm+(hl-hm)*.55+A((0,0,.02)),hm+(hr-hm)*.55+A((0,0,.02)),.108,.108,.08,SH);add('shoL','shoR',.050,.050,.07,SH);add('che','neck',.12,.055,.05,SH);add('neck','head',.047,.05,.02,SK)
    hd=A(P['head'],float);up=hd-A(P['neck'],float);up/=np.linalg.norm(up);fw=A(P.get('face',(0,1,0)),float);C.append((hd-up*.035*k_*hs+fw*.018*k_,hd+up*.028*k_*hs,.076*k_*hs,.094*k_*hs,.02,SK));C.append((hd+up*.040*k_*hs-fw*.018*k_,hd-up*.01*k_*hs-fw*.035*k_,.101*k_*hs,.088*k_*hs,.02,HR))
    allp=np.vstack([c[0] for c in C]+[c[1] for c in C]);lo=allp.min(0)-.17;hi=allp.max(0)+.17;v=vox*(.72 if child else 1);n=np.ceil((hi-lo)/v).astype(int);g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*v for i in range(3)],indexing='ij'),-1).reshape(-1,3).astype(np.float32)
    D=np.full((5,len(g)),9.,np.float32)
    for a,b,ra,rb,k,c in C:
        d,_=mao.sdcap(g,a,b,ra,rb);D[c]=np.where(D[c]>8,d,mao.smin(D[c],d,k))
    tot=D[0]
    for c in range(1,5):tot=mao.smin(tot,D[c],.012*k_)
    V,F,_,_=marching_cubes(tot.reshape(n),0.,spacing=(v,)*3);V=V+lo
    # cor por parte + pregas da roupa
    E=np.stack([np.min([mao.sdcap(V,a,b,ra,rb)[0] for a,b,ra,rb,k,c in C if c==q] or [np.full(len(V),9.)],0) for q in range(5)]);lab=E.argmin(0)
    pal=A([(.022,.026,.040),(.15,.18,.21),(.30,.16,.09),(.012,.009,.008),(.02,.015,.012)]) if not child else A([(.05,.09,.22),(.55,.13,.05) if seed%2 else (.75,.62,.22),(.30,.155,.085),(.012,.009,.008),(.1,.1,.1)])
    c0=(V[F].mean(1)-V.mean(0));Nn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V);[np.add.at(N,F[:,q],Nn) for q in range(3)];N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
    e=.004;gr=np.zeros_like(V)
    a,b,ra,rb,k,c=C[-3 if 0 else 0]
    if mao.sdcap(V[:1]+N[:1]*.01,C[0][0],C[0][1],0,0)[0]<0:pass
    cen=V-N*.01;ins=np.min([mao.sdcap(cen,a,b,ra,rb)[0] for a,b,ra,rb,k,c in C],0).mean()
    if ins>0:N=-N;F=F[:,::-1]
    fr=np.array([(1-2.2*abs(noise.noise((p[0]*9+seed,p[1]*9,p[2]*(15 if l<2 else 40)+3*noise.noise((p[0]*5,p[1]*5,p[2]*4))))) ) if l in(0,1) else (noise.noise(tuple(p*75))*1.6 if l==3 else 0) for p,l in zip(V,lab)]);V=V+N*(fr*np.where(lab==3,.007,.011 if child else .0075)*k_)[:,None]
    H=dict(V=V,F=F,red=np.zeros(len(V)),crease=np.zeros(len(V)));me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel());me.loops.add(len(F)*3);me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update(calc_edges=True)
    col=np.ones((len(V),4),np.float32);col[:,:3]=pal[lab];me.color_attributes.new('cor','FLOAT_COLOR','POINT').data.foreach_set('color',col.ravel())
    m=bpy.data.materials.get('corpo') or mat('corpo',rough=.85,sheen=.3);t=NT(m)
    if not m.get('ok'):t.out(col=t.n('Attribute',attribute_name='cor').outputs[0],nrm=t.bump(t.noise(t.co(),90,5),.4,.004));m['ok']=1
    me.materials.append(m);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o,[(a.tolist(),b.tolist(),ra,rb) for a,b,ra,rb,k,c in C]
def walk(ph,stride=.30,lean=.10,sway=0.,arm=.5,lift=.30,h=1.,drunk=0.,crouch=0.):
    """esqueleto a andar: ph fase (rad), devolve articulações (y em frente)."""
    A=np.array;P={};z0=.90-crouch;bob=.018*math.cos(2*ph);pel=A([sway+.022*math.sin(ph),0,z0+.03+bob])
    up=A([.10*drunk*math.sin(ph*.5+.4)+.02*math.sin(ph),math.sin(lean),math.cos(lean)]);up/=np.linalg.norm(up);P['pel']=pel+up*.05;P['che']=pel+up*.37;nk=pel+up*.545;P['neck']=nk;hf=lean+.18*drunk+.12;hu=A([.10*drunk*math.sin(ph*.5+1.2),math.sin(hf+.25*drunk),math.cos(hf+.25*drunk)]);P['head']=nk+hu/np.linalg.norm(hu)*.17;P['face']=(0,math.cos(hf),-math.sin(hf))
    for q,s,o in(('L',-1,0),('R',1,math.pi)):
        a=ph+o;hip=pel+A([s*.088,0,0]);y=stride*math.sin(a);lf=max(0,math.cos(a))*lift*.45;an=A([sway+s*(.085+.03*drunk),y,.075+lf]);v=an-hip;L=np.linalg.norm(v);l1,l2=.425,.415
        if L>l1+l2-.004:an=hip+v/L*(l1+l2-.004);L=l1+l2-.004;v=an-hip
        d=(l1*l1-l2*l2+L*L)/(2*L);hh=math.sqrt(max(0,l1*l1-d*d));u=v/L;b=A([0,1.,0])-u*u[1];b/=np.linalg.norm(b);P['hip'+q]=hip;P['knee'+q]=hip+u*d+b*hh;P['ank'+q]=an;pt=-.55*max(0,-math.sin(a))*(1 if lf<.05 else .6);P['toe'+q]=an+A([s*.02,.155*math.cos(pt),.155*math.sin(pt)-.035])
        sh=nk+A([s*.175,0,-.055]);sw=-arm*math.sin(a);e=sh+.28*A([s*.16,math.sin(sw+lean*.5),-math.cos(sw+lean*.5)]);w=e+.25*A([s*.05,math.sin(sw+.35+.5*arm*max(0,-math.sin(a))),-math.cos(sw+.35+.5*arm*max(0,-math.sin(a)))]);P['sho'+q]=sh;P['elb'+q]=e;P['wri'+q]=w;P['fin'+q]=w+(w-e)*.55
    return {k:(A(v)*(h if k!='face' else 1)) for k,v in P.items()}
if __name__=='__main__':
    S=reset();S.world.node_tree.nodes['Background'].inputs[0].default_value=(.25,.3,.4,1)
    for i,(x,ch,pz) in enumerate(((-.7,0,walk(1.2,.24,.16,drunk=1,arm=.25)),(.1,1,walk(1.0,.42,.28,arm=1.1,lift=.7,h=.67)),(.8,1,walk(3.3,.4,.25,arm=1.1,lift=.7,h=.67)))):
        o,_=figure(pz,child=bool(ch),seed=i);o.location=(x,0,0);o.rotation_euler=(0,0,.5*i)
    box('ch',(9,9,.1),(0,0,-.05),mat('c',(.2,.2,.2)),0);area('k',(-2,-2.5,3),(0,0,.8),1,160,(1,.8,.6));area('r',(1,3,2.),(0,0,.8),1,250,(.5,.8,1));camera((.2,-3.6,1.3),(.1,0,.85),42);render(sys.argv[1],900,900,32)
