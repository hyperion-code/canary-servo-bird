"""Caption the Cycles output for the shared gallery."""
from pathlib import Path
import tempfile,shutil
from PIL import Image,ImageFont,ImageDraw
tmp=Path(tempfile.gettempdir())/'canary_diam_studio'
out=Path(__file__).resolve().parents[1]/'outputs'/'concepts'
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
