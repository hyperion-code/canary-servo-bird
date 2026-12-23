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
pkg.OUTPUT=out/'Canary-91-Remaining.3mf'
pkg.PARTS=tuple(pkg.Part(k+'.stl',n,xy) for k,n,xy in [
('mg996r-flush','Reinforced bird',(54,128)),('mg996r-wing','Free wing',(110,146)),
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
fig.savefig(out/'Canary-91-Remaining.png',dpi=135)
