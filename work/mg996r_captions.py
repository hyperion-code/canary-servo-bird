"""Caption the Cycles output for the shared gallery."""
from pathlib import Path
import tempfile,shutil
from PIL import Image,ImageFont,ImageDraw
tmp=Path(tempfile.gettempdir())/'canary_diam_studio'
out=Path(__file__).resolve().parents[1]/'outputs'/'concepts'
import sys
if '--usb2' in sys.argv:
    sheet=Image.new('RGB',(1920,750),'#faf9f4')
    for i,(key,label) in enumerate([('base91','Original    /    14 mm open notch'),('base91usb','Revised    /    11.8 × 6.8 mm')]):
        sheet.paste(Image.open(tmp/(key+'-port.png')),(960*i,0))
        ImageDraw.Draw(sheet).text((480+960*i,693),label,font=ImageFont.truetype('segoeuib.ttf',38),fill='#20434a',anchor='mm')
    sheet.save(out/'Canary-91-USB2.png')
    sys.exit()
if '--slim' in sys.argv:
    sheet=Image.new('RGB',(2000,1260),'#f7f6f1')
    draw=ImageDraw.Draw(sheet)
    for i,(key,title) in enumerate([('straight','Straight wall   /   58.3 mm'),('slim','Rounded back   /   56.3 mm')]):
        sheet.paste(Image.open(tmp/(key+'-compare.png')),(1000*i,0))
        x=500+1000*i
        draw.text((x,1170),title,font=ImageFont.truetype('segoeuib.ttf',42),fill='#20434a',anchor='mm')
        draw.text((x,1220),'Ø91 mm face    -    enclosure depth study',font=ImageFont.truetype('segoeui.ttf',27),fill='#446369',anchor='mm')
    sheet.save(out/'mg996r-depth.png')
    shutil.copyfile(tmp/'slim-hero.png',out/'mg996r-slim.png')
    sys.exit()
for key,diameters in [('front',[116,104,96,92]),('inside',[104,92])]:
    im=Image.open(tmp/(key+'.png'))
    sheet=Image.new('RGB',(im.width,im.height+104),'#f7f6f1')
    sheet.paste(im,(0,0))
    draw=ImageDraw.Draw(sheet)
    for i,d in enumerate(diameters):
        x=im.width*(i+.5)/len(diameters)
        draw.text((x,im.height+49),f'Ø{d} mm',font=ImageFont.truetype('segoeuib.ttf',37),fill='#20434a',anchor='mm')
    sheet.save(out/('mg996r-studio-'+key+'.png'))
shutil.copyfile(tmp/'hero.png',out/'mg996r-studio-92.png')
