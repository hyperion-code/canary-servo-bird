"""Open-backed 91 mm housing. Run after the pins-down study."""
from mg996r_slim import *
# Keep rear lip clear for a future 2.2 mm cover. Face prints on bed.
top=drum(45.5,-59.7,-3.4,.6).edges('>Z').fillet(.8).val()
top=top.cut(cyl(0,0,-61,43.2,54.6))
top=top.fuse(cyl(0,0,-7.7,8,1.5)).cut(cyl(0,0,-9,5.3,7))
seat=cyl(0,0,-57.5,43.3,2).cut(cyl(0,0,-58,41,4))
top=top.fuse(seat,*posts,parts[11])
# Closed port at the existing adapter datum. Preserve the rear rim.
z=usb.Center().z
def window(w,h,cy,length,r):
    return cq.Workplane(obj=box(0,cy,z-h/2,w,length,h)).edges('|Y').fillet(r).val()
top=top.cut(window(16,8.2,-face-2,4,1)).cut(window(11.8,6.8,12-face,26,.4))
assert z+3.4 < -50 and abs(z+53.82)<.001
assert abs(z-3.4+59.7-2.48)<.001
assert top.intersect(usb.translate((0,-3,0))).Volume()<1e-6
for x in (-6,-1,4):
    top=top.cut(box(x,42,-29,2.2,12,8))
    assert top.intersect(box(x,38,-26,1.5,24,2)).Volume()<1e-5
for x,y in product((-14.15,34.85),(-5,5)):
    top=top.fuse(cyl(x,y,-17.7,3.6,11.5)).cut(cyl(x,y,-18,1.425,10))
beads=[]
for side in (-1,1):
    top=top.fuse(box(10.35,side*10.95,-29,13,1.8,23))
    for x in (-3,23.7):
        top=top.fuse(box(x,side*10.95,-30,8,1.6,24))
        beads.append(cq.Workplane('YZ',origin=(x-3,side*10.95,-28)).circle(1.2).extrude(6).val())
for x in (-10.9,31.6):
    top=top.fuse(box(x,0,-17.6,1.6,11.8,11.5))
top=top.clean()
for i,q in enumerate(parts):
    if i==11: continue
    v=top.intersect(q).Volume()
    print('part',i,round(v,4),round(top.distance(q),3))
    if i in (6,7,8,9,12,13):
        assert 0<v<8
    else: assert v<1e-5
for q in beads:
    assert 0<q.intersect(p[3]).Volume()<1
top=top.fuse(*beads).clean()
assert abs(top.intersect(p[3]).Volume()-sum(b.intersect(p[3]).Volume() for b in beads))<1e-5
assert len(top.Solids())==1 and top.isValid()
bird=cq.importers.importStep(str(out/'mg996r-flush.step')).val()
assert abs(bird.distance(top)-.2)<1e-5
assert abs(usb.distance(top)-.4)<1e-4
export('base91usb',top)
old=cq.importers.importStep(str(out/'Canary-91-BaseOnly.step')).val()
assert old.cut(top).Volume()<1e-5
export('base91',old)
name='Canary-91-USB2'
cq.exporters.export(top,str(out/(name+'.step')))
stl=out/(name+'.stl')
bed=top.rotate((0,0,0),(0,1,0),180).translate((0,0,-3.4))
cq.exporters.export(bed,str(stl),tolerance=.015,angularTolerance=.055)
m=trimesh.load_mesh(stl)
print(m.bounds,m.volume,m.is_volume,m.body_count)
assert m.is_volume and m.body_count==1 and abs(m.volume/top.Volume()-1)<.001
assert abs(m.bounds[0,2])<.001 and abs(m.extents[2]-56.3)<.001
