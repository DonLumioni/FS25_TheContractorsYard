"""Blender asset review renderer. Not a game screenshot. Same geometry as the I3D generator."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).parent))
from build import Model,wash,mains,P,make_textures
args=sys.argv[sys.argv.index("--")+1:]
out=Path(args[0]);out.mkdir(exist_ok=True,parents=True)
make_textures(out)
def material(name, rgb):
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
 n=m.node_tree.nodes;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1)
 p.inputs['Roughness'].default_value=.88 if name in ('concrete','concreteEdge','darkConcrete','mud','moss','rubber') else .63
 if 'steel' in name or name in ('brass','rust'):p.inputs['Metallic'].default_value=.47
 if name in ('concrete','concreteEdge','darkConcrete','steel','steelDark','green','greenDark'):
    tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=45 if 'concrete' in name else 32;tex.inputs['Detail'].default_value=4
    ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(*(v*.65 for v in rgb),1);ramp.color_ramp.elements[1].position=.86;ramp.color_ramp.elements[1].color=(*(min(v*1.28,1) for v in rgb),1)
    m.node_tree.links.new(tex.outputs['Fac'],ramp.inputs['Fac']);m.node_tree.links.new(ramp.outputs['Color'],p.inputs['Base Color'])
    bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.028
    m.node_tree.links.new(tex.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],p.inputs['Normal'])
 return m
def mesh(name,vs,faces,mat):
 # Convert Y-up to Blender Z-up, retaining right-handed mesh winding.
 v=[(x,-z,y) for x,y,z in vs]
 data=bpy.data.meshes.new(name);data.from_pydata(v,[],faces);data.update()
 ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob);ob.data.materials.append(mat)
 if mat.name.startswith("washConcrete"):
    uv_layer=data.uv_layers.new(name="UVMap")
    for poly in data.polygons:
       for loop_index in poly.loop_indices:
          x,negz,y=data.vertices[data.loops[loop_index].vertex_index].co
          uv_layer.data[loop_index].uv=((x+3.5)/7,(-negz+6)/12)
 return ob
def text(label,position,size,mat):
 data=bpy.data.curves.new(label,'FONT');data.body=label;data.size=size;data.align_x='CENTER';data.align_y='CENTER';data.extrude=.001
 ob=bpy.data.objects.new(label,data);bpy.context.collection.objects.link(ob);x,y,z=position;ob.location=(x,-z,y);ob.rotation_euler=(math.pi/2,0,0);data.materials.append(mat)
def setup(m,cam,target,scale):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 mats={k:material(k,v) for k,v in P.items()}
 for name,mat,vs,faces,group in m.parts:
    if group not in ('spray','activeLamp','dryLamp','collisionOnly','ink'):
       mesh(name,vs,faces,mats[mat])
 if m.name=='agriculturalWashBay':
    mt=mats['washConcrete'];nodes=mt.node_tree.nodes;tex=nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(out/'images/yardWater/washConcrete.png'))
    mt.node_tree.links.new(tex.outputs['Color'],nodes['Principled BSDF'].inputs['Base Color'])
 # Render the actual design with an example dynamic company name.
 if m.name=='agriculturalWashBay':text("CORNHILL", (3.16,1.85,1.70),.088,mats['steelDark'])
 else:
    text("CORNHILL",( -.25,1.01,.50),.096,mats['steelDark']);text("MWC–250",(-.25,.94,.50),.052,mats['steelDark'])
 ground=Model("ground");ground.box("yard","mud",(0,-.105,0),(60,.20,60))
 for name,mat,vs,faces,g in ground.parts:mesh(name,vs,faces,mats[mat])
 # daylight / sky
 world=bpy.context.scene.world;world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.66,.78,1);world.node_tree.nodes['Background'].inputs[1].default_value=.5
 bpy.ops.object.light_add(type='SUN',location=(4,-6,10));sun=bpy.context.object;sun.rotation_euler=(math.radians(32),math.radians(-26),math.radians(-30));sun.data.energy=2.1;sun.data.angle=.18
 bpy.ops.object.light_add(type='AREA',location=(-5,-4,9));bpy.context.object.data.energy=1000;bpy.context.object.data.shape='DISK';bpy.context.object.data.size=8
 bpy.ops.object.camera_add(location=cam);camera=bpy.context.object;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=scale;bpy.context.scene.camera=camera
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False;s.render.resolution_x=1000;s.render.resolution_y=780;s.render.resolution_percentage=100
 s.render.image_settings.file_format='PNG';s.render.filepath=str(out/(m.name+".png"));s.view_settings.view_transform='AgX'
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(m.name+".blend")))
 bpy.ops.render.render(write_still=True)
setup(wash(),(14,-19,11),(0,0,2),16.5)
setup(mains(),(3,-4,2.3),(0,0,.68),2.65)
