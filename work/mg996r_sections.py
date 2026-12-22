"""Run after mg996r_flush, mg996r_slim and Blender studio --flush."""
from mg996r_render_mesh import *
import numpy as np
import trimesh as tm
import matplotlib.pyplot as plt
import shutil
from matplotlib.patches import Rectangle
ink='#173d45'
bg='#faf9f4'
fig,axes=plt.subplots(1,2,figsize=(12,6.65),facecolor=bg)
for ax,key,title in zip(axes,['body','flush'],['Original rear    /    1.8 mm','Reinforced rear    /    5.0 mm']):
    ax.imshow(plt.imread(tmp/(key+'-rear.png')))
    ax.set_title(title,color=ink,weight='bold',fontsize=16,pad=14)
    ax.axis('off')
fig.subplots_adjust(left=.025,right=.975,wspace=.025,top=.89,bottom=.12)
fig.text(.5,.053,'Servo side shown. The rib meets the back of the flange and clears the base by 0.20 mm.',ha='center',color=ink,fontsize=13)
fig.savefig(out/'mg996r-bridge.png',dpi=140)
shutil.copyfile(tmp/'compact-hero.png',out/'mg996r-compact.png')
fig=plt.figure(figsize=(12,7),facecolor=bg)
ax=fig.add_axes([.02,.045,.52,.83],aspect='equal',xlim=(-7,62),ylim=(-50,50))
ax.axis('off')
def section(q,color):
    if isinstance(q,str): m=tm.load_mesh(tmp/(q+'.stl'))
    else:
        v,f=q.tessellate(.01)
        m=tm.Trimesh([a.toTuple() for a in v],f)
    cut=m.section([1,0,0],[.01,0,0])
    for e in cut.entities:
        a=e.discrete(cut.vertices)
        ax.fill(-a[:,2]-3.4,a[:,1],color=color,lw=.6,ec=ink)
face=math.sqrt(45.5**2-64)
dy=math.sqrt(58**2-64)-face
section('compact','#b8cad0')
section('flush','#fac44a')
section('cap','#ffffff')
section('motor','#335b68')
section(p[9],'#e18e58')
for i,c in [(4,'#168b79'),(5,'#6875aa'),(6,'#48b09c')]:
    section(p[i].translate((0,dy,0)),c)
section(turn(p[7]).translate((-2.5,-2.5,0)),'#168b79')
ax.text(23,0,'MG996R',color='white',ha='center',weight='bold',size=14)
ax.text(20,26,'CO₂ sensor',ha='center',size=10,color=ink)
ax.text(42,-33,'USB-C',ha='right',color=ink)
ax.annotate('',(56.3,-48),(0,-48),arrowprops=dict(arrowstyle='<->',color=ink))
ax.text(28,-48,' 56.3 mm ',ha='center',va='center',backgroundcolor=bg,color=ink)
fig.text(.06,.915,'Ø91 straight wall    /    Center section',size=21,weight='bold',color=ink)
fig.text(.56,.79,'From the front face to the wall',size=16,weight='bold',color=ink)
for i,(label,value,c) in enumerate([('Front face to motor back','44.10','#335b68'),('Insulating spacer and glue','3.50','#e18e58'),('Teensy PCB','1.57','#168b79'),('Component allowance','3.50','#48b09c'),('Gap to cover','1.43','#e1ded2'),('Back cover','2.20','#b8cad0')]):
    y=.70-i*.075
    fig.add_artist(Rectangle((.56,y-.005),.014,.027,transform=fig.transFigure,color=c))
    fig.text(.589,y,label,color=ink,size=13)
    fig.text(.93,y,value+' mm',ha='right',color=ink,size=13)
fig.text(.56,.19,'The USB-C adapter reaches 0.75 mm farther\nback than the component allowance. Its opening\nlocally cuts into the cover.',size=12,linespacing=1.5,color=ink,va='top')
fig.savefig(out/'mg996r-z.png',dpi=140)
