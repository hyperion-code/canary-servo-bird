"""Render temporary CAD meshes from mg996r_usb_insert.py in Blender 5."""
import math
from pathlib import Path
import sys
import tempfile

import bpy
from mathutils import Vector

sleeve = "--sleeve" in sys.argv
face = "--face" in sys.argv
folder = "canary-91-usb-sleeve" if sleeve else "canary-91-usb-insert"
tmp = Path(tempfile.gettempdir()) / ("canary-usb-face" if face else folder)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.render.resolution_percentage = 100
scene.world = bpy.data.worlds.new("Studio")
scene.world.color = (.33, .38, .44)
scene.view_settings.view_transform = "Khronos PBR Neutral"
scene.view_settings.look = "None"
scene.view_settings.exposure = 2.40
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    if any(d.type == "OPTIX" for d in prefs.devices):
        for d in prefs.devices:
            d.use = d.type == "OPTIX"
        scene.cycles.device = "GPU"
except (TypeError, RuntimeError):
    pass


def surface(obj, color, metal=0):
    material = bpy.data.materials.new(obj.name)
    material.use_nodes = True
    p = material.node_tree.nodes.get("Principled BSDF").inputs
    p["Base Color"].default_value = (*color, 1)
    p["Metallic"].default_value = metal
    p["Roughness"].default_value = .33 if metal else .45
    obj.data.materials.append(material)
    return obj


def mesh(key, color, metal=0):
    bpy.ops.wm.stl_import(filepath=str(tmp / (key+".stl")))
    return surface(bpy.context.object, color, metal)


def render(name, target, direction, scale, w, h):
    camera.location = Vector(target) + Vector(direction).normalized()*160
    camera.rotation_euler = (-Vector(direction)).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = scale
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.filepath = str(tmp / (name+".png"))
    bpy.ops.render.render(write_still=True)


for loc, energy, size in [((-18, -24, 35), 2200, 23), ((22, -20, 12), 800, 17),
                          ((-6, 18, 29), 1700, 15)]:
    bpy.ops.object.light_add(type="AREA", location=loc)
    light = bpy.context.object
    light.data.energy = energy
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (-light.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add()
camera = scene.camera = bpy.context.object
camera.data.type = "ORTHO"
if face:
    part = mesh("part", (1, .46, .014))
    part.rotation_euler.x = -math.pi/2
    part.location.z = 18
    bpy.ops.mesh.primitive_plane_add(size=500)
    ground = surface(bpy.context.object, (.58,.66,.65))
    render("loose", (0,1.5,10), (.56,-1,1.35), 35, 1440, 1080)
    ground.hide_render = True
    part.rotation_euler.x = part.location.z = 0
    scene.view_settings.exposure = 2.85
    old = mesh("old", (1, .46, .014))
    mesh("shell", (.82, .82, .77))
    mesh("cover", (.78, .78, .73))
    adapter = [mesh("body", (.035,.046,.058)), mesh("liner", (.7,.74,.75),.74),
               mesh("tongue", (.10,.12,.14))]
    for key in ("before","after"):
        old.hide_render = key == "after"
        part.hide_render = not old.hide_render
        for obj in adapter:
            obj.location.y = .4 if key == "after" else 0
        render(key, (0,0,0), (.10,-1,.07), 19.5, 1200, 600)
    sys.exit(0)

if sleeve:
    gold, teal = (1, .46, .014), (.012, .29, .26)
    for name, area, x, y, h in [("short","old_area",-16.4,.95,5.92),
                                ("sleeve","new_area",9.6,-4.05,18)]:
        for item in (mesh(name,gold), mesh(area,teal)):
            item.rotation_euler.x = -math.pi/2
            item.location = (x,y,h)
    bpy.ops.mesh.primitive_plane_add(size=500)
    surface(bpy.context.object, (.58,.66,.65))
    render("surfaces", (0,0,9), (0,-.34,1.25), 53, 1500, 750)
    for obj in list(scene.objects):
        if obj.type == "MESH":
            bpy.data.objects.remove(obj, do_unlink=True)
    mesh("sleeve",gold)
    mesh("body",(.032,.043,.058))
    mesh("shell",(.82,.82,.77))
    mesh("cover",(.71,.78,.76))
    scene.view_settings.exposure = 2.70
    render("inside", (0,9,2), (.75,1.1,1.03), 45, 1440, 1080)
    sys.exit(0)

insert = mesh("insert", (1, .46, .014))
insert.rotation_euler.x = -math.pi/2
insert.location.z = 5.92
bpy.ops.mesh.primitive_plane_add(size=500)
ground = surface(bpy.context.object, (.58, .66, .65))
render("loose", (0, .4, 2.2), (.55, -.94, 1.34), 20.6, 1280, 960)
ground.hide_render = True
scene.view_settings.exposure = 2.85
insert.rotation_euler.x = insert.location.z = 0
mesh("shell", (.82, .82, .77))
mesh("cover", (.78, .78, .73))
mesh("body", (.035, .046, .058))
mesh("liner", (.7, .74, .75), .74)
mesh("tongue", (.10, .12, .14))
for name in ("before", "after"):
    insert.hide_render = name == "before"
    render(name, (0, 0, 0), (.085, -1, .08), 19.5, 1200, 600)
