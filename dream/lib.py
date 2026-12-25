# utilitários de modelação (Blender/Cycles). Tudo é gerado aqui, sem modelos externos.
import bpy,math,random,sys
from mathutils import Vector,Matrix,noise
R=random.Random(7)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=10;c.transparent_max_bounces=24;c.sample_clamp_indirect=6;c.caustics_refractive=False;c.caustics_reflective=False
    s.view_settings.view_transform='AgX';s.world=bpy.data.worlds.new('w');s.world.use_nodes=True;return s
def mat(name,col=(.5,.5,.5),rough=.5,**k):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough
    for a,v in k.items():
        b.inputs[{'metal':'Metallic','trans':'Transmission Weight','ior':'IOR','coat':'Coat Weight','sheen':'Sheen Weight','sss':'Subsurface Weight','emit':'Emission Strength','ecol':'Emission Color','alpha':'Alpha'}[a]].default_value=(*v,1) if a=='ecol' else v
    return m
class NT:
    def __init__(s,m):s.t=m.node_tree;s.b=s.t.nodes.get('Principled BSDF')
    def n(s,ty,inp={},**p):
        x=s.t.nodes.new('ShaderNode'+ty)
        for k,v in p.items():setattr(x,k,v)
        for k,v in inp.items():s.set(x,k,v)
        return x
    def set(s,x,k,v):
        i=x.inputs[k]
        if hasattr(v,'is_output'):s.t.links.new(v,i)
        else:i.default_value=v
    def ramp(s,f,stops):
        x=s.n('ValToRGB');s.set(x,0,f);e=x.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for q,(p,c) in zip(e,stops):q.position=p;q.color=(*c,1) if len(c)==3 else c
        return x.outputs[0]
    def noise(s,v,scale,det=5,rough=.55,dist=0):
        return s.n('TexNoise',{'Vector':v,'Scale':scale,'Detail':det,'Roughness':rough,'Distortion':dist}).outputs[0]
    def co(s,o='Object',scale=None):
        v=s.n('TexCoord').outputs[o]
        return s.n('Mapping',{'Vector':v,'Scale':scale}).outputs[0] if scale else v
    def bump(s,h,st=.3,d=.01,nrm=None):
        x=s.n('Bump',{'Height':h,'Strength':st,'Distance':d});
        if nrm:s.set(x,'Normal',nrm)
        return x.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('MixRGB',{0:f,1:a if hasattr(a,'is_output') else (*a,1),2:b if hasattr(b,'is_output') else (*b,1)},blend_type=mode);return x.outputs[0]
    def out(s,**k):
        for a,v in k.items():s.set(s.b,{'col':'Base Color','rough':'Roughness','nrm':'Normal','alpha':'Alpha','emit':'Emission Strength','ecol':'Emission Color'}[a],v)
def obj(name,V,F,m=None,smooth=False,loc=(0,0,0),rot=(0,0,0),uv=None):
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],F);me.update()
    if uv:
        l=me.uv_layers.new()
        for p in me.polygons:
            for li in p.loop_indices:l.data[li].uv=uv[me.loops[li].vertex_index]
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=rot
    if m:me.materials.append(m)
    return o
def box(name,size,loc,m,bev=.006,rot=(0,0,0),seg=3):
    x,y,z=[a/2 for a in size];V=[(i*x,j*y,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)];F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=obj(name,V,F,m,True,loc,rot)
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=seg;b.harden_normals=True
    return o
def lathe(name,prof,m,loc=(0,0,0),rot=(0,0,0),n=72,shape=None):
    V=[];F=[]
    for r,z in prof:
        for i in range(n):
            a=2*math.pi*i/n;q=shape(a,z) if shape else 1;V.append((r*q*math.cos(a),r*q*math.sin(a),z))
    for j in range(len(prof)-1):
        for i in range(n):F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    return obj(name,V,F,m,True,loc,rot)
def smoothprof(P,k=6):
    # catmull-rom no perfil
    out=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for j in range(k):
            t=j/k;out.append(tuple(max(0,.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3)) if q==0 else .5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3) for q in(0,1)))
    return out+[P[-1]]
def grid(nx,ny,sx,sy,f=lambda x,y:0):
    V=[((i/nx-.5)*sx,(j/ny-.5)*sy,f((i/nx-.5)*sx,(j/ny-.5)*sy)) for j in range(ny+1) for i in range(nx+1)]
    return V,[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
def tube(name,strands,m,res=4):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=res;c.use_fill_caps=True
    for pts in strands:
        s=c.splines.new('POLY');s.points.add(len(pts)-1)
        for p,(v,r) in zip(s.points,pts):p.co=(*v,1);p.radius=r
        s.use_smooth=True
    o=bpy.data.objects.new(name,c);bpy.context.scene.collection.objects.link(o);c.materials.append(m);return o
def area(name,loc,to,size,power,col,sy=None):
    l=bpy.data.lights.new(name,'AREA');l.energy=power;l.color=col;l.size=size
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new(name,l);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return o
def camera(loc,to,lens,focus=None,f=2.8,roll=0):
    c=bpy.data.cameras.new('cam');o=bpy.data.objects.new('cam',c);bpy.context.scene.collection.objects.link(o);o.location=loc;q=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y');o.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler();c.lens=lens;c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_start=.01;c.clip_end=2000
    if focus:c.dof.use_dof=True;c.dof.focus_distance=focus;c.dof.aperture_fstop=f
    bpy.context.scene.camera=o;return o
def cloth(name,V,F,m,loc,rot,coll,frames=45,thick=.004,stiff=5):
    o=obj(name,V,F,m,True,loc,rot);c=o.modifiers.new('c','CLOTH');s=c.settings;s.quality=6;s.mass=.25;s.tension_stiffness=stiff;s.compression_stiffness=stiff;s.shear_stiffness=stiff;s.bending_stiffness=.05;s.air_damping=2
    c.collision_settings.distance_min=.006;c.collision_settings.use_self_collision=True;c.collision_settings.self_distance_min=.004;c.point_cache.frame_end=frames
    return o
def simulate(cloths,coll,frames=45,thick=.004):
    for o in coll:o.modifiers.new('col','COLLISION');o.collision.thickness_outer=.006;o.collision.cloth_friction=25
    s=bpy.context.scene
    for f in range(1,frames+1):s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    for o in cloths:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me
        t=o.modifiers.new('t','SOLIDIFY');t.thickness=thick;q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=2
    for o in coll:o.modifiers.remove(o.modifiers['col'])
def render(path,w,h,spp):
    s=bpy.context.scene;s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=spp;s.render.image_settings.file_format='PNG';s.render.filepath=path;bpy.ops.render.render(write_still=True)
import os
TEX=os.environ.get('TEX','/tmp/tex')
def ruinmat(name,ua,va,w,h,u0,v0,rough=.85,bd=.03,wet=0):
    # ua/va: eixos do mundo usados como u/v
    m=mat(name+'_m',rough=rough);t=NT(m);g=t.n('SeparateXYZ',{0:t.n('NewGeometry').outputs['Position']})
    f=lambda a,o,s:t.n('Math',{0:t.n('Math',{0:g.outputs[a],1:o},operation='SUBTRACT').outputs[0],1:s},operation='DIVIDE').outputs[0]
    v=t.n('CombineXYZ',{0:f(ua,u0,w),1:f(va,v0,h)}).outputs[0]
    a=t.n('TexImage',{0:v});a.image=bpy.data.images.load(f'{TEX}/{name}_c.png');b=t.n('TexImage',{0:v});b.image=bpy.data.images.load(f'{TEX}/{name}_h.png');b.image.colorspace_settings.name='Non-Color'
    t.out(col=a.outputs[0],nrm=t.bump(b.outputs[0],1.,bd))
    if wet:t.out(rough=t.ramp(b.outputs[0],[(.3,(.85,)*3),(.6,(wet,)*3)]))
    return m
def flakes(name,ua,va,w,h,u0,v0,na,npos,sgn,col,n,back=(.5,.47,.4)):
    # lascas de tinta enroladas, a descolar na borda do estuque
    import numpy as np
    p=np.load(f'{TEX}/{name}_p.npy');H,W=p.shape;ys,xs=np.nonzero(p>.35);m=mat('lasca',col,.7);V=[];F=[]
    for k in range(n):
        i=int(R.random()*len(ys));u=u0+(xs[i]+R.random())/W*w;v=v0+(1-(ys[i]+R.random())/H)*h;s=R.uniform(.007,.026);a=R.random()*6.28;cu=R.uniform(.5,1.5);s0=len(V);kk=6
        for q in range(kk+1):
            for e in(-1,1):
                l=q/kk;r=s*.75;d=l*s*1.4;an=d/r*cu;dx=r*math.sin(an)/cu;dn=r*(1-math.cos(an))/cu;ww=s*(.55-.25*l+.15*noise.noise((k,q*.8,e)));x=dx*math.cos(a)-e*ww*math.sin(a);y=dx*math.sin(a)+e*ww*math.cos(a);P=[0,0,0];P[ua]=u+x;P[va]=v+y;P[na]=npos+sgn*(dn+.002);V.append(tuple(P))
        F+=[(s0+2*q,s0+2*q+1,s0+2*q+3,s0+2*q+2) for q in range(kk)]
    return obj('lascas',V,F,m,True)
def bag(loc,s,seed,m):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=1);o=bpy.context.object
    for v in o.data.vertices:
        p=v.co.copy();r=1+.22*noise.noise(p*1.3+Vector((seed,0,0)))+.10*abs(noise.noise(p*4+Vector((seed,3,0))))-.05*abs(noise.noise(p*9+Vector((0,seed,0))));z=p.z;nk=max(0,z-.72)
        v.co=Vector((p.x*r*(1-1.6*nk),p.y*r*(1-1.6*nk),max(-.62,z*r)*(1)+nk*1.4))*s
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.materials.append(m);o.location=Vector(loc)+Vector((0,0,.60*s));o.rotation_euler=(0,0,seed*2.1);return o
def posmat():
    m=bpy.data.materials.new('POS');m.use_nodes=True;t=m.node_tree;t.nodes.clear();g=t.nodes.new('ShaderNodeNewGeometry');e=t.nodes.new('ShaderNodeEmission');o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(g.outputs['Position'],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0]);return m
def finish(out,args):
    if out.endswith('.blend'):bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=out)
    else:render(out,*args)
