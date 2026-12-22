"""Section the current MG996R STEP for the shared design review."""
from pathlib import Path
import cadquery as cq
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection

out=Path(__file__).resolve().parents[1]/'outputs'/'concepts'
parts=cq.importers.importStep(str(out/'mg996r-assembly.step')).solids().vals()
assert len(parts)==20 and abs(parts[10].BoundingBox().xlen-10.6)<.001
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
    if index==4:
        p=p.intersect(cq.Solid.makeBox(24,18,20,(-12,44 if turn else -62,-28)))
    if vertical:
        p=p.rotate((0,0,0),(1,0,0),-90)
    p=p.intersect(cq.Solid.makeBox(180,180,100,(-90,-90,z)))
    for face in p.Faces():
        b=face.BoundingBox()
        if max(abs(b.zmin-z),abs(b.zmax-z))<.0001:
            v,t=face.tessellate(.005,.04)
            if not t: continue
            tri=np.array([a.toTuple() for a in v])[np.array(t)]
            ax.add_collection(PolyCollection(tri[:,:,:2],facecolors=color,edgecolors=color,lw=.25,antialiaseds=False))
ax=panel(0,'01   Flush USB-C',(-12,12,46,62),'14 × 7 flat   /   0.42 maximum cut\nDashed line shows the original wall.')
for n,c in [(0,ink),(4,gold)]: section(ax,n,c,-18,180)
x=np.linspace(-10,10,201)
ax.plot(x,np.sqrt(58**2-x**2),'--',color=red,lw=1.2)
ax=panel(1,'02   Servo cradle',(-12,33,-16,16),'Four flexible ribs grip the case.\nFixed center lands take adhesive.')
for n,c in [(2,blue),(0,ink)]: section(ax,n,c,-28)
ax.text(10.35,0,'19.7 mm case',ha='center',va='center',color=ink)
ax=panel(2,'03   Foot cap',(-7,7,-5,3),'The cap covers the last 1 mm.\nIts lip extends 0.30 past each side.')
for n,c in [(8,gold),(12,red),(10,green)]: section(ax,n,c,0,vertical=True)
fig.savefig(out/'mg996r-details.png',dpi=125)

plt.close(fig)
fig=plt.figure(figsize=(12,6),facecolor='#faf9f5')
fig.text(.04,.91,'Canary   /   Sensor mounting',size=19,weight='bold',color=ink)
fig.text(.96,.91,'SEN0678    •    STEP sections    /    mm',ha='right',color=ink)
def detail(rect,title,bounds):
    ax=fig.add_axes(rect,aspect='equal',xlim=bounds[:2],ylim=bounds[2:])
    ax.axis('off')
    ax.set_title(title,weight='bold',color=ink,loc='left',pad=10)
    return ax
ax=detail([.03,.13,.36,.68],'01   Installed orientation   /   front datum',(-65,65,-65,65))
for n,c,z in [(0,ink,-33),(2,blue,-33),(3,green,-20),(4,gold,-18),(5,green,-28),(18,red,-30),(19,red,-30)]:
    section(ax,n,c,z)
ax.text(10,0,'Servo',ha='center',va='center',color=ink)
ax.text(0,-31,'Teensy',rotation=90,ha='center',va='center',color='white')
ax.text(-35,5,'CO₂',ha='center',va='center',color='white')
ax.text(0,-64,'USB-C',ha='center',color=ink,weight='bold')
ax=detail([.405,.24,.345,.49],'02   Side vents and board',(-63,-13,-12,22))
for n,c,z in [(0,ink,-33),(5,green,-28),(5,gold,-29.5),(18,red,-30),(19,red,-30)]:
    section(ax,n,c,z)
for y in (1,5,9):
    ax.annotate('',(-41,y),(-62,y),arrowprops=dict(arrowstyle='->',lw=1.7,color='#1687c2'))
ax.text(-38,-2,'STCC4',ha='center',color='white',size=9,weight='bold')
ax.text(-22,5,'I²C',ha='center',va='center',color=ink,weight='bold')
ax.annotate('',(-43,12.5),(-43,-2.5),arrowprops=dict(arrowstyle='<->',color='white'))
ax.text(-42,11,'15 mm',color='white',size=9)
ax=detail([.765,.18,.2,.60],'03   Screw and post',(-59,-36,-35,-1))
for n,c in [(0,ink),(5,green),(18,red)]:
    section(ax,n,c,2.5,vertical=True)
ax.text(-44,-16,'Ø2.85\npilot',color=ink,size=10)
ax.text(-44,-32,'M3 × 8',color=ink,size=10)
fig.text(.04,.055,'Left wall vents   /   bottom cable exit',color=ink,weight='bold')
fig.text(.405,.055,'Blue arrows show clear paths. Check screw fit and connector clearance on hardware.',color=ink,size=9)
fig.savefig(out/'mg996r-sensor.png',dpi=125)
