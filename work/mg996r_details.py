"""Section the current MG996R STEP for the shared design review."""
from pathlib import Path
import cadquery as cq
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

out=Path(__file__).resolve().parents[1]/'outputs'/'concepts'
parts=cq.importers.importStep(str(out/'mg996r-assembly.step')).solids().vals()
assert len(parts)==18 and abs(parts[10].BoundingBox().xlen-9.2)<.001
ink,blue,gold,green,red='#243e51','#91bfce','#efb440','#38a78d','#c96060'
fig=plt.figure(figsize=(12,5),facecolor='#faf9f5')
fig.text(.04,.89,'Canary   /   Fit details',size=19,weight='bold',color=ink)
fig.text(.96,.89,'MG996R     •     STEP sections     /     mm',ha='right',color=ink)
def panel(i,title,limits,note):
    x=.04+i*.32
    fig.text(x,.76,title,weight='bold',color=ink,size=13)
    fig.text(x,.09,note,color=ink,size=10,linespacing=1.5)
    ax=fig.add_axes([x,.24,.28,.47],aspect='equal',xlim=limits[:2],ylim=limits[2:])
    ax.axis('off')
    return ax
def section(ax,index,color,z,turn=0,vertical=False):
    p=parts[index].rotate((0,0,0),(0,0,1),turn)
    if vertical:
        p=p.rotate((0,0,0),(1,0,0),-90)
    p=p.intersect(cq.Solid.makeBox(180,180,100,(-90,-90,z)))
    for face in p.Faces():
        b=face.BoundingBox()
        if max(abs(b.zmin-z),abs(b.zmax-z))<.0001:
            v,t=face.tessellate(.005,.04)
            tri=np.array([a.toTuple() for a in v])[np.array(t)]
            ax.add_collection(PolyCollection(tri[:,:,:2],facecolors=color,edgecolors=color,lw=.25,antialiaseds=False))
ax=panel(0,'01   Flush USB-C',(-12,12,46,62),'14 × 7 flat   /   0.42 maximum cut\nDashed line shows the original wall.')
for n,c in [(0,ink),(4,gold)]: section(ax,n,c,-18,110)
x=np.linspace(-10,10,201)
ax.plot(x,np.sqrt(58**2-x**2),'--',color=red,lw=1.2)
ax=panel(1,'02   Servo cradle',(-12,33,-16,16),'Four flexible ribs grip the case.\nFixed center lands take adhesive.')
for n,c in [(2,blue),(0,ink)]: section(ax,n,c,-28)
ax.text(10.35,0,'19.7 mm case',ha='center',va='center',color=ink)
ax=panel(2,'03   Foot cap',(-6,6,-5,3),'The cap covers the last 1 mm.\nIts lip extends 0.30 past each side.')
for n,c in [(8,gold),(12,red),(10,green)]: section(ax,n,c,0,vertical=True)
fig.savefig(out/'mg996r-details.png',dpi=125)
