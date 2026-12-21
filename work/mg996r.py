"""Canary MG996R fit study. Run as a standalone generator. All dimensions in mm."""
from dataclasses import replace
from itertools import combinations, product
import math
import cadquery as cq
import trimesh as tm
import numpy as np
import foot_pivot_concept as f
import enclosure_concept as e
import build_bambu_printable_set as plate
from matplotlib import pyplot as plt
from matplotlib.collections import PolyCollection

out = f.OUT
# Bird coordinates. Front skin -3.4 clears the moving rear wing retainer.
R, floor, deck = 58., -54.2, -6.4
e.D = replace(e.D, enclosure_od=116, bottom_bolt_circle=49)
e.BOTTOM_R = R - e.D.wall - .25
f.D = replace(f.D, shaft_diameter=9, bearing_bore_diameter=9.6,
    short_peg_diameter=8.6, integral_web_axis_width=8.6, integral_web_body_width=8,
    root_flange_thickness=3.2,
    direct_shaft_back_z=-8.6, direct_spline_base_z=-8.6,
    direct_spline_tip_z=-4.6, direct_spline_socket_front_z=-4.6,
    direct_spline_teeth=25, direct_spline_major_diameter=6, direct_spline_minor_diameter=5.4,
    direct_screw_seat_z=-3.8, direct_servo_screw_head_diameter=5.6,
    direct_servo_screw_head_thickness=2, direct_servo_screw_shank_diameter=3,
    direct_servo_screw_pass_diameter=3.4, direct_screw_access_diameter=6.1,
    direct_servo_screw_back_z=-10.8, direct_servo_pilot_back_z=-11.4)
D = f.D

def box(x,y,z,w,d,h):
    return e.rounded_box(w,d,h,center=(x,y),z=z)

def pin(x,y,z,d,h):
    return e.at_z(z).center(x,y).circle(d/2).extrude(h)

def shape(p):
    return f.solid(p)

def overlap(a,b):
    return shape(a).intersect(shape(b)).Volume()

def clear(a,b,label):
    v = overlap(a,b)
    assert v < 1e-6, (label,v)

def contact(a,b,label):
    clear(a,b,label)
    assert shape(a).distance(shape(b)) < 1e-6, label

# 40.7 x 19.7 x 42.9 family envelope. Ear and output datums provisional.
top = pin(0,0,deck,116,3).union(e.annulus(R,54.7,deck-floor,floor))
top = top.union(e.annulus(54.7,51.5,2,floor+2.4)).union(pin(0,0,-7.7,16,4))
top = top.cut(pin(0,0,-8,9.6,8))
for x,y in e.bolt_points():
    top = top.union(pin(x,y,floor+2.4,7.4,48)).cut(pin(x,y,floor+2.3,2.8,11))
bottom = e.make_bottom().translate((0,0,floor))
case = box(10.35,0,-47.5,40.7,19.7,37)
ears = box(10.35,0,-20.7,54,19.7,3)
fasteners = []
for x,y in product((-14.15,34.85),(-5,5)):
    ears = ears.cut(pin(x,y,-21,4.4,4))
    boss = pin(x,y,-17.7,7.2,14).cut(pin(x,y,-18,2.8,10))
    top = top.union(boss)
    fasteners.append(pin(x,y,-23.1,6,2.4).union(pin(x,y,-20.7,3,10)))
spline = f.spline_prism(6,5.4,25,-8.6,4)
motor = case.union(ears).union(pin(0,0,-10.6,12,2)).union(spline)
motor = motor.cut(pin(0,0,-11.4,2.7,7))
screw = f.make_included_servo_screw()
# Positive stop for a removable plug, face 0.2 below the leg.
rim = pin(0,0,.8,7.1,2)
core = f.make_integral_drive_core(deck_face=deck+3).cut(rim)
cap = pin(0,0,.8,6.9,.8).union(pin(0,0,-.6,6.1,1.4).edges('<Z').chamfer(.25))
arch = f.with_active_free_wing(f.load_archived_components(),
    f.make_larger_wing(include_foot_sweep_relief=False),source_label='+8%')
arch = f.with_integral_body_drive(arch,core)
body = arch['integral_body_shape'].cut(shape(rim)).clean()
wing = arch['wing_shape']
ret = f.make_free_wing_retainer()
# Side port on a local flat. Rear-loaded adapter shoulder seats against a glue pad.
# Fill the curved wall first so the flat has a continuous perimeter.
pad = box(49,-26,-24,14,16,12).intersect(pin(0,0,-25,116,14))
top = top.union(pad).cut(box(56,-26,-23,16,14,10))
top = top.cut(box(48,-26,-20,16,9.6,4))
usb = box(45,-26,-19.7,6,9,3.4).union(box(36,-26,-21,12,11,6))
board = box(12.22,-26,-20.5,35.56,17.78,1.57)
jack = box(27.5,-26,-18.93,5,8,2.5)
board = board.union(jack)
wires = box(12.22,-26,-40.5,35.56,21,20)
# Slide board along side guides into adapter. Retain with small glue dots.
for y in (-36.4,-15.6):
    top = top.union(box(11,y,-20.5,31,2.6,17))
    top = top.union(box(11,y+(.9 if y<-26 else -.9),-18.75,31,3,2))
sensor = box(-9,30,-16,32,22,1.6).union(box(-9,30,-14.4,16,16,6))
power = box(-34,0,-28,18,20,10)
paths = []
for x in (-15.8,-11,-6.2):
    top = top.cut(box(x,56,-15.4,2.2,11,8))
    paths.append(box(x,45,-8.25,1.5,30,.7))

components = dict(shell=top,back=bottom,servo=motor,board=board,USB=usb,
                  sensor=sensor,power=power,leads=wires,bird=body,wing=wing,cap=cap,retainer=ret)
for (a,p),(b,q) in combinations(components.items(),2):
    clear(p,q,(a,b))
for path in paths:
    for name,p in components.items():
        clear(path,p,name)
for bolt in fasteners:
    contact(bolt, motor, 'ear bearing')
    assert overlap(bolt,top)>0
    for name,p in components.items():
        if name not in ('servo','shell'):
            clear(bolt,p,name)
contact(body,cap,'cap')
contact(body,screw,'bearing')
contact(body,motor,'spline end')
contact(top,motor,'posts')
contact(board,usb,'adapter')
contact(top,usb,'glue pad')
clear(cap,screw,'cap to screw')
clear(f.make_included_servo_screw_head(),motor,'head')
assert overlap(screw,motor)>0
assert abs(shape(screw).BoundingBox().zmin-D.direct_servo_pilot_back_z-.6)<1e-5
assert abs(body.distance(shape(top))-.2)<1e-5
print('Fit checks passed',flush=True)

printed = dict(top=top,bottom=bottom,body=body,wing=wing,retainer=ret,cap=cap)
plate.PARTS = tuple(plate.Part('mg996r-'+k+'.stl',k,c) for k,c in
    zip(printed,[(65,65),(190,65),(43,185),(105,180),(143,180),(165,180)]))
plate.OUTPUT = out/'mg996r-inspection.3mf'
for name,p in printed.items():
    assert shape(p).isValid() and len(shape(p).Solids())==1,name
    cq.exporters.export(shape(p),str(out/f'mg996r-{name}.stl'),tolerance=.015,angularTolerance=.1)
assembly = cq.Assembly()
for name,p in dict(components,center_screw=screw,wing_screw=f.make_free_wing_screw(),
                   **{f'mount{i}':b for i,b in enumerate(fasteners)}).items():
    assembly.add(shape(p),name=name)
step = str(out/'mg996r-assembly.step')
assembly.export(step)
assert cq.importers.importStep(step).val().isValid()
plate.main()

def plot(ax,p,color,cut=None):
    obj = shape(p)
    if cut is not None:
        obj = obj.intersect(shape(box(0,cut+70,-70,160,140,100)))
    tri = f.cq_mesh(obj,.05).triangles
    if cut is not None:
        tri = tri[np.max(abs(tri[:,:,1]-cut),axis=1)<1e-5][:,:,[0,2]]
    else:
        tri = tri[:,:,:2]
    ax.add_collection(PolyCollection(tri,facecolors=color,edgecolors=color,linewidth=.18))
ink,blue,gold,green,red = '#344d61','#76a9bf','#ebb64d','#53ae98','#bb5262'
fig = plt.figure(figsize=(13,7),facecolor='#faf9f5')
def panel(rect,title,x,y):
    ax=fig.add_axes(rect,xlim=x,ylim=y,aspect='equal')
    ax.axis('off')
    ax.set_title(title,loc='left',weight='bold',color=ink)
    return ax
ax=panel([.02,.1,.46,.8],'01   Rear access  /  cover removed',(-60,60),(-60,60))
for p,col in [(top,'#d3dce0'),(motor,blue),(board,green),(usb,gold),(sensor,green),(power,'#ada5bb')]:
    plot(ax,p,col)
for bolt in fasteners:
    plot(ax,bolt,red)
for x,y,label in [(10,0,'MG996R'),(12,-26,'Teensy'),(-9,30,'CO₂'),(-34,0,'Power')]:
    ax.text(x,y,label,ha='center',va='center',fontsize=9)
for x,y in e.bolt_points():
    ax.add_patch(plt.Circle((x,y),1.4,color=ink))
ax=panel([.49,.52,.22,.37],'02   Ear screws',(-20,40),(-49,0))
for p,col in [(top,ink),(motor,blue),*( (b,red) for b in fasteners[1::2])]:
    plot(ax,p,col,5)
ax=panel([.73,.52,.25,.37],'03   Recessed cap',(-9,9),(-12,3))
for p,col in [(top,ink),(motor,blue),(body,gold),(screw,red),(cap,green)]:
    plot(ax,p,col,0)
ax=panel([.49,.12,.49,.32],'04   Micro USB to USB-C  /  glue at the inner shoulder',(-8,56),(-38,-4))
for p,col in [(top,ink),(board,green),(usb,gold)]:
    plot(ax,p,col,-26)
ax.text(5,-27,'18 mm setback from flat',fontsize=10)
fig.text(.5,.49,'Four M3 mounts                 0.8 mm seat above spline',color=ink)
fig.text(.04,.04,'MG996R   /   Provisional hardware envelopes     •     Verify ear spacing, spline, screws and adapter before printing',color=ink)
fig.savefig(out/'mg996r-fit.png',dpi=110)
plt.close(fig)

sweep = f.sample_drive_core_to_wing_clearance(
    dict(integral_body=body,drive_core=core,front_features=f.make_visible_foot_feature_components()['fused']),wing)
gap = min(sweep['drive-core-minimum'], sweep['features-minimum'], shape(cap).distance(wing))
assert gap >= .5
assert abs(shape(ret).distance(shape(top))-.45)<1e-5
(out/'mg996r-validation.txt').write_text(
    'Provisional MG996R fit study. Digital checks only.\n'
    'Six single watertight prints, STEP reimport valid, plate spacing checked.\n'
    'Four posts contacting ears, M3 x 10 envelopes, 2.8 pilots and 4.4 ear clearance.\n'
    'Head and spline end touch opposite faces of 0.80 land. Pilot floor clearance 0.60.\n'
    'Cap nominal line fit, 0.20 recessed. Flange gap 0.20, rear retainer gap 0.45.\n'
    'Three side vent paths clear. Adapter shoulder contacts pad. 20 mm wire allowance.\n'
    f'61 poses +/-15 degrees. Drive clearance >= {gap:.3f} mm. Body/wing overlap {sweep["integral-body-maximum-overlap"]:.6f} mm3.\n'
    'Measure actual hardware and test thread fit, printed spline strength, cap retention, sensor placement and response.\n',
    encoding='utf8', newline='\n')
