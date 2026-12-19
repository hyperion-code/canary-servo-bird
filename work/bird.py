"""Make a single support-free relief from the side profile of a small canary."""
from pathlib import Path
import cadquery as cq
import numpy as np
import trimesh as tm
import sys

DIR=Path(__file__).resolve().parent
OUT=DIR.parent/'outputs'
S=80.0/58.07945
def p(x,y):
    return ((x-108)*S,(79-y)*S)

def closest(shape, pt):
    return shape.edges(cq.selectors.NearestToPointSelector(pt))

def soften(shape, pt, r, height):
    return closest(shape,(*p(*pt),height/2)).fillet(r)

def part():
    H=11.2
    hero=(cq.Workplane("XY")
        .moveTo(*p(93.55,62.45))
        .threePointArc(p(106.0,50),p(118.45,62.45))
        .lineTo(*p(118.45,108.95))
        .bezier([p(101.7,103.2),p(93.55,91.3),p(93.55,76.6)],includeCurrent=True)
        .close().extrude(H))
    hero=soften(hero,(118.45,108.95),2.72,H)
    hero=hero.faces(">Z").edges().fillet(2.25)
    # Keep the tips blunt enough for a 0.4 mm nozzle.
    tailH=5.6
    tail=(cq.Workplane('XY').polyline([p(111.0,74),p(127.9,108.45),p(109.1,101.1)])
          .close().extrude(tailH))
    tail=soften(tail,(127.9,108.45),1.35,tailH)
    tail=tail.faces(">Z").edges().fillet(1.23)
    beakH=7.6
    beak=(cq.Workplane('XY').polyline([p(96,59.7),p(88.5,65.7),p(96,70)])
          .close().extrude(beakH))
    beak=soften(beak,(88.5,65.7),1.08,beakH)
    beak=beak.faces(">Z").edges().fillet(0.98)
    body=hero.union(beak).union(tail)
    # Gentle radius around a folded teardrop wing.
    wingH=16.0
    wing=(cq.Workplane("XY")
        .moveTo(*p(97.8,75.6))
        .threePointArc(p(107.075,66.325),p(116.35,75.6))
        .lineTo(*p(116.35,105.52))
        .bezier([p(103.25,99.6),p(97.8,90.8),p(97.8,75.6)],includeCurrent=True)
        .close().extrude(wingH))
    wing=soften(wing,(116.35,105.52),2.68,wingH)
    wing=wing.faces(">Z").edges().fillet(2.28)
    body=body.union(wing)
    # Slight bevels keep the eye open and break the contact perimeter.
    eye=(cq.Workplane('XY').center(*p(102.45,60.75)).circle(1.82).extrude(H+1))
    body=body.cut(eye)
    body=closest(body,(*p(102.45,60.75),H)).fillet(0.42)
    body=body.faces("<Z").edges().chamfer(0.34)
    return body.val()

def summarize(b):
    box=b.BoundingBox()
    print("BRep", b.isValid(),len(b.Solids()),len(b.Faces()),'volume',b.Volume(), 'box',box.xlen,box.ylen,box.zlen)
    print("tips",box.xmin/S+108,box.xmax/S+108,79-box.ymin/S,79-box.ymax/S)
    assert len(b.Solids())==1 and b.isValid()
    return box

if __name__=='__main__':
    b=part()
    box=summarize(b)
    b=b.translate((-(box.xmin+box.xmax)/2,-(box.ymin+box.ymax)/2,0)).scale(80/box.ylen)
    box=summarize(b)
    slug='Canary'
    path=OUT if 'release' in sys.argv else DIR
    b.exportStl(str(path/(slug+'.stl')),tolerance=0.007,angularTolerance=0.075,relative=False)
    m=tm.load_mesh(path/(slug+'.stl'))
    print(m,m.extents,m.volume,m.euler_number,m.body_count,m.is_volume,'min triangle area', m.area_faces.min())
    if 'release' in sys.argv:
        assert m.is_volume and m.body_count==1 and m.euler_number==0
        assert abs(m.volume/b.Volume()-1)<0.0006
        cq.exporters.export(b,path.joinpath(slug+'.step').as_posix())
