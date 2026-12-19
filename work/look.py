from pathlib import Path
import bpy, sys, math
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=16 if not 'hi' in args else 48
scene.cycles.use_denoising=True
scene.cycles.max_bounces=5
scene.render.resolution_x=700 if not 'hi' in args else 1250
scene.render.resolution_y=int(scene.render.resolution_x*1.15)
scene.render.resolution_percentage=100
scene.view_settings.view_transform='Khronos PBR Neutral'
scene.view_settings.exposure=-.88
scene.world=bpy.data.worlds.new('Studio')
scene.world.use_nodes=True
sky=scene.world.node_tree.nodes.get('Background')
sky.inputs['Color'].default_value=(1,.98,.97,1)
sky.inputs['Strength'].default_value=.38

def material(name,color,roughness):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    bsdf=mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value=(*color,1)
    bsdf.inputs['Roughness'].default_value=roughness
    return mat

bpy.ops.wm.stl_import(filepath=str(Path(args[0]).resolve()))
model=bpy.context.object
model.data.materials.append(material("Canary yellow",(1,.755,.002),.365))
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(27))
if 'motion' in args:
    model.location.x=-39
    bpy.ops.wm.stl_import(filepath=str(Path('work/open.stl').resolve()))
    second=bpy.context.object
    second.location.x=29
    second.data.materials.append(model.data.materials[0])
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(27))
    scene.render.resolution_x=1540 if 'hi' in args else 920
    scene.render.resolution_y=int(scene.render.resolution_x*.64)
bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-.01))
bpy.context.object.data.materials.append(material("Stone",(.46,.455,.435),.62))
def light(point, size, power, tint=(1,1,1)):
    lamp=bpy.data.lights.new('Softbox',type='AREA')
    lamp.energy=power
    lamp.color=tint
    lamp.shape='DISK'
    lamp.size=size
    obj=bpy.data.objects.new('Studio light',lamp)
    scene.collection.objects.link(obj)
    obj.location=point
    obj.rotation_euler=(Vector((0,0,4))-obj.location).to_track_quat('-Z','Y').to_euler()
light((-66,87,123),68,320000)
light((81,44,53),52,100000,(.91,.95,1))
light((20,-93,60),100,70000)
camera_data=bpy.data.cameras.new('View')
camera_data.type='ORTHO'
cam=bpy.data.objects.new('Camera', camera_data)
scene.collection.objects.link(cam)
scene.camera=cam
for tag,pos,focus,scale in [('front',(0,0,250),(0,0,0),98),('angle',(105,-110,245),(-1,-1,7),94),('canary',(93,-74,250),(-2,-1,6),98),('motion',(70,-76,275),(1,-1,7),157)]:
    if tag not in args: continue
    cam.location=pos
    cam.rotation_euler=(Vector(focus)-cam.location).to_track_quat('-Z','Y').to_euler()
    if tag=='canary':
        from mathutils import Quaternion
        cam.rotation_euler=(cam.rotation_euler.to_quaternion() @ Quaternion((0,0,1),-0.894)).to_euler()
    if tag=='motion':
        from mathutils import Quaternion
        cam.rotation_euler=(cam.rotation_euler.to_quaternion() @ Quaternion((0,0,1),-0.77)).to_euler()
    cam.data.ortho_scale=scale
    scene.render.filepath=str(Path(__file__).resolve().parent/(tag+'.png'))
    bpy.ops.render.render(write_still=True)
