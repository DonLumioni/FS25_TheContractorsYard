"""Build a disposable Yard candidate from the exact existing 0.3.6.0 release.
Does not modify the input. i3d conversion and FS25 acceptance remain required.
"""
import sys, shutil, subprocess, tempfile, xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageOps
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent
if len(sys.argv)!=3:
 raise SystemExit("usage: python stage.py UNPACKED_YARD_0.3.6.0 NEW_OUTPUT_DIRECTORY")
base,out=map(lambda p:Path(p).resolve(),sys.argv[1:])
if out.exists() or base==out or base in out.parents:
 raise SystemExit("Output must be a new directory outside the existing Yard")
md=base/"modDesc.xml"
if not md.is_file() or ET.parse(md).findtext("version")!="0.3.6.0":
 raise SystemExit("Expected unpacked Yard release v0.3.6.0; rebase changes for other versions.")
with tempfile.TemporaryDirectory() as temp:
 temp=Path(temp)
 subprocess.run([sys.executable,str(HERE/"build.py"),str(temp)],check=True)
 for item in temp.glob("xml/*.xml"):
    if item.read_bytes()!=(SOURCE/"xml"/item.name).read_bytes():raise SystemExit("Generated XML diverges from checked-in XML: "+item.name)
 # Existing assets remain unchanged. Store art is derived from our own model render.
 for key in ("agriculturalWashBay","mwc250"):
    preview=SOURCE.parent/"docs"/(key+"_preview.jpg")
    img=Image.open(preview).convert("RGB")
    ImageOps.pad(img,(256,256),color=(110,107,98)).save(temp/"images"/(key+".dds"))
 shutil.copytree(base,out)
 for folder in ("xml","i3d","images"):
    for path in (temp/folder).rglob("*"):
       if path.is_file() and path.suffix!=".png":
          dest=out/path.relative_to(temp)
          if dest.exists():raise SystemExit("Unexpected asset collision: "+str(dest))
          dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
 shutil.copy2(SOURCE/"scripts/PlaceableYardWater.lua",out/"scripts/PlaceableYardWater.lua")
 # Derive only the approved additions from source; keep every other release entry.
 tree=ET.parse(out/"modDesc.xml"); root=tree.getroot(); expected=ET.parse(SOURCE/"modDesc.xml").getroot()
 root.find("version").text=expected.findtext("version")
 root.find("description/en").text=expected.findtext("description/en")
 for section,names,attribute in [("storeItems",["xml/agriculturalWashBay.xml","xml/mwc250.xml"],"xmlFilename"),
                              ("placeableSpecializations",["yardWater"],"name"),("placeableTypes",["yardWaterFacility"],"name")]:
    node=root.find(section)
    for item in expected.find(section):
       if item.get(attribute) in names:node.append(item)
 ET.indent(tree);tree.write(out/"modDesc.xml",encoding="utf-8",xml_declaration=True)
 print("STAGED ONLY:",out)
 print("Convert the two text i3d models with GIANTS' converter. Test assets and game log before packaging.")
