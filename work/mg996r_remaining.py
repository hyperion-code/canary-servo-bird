"""Remaining parts for the USB2 housing. No housing or material assignment."""
from itertools import product
from dataclasses import replace
import cadquery as cq
import enclosure_concept as e
import build_bambu_printable_set as pkg
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
out=pkg.SOURCE
e.D=replace(e.D,bottom_through_hole=3.4)
e.BOTTOM_R=42.95
e.bolt_points=lambda:list(product((-26,26),(-18,18)))
cover=e.make_bottom().val()
shell=cq.importers.importStep(str(out/'Canary-91-USB2.step')).val()
installed=cover.translate((0,0,-59.7))
assert cover.isValid() and len(cover.Solids())==1
assert installed.intersect(shell).Volume()<1e-5 and installed.distance(shell)<1e-5
for x,y in e.bolt_points():
    assert shell.intersect(cq.Solid.makeCylinder(1.424,10,(x,y,-57.5))).Volume()<1e-6
    assert shell.intersect(cq.Solid.makeCylinder(1.5,10,(x,y,-57.5))).Volume()>6
    assert cover.intersect(cq.Solid.makeCylinder(1.69,3,(x,y,0))).Volume()<1e-6
for a,b in [(e.make_bottom_fastener_cuts(),e.make_command_strip_guide_cuts()),(e.make_bottom_fastener_cuts(),e.make_wall_keyhole_cuts()),(e.make_wall_keyhole_cuts(),e.make_command_strip_guide_cuts())]:
    assert not a.intersect(b).solids().vals()
cq.exporters.export(cover,str(out/'Canary-91-Cover.step'))
cq.exporters.export(cover.rotate((0,0,0),(0,1,0),180),str(out/'Canary-91-Cover.stl'),tolerance=.015,angularTolerance=.055)
pkg.OUTPUT=out/'Canary-91-BedContact.3mf'
pkg.PARTS=tuple(pkg.Part(k+'.stl',n,xy) for k,n,xy in [
('Canary-91-BedFoot','Bird with bed-contact foot',(54,128)),('mg996r-wing','Free wing',(110,146)),
('mg996r-retainer','Wing retainer',(97,94)),('mg996r-cap','Screw cap',(121,94)),
('mg996r-pins-down-spacer','Teensy spacer',(109,72)),('Canary-91-Cover','Rear cover',(186,128))])
pkg.main()
fig,ax=plt.subplots(figsize=(11,6),facecolor='#f9f8f3')
ax.set(aspect='equal',xlim=(15,240),ylim=(55,191))
ax.axis('off')
for i,q in enumerate(pkg.PARTS):
    m=pkg.load_and_place(q)
    tri=m.triangles[m.face_normals[:,2]>.001]
    tri=tri[tri[:,:,2].mean(axis=1).argsort()]
    colors=['#dfa327','#f2bf36','#54737b','#54737b','#54737b','#699695']
    c=[colors[i] if i!=5 or z>2.19 else '#244b53' for z in tri[:,:,2].mean(axis=1)]
    ax.add_collection(PolyCollection(tri[:,:,:2],facecolors=c,edgecolors=c,lw=.2,antialiaseds=False))
    ax.text(q.plate_center_xy[0],m.bounds[0,1]-4,['Bird','Wing','Retainer','Cap','Spacer','Rear cover'][i],ha='center',va='top',color='#163e47',weight='bold')
ax.set_title('Canary    /    Remaining parts for the 91 mm housing',fontsize=17,color='#163e47')
fig.tight_layout()
fig.savefig(out/'Canary-91-BedContact.png',dpi=135)
# Render the side elevation from the actual packaged vertices, including the old plate.
import zipfile
import numpy as np
import xml.etree.ElementTree as ET
fig,axes=plt.subplots(2,1,figsize=(12,6.1),facecolor='#faf9f4')
for i,(ax,key) in enumerate(zip(axes,['Remaining','BedContact'])):
    with zipfile.ZipFile(out/('Canary-91-'+key+'.3mf')) as z:
        root=ET.fromstring(z.read('3D/3dmodel.model'))
    obj=root.find('.//{*}object')
    assert 'bird' in obj.attrib['name'].lower()
    vertices=np.array([[float(v.attrib[k]) for k in 'xyz'] for v in obj.findall('.//{*}vertex')])
    faces=np.array([[int(v.attrib[k]) for k in ['v1','v2','v3']] for v in obj.findall('.//{*}triangle')])
    xy=np.c_[vertices[:,1].max()-vertices[:,1],vertices[:,2]]
    if i:
        assert xy[xy[:,0]>86,1].min()<.001
        assert xy[xy[:,1]<.001,0].max()>88
    ax.set(aspect='equal',xlim=(-2,96),ylim=(-2,21))
    ax.axis('off')
    ax.axhspan(-2,0,color='#d4e0de')
    ax.axhline(0,color='#047d78',lw=2)
    col=['#536974','#e8a619'][i]
    ax.add_collection(PolyCollection(xy[faces],facecolors=col,edgecolors=col,lw=.22,antialiaseds=False))
    ax.text(0,18,['Previous plate    /    Foot suspended','Corrected plate    /    Foot on the bed'][i],fontsize=15,weight='bold',color='#173d45')
    ax.annotate(['Gap','Contact'][i],xy=(85,3 if not i else 0),xytext=(91,6),arrowprops=dict(arrowstyle='->',color='#01766e',lw=2),color='#01766e',ha='center',weight='bold')
fig.tight_layout()
fig.savefig(out/'Canary-91-Side.png',dpi=135)
