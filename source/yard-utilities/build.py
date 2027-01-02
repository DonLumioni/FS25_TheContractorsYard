"""Original, parametric Yard wash gantry + MWC-250 geometry.
Generates text i3d and XML for review. Use GIANTS Editor/converter before packaging.
Coordinates: x across, y up, z along traffic.
"""
from pathlib import Path
import math, random, sys, xml.etree.ElementTree as E
from collections import defaultdict

P={
 "concrete":(.39,.38,.34),"washConcrete":(.39,.38,.34),"concreteEdge":(.34,.33,.29),"darkConcrete":(.28,.28,.25),
 "steel":(.37,.40,.39),"steelDark":(.22,.25,.24),"rust":(.30,.15,.075),
 "grate":(.105,.115,.105),"mud":(.24,.18,.12),"moss":(.19,.24,.13),
 "green":(.24,.30,.19),"greenDark":(.16,.21,.13),"cream":(.75,.73,.64),
 "brass":(.52,.39,.14),"rubber":(.06,.065,.06),"red":(.60,.12,.055),
 "amber":(.90,.38,.045),"spray":(.63,.79,.82),"white":(.84,.83,.78),
}
def vec(a): return " ".join(f"{x:.5f}" for x in a)
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def mul(a,s): return tuple(x*s for x in a)
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return mul(a,1/math.sqrt(dot(a,a)))
class Model:
 def __init__(self,name):
    self.name=name;self.parts=[];self.markers=[];self.collisions=[]
 def poly(self,name,mat,vs,faces,group="body"):
    self.parts.append((name,mat,vs,faces,group))
 def box(self,name,mat,c,d,group="body",collision=False):
    x,y,z=c; a,b,f=(v/2 for v in d)
    vs=[(x+i*a,y+j*b,z+k*f) for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    self.poly(name,mat,vs,[(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(0,1,5,4),(3,7,6,2)],group)
    if collision:self.collisions.append((name,vs))
 def pipe(self,name,mat,a,b,r,n=12,group="body"):
    w=norm(sub(b,a)); u=norm(cross(w,(0,1,0) if abs(w[1])<.9 else (1,0,0))); v=cross(w,u)
    ring=lambda c:[add(c,add(mul(u,r*math.cos(k*2*math.pi/n)),mul(v,r*math.sin(k*2*math.pi/n)))) for k in range(n)]
    vs=ring(a)+ring(b)
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    self.poly(name,mat,vs,faces,group)
 def marker(self,name,xyz):self.markers.append((name,xyz))
 def bounds(self,w,l):
    for k,p in {"testStart":(-w/2,0,-l/2),"testEnd":(w/2,5.8 if self.name=="agriculturalWashBay" else 1.5,l/2),"levelStart":(-w/2,0,-l/2),"levelWidth":(w/2,0,-l/2),"levelHeight":(-w/2,0,l/2),"updateStart":(-w/2,0,-l/2),"updateEnd":(w/2,0,l/2),"clearStart":(-w/2,0,-l/2),"clearWidth":(w/2,0,-l/2),"clearHeight":(-w/2,0,l/2),"origin":(0,.07,0)}.items():self.marker(k,p)
def wash():
 m=Model("agriculturalWashBay");rng=random.Random(601)
 # Top of slab is just beyond terrain. Separate slab pours & a flush drain.
 for x0,x1 in [(-3.5,-.27),(.27,3.5)]:
    for z in (-4.01,0,4.01):
       m.box("slab","washConcrete",((x0+x1)/2,-.085,z),(x1-x0,.23,3.96),collision=True)
 m.box("drainChannel","grate",(0,-.11,0),(.54,.20,12))
 for i in range(81):m.box("grateBar","steelDark",(0,.028,-5.94+i*.148),(.51,.07,.048))
 for x in [-.26,.26]:m.box("grateEdge","steel",(x,.034,0),(.045,.055,12))
 for x in (-3.37,3.37):
    m.box("splashKerb","concreteEdge",(x,.14,0),(.24,.28,5.6),collision=True)
    for i in range(12):
       z=-2.65+i*.46;m.box("kerbStain","moss",(x,.282,z),(.16,.006,.23))
 # Three 1.5m-spaced arches, precisely 3m between outer centre lines.
 for n,z in enumerate((-1.5,0,1.5)):
    for x in (-3.16,3.16):
       m.box("basePlate","steelDark",(x,.07,z),(.29,.08,.31))
       for dx in (-.10,.10):
         for dz in (-.10,.10):m.pipe("anchor","rust",(x+dx,.11,z+dz),(x+dx,.155,z+dz),.021,6)
       m.pipe("upright","steel",(x,.085,z),(x,5.62,z),.105)
       m.box("columnCollision","steel",(x,2.8,z),(.21,5.5,.21),collision=True,group="collisionOnly")
       for y in (.22,1.6,3.2,5.45):
          m.pipe("joint","steelDark",(x,y-.04,z),(x,y+.04,z),.125)
          m.pipe("oxide","rust",(x,y-.045,z),(x,y-.02,z),.126)
       side=1 if x<0 else -1
       for y in (.40,1.0,1.75,2.55,3.4,4.2):
          m.pipe("sideJet","brass",(x,y,z),(x+side*.22,y,z),.035,8)
          m.pipe("jet","spray",(x+side*.23,y,z),(x+side*1.85,y-.35,z),.008,5,"spray")
    m.pipe("crossPipe","steel",(-3.16,5.62,z),(3.16,5.62,z),.105)
    m.box("beamCollision","steel",(0,5.62,z),(6.34,.21,.21),collision=True,group="collisionOnly")
    for x in [-2.55,-1.7,-.85,0,.85,1.7,2.55]:
       m.pipe("topJet","brass",(x,5.57,z),(x,5.42,z),.032,8)
       m.pipe("jet","spray",(x,5.41,z),(x,2.1,z+.28),.009,5,"spray")
 for x in (-3.16,3.16):
    m.pipe("feedHeader","steelDark",(x,4.75,-1.64),(x,4.75,1.64),.065)
 # Local pump / filter (not a mains source), shallow and outside the running lane.
 m.box("plinth","concreteEdge",(3.94,.09,.1),(.72,.18,1.07),collision=True)
 m.box("pumpHousing","greenDark",(3.94,.62,.1),(.54,.88,.84),collision=True)
 m.box("door","green",(3.94,.63,.536),(.49,.78,.035))
 m.box("latch","steelDark",(4.12,.65,.57),(.08,.05,.035))
 m.pipe("supplyPipe","steelDark",(3.94,1.03,.1),(3.94,1.35,.1),.055)
 m.pipe("supplyPipe","steelDark",(3.94,1.35,.1),(3.16,1.35,.1),.055)
 m.box("sign","cream",(3.16,1.85,1.66),(.63,.24,.055))
 m.box("ink","steelDark",(3.16,1.73,1.697),(.06,.018,.012),"ink")
 m.box("lampBase","rubber",(3.94,1.08,.35),(.2,.09,.24))
 m.box("activeLamp","amber",(3.94,1.17,.30),(.10,.12,.10),"activeLamp")
 m.box("dryLamp","red",(3.94,1.17,.45),(.10,.12,.10),"dryLamp")
 m.bounds(8.7,12.2)
 return m
def mains():
 m=Model("mwc250");rng=random.Random(250)
 m.box("plinth","concrete",(0,.055,0),(1.86,.15,1.30),collision=True)
 m.box("cabinet","greenDark",(-.25,.70,0),(.97,1.16,.84),collision=True)
 m.box("door","green",(-.25,.69,.439),(.89,1.06,.036))
 m.box("cap","steelDark",(-.25,1.30,0),(1.04,.09,.92))
 for x in (-.61,.11):
    for y in (.22,1.14):m.box("hinge","steelDark",(x,y,.47),(.064,.08,.035))
 m.box("handle","steelDark",(.08,.66,.48),(.075,.13,.05))
 m.box("sign","cream",(-.25,.99,.466),(.70,.20,.02))
 m.box("ink","steelDark",(-.25,.89,.485),(.05,.018,.012),"ink")
 for i in range(40):
    x=rng.uniform(-.65,.17);y=rng.uniform(.19,.80)
    m.box("scrape",rng.choice(["greenDark","rust","steelDark"]),(x,y,.4575),(rng.uniform(.012,.07),.005,.001))
 m.pipe("riser","steel",(.56,.09,.10),(.56,1.13,.10),.067)
 m.pipe("header","steel",(.56,1.13,.1),(.14,1.13,.1),.067)
 for y in (.21,.46,.82):m.pipe("union","rust",(.56,y-.035,.1),(.56,y+.035,.1),.084)
 m.pipe("valve","brass",(.56,.60,.1),(.56,.70,.1),.103)
 m.pipe("valveStem","brass",(.56,.65,.1),(.56,.65,.35),.025)
 for j in range(5):
    a=j*math.tau/5;m.pipe("wheel","red",(.56+.12*math.cos(a),.65+.12*math.sin(a),.36),(.56+.12*math.cos(a+math.tau/5),.65+.12*math.sin(a+math.tau/5),.36),.019)
 m.pipe("gaugeStem","brass",(.56,.94,.1),(.56,.94,.26),.028)
 m.pipe("gauge","steelDark",(.56,.94,.26),(.56,.94,.32),.098,20)
 m.pipe("gaugeFace","white",(.56,.94,.321),(.56,.94,.326),.078,20)
 m.pipe("dialNeedle","red",(.56,.94,.329),(.60,.99,.329),.005,6)
 m.bounds(2.0,1.45)
 return m

def face_triangles(poly):
 for i in range(1,len(poly)-1):yield (poly[0],poly[i],poly[i+1])
def generate_i3d(m,path):
 root=E.Element("i3D",name=m.name,version="1.6"); files=E.SubElement(root,"Files")
 mats=E.SubElement(root,"Materials"); matid={}
 for k,(r,g,b) in P.items():
    matid[k]=str(len(matid)+1)
    textured=k in TEXTURED
    mt=E.SubElement(mats,"Material",name=k,materialId=matid[k],diffuseColor=vec((1,1,1,1) if textured else (r,g,b,1)),specularColor="0.12 1 0")
    if textured:
       E.SubElement(files,"File",fileId=matid[k],filename=f"../images/yardWater/{k}.dds")
       E.SubElement(mt,"Texture",fileId=matid[k])
 shapes=E.SubElement(root,"Shapes"); scene=E.SubElement(root,"Scene"); model=E.SubElement(scene,"TransformGroup",name=m.name,nodeId="1")
 nodes=1;sid=0;mapping={"itemRoot":"0>"}
 def node(parent,tag,**kw):
    nonlocal nodes
    nodes+=1;return E.SubElement(parent,tag,nodeId=str(nodes),**kw)
 def shape(parent,name,mat,polys,attrs=None):
    nonlocal sid
    sid+=1; vs=[]; ts=[]
    for verts,faces in polys:
       for face in faces:
          for tri in face_triangles(face):
             p=[verts[i] for i in tri]
             try:n=norm(cross(sub(p[1],p[0]),sub(p[2],p[0])))
             except ZeroDivisionError:continue
             s=len(vs);vs.extend((v,n) for v in p);ts.append((s,s+1,s+2))
    radius=max(math.sqrt(dot(v,v)) for v,n in vs)
    sh=E.SubElement(shapes,"IndexedTriangleSet",name=name,shapeId=str(sid),bvCenter="0 0 0",bvRadius=f"{radius:.5f}")
    vx=E.SubElement(sh,"Vertices",count=str(len(vs)),normal="true",uv0="true")
    for v,n in vs:
       axis=max(range(3),key=lambda i:abs(n[i])); a,b=[i for i in range(3) if i!=axis]
       E.SubElement(vx,"v",p=vec(v),n=vec(n),t0=vec(((v[0]+3.5)/7,(v[2]+6)/12) if mat=="washConcrete" else (v[a]*.65,v[b]*.65)))
    tr=E.SubElement(sh,"Triangles",count=str(len(ts)))
    for t in ts:E.SubElement(tr,"t",vi=" ".join(map(str,t)))
    ss=E.SubElement(sh,"Subsets",count="1");E.SubElement(ss,"Subset",firstVertex="0",numVertices=str(len(vs)),firstIndex="0",numIndices=str(len(ts)*3))
    return node(parent,"Shape",name=name,shapeId=str(sid),materialIds=matid[mat],**(attrs or {"castsShadows":"true","receiveShadows":"true"}))
 bygroup=defaultdict(lambda:defaultdict(list))
 for name,mat,vs,faces,group in m.parts:
    if group!="collisionOnly":bygroup[group][mat].append((vs,faces))
 for group,mats in bygroup.items():
    idx=len(model);parent=node(model,"TransformGroup",name=group,visibility="false" if group in {"spray","activeLamp","dryLamp"} else "true")
    mapping[group]=f"0>{idx}"
    for mat,polys in mats.items():
       child=shape(parent,group+"_"+mat,mat,polys,{"castsShadows":"false","receiveShadows":"false"} if group=="spray" else None)
       if group=="ink":mapping["signInk"]=f"0>{idx}|{len(parent)-1}"
 # Solid hidden collisions are separate from the render mesh.
 col=node(model,"TransformGroup",name="collision")
 for name,vs in m.collisions:
    shape(col,name,"steelDark",[(vs,[(0,3,2,1),(4,5,6,7),(0,4,7,3),(1,2,6,5),(0,1,5,4),(3,7,6,2)])],{"static":"true","collisionFilterGroup":"0x1024","collisionFilterMask":"0xfffffbff","nonRenderable":"true","castsShadows":"false","receiveShadows":"false"})
 for name,xyz in m.markers:
    mapping[name]=f"0>{len(model)}";node(model,"TransformGroup",name=name,translation=vec(xyz))
 E.indent(root);E.ElementTree(root).write(path,encoding="utf-8",xml_declaration=True)
 return mapping

def generate_xml(m,mapping,out):
 iswash=m.name=="agriculturalWashBay"
 price,upkeep=(22500,10) if iswash else (5000,5)
 name="Agricultural drive-through wash bay" if iswash else "MWC-250 mains water connection"
 desc="Automatic water-fed drive-through wash gantry. Requires nearby MWC-250 mains or stored water." if iswash else "Metered farm water utility. Supplies eligible same-farm facilities within 25 m."
 root=E.Element("placeable",type="yardWaterFacility")
 sd=E.SubElement(root,"storeData")
 for k,v in {"name":name,"image":f"images/{m.name}.dds","price":price,"dailyUpkeep":upkeep,"lifetime":1000,"rotation":0,"brand":"NONE","species":"PLACEABLE","category":"misc","canBeSold":"true","showInStore":"true"}.items(): E.SubElement(sd,k).text=str(v)
 E.SubElement(E.SubElement(sd,"functions"),"function").text=desc
 brush=E.SubElement(sd,"brush")
 for k,v in {"type":"placeable","category":"buildings","tab":"contractorsYard"}.items():E.SubElement(brush,k).text=v
 base=E.SubElement(root,"base");E.SubElement(base,"filename").text=f"i3d/{m.name}.i3d";E.SubElement(base,"canBeDeleted").text="true"
 place=E.SubElement(root,"placement",useRandomYRotation="false",useManualYRotation="true")
 E.SubElement(E.SubElement(place,"testAreas"),"testArea",startNode="testStart",endNode="testEnd")
 E.SubElement(E.SubElement(root,"clearAreas"),"clearArea",startNode="clearStart",widthNode="clearWidth",heightNode="clearHeight")
 lev=E.SubElement(root,"leveling",requireLeveling="true",maxSmoothDistance="3",maxSlope="15",maxEdgeAngle="30")
 E.SubElement(E.SubElement(lev,"levelAreas"),"levelArea",startNode="levelStart",widthNode="levelWidth",heightNode="levelHeight",groundType="asphalt")
 E.SubElement(E.SubElement(root,"tipOcclusionUpdateAreas"),"tipOcclusionUpdateArea",startNode="updateStart",endNode="updateEnd")
 E.SubElement(E.SubElement(E.SubElement(root,"ai"),"updateAreas"),"updateArea",startNode="updateStart",endNode="updateEnd")
 water={"kind":"wash","rate":"120","capacity":"2000","halfWidth":"3","halfLength":"2","clearHeight":"5.5","cleanSeconds":"6","origin":"origin","spray":"spray","dryLamp":"dryLamp","activeLamp":"activeLamp"} if iswash else {"kind":"mains","rate":"250","radius":"25","tariff":"2.5","origin":"origin"}
 E.SubElement(root,"yardWater",**water)
 award=E.SubElement(root,"yardAward",root="itemRoot",translation="3.16 1.85 1.696" if iswash else "-0.25 0.99 0.486",rotation="0 0 0")
 E.SubElement(award,"line",text="{firm}",height=".025" if not iswash else ".01",size=".09",width=".58" if iswash else ".63",materialNode="signInk")
 if not iswash:E.SubElement(award,"line",text="MWC-250",height="-.055",size=".052",width=".55",materialNode="signInk")
 mp=E.SubElement(root,"i3dMappings")
 for k,v in mapping.items(): E.SubElement(mp,"i3dMapping",id=k,node=v)
 E.indent(root);E.ElementTree(root).write(out,encoding="utf-8",xml_declaration=True)
TEXTURED={"washConcrete","concrete","concreteEdge","darkConcrete","steel","steelDark","green","greenDark","mud","moss"}
def make_textures(out):
 from PIL import Image, ImageFilter
 import numpy as np
 path=out/"images"/"yardWater";path.mkdir(parents=True,exist_ok=True)
 for i,k in enumerate(sorted(TEXTURED)):
    rng=np.random.default_rng(190+i)
    low=Image.fromarray(rng.integers(0,255,(32,32),dtype=np.uint8)).resize((512,512),Image.Resampling.BICUBIC)
    noise=(np.array(low,dtype=np.float32)/255-.5)*.18+rng.normal(0,.035,(512,512))
    pits=rng.random((512,512))<.015
    noise[pits]-=.13
    colour=np.array(P[k])[None,None,:]+noise[:,:,None]
    if k=="washConcrete":
        yy,xx=np.mgrid[0:512,0:512];x=(xx/511-.5)*7;z=(yy/511-.5)*12
        bands=np.exp(-((x-1.65-.1*np.sin(z*.8))/.44)**2)+np.exp(-((x+1.65+.12*np.sin(z*.7))/.44)**2)
        humidity=np.exp(-(z/2.3)**2)*.07
        stains=np.clip(bands*(.075+.045*np.cos(z*4)+noise*.28)+humidity,0,.22)
        colour-=stains[:,:,None]*np.array([.85,1,1.2])[None,None,:]
        # Edge moss and rusty water streaks near the post anchors.
        edge=np.clip((np.abs(x)-3.05)/.45,0,1)*np.clip((noise+.07)*1.4,0,.25)
        colour+=edge[:,:,None]*np.array([-.14,.015,-.11])[None,None,:]
    rgb=np.uint8(np.clip(colour*255,0,255))
    Image.fromarray(rgb,"RGB").save(path/(k+".dds"))
    Image.fromarray(rgb,"RGB").save(path/(k+".png"))
def main():
 out=Path(sys.argv[1]); (out/"i3d").mkdir(parents=True,exist_ok=True);(out/"xml").mkdir(exist_ok=True)
 make_textures(out)
 for m in [wash(),mains()]:
    maps=generate_i3d(m,out/"i3d"/(m.name+".i3d"));generate_xml(m,maps,out/"xml"/(m.name+".xml"))
    print(m.name,len(m.parts),"parts",len(m.collisions),"collision boxes")
if __name__=="__main__":main()
