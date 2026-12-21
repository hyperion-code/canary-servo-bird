"""Compare actual plate orientations to the previous published mesh."""
from pathlib import Path
import subprocess, io
import numpy as np
import trimesh as tm
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import cadquery as cq

root=Path(__file__).resolve().parents[1]
out=root/'outputs/concepts'
old=tm.load_mesh(io.BytesIO(subprocess.check_output(['git','show','10ce28c:outputs/concepts/mg996r-body.stl'],cwd=root)),file_type='stl')
new=tm.load_mesh(out/'mg996r-body.stl')
parts=cq.importers.importStep(str(out/'mg996r-assembly.step')).solids().vals()
shell,body,wing,ret=map(parts.__getitem__,[0,8,9,11])
def cylinders(part,d):
    return [f for f in part.Faces() if f.geomType()=='CYLINDER' and abs(f._geomAdaptor().Radius()*2-d)<1e-5]
assert len(cylinders(shell,2.85))==10
assert cylinders(wing,2.9) and cylinders(ret,3.4) and cylinders(body,7.6)
assert abs(body.distance(ret)-.55)<1e-5 and wing.distance(ret)<1e-5
assert body.distance(wing) > .15  # closest at shoulder fillet
ink,green,gold='#203e51','#138879','#f4bc32'
fig=plt.figure(figsize=(12,6),facecolor='#faf9f5')
fig.text(.045,.91,'Canary   /   Print revision',size=20,color=ink,weight='bold')
fig.text(.955,.91,'Body and tail    •    STL sections in mm',ha='right',color=ink)
for i,m in enumerate([old,new]):
    m.apply_translation((0,0,-m.bounds[0,2]))
    if i: m.apply_transform(np.diag([-1,1,1,1]))
    tri=m.triangles
    bed=tri[tri[:,:,2].max(axis=1)<.001]
    area=tm.triangles.area(bed).sum()
    print('Contact',area,'mm2. Volume',m.volume)
    if i:
        assert bed[:,:,0].max()>21 and area>1500
    ax=fig.add_axes([.04+i*.21,.155,.195,.66],aspect='equal',xlim=(-30,30),ylim=(-12,86))
    ax.axis('off')
    ax.set_title(['Previous','Face down'][i],color=ink,weight='bold')
    for triangles,color in [(tri,'#d9e1df'),(bed,green)]:
        ax.add_collection(PolyCollection(triangles[:,:,:2],facecolors=color,edgecolors=color,lw=.15,antialiaseds=False))
    ax.axhline(10,color=ink,ls='--',lw=1)
    ax.text(0,-10,f'{area:.0f} mm² on bed',ha='center',color=ink)
    ax=fig.add_axes([.49,.525-i*.33,.465,.255],aspect='equal',xlim=(-12,30),ylim=(-1,22))
    ax.axis('off')
    ax.set_title(['Before    /    8.6 mm above bed','Revised    /    tail starts on bed'][i],color=ink,weight='bold',loc='left')
    cut=m.section([0,1,0],[0,10,0])
    for line in cut.entities:
        loop=line.discrete(cut.vertices)
        ax.fill(loop[:,0],loop[:,2],color=gold if i else '#97abb2')
    ax.axhline(0,color=ink,lw=2)
    ax.text(7,[14,4][i],['11.2','9.6'][i],ha='center',color=ink,weight='bold')
    ax.text(18,[10.5,2][i],['5.6','6.0'][i],ha='center',color=ink,weight='bold')
fig.text(.045,.065,'Green shows direct bed contact. The dashed line marks the section through the tail.',color=green)
fig.text(.95,.065,'Foot Ø8.6 → 10    /    M3 post pilots Ø2.85',ha='right',color=ink)
fig.savefig(out/'mg996r-print.png',dpi=125)
