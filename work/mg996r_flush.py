"""Servo-side web revision from the actual pins-down assembly."""
from mg996r_render_mesh import *
import trimesh as tm
old,wing,cap,ret=p[10:14]
# Extend only behind Z0, stopping flush with the moving flange.
x,y=5.5,7.5
nx,ny=-y/math.hypot(x,y),x/math.hypot(x,y)
outline=[(-5*nx,-5*ny),(x-4.5*nx,y-4.5*ny),(x+4.5*nx,y+4.5*ny),(5*nx,5*ny)]
bar=cq.Workplane('XY',origin=(0,0,-3.2)).polyline(outline).close().extrude(3.2).edges('|Z').fillet(.55).val()
extra=bar.fuse(cyl(x,y,-3.2,4.5,3.2)).cut(cyl(0,0,-4,5,5))
body=old.fuse(extra).clean()
print(body.isValid(),len(body.Solids()),extra.Volume(),body.Volume()-old.Volume())
assert body.isValid() and len(body.Solids())==1
for q in [cap,wing,ret,p[3],cyl(0,0,-6.4,45.5,3).cut(cyl(0,0,-7,5.3,5))]:
    print('clearance',body.distance(q),body.intersect(q).Volume())
    assert body.intersect(q).Volume()<1e-5
assert abs(body.distance(ret)-.55)<1e-5
assert abs(body.distance(q)-.20)<1e-5
assert extra.BoundingBox().zmax<1e-6
assert extra.distance(wing)>9
assert body.intersect(cyl(0,0,-9,5,20)).Volume()-old.intersect(cyl(0,0,-9,5,20)).Volume()<1e-5
export('flush',body)
cq.exporters.export(body,str(out/'mg996r-flush.step'))
stl=out/'mg996r-flush.stl'
cq.exporters.export(body.rotate((0,0,0),(0,1,0),180).translate((0,0,9.6)),str(stl),tolerance=.015,angularTolerance=.08)
mesh=tm.load_mesh(stl)
print(mesh.is_volume,mesh.body_count,mesh.volume,body.Volume())
assert mesh.is_volume and mesh.body_count==1 and abs(mesh.volume/body.Volume()-1)<.001
