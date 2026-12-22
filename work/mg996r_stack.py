"""Selectable pins-up or pins-down rear extension for the original 116 mm shell at 33bc853."""
from pathlib import Path
from itertools import product
import subprocess, tempfile, math
import cadquery as cq
import build_bambu_printable_set as plate

root=Path(__file__).resolve().parents[1]
out=root/'outputs/concepts'
with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'shell.step'
    path.write_bytes(subprocess.check_output(['git','show','33bc853:outputs/concepts/mg996r-assembly.step'],cwd=root))
    original=cq.importers.importStep(str(path)).solids().vals()
shell,back,motor=original[:3]
def box(x,y,z,w,l,h):
    return cq.Solid.makeBox(w,l,h,(x-w/2,y-l/2,z))
def pin(x,y,z,d,h):
    return cq.Solid.makeCylinder(d/2,h,(x,y,z))
def clear(a,b):
    v=a.intersect(b).Volume()
    assert v<1e-5,(v,a.Center(),b.Center())
def touch(a,b):
    clear(a,b)
    assert a.distance(b)<1e-5,(a.Center(),b.Center(),a.distance(b))
import sys
down='--pins-down' in sys.argv
rise=7.5 if down else 20
lead_height=16
front=-54.2
rear=front-rise
back=back.translate((0,0,-rise))
face=math.sqrt(58**2-8**2)
edge=face-24
mid=17.78-edge
# PCB front face sits on a 3.5 mm insulating bond stack behind servo.
axis=-(47.5+3.5+1.57+1.25) if down else -51.25
pcb=axis+1.25 if down else axis-1.25-1.57
ring=pin(0,0,rear,116,rise).cut(pin(0,0,rear-1,109.4,rise+2))
ring=ring.fuse(pin(0,0,rear+2.4,110,2).cut(pin(0,0,rear+2,103,3)))
bolts=[]
for x,y in product([-49/math.sqrt(2),49/math.sqrt(2)],repeat=2):
    boss=pin(x,y,rear+2.4,8,rise-2.4)
    # Tie the sleeves into the rim along their entire height.
    rib=box(x*1.07,y*1.07,rear+2.4,6,6,rise-2.4).intersect(pin(0,0,rear,115,rise))
    ring=ring.fuse(boss,rib).cut(pin(x,y,rear,3.4,rise+1))
    bolt=pin(x,y,rear+.1,6,.9).fuse(pin(x,y,rear+1,3,16 if down else 30))
    touch(bolt,back)
    clear(bolt,ring)
    assert bolt.intersect(shell).Volume()>0
    bolts.append(bolt)
# Side arms leave an open center for the components. The rails project
# inside the original shell, so the board can sit forward of the rim.
for side in (() if down else (-1,1)):
    arm=box(34*side,-16,front-3,46,13,3).intersect(pin(0,0,front-4,113,5))
    spine=box(12*side,mid,front-3,2.4,32,7.2)
    guide=box(10.4*side,mid,pcb,2.6,32,-50-pcb)
    ledge=box(9.6*side,mid,pcb+1.57,2.4,32,-50-pcb-1.57)
    ring=ring.fuse(arm,spine,guide,ledge).clean()
# Opening crosses the seam. File the rear rim or print the notched shell.
flat=box(0,-face-2,axis-5.5,18,4,11)
opening=box(0,-56,axis-4.5,14,12,9)
shell=shell.cut(flat).cut(opening).clean()
ring=ring.cut(flat).cut(opening).clean()
board=box(0,mid,pcb,17.78,35.56,1.57)
jack=box(0,2.5-edge,axis-1.25,8,5,2.5)
board=board.fuse(jack)
usb=box(0,12-face,axis-3,11,24,6)
extras={}
if down:
    underside=pcb+1.57
    chip_space=box(0,mid+2,pcb-3.5,14,24,3.5)
    # First nine positions retain I2C 18/19 and servo 23. 2.54 pitch.
    retained=7
    leads=box(0,-edge+retained*1.27,underside,18,retained*2.54,lead_height)
    pins=[pin(x,-edge+(i+.5)*2.54,underside,.65,8.5 if i<retained else 3)
          for x,i in product((-7.62,7.62),range(14))]
    bond=box(0,-4,underside,10,10,3.5)
    touch(bond,motor)
    touch(bond,board)
    for side in (-1,1):
        strip=box(side*7.62,mid,underside,2.54,35.56,2.54)
        clear(strip,bond)
        clear(strip,motor)
    for q in pins:
        clear(q,motor)
        clear(q,bond)
    spacer=box(0,-4,underside+.15,10,10,3.2)
    extras=dict(insulating_spacer=spacer)
    nine=box(0,-edge+9*1.27,underside,18,9*2.54,lead_height)
    assert nine.distance(motor)>.7
    assert leads.distance(motor)>5.8
    print('Nine positions clearance',nine.distance(motor))
    assert leads.distance(motor)>.7
    assert abs(chip_space.distance(back)-3.43)<1e-4
    print('Lead to motor',leads.distance(motor),'Chip to lid',chip_space.distance(back))
else:
    chip_space=box(0,mid+2,pcb+1.57,14,24,3.5)
    leads=box(0,mid,pcb-lead_height,21,35.56,lead_height)
    pins=[pin(x,mid+(i-6.5)*2.54,pcb-6,.65,6) for x,i in product((-7.62,7.62),range(14))]
touch(ring,shell)
clear(ring,back)
clear(ring,board) if down else touch(ring,board)
touch(usb,board)
assert abs(ring.distance(usb)-1.5)<1e-5
for p in (leads,chip_space,usb,board):
    for part in (back,shell,motor,*bolts):
        clear(p,part)
assert abs(shell.distance(usb)-1.5)<1e-5
if not down: assert abs(chip_space.distance(motor)-1.5)<1e-5
assert leads.distance(back)>1
clear(leads,ring)
clear(chip_space,ring)
print('Lid reserve',leads.distance(back),'PCB to servo',board.distance(motor),flush=True)
# Move the populated face toward the old opening. The two posts flank the
# sensitive area and the adhesive foot bears on the old flat interior.
def turn(p):
    return p.rotate((0,0,0),(1,0,0),180).rotate((0,0,0),(0,0,1),90).translate((-5,0,-60))
sensor=turn(original[5])
sensor_screws=[turn(p) for p in original[18:20]]
mount=box(0,-45.4,-9.4,23,12,3)
for side in (-1,1):
    x=side*7.5
    mount=mount.fuse(pin(x,-48.5,-31,6,23)).cut(pin(x,-48.5,-32,2.85,10))
mount=mount.clean()
touch(mount,shell)
touch(mount,sensor)
clear(sensor,shell)
for screw in sensor_screws:
    touch(screw,sensor)
    assert screw.intersect(mount).Volume()>0
    clear(screw,shell)
for item in [sensor,mount,*sensor_screws]:
    if down: clear(item,nine)
    for p in [motor,board,leads,chip_space,ring,usb,original[6],*original[14:18]]:
        clear(item,p)
# Air path through old hole, between screw posts, around side of existing guide.
paths=[box(0,-52,-19,6,16,2),box(0,-43,-27,6,3,10),box(0,-40,-28,6,7,2)]
for q in paths:
    for item in [shell,sensor,mount,*sensor_screws]:
        clear(q,item)
name='mg996r-pins-down' if down else 'mg996r-stack'
assembly=cq.Assembly()
items=dict(shell=shell,extension=ring,back=back,motor=motor,board=board,usb=usb,
           component_space=chip_space,sensor=sensor,sensor_mount=mount,power=original[6],**extras)
for key,p in items.items():
    assembly.add(p,name=key)
for i,p in enumerate([*original[8:18],*pins,*sensor_screws,*bolts]):
    assembly.add(p,name=f'part{i}')
step=str(out/(name+'.step'))
assembly.export(step)
assert cq.importers.importStep(step).val().isValid()
for key,p in [('ring',ring),('mount',mount),('notched-top',shell)]:
    assert p.isValid() and len(p.Solids())==1
    # Bed the ring on its continuous back rim. Support the arms in the slicer.
    printable=p if key=='ring' else p.rotate((0,0,0),(0,1,0),180)
    cq.exporters.export(printable,str(out/(name+'-'+key+'.stl')),tolerance=.015,angularTolerance=.1)
plate.PARTS=(plate.Part(name+'-ring.stl','Rear extension',(105,128)),plate.Part(name+'-mount.stl','Sensor mount',(195,128)))
if down:
    cq.exporters.export(spacer,str(out/(name+'-spacer.stl')))
    add=(plate.Part(name+'-spacer.stl','Insulating spacer',(193,165)),)
    plate.PARTS+=add
plate.OUTPUT=out/(name+'.3mf')
plate.main()
plate.PARTS=(plate.Part(name+'-ring.stl','Rear extension',(65,85)),
             plate.Part(name+'-notched-top.stl','Notched 116 mm shell',(190,85)),
             plate.Part(name+'-mount.stl','Sensor mount',(80,195)))
if down: plate.PARTS+=add
plate.OUTPUT=out/(name+'-with-shell.3mf')
plate.main()

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import numpy as np
ink,teal,gold,red,blue,light='#203e51','#177f74','#f4b43d','#c7523d','#78adcf','#d2dce0'
fig=plt.figure(figsize=(13,7),facecolor='#faf9f5')
fig.text(.04,.92,'Canary   /   Servo-mounted Teensy' if down else 'Canary   /   Pins-up rear extension',weight='bold',size=19,color=ink)
fig.text(.96,.92,'Ø116 retrofit    •    CAD study, dimensions in mm',ha='right',color=ink)
def panel(x,y,w,h,title,X,Y):
    ax=fig.add_axes([x,y,w,h],aspect='equal',xlim=X,ylim=Y)
    ax.set_title(title,loc='left',weight='bold',color=ink,pad=12)
    ax.axis('off')
    return ax
def draw(ax,p,col,cut=False):
    if cut:
        p=p.intersect(box(45,0,-100,90,160,120))
    v,t=p.tessellate(.04,.08)
    tri=np.array([pt.toTuple() for pt in v])[np.array(t)]
    if cut:
        tri=tri[np.max(abs(tri[:,:,0]),axis=1)<.0001][:,:,[1,2]]
        tri[:,:,1]*=-1
    else:
        tri=tri[:,:,:2]
        tri[:,:,0]*=-1
    ax.add_collection(PolyCollection(tri,facecolors=col,edgecolors=col,lw=.18,antialiaseds=False))
if down:
    ax=panel(.03,.16,.40,.66,'01    Header positions   /   USB end below',(-21,25),(-41,6))
    draw(ax,board,teal)
    draw(ax,usb,gold)
    draw(ax,spacer,blue)
    for q in pins:
        pt=q.Center()
        ax.add_patch(plt.Circle((-pt.x,pt.y),.87,color=gold if pt.y<mid else '#e6eaec',zorder=4))
    ax.axhline(mid,color=red,ls='--',lw=1.2)
    ax.text(0,-4,'Bond\npad',ha='center',va='center',color=ink,size=9)
    ax.text(10,-7,'7 short\n≤3 mm stubs',va='center',color=ink,size=10)
    ax.text(10,-25,'7 full length\nper row',va='center',color=ink,size=10)
    ax.text(0,-37,'USB',ha='center',color=ink,weight='bold')
else:
    ax=panel(.015,.14,.43,.69,'01    Open back   /   pins facing you',(-62,62),(-62,62))
    ax.add_patch(plt.Circle((0,0),57,color='#e9edec',zorder=0))
    for part,c in [(motor,blue),(sensor,'#a4d5c9'),(ring,ink),(board,teal),(usb,gold)]:
        draw(ax,part,c)
    for q in pins:
        pt=q.Center()
        ax.add_patch(plt.Circle((-pt.x,pt.y),.91,color=gold,zorder=4))
    for q in bolts:
        pt=q.Center()
        ax.add_patch(plt.Circle((-pt.x,pt.y),1.7,color='#faf9f5',zorder=4))
    ax.text(0,mid,'Teensy',rotation=90,color='white',va='center',ha='center',size=9)
    ax.text(-20,0,'Servo',ha='center',color=ink)
    ax.text(0,-46,'USB-C',rotation=90,ha='center',va='center',size=8,color=ink)
ax=panel(.46,.18,.51,.64,'02    Center section   /   back plate above',(-72,65),(-1,83))
for part,c in [(shell,light),(back,light),(motor,blue),(ring,ink),(mount,teal),(sensor,teal),(usb,gold),(board,teal)]:
    draw(ax,part,c,True)
draw(ax,chip_space,'#98cfc1',True)
if down:
    draw(ax,spacer,red,True)
    ax.annotate('3.5 mm with adhesive',xy=(-4,49),xytext=(11,41),color=red,fontsize=9,arrowprops=dict(arrowstyle='->',color=red))
    ax.fill_between([-edge,mid],35,51,color=gold,alpha=.25)
    ax.text(-24,43,'16 mm\nleads',ha='center',va='center',size=9,color=ink)
else:
    ax.annotate('1.5 mm gap',xy=(-3,48.25),xytext=(14,41),color=red,fontsize=9,arrowprops=dict(arrowstyle='->',color=red))
    ax.fill_between([-edge,35.56-edge],-pcb,lead_height-pcb,color=gold,alpha=.18)
    ax.text(mid,62,'16 mm\nlead space',ha='center',va='center',size=9,color=ink)
ax.text(0,30,'MG996R',ha='center',size=9,color=ink)
ax.text(-46,65,'USB-C',ha='center',color=ink,size=9)
ax.text(-33,39,'CO₂ board',ha='center',color=ink,size=9)
ax.plot([-65,-43,-43,-38],[18,18,27,27],color=red,lw=2)
ax.annotate('',(-38,30),(-38,26),arrowprops=dict(arrowstyle='->',color=red,lw=2))
ax.text(-64,11,'Old USB opening',color=red,size=9)
ax.annotate('',(41,-rear),(41,54.2),arrowprops=dict(arrowstyle='<->',color=ink))
ax.text(38,58 if down else 64,f'+{rise} mm',ha='right',color=ink,weight='bold')
ax.axhline(54.2,xmin=.1,xmax=.94,ls='--',lw=.75,color=ink)
ax.text(21,26,'Original shell',color=ink,size=9)
fig.text(.04,.065,'Seven positions require reassigned I²C. Keep nine for pins 18 and 19.   •   Check header height and underside pads before bonding.' if down else 'Rear rim needs a USB notch. Original lid and rails retained.   •   Confirm lead bends, header orientation and sensor response on hardware.',color=ink,size=11)
fig.savefig(out/(name+'.png'),dpi=118)
