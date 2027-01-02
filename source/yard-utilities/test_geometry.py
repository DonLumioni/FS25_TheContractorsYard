"""Offline model and XML contract checks; no GIANTS runtime claimed."""
import tempfile, subprocess, sys, xml.etree.ElementTree as ET
from pathlib import Path
HERE=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
 root=Path(td)
 subprocess.run([sys.executable,str(HERE/"build.py"),str(root)],check=True)
 n=0
 def check(ok,msg):
    global n
    assert ok,msg;n+=1
 for name,price,rate in [("agriculturalWashBay",22500,120),("mwc250",5000,250)]:
    xml=ET.parse(root/"xml"/(name+".xml")).getroot();i3d=ET.parse(root/"i3d"/(name+".i3d")).getroot()
    check(xml.findtext("storeData/price")==str(price),"price")
    check(xml.find("yardWater").get("rate")==str(rate),"rate")
    check(xml.get("type")=="yardWaterFacility","type")
    check((root/"xml"/(name+".xml")).read_bytes()==(HERE.parent/"xml"/(name+".xml")).read_bytes(),"deterministic XML")
    scene=i3d.find("Scene")
    for item in xml.findall("i3dMappings/i3dMapping"):
       path=item.get("node");top,rest=path.split(">");node=scene[int(top)]
       for idx in rest.split("|") if rest else []:node=node[int(idx)]
       check(node.get("nodeId") is not None,"valid mapping "+item.get("id"))
    for item in i3d.findall("Files/File"):
       check((root/"i3d"/item.get("filename")).resolve().is_file(),"texture exists")
    for shape in i3d.findall("Shapes/IndexedTriangleSet"):
       vs=shape.find("Vertices");ts=shape.find("Triangles")
       check(len(vs)==int(vs.get("count")) and len(ts)==int(ts.get("count")),"mesh counts")
       check(all(all(0<=int(i)<len(vs) for i in t.get("vi").split()) for t in ts),"triangle index bounds")
 from build import wash
 m=wash();arches=[v for name,mat,v,faces,g in m.parts if name=="crossPipe"]
 check(len(arches)==3,"exactly three arches")
 zs=[sum(p[2] for p in v)/len(v) for v in arches]
 check(abs(max(zs)-min(zs)-3)<1e-6,"3m gantry span")
 check(min(min(p[1] for p in v) for v in arches)>=5.5,"headroom")
 print(n,"geometry and XML checks passed")
