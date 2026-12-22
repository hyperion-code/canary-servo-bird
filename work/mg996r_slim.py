"""Ø91 depth study. Keep the rear plate integral for envelope checks only."""
from mg996r_render_mesh import *

face=math.sqrt(45.5**2-64)
edge=face-24
board,usb,chip=[q.translate((0,math.sqrt(58**2-64)-face,0)) for q in p[4:7]]
export('91_usb',usb)
leads=box(0,-edge+5.08,-51,18,10.16,16)
parts=[board,chip,usb,leads,p[3],p[9],*p[16:20]]
# Flip the inherited screws across the PCB midplane so heads bear on the rear.
def screw(q):
    return turn(q.rotate((0,-48.5,-31.8),(1,-48.5,-31.8),180))
parts.extend(q.translate((-2.5,-2.5,0)) for q in [sensor,mount,screw(p[48]),screw(p[49])])
posts=[cyl(x,y,-57.5,3.7,51.1).cut(cyl(x,y,-58,1.425,12)) for x,y in product([-26,26],[-18,18])]
for a,b in combinations(parts+posts,2):
    # The two thread-forming screws intentionally engage the bracket pilots.
    overlap=a.intersect(b).Volume()
    if a is parts[11] and b in parts[12:]:
        assert abs(overlap-math.pi*(1.5**2-1.425**2)*6.4)<1e-4
    else:
        assert overlap<1e-5,(a.Center(),b.Center())
print('lead gap',leads.distance(p[3]))

def drum(r,bottom,top,rounding):
    return cq.Workplane('XY',origin=(0,0,bottom)).circle(r).extrude(top-bottom).edges('<Z').fillet(rounding)
for slim,depth in [(False,58.3),(True,56.3),(False,56.3)]:
    name='slim' if slim else 'straight'
    if not slim and depth==56.3: name='compact'
    rear=-3.4-depth
    radius=42.8 if slim else 45.5
    outer=drum(radius,rear,-9 if slim else -3.4,12 if slim else 1).edges('>Z').fillet(1).val()
    if slim:
        lip=drum(45.5,-10.5,-3.4,1.2).edges('>Z').fillet(1.5).val()
        foot=cq.Workplane(obj=box(0,11-face,rear,18,22,12.5)).edges('|Y').fillet(1.5).val()
        outer=outer.fuse(lip,foot)
    inner=drum(radius-2.3,rear+2.2,-6.4,9.7 if slim else .5).val()
    shell=outer.cut(inner).cut(cyl(0,0,-8,5.3,6))
    shell=shell.cut(box(0,-face-2,-59.32,18,4,11)).cut(box(0,12-face,-58.32,14,26,9))
    for x in (-6,-1,4):
        shell=shell.cut(box(x,42,-29,2.2,12,8))
        probe=box(x,38,-26,1.5,24,2)
        for item in parts+[shell,*posts]:
            assert item.intersect(probe).Volume()<1e-5
    for i,q in enumerate(parts):
        v=shell.intersect(q).Volume()
        print(name,i,round(v,3),round(shell.distance(q),3))
        assert v<1e-5
    assert len(shell.Solids())==1
    export(name,shell)
    import trimesh
    mesh=trimesh.load_mesh(tmp/(name+'.stl'))
    assert mesh.is_volume and mesh.body_count==1
    assert abs(mesh.volume/shell.Volume()-1)<.002
