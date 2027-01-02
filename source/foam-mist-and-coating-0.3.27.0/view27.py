# view21.py <text i3d> <settings xml> <mod folder> <out> <cam> <look> <lens> <doors open 0..1, or names=share,...> [lamp x,y,z ...]
import bpy,sys,re,math,os,numpy as np,xml.dom.minidom as md; from mathutils import Vector
I,X,MOD,OUT=sys.argv[1:5]; cam,look=(tuple(map(float,a.split(','))) for a in sys.argv[5:7]); lens=float(sys.argv[7]); op=sys.argv[8]; lamps=[tuple(map(float,a.split(','))) for a in sys.argv[9:]]
d=md.parse(I); K=lambda n:[c for c in n.childNodes if c.nodeType==1]; A=lambda n,a,z='0 0 0':[float(v) for v in (n.getAttribute(a) or z).split()]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; files={f.getAttribute('fileId'):f.getAttribute('filename') for f in d.getElementsByTagName('File')}
M={}
for m in d.getElementsByTagName('Material'):
    n=m.getAttribute('name'); b=bpy.data.materials.new(n); b.use_nodes=True; N=b.node_tree.nodes; p=N['Principled BSDF']; c=A(m,'diffuseColor','1 1 1 1'); p.inputs['Base Color'].default_value=(*c[:3],1); s=A(m,'specularColor','.1 1 0'); p.inputs['Roughness'].default_value=.55; p.inputs['Metallic'].default_value=.8 if s[2]>.5 else 0
    t=[k for k in K(m) if k.tagName=='Texture']
    if t:
        f=files[t[0].getAttribute('fileId')]; f=os.path.join(MOD,'i3d',f)
        if os.path.exists(f): g=N.new('ShaderNodeTexImage'); g.image=bpy.data.images.load(os.path.realpath(f)); b.node_tree.links.new(g.outputs[0],p.inputs['Base Color'])
    if n in('foamSpray','foamFilm'): p.inputs['Emission Color'].default_value=(1,1,1,1); p.inputs['Emission Strength'].default_value=.1; b.node_tree.links.new(g.outputs[1],p.inputs['Alpha'])
    if 'lass' in n: N.clear(); o=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.10; a=N.new('ShaderNodeBsdfTransparent'); g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.02; L=b.node_tree.links.new; L(a.outputs[0],mx.inputs[1]); L(g.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
    M[m.getAttribute('materialId')]=b
SH={}
for s in d.getElementsByTagName('IndexedTriangleSet'):
    v=s.getElementsByTagName('v'); SH[s.getAttribute('shapeId')]=(np.array([A(q,'p') for q in v]),np.array([A(q,'n') for q in v]),np.array([A(q,'t0','0 0') for q in v]),[[int(q) for q in t.getAttribute('vi').split()] for t in s.getElementsByTagName('t')])
mv={}
for p in md.parse(X).getElementsByTagName('part'):
    n=p.getAttribute('node'); k=K(p)[-1]; f=float(op) if re.fullmatch(r'[\d.]+',op) else dict((q.split('=')[0],float(q.split('=')[1])) for q in op.split(',')).get(n,0); mv[n]=(f,k)
def walk(n,R,T):
    if n.getAttribute('visibility')=='false' and n.getAttribute('name')!='foamFloor' or n.getAttribute('nonRenderable')=='true' or n.getAttribute('name').startswith('glow'): return
    t=np.array(A(n,'translation')); a=A(n,'rotation'); k=n.getAttribute('name')
    if k in mv:
        f,e=mv[k]
        if e.getAttribute('translation'): t=t+(np.array(A(e,'translation'))-t)*f
        else: a=[v*f for v in A(e,'rotation')]
    x,y,z=map(math.radians,a); c,s=np.cos,np.sin; r=np.array([[c(z),-s(z),0],[s(z),c(z),0],[0,0,1]])@np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[1,0,0],[0,c(x),-s(x)],[0,s(x),c(x)]]); T=T+R@t; R=R@r
    i=n.getAttribute('shapeId')
    if n.tagName=='Shape' and i in SH and n.getAttribute('materialIds').split(',')[0].strip() in M:
        P,Nn,U,F=SH[i]; P=P@R.T+T; Nn=Nn@R.T; m=bpy.data.meshes.new(k); m.from_pydata(np.c_[P[:,0],-P[:,2],P[:,1]].tolist(),[],F); u=m.uv_layers.new(); u.data.foreach_set('uv',U[np.array(F).ravel()].ravel()); m.normals_split_custom_set_from_vertices(np.c_[Nn[:,0],-Nn[:,2],Nn[:,1]].tolist()); m.materials.append(M[n.getAttribute('materialIds').split(',')[0].strip()]); S.collection.objects.link(bpy.data.objects.new(k,m))
    for q in K(n):
        if q.tagName in('Shape','TransformGroup'): walk(q,R,T)
for n in K(d.getElementsByTagName('Scene')[0]): walk(n,np.eye(3),np.zeros(3))
if os.environ.get('FOAM'):
    import json
    by={n.getAttribute('name'):n for n in d.getElementsByTagName('Shape')}
    for name,mm in json.load(open(os.environ['FOAM'])):
        mm=np.array(mm)
        for nm in (('foamStream',) if name=='foamSpray' else (name,)):
            n=by[nm]; P,Nn,U,F=SH[n.getAttribute('shapeId')]; F=[f for f in F if nm!='foamStream' or max(f)<21 or 42<=min(f) and max(f)<46 or 50<=min(f) and max(f)<54]; P=P@mm[:3,:3].T+mm[:3,3]; Nn=Nn@np.linalg.inv(mm[:3,:3]); Nn/=np.linalg.norm(Nn,axis=1)[:,None]; m=bpy.data.meshes.new(nm); m.from_pydata(np.c_[P[:,0],-P[:,2],P[:,1]].tolist(),[],F); u=m.uv_layers.new(); u.data.foreach_set('uv',U[np.array(F).ravel()].ravel()); m.normals_split_custom_set_from_vertices(np.c_[Nn[:,0],-Nn[:,2],Nn[:,1]].tolist()); m.materials.append(M[n.getAttribute('materialIds')]); S.collection.objects.link(bpy.data.objects.new(nm,m))
    # a plain tractor-sized block where the test has its vehicle
    for sx,sy,sz,px,py,pz in ((2.4,2.6,4.8,0,1.7,6.7),): bpy.ops.mesh.primitive_cube_add(size=1,location=(px,-pz,py)); o=bpy.context.object; o.scale=(sx,sz,sy); g=bpy.data.materials.new('v'); g.use_nodes=True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.02,.16,.03,1); o.data.materials.append(g)
B=lambda p:Vector((p[0],-p[2],p[1]))
bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.25)); g=bpy.data.materials.new('gr'); g.use_nodes=True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.10,.15,.05,1); bpy.context.object.data.materials.append(g)
l=bpy.data.lights.new('s','SUN'); l.energy=3.2; l.angle=.02; o=bpy.data.objects.new('s',l); o.rotation_euler=(math.radians(50),0,math.radians(-35)); S.collection.objects.link(o)
for p in lamps: l=bpy.data.lights.new('p','POINT'); l.energy=90; l.shadow_soft_size=.15; l.color=(1,.93,.84); o=bpy.data.objects.new('p',l); o.location=B(p); S.collection.objects.link(o)
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.68,.85,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8
c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); o.location=B(cam); o.rotation_euler=(B(look)-B(cam)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); S.camera=o
S.render.engine='CYCLES'; S.cycles.samples=int(os.environ.get('SAMPLES','20')); S.cycles.use_denoising=True; S.render.resolution_x,S.render.resolution_y=map(int,os.environ.get('SIZE','900x650').split('x')); S.view_settings.view_transform='AgX'; S.view_settings.exposure=float(os.environ.get('EXP','0')); S.render.filepath=os.path.abspath(OUT); bpy.ops.render.render(write_still=True)
