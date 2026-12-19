from pivot import *
from shapely.geometry import Polygon
from shapely import set_precision
from functools import reduce
import operator
import manifold3d as md

def get_solid(m):
    m3=md.Manifold(md.Mesh(np.array(m.vertices,dtype='float32'),np.array(m.faces,dtype='uint32')))
    assert m3.status()==md.Error.NoError
    return m3

def section(m,z):
    cut=m.section(plane_origin=(0,0,z),plane_normal=(0,0,1))
    rings=[Polygon(p[:,:2]) for p in cut.discrete]
    poly=reduce(operator.xor,rings)
    assert poly.is_valid and poly.geom_type=='Polygon',(z,poly.geom_type)
    return set_precision(poly,0.0001).simplify(.00025)

for name in ['body','wing']:
    m=tm.load_mesh(DIR/(name+'.stl'))
    for dz in [.2,.24]:
        prev=None
        incs=[]
        for z in np.arange(.1,m.bounds[1,2],dz):
            poly=section(m,z)
            if prev is not None:
                incs.append(poly.difference(prev.buffer(dz+.012)).area)
            prev=poly
        print(name,dz,len(incs)+1,'connected layers. Overhang outside 45deg offset plus 12um:',round(max(incs),4),'mm2')

m=tm.load_mesh(DIR/'folded.stl')
body,wing=sorted(m.split(),key=lambda g:-g.volume)
B=get_solid(body)
W=get_solid(wing).translate((-X,-Y,0))
def shifted(deg,z):
    return W.rotate((0,0,deg)).translate((X,Y,z))

for deg in range(0,360,5):
    assert (B ^ shifted(deg,0)).volume()<1e-5,deg
print("Free motion at 72 angles.")
for h in np.linspace(.05,11.5,48):
    assert (B ^ shifted(180,h)).volume()<1e-5,h
print("Entry through aligned keyway passes in 48 steps.")
for a in [-90,0,45,90,120,150,170,180]:
    print(a,'pull-out obstruction at 1.5mm lift (mm3)',round((B ^ shifted(a,1.5)).volume(),4))
print('Vertical engagement test:')
for z in [0,.25,.4,.44,.46,.55,1,2,3,4]:
    print(z,round((B ^ shifted(0,z)).volume(),5))
