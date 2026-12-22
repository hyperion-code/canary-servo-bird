"""Retrofit the pre-rotation shell using two short remnants of the old guides."""
from pathlib import Path
import subprocess, tempfile
import cadquery as cq
import build_bambu_printable_set as plate
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import numpy as np

root=Path(__file__).resolve().parents[1]
out=root/'outputs/concepts'
with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'old.step'
    path.write_bytes(subprocess.check_output(['git','show','33bc853:outputs/concepts/mg996r-assembly.step'],cwd=root))
    old=cq.importers.importStep(str(path)).solids().vals()[0]
parts=cq.importers.importStep(str(out/'mg996r-assembly.step')).solids().vals()
new,back,motor,board,usb=parts[:5]
def box(x,y,z,w,l,h):
    return cq.Solid.makeBox(w,l,h,(x-w/2,y-l/2,z))
# Open the previous port through the pad to clear the measured casing.
# Register the collar to the original cylinder and print on its outer face.
face = -usb.BoundingBox().ymin
assert abs(usb.BoundingBox().ylen-24)<1e-6
opening=box(0,-63,-22.5,14,32,9)
old=old.cut(opening)
outer=cq.Workplane("XZ",origin=(0,-55,-18)).rect(20,15).extrude(face-55).edges("|Y").fillet(2.5).val()
collar=outer.cut(cq.Solid.makeCylinder(58,40,(0,0,-40))).cut(opening).clean()
assert collar.isValid() and len(collar.Solids())==1
assert collar.distance(old)<1e-6 and collar.intersect(old).Volume()<1e-6
for obj in (old,collar):
    assert abs(obj.distance(usb)-1.5)<1e-5
assert abs(collar.BoundingBox().ymin+face)<1e-5
# Dimensions in installed coordinates. The old rails were offset 1 mm left.
ys=(-36.4,-15.6)
base=box(-1,-26,-11.4,34.6,26.6,5)
for y in ys:
    old=old.cut(box(-1,y,-22,32,5.6,12.6))
    base=base.cut(box(-1,y,-10,31.6,3.2,4))
base=base.cut(box(-1,-26,-12,14,13,7))
guides=new.intersect(box(0,-31.4,-22,24,31.5,11.2))
assert len(guides.Solids())==2
for x in (-10.4,10.4):
    base=base.fuse(box(x,-42.9,-11.4,3,7.8,5))
carrier=base.fuse(*guides.Solids()).clean()
assert carrier.isValid() and len(carrier.Solids())==1
for item in [old,*parts[1:]]:
    assert carrier.intersect(item).Volume()<1e-6
for item in (board,usb,parts[6]):
    assert old.intersect(item).Volume()<1e-6
assert carrier.distance(old)<1e-6 and carrier.distance(board)<1e-6
for y in ys:
    stub=box(-1,y,-9.4,31,2.6,3)
    assert abs(stub.intersect(old).Volume()-stub.Volume())<1e-5
    assert abs(stub.distance(carrier)-.3)<1e-5
# Verify slot-down print export and installed STEP separately.
name='mg996r-teensy-retrofit'
cq.exporters.export(carrier,str(out/(name+'.step')))
assert cq.importers.importStep(str(out/(name+'.step'))).val().isValid()
cq.exporters.export(carrier.rotate((0,0,0),(0,1,0),180),str(out/(name+'.stl')))
ext='mg996r-usb-collar'
cq.exporters.export(collar,str(out/(ext+'.step')))
assert cq.importers.importStep(str(out/(ext+'.step'))).val().isValid()
cq.exporters.export(collar.rotate((0,0,0),(1,0,0),90),str(out/(ext+'.stl')))
plate.PARTS=(plate.Part(name+'.stl','Teensy slotted retrofit',(108,128)),
             plate.Part(ext+'.stl','USB adapter collar',(151,128)))
plate.OUTPUT=out/(name+'.3mf')
plate.main()

ink,teal,gold,red='#243e51','#218c81','#f0b446','#c45638'
fig=plt.figure(figsize=(13,6),facecolor='#faf9f5')
fig.text(.04,.91,'Canary   /   Inline Teensy retrofit',weight='bold',size=19,color=ink)
fig.text(.96,.91,'Ø116 shell    •    CAD fit study    /    mm',ha='right',color=ink)
def panel(x,w,title,xlim,ylim):
    fig.text(x,.78,title,weight='bold',color=ink,size=13)
    ax=fig.add_axes([x,.24,w,.49],aspect='equal',xlim=xlim,ylim=ylim)
    ax.axis('off')
    return ax
def draw(ax,obj,color,cut=None):
    if cut is not None:
        obj=obj.intersect(box(0,0,cut,150,150,100))
    for face in obj.Faces():
        if cut is not None and (abs(face.BoundingBox().zmin-cut)>1e-4 or abs(face.BoundingBox().zmax-cut)>1e-4):
            continue
        v,t=face.tessellate(.01,.08)
        if t:
            tri=np.array([a.toTuple() for a in v])[np.array(t)]
            ax.add_collection(PolyCollection(tri[:,:,:2],facecolors=color,edgecolors=color,lw=.2,antialiaseds=False))
ax=panel(.04,.24,'01   Connector alignment',(-30,30),(-77,-6))
draw(ax,old,ink,-18)
draw(ax,collar,teal,-18)
draw(ax,carrier,teal,-18)
draw(ax,board,'#92c9c1')
draw(ax,board,ink,-18)
draw(ax,usb,gold)
ax.axvline(0,color=red,ls='--',lw=1.2)
ax.text(1,-28,'Teensy',rotation=90,color=ink,va='center')
ax=panel(.32,.26,'02   Underside slots',(-21,19),(-49,-10))
draw(ax,carrier,teal,-8)
for y in ys:
    draw(ax,box(-1,y,-9.4,31,2.6,3),gold)
ax.text(-1,-26,'20.8 pitch',ha='center',va='center',rotation=90,color=ink)
ax=panel(.62,.345,'03   Section through the stubs',(-76,-10),(-27,6))
for obj,col in [(old,ink),(collar,teal),(carrier,teal),(board,'#92c9c1'),(usb,gold)]:
    draw(ax,obj.rotate((0,0,0),(0,0,1),-90).rotate((0,0,0),(1,0,0),-90),col,0)
for y in ys:
    ax.fill_between([y-1.3,y+1.3],-9.4,-6.4,color=gold)
    ax.annotate('3.0',xy=(y,-8),xytext=(y,0),ha='center',color=ink,arrowprops={'arrowstyle':'->','color':red})
ax.axhline(-18,color=red,ls='--',lw=1)
for x,note in [(.04,'Shared axis at x = 0, z = −18.\n24 mm reach   /   14 × 9 opening.'),(.32,'Gold shows the remaining rails.\nEach slot is 31.6 × 3.2 × 3.6 deep.'),(.62,'Trim to 3 mm above the inner face.\nCollar extends 16 mm beyond the old flat.')]:
    fig.text(x,.105,note,color=ink,size=10,linespacing=1.55)
fig.savefig(out/(name+'.png'),dpi=120)
