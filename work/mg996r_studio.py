"""Blender Cycles studio studies. Set CANARY_TMP to the render mesh folder."""
import bpy,os,math
from pathlib import Path
from mathutils import Vector,Matrix
b=bpy
tmp=Path(os.environ['CANARY_TMP'])
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=30
s.view_settings.exposure=-.55
s.cycles.use_denoising=True
s.cycles.max_bounces=5
prefs=b.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='OPTIX'
    prefs.get_devices()
    for d in prefs.devices: d.use=d.type=='OPTIX'
    if any(d.use for d in prefs.devices): s.cycles.device='GPU'
except Exception: pass
s.world=b.data.worlds.new('Gallery')
s.world.color=(.34,.39,.46)
s.view_settings.view_transform='Khronos PBR Neutral'
s.view_settings.look='None'
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
def mat(name,rgb,rough=.44,metal=0):
    m=b.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF').inputs
    p['Base Color'].default_value=(*rgb,1)
    p['Roughness'].default_value=rough
    p['Metallic'].default_value=metal
    return m
white=mat('porcelain',(.90,.90,.85))
yellow=mat('canary',(1,.59,.006))
wing=mat('sunflower',(1,.72,.018))
wall=mat('mineral',(.34,.45,.45),.85)
silver=mat('hardware',(.45,.51,.55),.32,.76)
black=mat('graphite',(.028,.038,.051))
green=mat('board',(.012,.27,.21))
gold=mat('pads',(.85,.53,.14),.27,.6)
def light(loc,energy,size):
    b.ops.object.light_add(type='AREA',location=loc)
    l=b.context.object;l.data.energy=energy;l.data.shape='DISK';l.data.size=size
    l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
light((-210,300,320),3400000,215)
light((260,80,210),1080000,250)
light((-80,-250,75),520000,150)
b.ops.object.camera_add()
cam=b.context.object;s.camera=cam
cam.data.type='ORTHO';cam.data.clip_end=2000
b.ops.mesh.primitive_plane_add(size=3000,location=(0,0,-61.78))
ground=b.context.object;ground.data.materials.append(wall)
def view(name,center,vec,scale,w,h):
    cam.location=Vector(center)+Vector(vec).normalized()*550
    z=Vector(vec).normalized()
    x=Vector((0,1,0)).cross(z).normalized()
    cam.rotation_euler=Matrix((x,z.cross(x),z)).transposed().to_euler()
    cam.data.ortho_scale=scale
    s.render.resolution_x=w;s.render.resolution_y=h
    s.render.filepath=str(tmp/(name+'.png'))
    b.ops.render.render(write_still=True)
def obj(name,material,x=0,rear=False):
    b.ops.wm.stl_import(filepath=str(tmp/(name+'.stl')))
    o=b.context.object;o.data.materials.append(material)
    o.location.x=x
    if rear: o.rotation_euler.y=math.pi;o.location.z=-64
    return o
def reset():
    for o in list(s.objects):
        if o.type=='MESH' and o!=ground: b.data.objects.remove(o,do_unlink=True)
def bird(d,x):
    for k,m in [('body',yellow),('wing',wing),('cap',white),('retainer',white),(str(d)+'_shell',white),(str(d)+'_lid',white),(str(d)+'_usb',black)]:
        obj(k,m,x)
import sys
if '--usb2' in sys.argv:
    ground.location.z=-3.47
    for k in ['base91','base91usb']:
        reset()
        o=obj(k,white)
        o.rotation_euler.y=math.pi
        o.location.z=-6.8
        view(k+'-port',(0,-44,45),(.23,-1,.34),45,960,640)
elif '--base91' in sys.argv:
    ground.location.z=-3.47
    o=obj('base91',white)
    o.rotation_euler.y=math.pi
    o.location.z=-6.8
    view('base91',(0,0,22),(.42,-.53,1),144,1280,1200)
elif '--flush' in sys.argv:
    ground.location.z=-59.78
    for key in ['body','flush']:
        reset()
        part=obj(key,yellow)
        part.rotation_euler.y=math.pi
        view(key+'-rear',(-3,5,0),(-.82,-.65,1),38,1000,900)
        reset()
        for k,m in [(key,yellow),('cap',white),('compact',white),('91_usb',black)]:
            obj(k,m)

        if key=='flush':
            obj('wing',wing)
            obj('retainer',white)
            view('compact-hero',(0,14,-18),(.78,-.29,1),180,1220,1120)
elif '--slim' in sys.argv:
    for name,depth in [('straight',58.3),('slim',56.3)]:
        reset()
        ground.location.z=-3.48-depth
        for key,m in [('body',yellow),('wing',wing),('cap',white),('retainer',white),(name,white),('91_usb',black)]:
            obj(key,m)
        view(name+'-compare',(0,16,-23),(1.28,-.19,1),164,1000,1120)
        if name=='slim':
            view('slim-hero',(0,14,-18),(.71,-.44,1),185,1360,1200)
else:
    for d,x in zip([116,104,96,92],[-207,-69,69,207]): bird(d,x)
    view('front',(0,11,0),(0,0,1),568,2272,720)
    reset()
    bird(92,0)
    view('hero',(0,14,-18),(.76,-.28,1),205,1440,1152)
    reset()
    for d,x in [(104,-69),(92,69)]:
        for k,m in [('shell',white),('posts',white),('board',green),('chip',black),('pins',gold),('usb',black)]: obj(str(d)+'_'+k,m,x,True)
        for k,m in [('motor',black),('sensor',green),('bracket',white),('screw0',silver),('screw1',silver),('spacer',white),*[(f'ear{i}',silver) for i in range(4)]]:obj(k,m,x,True)
    view('inside',(0,0,-25),(.095,-.15,1),277,1662,800)
