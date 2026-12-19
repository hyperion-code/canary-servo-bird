from pathlib import Path
import math,sys,time
import numpy as np, trimesh as tm
from PIL import Image, ImageDraw, ImageFont
import pyvista as pv
import vtk
from scipy.spatial.transform import Rotation
import imageio_ffmpeg as ff
here=Path(__file__).resolve().parent
out=here.parent/'outputs'
S=80.0/58.07945
O=np.array([-.925*S,3.4*S,0])
bird,wing=sorted(tm.load_mesh(here/'folded.stl').split(),key=lambda a:-a.volume)
for m in (bird,wing):m.apply_translation(-O)
def surface(m):
    return pv.wrap(m).clean().compute_normals(split_vertices=True,feature_angle=32)
body,arm=surface(bird),surface(wing)
slice_mesh=pv.wrap(bird).clip_closed_surface(normal=(-1,0,0),origin=(0,0,0))
slice_mesh=slice_mesh.compute_normals(split_vertices=True,feature_angle=32)
print('cut',slice_mesh.bounds,flush=True)
gold='#FFCE20'
blue='#1489A2'
ink='#183740'
muted='#496169'
bg='#F4F4EF'
aa=2
cw=360
ch=378
def pane(d,ctr,span,obj=body):
    p=pv.Plotter(off_screen=True,window_size=[cw*aa,ch*aa],lighting='none')
    p.set_background(bg)
    p.ren_win.SetMultiSamples(4)
    d=np.array(d,dtype=float); d/=np.linalg.norm(d)
    right=np.cross([0,1,0],d); right/=np.linalg.norm(right)
    top=np.cross(d,right)
    loc=np.array(ctr,dtype=float)
    for vector,i in [((-.48,.75,.92),.82),((.8,-.15,.4),.35),((.12,.75,-.6),.22)]:
        v=vector[0]*right+vector[1]*top+vector[2]*d
        p.add_light(pv.Light(position=loc+v*175,focal_point=loc,light_type='scene light',intensity=i))
    props=dict(show_edges=False,ambient=.34,diffuse=.74,specular=.16,specular_power=36)
    p.add_mesh(obj,color=gold,**props)
    part=p.add_mesh(arm,color=blue,**props)
    p.camera_position=[loc+250*d,loc,top]
    p.enable_parallel_projection()
    p.camera.parallel_scale=span/2
    p.camera.clipping_range=(100,400)
    p.enable_ssao(radius=span*.046,bias=span*.00065,kernel_size=40,blur=True)
    p.show(auto_close=False,interactive=False)
    def render(a,z):
        r=np.eye(4); r[:3,:3]=Rotation.from_euler('z',a,degrees=True).as_matrix()
        r[2,3]=z
        part.user_matrix=r
        p.render()
        return Image.fromarray(p.screenshot(return_img=True))
    return render
front=pane((.24,-.14,1),(9,-.9,6),103)
side=pane((1,0,0),(0,0,13.5),38,slice_mesh)
rear=pane((0,.015,-1),(0,0,0),19)
def font(size,weight=''):
    return ImageFont.truetype('C:/Windows/Fonts/segoeui'+weight+'.ttf',size*aa)
title=font(25,'b')
label=font(17,'b')
note=font(17)
def frame(a,z,head,explain):
    im=Image.new('RGB',(1140*aa,524*aa),'#FFFFFF')
    dr=ImageDraw.Draw(im)
    dr.text((20*aa,8*aa),head,ink,font=title)
    for i,(view,sub) in enumerate(zip([front,side,rear],['Front','Shoulder cross-section','Back of the pivot'])):
        x=(15+i*375)*aa
        im.paste(view(a,z),(x,52*aa))
        dr.text((x+cw*aa//2,448*aa),sub,ink,font=label,anchor='mm')
    dr.line((18*aa,469*aa,1122*aa,469*aa),fill='#CFD9D7',width=aa)
    dr.text((570*aa,493*aa),explain,muted,font=note,anchor='mm')
    return im.resize((1140,524),Image.Resampling.LANCZOS)
lines=[
('1   Align the tab with the slot', 'The blue wing and its post print as one piece. Point the tab toward the bird’s head.'),
('2   Push the post all the way through', 'The tab must clear the back of the slot before the wing can turn.'),
('3   Swing the wing down', 'The round shaft turns in the hole. The tab moves inside the recess on the back.'),
('4   Lift and lower the wing', 'The tab keeps the wing attached until it lines up with the slot again.')]
if 'test' in sys.argv:
    for i,(angle,z) in enumerate([(180,12),(180,0),(65,0),(0,0)]):
        frame(angle,z,*lines[i]).save(here/f'motion{i}.png')
        print('saved',i,flush=True)
    sys.exit(0)

def ramp(a,b,n):
    for i in range(1,n+1):
        yield a+(b-a)*(.5-.5*math.cos(i*math.pi/n))
poses=[(180,12,0,1800)]
poses+=[(180,z,1,70) for z in ramp(12,0,19)]
poses[-1]=(*poses[-1][:3],1200)
poses+=[(a,0,2,60) for a in ramp(180,0,32)]
poses[-1]=(*poses[-1][:3],1100)
poses+=[(a,0,3,60) for a in ramp(0,82,21)]
poses[-1]=(*poses[-1][:3],460)
poses+=[(a,0,3,60) for a in ramp(82,0,21)]
poses[-1]=(*poses[-1][:3],1600)
program=[]
start=time.time()
for n,(a,z,line,duration) in enumerate(poses):
    f=frame(a,z,*lines[line])
    program.append(f)
    if n%20==0: print(n,time.time()-start,flush=True)
palette=Image.new('RGB',(1140*3,524))
for i,n in enumerate([0,34,50]):palette.paste(program[n],(1140*i,0))
palette=palette.quantize(colors=255)
gif=[p.quantize(palette=palette,dither=Image.Dither.NONE) for p in program]
gif[0].save(out/'Canary - How the pivot works.gif',save_all=True,append_images=gif[1:],loop=0,duration=[p[-1] for p in poses],optimize=False,disposal=1)
print('finished',time.time()-start)
