from pathlib import Path
import zipfile, trimesh as tm
import numpy as np
here=Path(__file__).resolve().parent
dst=here.parent/'outputs'
def make():
    path=dst/'Canary - Pivot Wing.3mf'
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        z.writestr('[Content_Types].xml','''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>''')
        z.writestr('_rels/.rels','''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>''')
        xml=['''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">
<metadata name="Title">Canary - Pivot Wing</metadata>
<metadata name="Description">Print both components as laid out. Turn the wing upside down relative to the bird so the tab points toward the head. Insert the post and swing the wing back toward the tail.</metadata>
<resources>''']
        build=[]
        for i,name,filename in [(1,'Canary body','body'),(2,'Wing with pivot','wing')]:
            m=tm.load_mesh(here/(filename+'.stl'))
            xml.append(f'<object id="{i}" name="{name}" type="model"><mesh><vertices>')
            xml.extend('<vertex x="%.9g" y="%.9g" z="%.9g"/>'%(x,y,max(z-1e-7,0)) for x,y,z in m.vertices)
            xml.append('</vertices><triangles>')
            xml.extend('<triangle v1="%d" v2="%d" v3="%d"/>'%(a,b,c) for a,b,c in m.faces)
            xml.append('</triangles></mesh></object>')
            build.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 170 160 0"/>')
        xml.extend(['</resources><build>',*build,'</build></model>'])
        z.writestr('3D/3dmodel.model','\n'.join(xml))
    s=tm.load_scene(path)
    print(s,len(s.geometry),s.bounds)
    for geom in s.geometry.values():
        print(geom.is_volume,geom.volume,geom.body_count)
        assert geom.is_volume and geom.body_count==1
    assert len(s.geometry)==2
if __name__=='__main__':
    make()
