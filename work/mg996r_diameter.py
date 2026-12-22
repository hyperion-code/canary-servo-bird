"""Envelope comparison only. No replacement print files or changes to the drive."""
import math
from pathlib import Path
from itertools import combinations, product
import cadquery as cq
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
out=Path(__file__).resolve().parents[1]/'outputs'/'concepts'
parts=cq.importers.importStep(str(out/'mg996r-pins-down.step')).solids().vals()
assert len(parts)==55
def box(x,y,z,w,l,h):
    return cq.Solid.makeBox(w,l,h,(x-w/2,y-l/2,z))
def turn(p):
    return p.rotate((0,-36,0),(0,-36,1),90).translate((3,5.5,0))
def draw(ax,p,c):
    v,t=p.tessellate(.06,.12)
    tri=np.array([a.toTuple() for a in v])[np.array(t)]
    ax.add_collection(PolyCollection(tri[:,:,:2],facecolors=c,edgecolors=c,lw=.1,antialiaseds=False))
ink='#203e51'
fig=plt.figure(figsize=(13,5.8),facecolor='#faf9f5')
fig.text(.04,.91,'Canary   /   Smaller base options',color=ink,size=19,weight='bold')
fig.text(.96,.91,'Envelope study    •    Ø116 reference dashed    /    mm',color=ink,ha='right')
notes=[]
for i,(diam,n) in enumerate([(108,7),(104,6),(100,5)]):
    r=diam/2
    edge=math.sqrt(r*r-64)-24
    d=math.sqrt(58**2-64)-24-edge
    board,usb,chip=[q.translate((0,d,0)) for q in parts[4:7]]
    motor=parts[3]
    sensor,mount=map(turn,parts[7:9])
    power=parts[9].translate((0,-3,0))
    leads=box(0,-edge+n*1.27,-51,18,n*2.54,16)
    margin=leads.distance(motor)
    assert margin>=1.5
    wall=cq.Solid.makeCylinder(65,60,(0,0,-62)).cut(cq.Solid.makeCylinder(r-3.3,62,(0,0,-63)))
    posts=[cq.Solid.makeCylinder(4,53,(x,y,-59)) for x,y in product([-(r-9)/math.sqrt(2),(r-9)/math.sqrt(2)],repeat=2)]
    screws=[turn(q) for q in parts[49:51]]
    assert all(q.distance(sensor)<1e-5 for q in screws)
    inside=[board,chip,motor,sensor,mount,power,leads,*parts[17:21],*screws]
    for a,b in combinations(inside+[usb]+posts,2):
        if a in screws and b==mount or a==mount and b in screws: continue
        assert a.intersect(b).Volume()<1e-5,(diam,a.Center(),b.Center())
    wall_gap=min(wall.distance(p) for p in inside)
    assert wall_gap>.5,wall_gap
    air=box(3,-44,-26,6,33,3)
    for p in inside+posts: assert air.intersect(p).Volume()<1e-5
    ax=fig.add_axes([.026+i*.322,.225,.31,.555],aspect='equal',xlim=(-61,61),ylim=(-61,61))
    ax.axis('off')
    ax.set_title(f'Ø{diam}    /    {n} full pins per row',loc='center',color=ink,weight='bold')
    ax.add_patch(plt.Circle((0,0),58,fill=False,ls='--',ec='#9aa5aa'))
    ax.add_patch(plt.Circle((0,0),r-1.65,fill=False,lw=6,ec=ink,zorder=0))
    for q in posts:
        x,y,_=q.Center().toTuple()
        ax.add_patch(plt.Circle((x,y),4,color=ink))
        ax.add_patch(plt.Circle((x,y),1.7,color='white'))
    for q,c in [(motor,'#87b7d0'),(power,'#d4d9df'),(sensor,'#b7dac8'),(board,'#197e73'),(usb,'#efbc51')]:
        draw(ax,q,c)
    for x,j in product([-7.62,7.62],range(14)):
        ax.add_patch(plt.Circle((x,-edge+(j+.5)*2.54),.86,color='#ffc651' if j<n else '#c3d6d6',zorder=4))
    for x,y,label in [(20,0,'Servo'),(0,28,'Power'),(13,-31,'CO₂')]:
        ax.text(x,y,label,ha='center',va='center',color=ink,size=8)
    ax.text(0,-edge+17.78,'Teensy',rotation=90,ha='center',va='center',color='white',size=8)
    fig.text(.18+i*.322,.167,f'{margin:.2f} mm jumper clearance',color=ink,ha='center',weight='bold',size=11)
    notes.append(f'OD {diam}, full positions {n}, leads to motor {margin:.3f}, minimum modeled wall gap {wall_gap:.3f}')
fig.text(.04,.055,'Gold dots are full-length pins. Sensor turns across the base. New shell, lid and post pattern required. Wire bends and mounts unverified.',color=ink)
fig.savefig(out/'mg996r-diameter.png',dpi=120)
print(*notes,sep='\n')
