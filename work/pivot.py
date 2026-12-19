from bird import *
import os
from math import sqrt
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

H=11.2
X,Y=p(107.075,75.6)
O=(X,Y,0)
Z=(X,Y,1)
def axis(z):
    return cq.Workplane("XY",origin=(X,Y,z))

def turned(profile):
    return cq.Workplane("XZ",origin=O).polyline(profile).close().revolve(360,(0,0),(0,1))

def spine(a):
    return a.val().Solids()[0]

def model():
    # Profile and tip radii match the earlier fixed version.
    hero=(cq.Workplane("XY")
        .moveTo(*p(93.55,62.45))
        .threePointArc(p(106.0,50),p(118.45,62.45))
        .lineTo(*p(118.45,108.95135))
        .bezier([p(101.7,103.2),p(93.55,91.3),p(93.55,76.6)],includeCurrent=True)
        .close().extrude(H))
    hero=soften(hero,(118.45,108.95135),2.72,H)
    hero=hero.faces(">Z").edges().fillet(2.25)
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
    eye=(cq.Workplane('XY').center(*p(102.45,60.75)).circle(1.82).extrude(H+1))
    body=body.cut(eye)
    body=closest(body,(*p(102.45,60.75),H)).fillet(0.42)
    body=body.faces("<Z").edges().chamfer(0.34)
    # Hidden bayonet joint. Upper entry slot admits a single tab only at 180 degrees.
    # Back countersink slopes one mm inward per mm of height.
    cutout=turned([(0,-1),(6.55,-1),(6.55,0),(6.20,.35),(6.20,1.35),
                   (3.80,3.75),(3.80,H-.55),(4.35,H),(4.35,H+1),(0,H+1)])
    key=axis(-1).center(0,3.05).rect(5.4,6.10).extrude(H+2).edges('|Z').fillet(.55)
    body=body.cut(cutout.union(key))

    # Printed face down with a 45 degree lead-in and rounded shoulder.
    W=4.8
    wing=(cq.Workplane("XY")
        .moveTo(*p(97.8,75.6))
        .threePointArc(p(107.075,66.325),p(116.35,75.6))
        .lineTo(*p(116.35,105.52))
        .bezier([p(103.25,99.6),p(97.8,90.8),p(97.8,75.6)],includeCurrent=True)
        .close().extrude(W))
    wing=soften(wing,(116.35,105.52),2.68,W)
    wing=wing.faces(">Z").edges().chamfer(1.25)
    wing=closest(wing,(p(116.35,80)[0],Y-12,W-1.25)).fillet(2.15)
    wing=wing.faces("<Z").edges().fillet(.72)
    wing=wing.translate((0,0,H+.6))
    boss=axis(H).circle(9.55).extrude(.82)
    stem=axis(.45).circle(3.5).extrude(11.0)
    # Cam surface stays 0.45 mm below the 45 degree rear seat in the resting position.
    flare=turned([(0,.45),(5.75,.45),(5.75,1.35),(3.5,3.60),(0,3.6)])
    mask=axis(0).center(0,-3.0).rect(4.60,6.0).extrude(5)
    lug=flare.intersect(mask)
    peg=stem.union(lug).union(boss)
    peg=peg.faces('<Z').edges().chamfer(.20)
    peg=closest(peg,(X+3.50,Y,H)).fillet(.44)
    wing=wing.union(peg)
    for b in [body,wing]:
        assert len(b.val().Solids())==1 and b.val().isValid()
    return spine(body),spine(wing)

def store_stl(s,f,n,euler):
    s.exportStl(str(f),tolerance=0.007,angularTolerance=0.075,relative=False)
    m=tm.load_mesh(f)
    print(f.name,m,m.extents,m.volume,m.euler_number,m.body_count,m.is_volume, 'min z',m.bounds[0,2])
    assert m.is_volume and m.body_count==n and m.euler_number==euler
    assert abs(m.volume/s.Volume()-1)<0.0006
    return m

def turn(w,deg):
    return w.rotate(O,Z,deg)

def layout(s,cx):
    bb=s.BoundingBox()
    return s.translate((cx-(bb.xmin+bb.xmax)/2,-(bb.ymin+bb.ymax)/2,-bb.zmin))

def pair(a,b):
    return cq.Compound.makeCompound([a,b])

if __name__=='__main__':
    b,w=model()
    for v in b,w: summarize(v)
    # build plate: back of bird on bed, front of wing on bed
    a=layout(b,-17.7)
    c=layout(w.rotate((0,0,0),(0,1,0),180),30.6)
    dst=OUT if 'release' in sys.argv else DIR
    store_stl(a,DIR/'body.stl',1,-2)
    store_stl(c,DIR/'wing.stl',1,2)
    store_stl(pair(a,c),dst/'Canary - Print Both.stl',2,0)
    for name,deg in [('folded',0),('open',65),('keyed',180)]:
        store_stl(pair(b,turn(w,deg)),DIR/(name+'.stl'),2,0)
    print('Interference (mm3)')
    for angle in [0,65,180]:
        print(angle, b.intersect(turn(w,angle)).Volume())
    if 'release' in sys.argv:
        assembly=cq.Assembly(name='Canary')
        gold=cq.Color(1,.84,.015)
        assembly.add(b,name='Body',color=gold)
        assembly.add(w,name='Pivot wing',color=gold)
        assembly.export(str(OUT/'Canary - Assembled.step'))
