"""Face-down web revision from the actual pins-down assembly."""
from mg996r_render_mesh import *
import trimesh as tm
old,wing,cap,ret=p[10:14]
# Rebuild the full tapered bridge into the body, filling its edge chamfer.
x,y=5.5,7.5
nx,ny=-y/math.hypot(x,y),x/math.hypot(x,y)
outline=[(-5*nx,-5*ny),(x-4.5*nx,y-4.5*ny),(x+4.5*nx,y+4.5*ny),(5*nx,5*ny)]
bar=cq.Workplane('XY',origin=(0,0,1.8)).polyline(outline).close().extrude(7.8).edges('|Z').fillet(.55).val()
extra=bar.fuse(cyl(x,y,1.8,4.5,7.8)).cut(cyl(0,0,1,5.5,10))
body=old.fuse(extra).clean()
print(body.isValid(),len(body.Solids()),extra.Volume(),body.Volume()-old.Volume())
assert body.isValid() and len(body.Solids())==1
for q in [cap,wing,ret,p[3],cyl(0,0,-6.4,45.5,3).cut(cyl(0,0,-7,5.3,5))]:
    print('clearance',body.distance(q),body.intersect(q).Volume())
    assert body.intersect(q).Volume()<1e-5
assert abs(body.distance(ret)-.55)<1e-5
# The entire wing stays at or above 9.8 outside the shoulder shaft.
assert extra.distance(cap)>.19
assert wing.cut(cyl(-.27,47.28,-1,4,12)).BoundingBox().zmin>9.79
assert math.hypot(-.27-x,47.28-y)>4+5
assert body.Faces()
assert max(f.Area() for f in body.Faces() if f.BoundingBox().zmin>9.599)>2220
export('flush',body)
cq.exporters.export(body,str(out/'mg996r-flush.step'))
stl=out/'mg996r-flush.stl'
cq.exporters.export(body.rotate((0,0,0),(0,1,0),180).translate((0,0,9.6)),str(stl),tolerance=.015,angularTolerance=.08)
mesh=tm.load_mesh(stl)
print(mesh.is_volume,mesh.body_count,mesh.volume,body.Volume())
assert mesh.is_volume and mesh.body_count==1 and abs(mesh.volume/body.Volume()-1)<.001
