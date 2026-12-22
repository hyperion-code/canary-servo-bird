"""Render-only packaging studies. Run with CadQuery, then mg996r_studio.py in Blender."""
from pathlib import Path
from itertools import combinations,product
import math,tempfile
import cadquery as cq
out=Path(__file__).resolve().parents[1]/'outputs'/'concepts'
tmp=Path(tempfile.gettempdir())/'canary_diam_studio'
tmp.mkdir(exist_ok=True)
p=cq.importers.importStep(str(out/'mg996r-pins-down.step')).solids().vals()
assert len(p)==54
def box(x,y,z,w,l,h):
    return cq.Solid.makeBox(w,l,h,(x-w/2,y-l/2,z))
def cyl(x,y,z,r,h):
    return cq.Solid.makeCylinder(r,h,(x,y,z))
def export(key,obj):
    assert obj.isValid(),key
    cq.exporters.export(obj,str(tmp/(key+'.stl')),tolerance=.018,angularTolerance=.06)
for k,q in zip(['body','wing','cap','retainer','motor','spacer'],[p[10],p[11],p[12],p[13],p[3],p[9]]):
    export(k,q)
def turn(obj):
    return obj.rotate((0,-36,0),(0,-36,1),90).translate((1,63,0))
sensor,mount=map(turn,p[7:9])
export('sensor',sensor)
export('bracket',mount)
for i,q in enumerate(p[48:50]): export('screw'+str(i),turn(q))
for i,q in enumerate(p[16:20]): export('ear'+str(i),q)
if __name__=='__main__':
    for diam,n in [(92,4),(96,5),(104,6),(116,7)]:
        r=diam/2
        def save(name,obj): export(str(diam)+'_'+name,obj)
        face=math.sqrt(r*r-64)
        edge=face-24
        dy=math.sqrt(58**2-64)-face
        board,usb,chip=[q.translate((0,dy,0)) for q in p[4:7]]
        leads=box(0,-edge+n*1.27,-51,18,n*2.54,16)
        assert leads.distance(p[3])>.7
        posts=[cyl(x,y,-59.3,4,53).cut(cyl(x,y,-60,1.425,13)) for x,y in product([-.8660254*(r-9),.8660254*(r-9)],[-.5*(r-9),.5*(r-9)])]
        inside=[sensor,mount,board,chip,leads,p[3],*p[16:20]]
        for a,b in combinations(inside+[usb]+posts,2):
            assert a.intersect(b).Volume()<1e-5,(diam,a.Center(),b.Center())
        wall=cyl(0,0,-62,66,60).cut(cyl(0,0,-63,r-3.3,62))
        gap=min(wall.distance(q) for q in inside)
        print(diam,n,leads.distance(p[3]),gap,flush=True)
        assert gap>.5
        shell=cq.Workplane('XY',origin=(0,0,-61.7)).circle(r).extrude(58.3).edges('%CIRCLE').fillet(1).val()
        shell=shell.cut(cyl(0,0,-62,r-3.3,55.6)).cut(cyl(0,0,-8,5.3,6))
        shell=shell.cut(box(0,-face-2,-59.32,18,4,11)).cut(box(0,2-r,-58.32,14,10,9))
        for x in (-4,1,6):
            shell=shell.cut(box(x,r-2,-29,2.2,10,8))
            probe=box(x,(r+26)/2,-26,1.5,r-20,2)
            for item in inside+[shell,*posts]:
                assert item.intersect(probe).Volume()<1e-5
        for k,q in [('shell',shell),('posts',cq.Compound.makeCompound(posts)),('board',board),('usb',usb),('chip',chip),('lid',cyl(0,0,-61.7,r-3.55,2.2))]:
            save(k,q)
        save('pins',cq.Compound.makeCompound([cyl(x,-edge+(j+.5)*2.54,-53,.34,10.5 if j<n else 5) for x,j in product([-7.62,7.62],range(14))]))
