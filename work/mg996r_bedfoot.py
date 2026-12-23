"""Bed-contact foot revision from the actual pins-down assembly."""
from mg996r_render_mesh import *
import trimesh as tm
old,wing,cap,ret=p[10:14]
# Start from the original, without the extra rear rib. Model +Z points down in the 3MF.
x,y=5.5,7.5
nx,ny=-y/math.hypot(x,y),x/math.hypot(x,y)
outline=[(-5*nx,-5*ny),(x-4.5*nx,y-4.5*ny),(x+4.5*nx,y+4.5*ny),(5*nx,5*ny)]
bar=cq.Workplane('XY').polyline(outline).close().extrude(9.6).edges('|Z').fillet(.55).val()
extra=bar.fuse(cyl(x,y,0,4.5,9.6),cyl(0,0,0,6.7,9.6))
extra=extra.cut(cyl(0,0,-1,3.05,12)).cut(cyl(0,0,8.4,5.5,2))
cap=cap.translate((0,0,7.6))
body=old.fuse(extra).clean()
print(body.isValid(),len(body.Solids()),extra.Volume(),body.Volume()-old.Volume())
assert body.isValid() and len(body.Solids())==1
for q in [cap,wing,ret,p[3],cyl(0,0,-6.4,45.5,3).cut(cyl(0,0,-7,5.3,5))]:
    print('clearance',body.distance(q),body.intersect(q).Volume())
    assert body.intersect(q).Volume()<1e-5
assert abs(body.distance(ret)-.55)<1e-5
assert abs(body.distance(q)-.20)<1e-5
assert abs(body.distance(cap))<1e-5
assert body.intersect(cyl(0,0,-3.799,3.049,14)).Volume()<1e-6
assert body.intersect(cyl(0,0,-9,25,9)).cut(old).Volume()<1e-6
# Check all wing angles by separating the shoulder cylinder and blade in Z.
assert wing.cut(cyl(-.27,47.28,-1,4,12)).BoundingBox().zmin>9.79
assert extra.distance(cyl(-.27,47.28,-1,4,12))>28
assert body.intersect(cq.importers.importStep(str(out/'Canary-91-USB2.step')).val()).Volume()<1e-6
export('bedfoot',body)
cq.exporters.export(body,str(out/'Canary-91-BedFoot.step'))
stl=out/'Canary-91-BedFoot.stl'
cq.exporters.export(body.rotate((0,0,0),(0,1,0),180).translate((0,0,9.6)),str(stl),tolerance=.015,angularTolerance=.08)
mesh=tm.load_mesh(stl)
print(mesh.is_volume,mesh.body_count,mesh.volume,body.Volume())
assert mesh.is_volume and mesh.body_count==1 and abs(mesh.volume/body.Volume()-1)<.001
# Require the bed-contact face to run continuously from the boss into the body.
bed=mesh.triangles[mesh.triangles[:,:,2].max(axis=1)<.001]
assert any(f.Area()>2200 and f.BoundingBox().ymin<-6.6 and f.BoundingBox().zmin>9.599 for f in body.Faces())
print('Bed contact',tm.triangles.area(bed).sum())
