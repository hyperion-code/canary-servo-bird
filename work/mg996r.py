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
e.D = replace(e.D, enclosure_od=116, bottom_bolt_circle=49, diagonal_posts=True)
e.BOTTOM_R = R - e.D.wall - .25
f.D = replace(f.D, shaft_diameter=10, bearing_bore_diameter=10.6,
    short_peg_diameter=10, hidden_hub_diameter=10, integral_web_axis_width=10, integral_web_body_width=9,
    root_flange_diameter=11.5, root_flange_thickness=3.2,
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
    if v>=1e-6: print(label,shape(a).intersect(shape(b)).Center(),flush=True)
    assert v < 1e-6, (label,v)

def contact(a,b,label):
    clear(a,b,label)
    assert shape(a).distance(shape(b)) < 1e-6, label

# 40.7 x 19.7 x 42.9 family envelope. Ear and output datums provisional.
top = pin(0,0,deck,116,3).union(e.annulus(R,54.7,deck-floor,floor))
top = top.union(e.annulus(54.7,51.5,2,floor+2.4)).union(pin(0,0,-7.7,16,4))
major = 3.0
pilot = major - 0.15
top = top.cut(pin(0,0,-8,D.bearing_bore_diameter,8))
for x,y in e.bolt_points():
    top = top.union(pin(x,y,floor+2.4,7.4,48)).cut(pin(x,y,floor+2.3,pilot,11))
bottom = e.make_bottom().translate((0,0,floor))
case = box(10.35,0,-47.5,40.7,19.7,37)
ears = box(10.35,0,-20.7,54,19.7,3)
# Printed receiving pilots for provisional M3 thread-forming fasteners.
ear_clear = 4.4
assert pilot < major < ear_clear
fasteners = []
for x,y in product((-14.15,34.85),(-5,5)):
    ears = ears.cut(pin(x,y,-21,ear_clear,4))
    boss = pin(x,y,-17.7,7.2,14).cut(pin(x,y,-18,pilot,10))
    top = top.union(boss)
    fasteners.append(pin(x,y,-23.1,6,2.4).union(pin(x,y,-20.7,major,10)))
# Fixed glue lands and four independent flex fingers. The round beads
# intentionally intrude 0.10 per side into the nominal case envelope.
beads = []
for side in (-1,1):
    top = top.union(box(10.35,side*10.95,-29,13,1.8,24))
    for x in (-3,23.7):
        top = top.union(box(x,side*10.95,-30,8,1.6,25))
        beads.append(cq.Workplane("YZ",origin=(x-3,side*10.95,-28)).circle(1.2).extrude(6))
for x in (-10.9,31.6):
    top = top.union(box(x,0,-17.6,1.6,18,12))
spline = f.spline_prism(6,5.4,25,-8.6,4)
motor = case.union(ears).union(pin(0,0,-10.6,12,2)).union(spline)
motor = motor.cut(pin(0,0,-11.4,2.7,7))
screw = f.make_included_servo_screw()
# Full-width cap owns the last millimetre, overhanging the foot by 0.3 radial.
trim = pin(0,0,.8,11,2)
core = f.make_integral_drive_core(deck_face=deck+3).cut(trim)
cap = pin(0,0,.8,10.6,1).edges(">Z").fillet(.35).union(pin(0,0,-.6,6.1,1.4).edges('<Z').chamfer(.25))
# Same XY design curves as pivot.model. All three front surfaces share
# the bed. Relief is on the rear so the tail does not begin in mid-air.
from bird import p, soften
from pivot import axis
height = 9.6
hero = (cq.Workplane("XY").moveTo(*p(93.55,62.45))
        .threePointArc(p(106,50),p(118.45,62.45)).lineTo(*p(118.45,108.95135))
        .bezier([p(101.7,103.2),p(93.55,91.3),p(93.55,76.6)],includeCurrent=True)
        .close().extrude(height))
hero = soften(hero,(118.45,108.95135),2.72,height)
def relief(points,depth,radius):
    piece = cq.Workplane('XY').polyline([p(*xy) for xy in points]).close().extrude(depth)
    return soften(piece,points[1],radius,depth).faces('<Z').edges().chamfer(.34).translate((0,0,height-depth))
tail = relief([(111,74),(127.9,108.45),(109.1,101.1)],6,2)
beak = relief([(96,59.7),(88.5,65.7),(96,70)],7.6,1.08)
blank = hero.union(tail).union(beak).faces('>Z').edges().chamfer(.8)
blank = blank.cut(pin(*p(102.45,60.75),-1,3.64,height+2)).cut(axis(-1).circle(3.8).extrude(height+2))
blank = blank.faces('<Z').edges().chamfer(.34)
arch = f.with_active_free_wing({'body_shape':shape(blank).translate(tuple(f.BIRD_SHIFT))},
    f.make_larger_wing(body_height=height),source_label='+8%')
arch = f.with_integral_body_drive(arch,core)
body = arch['integral_body_shape'].cut(shape(trim)).clean()
wing = arch['wing_shape']
ret = f.make_free_wing_retainer()
# Radial port. Only the 7 mm high band is chord-cut.
angle = -90
def radial(part,deg=angle):
    return part.rotate((0,0,0),(0,0,1),deg)
face = math.sqrt(R**2-7**2)
pad = box(face-4,0,-22,4,14,8)
top = top.union(radial(pad)).cut(radial(box(face+2,0,-21.5,4,16,7)))
def nose(start,length,width,height):
    return cq.Workplane('YZ',origin=(start,0,-18)).slot2D(width,height).extrude(length)
top = top.cut(radial(nose(face-7,9,9.6,4)))
# Both receptacles share x=0, z=-18. Measure installed reach from PCB
# edge to USB-C face with the Micro-B male fully seated.
reach = 8.50
edge = face - reach
mid = edge - 35.56/2
board_z = -18 - 2.5/2 - 1.57
jack = radial(box(edge-2.5,0,-19.25,5,8,2.5))
board = radial(box(mid,0,board_z,35.56,17.78,1.57)).union(jack)
wires = radial(box(mid,0,board_z-20,35.56,21,20))
for sign in (-1,1):
    rail = box(mid,sign*10.4,board_z,31,2.6,-5-board_z)
    ledge = box(mid,sign*9.5,board_z+1.57,31,3,2)
    guide = radial(rail.union(ledge))
    top = top.union(guide)
# Neck is the installed plug envelope outside the Micro-B jack.
socket = radial(nose(face-6,6,9,3.4).union(box(face-6.75,0,-21,1.5,12,6)))
micro = radial(box(edge+(reach-7.5)/2,0,-19.25,reach-7.5,8,2.5))
usb = socket.union(micro)
plug = radial(box(face+7,0,-21.25,14,13,6.5))
contact(top,plug,'cable head flat')
contact(socket,plug,'flush port')
contact(micro,jack,'Micro-B mating plane')
for item in (jack,micro,socket,plug):
    center = shape(item).BoundingBox().center
    assert abs(center.x)<1e-6 and abs(center.z+18)<1e-6
assert abs(shape(socket).BoundingBox().ymin+face)<1e-6
assert edge-35.56-12.15>1
# SEN0678 V1.0 drawing: 32 x 22 x 1.6, two holes at 15 pitch.
# Inset scaled from artwork. M3 hole, connector and chip envelopes provisional.
sx,sy = -36.,5.
pcb_z = -29.
pcb = e.rounded_box(32,22,1.6,center=(sx,sy),z=pcb_z,radius=3.5)
sensor_bolts = []
sensor_x = sx-12.5
for y in (sy-7.5,sy+7.5):
    pcb = pcb.cut(pin(sensor_x,y,pcb_z-1,3.4,4))
    post = pin(sensor_x,y,pcb_z+1.6,6,22).cut(pin(sensor_x,y,pcb_z+1.5,pilot,9))
    top = top.union(post)
    sensor_bolts.append(pin(sensor_x,y,pcb_z-2,5.5,2).union(pin(sensor_x,y,pcb_z,major,8)))
chip = box(sx-1.7,sy,pcb_z-1.17,4,3,1.17)
sht = box(sensor_x,sy,pcb_z-1,1.5,1.5,1)
gravity = box(-22,sy,pcb_z-7,12,13,7)
sensor = pcb.union(chip).union(sht).union(gravity)
power = box(0,31,-28,18,20,10)
paths = []
for y in (sy-4,sy,sy+4):
    top = top.cut(box(-56,y,-37,12,2.2,8))
    paths.append(box(-48,y,-34.5,24,1.5,2))
contact(sensor,top,'PCB rests on posts')
for bolt in sensor_bolts:
    contact(bolt,sensor,'head bears on PCB')
    assert overlap(bolt,top)>0
    for path in paths:
        clear(path,bolt,'air to STCC4')

components = dict(shell=top,back=bottom,servo=motor,board=board,USB=usb,
                  sensor=sensor,power=power,leads=wires,bird=body,wing=wing,cap=cap,retainer=ret)
for (a,p),(b,q) in combinations(components.items(),2):
    clear(p,q,(a,b))
for path in paths:
    for name,p in components.items():
        clear(path,p,name)
for bolt in sensor_bolts:
    for name,p in components.items():
        if name not in ('shell','sensor'):
            clear(bolt,p,name)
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
for bead in beads:
    assert 0 < overlap(bead,case) < 1
    for name,p in components.items():
        if name not in ('servo','shell'):
            clear(bead,p,name)
    top = top.union(bead)
components['shell']=top
assert abs(overlap(top,motor)-sum(overlap(b,case) for b in beads))<1e-5
print('Fit checks passed',flush=True)

printed = dict(top=top,bottom=bottom,body=body,wing=wing,retainer=ret,cap=cap)
plate.PARTS = tuple(plate.Part('mg996r-'+k+'.stl',k,c) for k,c in
    zip(printed,[(65,65),(190,65),(43,185),(105,180),(143,180),(165,180)]))
plate.OUTPUT = out/'mg996r-inspection.3mf'
for name,p in printed.items():
    assert shape(p).isValid() and len(shape(p).Solids())==1,name
    part = shape(p)
    if name in ('body','wing','cap','top'):
        part = part.rotate((0,0,0),(0,1,0),180)
    cq.exporters.export(part,str(out/f'mg996r-{name}.stl'),tolerance=.015,angularTolerance=.1)
assembly = cq.Assembly()
for name,p in dict(components,center_screw=screw,wing_screw=f.make_free_wing_screw(),
                   **{f'mount{i}':b for i,b in enumerate(fasteners+sensor_bolts)}).items():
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
for bolt in fasteners+sensor_bolts:
    plot(ax,bolt,red)
for x,y,label in [(10,0,'MG996R'),(0,-mid,'Teensy'),(sx,sy,'CO₂'),(0,31,'Power')]:
    ax.text(x,y,label,ha='center',va='center',fontsize=9,rotation=90 if label=="Teensy" else 0)
for x,y in e.bolt_points():
    ax.add_patch(plt.Circle((x,y),1.4,color=ink))
ax=panel([.49,.52,.22,.37],'02   Ear screws',(-20,40),(-49,0))
for p,col in [(top,ink),(motor,blue),*( (b,red) for b in fasteners[1::2])]:
    plot(ax,p,col,5)
ax=panel([.73,.52,.25,.37],'03   Overlapping cap',(-9,9),(-12,3))
for p,col in [(top,ink),(motor,blue),(body,gold),(screw,red),(cap,green)]:
    plot(ax,p,col,0)
ax=panel([.49,.12,.49,.32],'04   Radial USB-C  /  common connector axis',(9,79),(-33,-7))
for p,col in [(top,ink),(board,green),(usb,gold),(plug,blue)]:
    plot(ax,radial(p,-angle),col,0)
ax.axhline(-18,color=red,ls='--',lw=1)
ax.text(39,-27,'8.5 mm installed reach',fontsize=9)
fig.text(.5,.49,'Four M3 mounts                 0.8 mm seat above spline',color=ink)
fig.text(.04,.04,'MG996R   /   Provisional hardware envelopes     •     Verify ear spacing, spline, screws and adapter before printing',color=ink)
fig.savefig(out/'mg996r-fit.png',dpi=110)
plt.close(fig)

sweep = f.sample_drive_core_to_wing_clearance(
    dict(integral_body=body,drive_core=core,front_features=cap),wing)
gap = min(sweep['drive-core-minimum'], sweep['features-minimum'], shape(cap).distance(wing))
assert gap >= .5
assert abs(shape(ret).distance(shape(top))-.45)<1e-5
(out/'mg996r-validation.txt').write_text(
    'Provisional MG996R fit study. Digital checks only.\n'
    'Six single watertight prints, STEP reimport valid, plate spacing checked.\n'
    'Body 9.60, tail 6.00 with R2 tip. Face down. Foot and shaft 10, support 10.6.\n'
    'M3 cover, sensor and servo pilots 2.85. Cover and retainer pass 3.4. Wing pilot remains 2.90.\n'
    'Four posts contacting ears, M3 x 10 envelopes, 2.85 pilots and 4.4 ear clearance.\n'
    'Head and spline end touch opposite faces of 0.80 land. Pilot floor clearance 0.60.\n'
    'Cap nominal line fit, 0.30 radial overhang. Flange gap 0.20, rear retainer gap 0.45.\n'
    'SEN0678 on two posts at 15 pitch. M3 x 8, 2.85 pilot and assumed 3.4 PCB clearance.\n'
    'Left vents to sensor face. USB-C at six oclock. Diagonal cover pattern.\n'
    'Three side vent paths clear. Adapter shoulder contacts pad. 20 mm wire allowance.\n'
    'Four spring beads with 0.10 nominal interference per side. No other motor overlap.\n'
    'Flush radial USB-C. 14 x 7 chord, 13 x 6.5 plug envelope clears. Rigid 8.5 mm installed reach.\n'
    f'USB axes x=0 z=-18. PCB edge y={-edge:.3f}. Clearance to cradle envelope {edge-35.56-12.15:.3f}. OD {2*R:.1f}.\n'
    f'61 poses +/-15 degrees. Drive clearance >= {gap:.3f} mm. Body/wing overlap {sweep["integral-body-maximum-overlap"]:.6f} mm3.\n'
    'Measure actual hardware and test thread fit, printed spline strength, cap retention, sensor placement and response.\n',
    encoding='utf8', newline='\n')
