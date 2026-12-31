"""Original AWB-120 truss and turbulent visual effect patch. Requires v0.3.12.0 ZIP.
Usage: python revise_wash_v013.py INPUT.zip OUTPUT.zip
No third-party mesh or texture data is used.
"""
import sys, math, tempfile, subprocess, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from collections import defaultdict
assert len(sys.argv)==3
BASE,OUT=map(Path,sys.argv[1:]);assert BASE.resolve()!=OUT.resolve()
rng=np.random.default_rng(131213)
def unit(v):
 v=np.asarray(v,float);return v/max(1e-12,np.linalg.norm(v))
def fmt(v): return ' '.join(f'{a:.6f}' for a in v)
class Mesh:
 def __init__(self):self.v=[];self.t=[]
 def vertex(self,p,n,uv):self.v.append((np.asarray(p),np.asarray(n),uv));return len(self.v)-1
 def quad(self,p,n,uv,double=False):
  k=len(self.v)
  for j in range(4):self.vertex(p[j],n[j] if len(np.shape(n))==2 else n,uv[j])
  self.t.extend([(k,k+1,k+2),(k,k+2,k+3)])
  if double:self.t.extend([(k+2,k+1,k),(k+3,k+2,k)])
 def tube(self,a,b,r,n=16, caps=True):
  a,b=np.array(a,float),np.array(b,float);axis=unit(b-a);length=np.linalg.norm(b-a)
  if length<.0001:return
  e=unit(np.cross(axis,[0,0,1] if abs(axis[2])<.8 else [0,1,0]));f=np.cross(axis,e)
  ring=[e*math.cos(2*math.pi*i/n)+f*math.sin(2*math.pi*i/n) for i in range(n+1)]
  for i in range(n):
   c,d=ring[i:i+2];u=i/n;u2=(i+1)/n
   self.quad([a+r*c,a+r*d,b+r*d,b+r*c],[c,d,d,c],[(u,0),(u2,0),(u2,length),(u,length)])
  if caps:
   for i in range(n):
    c,d=ring[i:i+2]
    for ctr,normal,rev in [(a,-axis,True),(b,axis,False)]:
     k=len(self.v)
     for p,uv in [(ctr,(.5,.5)),(ctr+r*c,(.5+.49*math.cos(2*math.pi*i/n),.5+.49*math.sin(2*math.pi*i/n))),(ctr+r*d,(.5+.49*math.cos(2*math.pi*(i+1)/n),.5+.49*math.sin(2*math.pi*(i+1)/n)))]:self.vertex(p,normal,uv)
     self.t.append((k,k+2,k+1) if rev else (k,k+1,k+2))
 def box(self,lo,hi):
  lo=np.array(lo,float);hi=np.array(hi,float)
  for axis in range(3):
   j=(axis+1)%3;k=(axis+2)%3
   for sign in (-1,1):
    p=[]
    for u,v in [(0,0),(1,0),(1,1),(0,1)]:
     x=lo.copy();x[axis]=hi[axis] if sign>0 else lo[axis];x[j]=lo[j]+u*(hi[j]-lo[j]);x[k]=lo[k]+v*(hi[k]-lo[k]);p.append(x)
    if sign<0:p.reverse()
    no=np.zeros(3);no[axis]=sign
    self.quad(p,no,[(0,0),(1,0),(1,1),(0,1)])
 def from_old(self,shape,keep):
  old=shape.find('Vertices');uv=lambda v:tuple(map(float,v.get('t0').split()))
  p=np.array([list(map(float,v.get('p').split())) for v in old]);n=np.array([list(map(float,v.get('n').split())) for v in old])
  for tri in shape.find('Triangles'):
   ids=list(map(int,tri.get('vi').split()))
   if keep(p[ids]):
    j=len(self.v)
    for k in ids:self.vertex(p[k],n[k],uv(old[k]))
    self.t.append((j,j+1,j+2))
 def write(self,shape):
  for child in list(shape):shape.remove(child)
  vv=ET.SubElement(shape,'Vertices',count=str(len(self.v)),normal='true',uv0='true')
  for p,n,uv in self.v:ET.SubElement(vv,'v',p=fmt(p),n=fmt(n),t0=fmt(uv))
  tt=ET.SubElement(shape,'Triangles',count=str(len(self.t)))
  for tri in self.t:ET.SubElement(tt,'t',vi=' '.join(map(str,tri)))
  ss=ET.SubElement(shape,'Subsets',count='1')
  ET.SubElement(ss,'Subset',firstVertex='0',numVertices=str(len(self.v)),firstIndex='0',numIndices=str(len(self.t)*3))
  shape.set('bvCenter','0 0 0');shape.set('bvRadius',f'{max(np.linalg.norm(p) for p,_,_ in self.v)+.05:.5f}')
def dds(im,compression):
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);im.save(p/'src.png');subprocess.run(['magick',str(p/'src.png'),'-define','dds:compression='+compression,'-define','dds:mipmaps='+str(int(math.log2(max(im.size)))+1),str(p/'out.dds')],check=True)
  return (p/'out.dds').read_bytes()
def noise(n,sig,seed):
 g=np.random.default_rng(seed);q=gaussian_filter(g.standard_normal((n,n),dtype=np.float32),sig,mode='wrap');return q/(q.std()+1e-6)
def al_texture(n=2048):
 # Seamless brushed aluminium with restrained circumferential reflection bands.
 u=np.arange(n,dtype=np.float32)[None,:]/n
 grain=noise(n,(15,.6),67)
 base=183+17*np.cos(2*np.pi*(u-.19))+8*np.cos(4*np.pi*(u-.21))+2*grain+noise(n,2,68)*1.1
 return Image.fromarray(np.uint8(np.clip(np.stack([base-1,base,base+2],axis=-1),0,255)),'RGB')
def gloss_texture(n=512):
 # Neutral high-reflectivity grey map; avoid painted diffuse-only look.
 v=np.clip(181+noise(n,(9,1),42)*3,0,255).astype(np.uint8)
 return Image.fromarray(np.stack([v,v,v],axis=-1),'RGB')
def water_texture(mist,n=512):
 u=np.linspace(-1,1,n)[None,:];v=np.linspace(-1,1,n)[:,None]
 broad=noise(n,(12,9),12 if mist else 15)
 fine=noise(n,(2.5,1.5),13 if mist else 17)
 if mist:
  # Irregular atomised plume with feathered edges and no hard rectangle.
  r=np.sqrt((u*(1+.09*broad))**2+(v*(1+.08*broad))**2)
  a=82*np.maximum(0,1-r)**1.45*np.clip(.78+.21*broad+.08*fine,0,1.3)
 else:
  # Dense short wet core with a ragged boundary; broken streaks rather than a laser.
  core=np.exp(-8*(u+.075*broad)**2);edge=np.maximum(0,1-np.abs(v))**.30*np.maximum(0,1-np.abs(u))
  a=195*core*edge*np.clip(.82+.24*broad+.12*fine,.18,1.25)
 rgba=np.zeros((n,n,4),np.uint8);rgba[:,:,:3]=(224,235,241) if not mist else (218,227,232)
 rgba[:,:,3]=np.clip(a,0,230).astype(np.uint8);return Image.fromarray(rgba,'RGBA')

with zipfile.ZipFile(BASE) as z:
 root=ET.fromstring(z.read('i3d/agriculturalWashBay.i3d'));shapes=root.find('Shapes');scene=root.find('Scene')
 lookup={s.get('name'):s for s in shapes};metal=Mesh();dark=Mesh()
 # retain original pump elbow separately from old arches, and hardware around pumps/drains.
 metal.from_old(lookup['body_steel'],lambda p: p[:,0].max()>3.57 and p[:,1].max()<1.6)
 # old pipe collars and bulky cross bars are replaced by fabricated truss; retain drain, nozzle and pump fittings.
 def retain_dark(p):
  c=p.mean(0);x,y,zz=c
  if abs(x)>3.50 or abs(x)<2.9 or y<.16:return True
  if abs(y-4.75)<.13 or abs(y-2.72)<.035 or abs(y-.28)<.04:return False
  return True
 dark.from_old(lookup['body_steelDark'],retain_dark)

 # Two four-chord portal frames, connected by longitudinal braces. Original dimensions
 # fit same wash slab and nozzles; narrower separate pressure manifolds in all three rows.
 for zz in (-1.5,1.5):
  z0,z1=zz-.15,zz+.15
  for sign in (-1,1):
   inner,outer=sign*3.11,sign*3.43
   lo,hi=sorted((inner,outer))
   for x in (inner,outer):
    for zp in (z0,z1):metal.tube((x,.12,zp),(x,5.78,zp),.046,24)
   # X-braced faces, ladder ties between the four chords.
   levels=np.linspace(.18,5.58,10)
   for k,y in enumerate(levels):
    for zp in (z0,z1):metal.tube((inner,y,zp),(outer,y,zp),.021,12)
    for x in (inner,outer):metal.tube((x,y,z0),(x,y,z1),.021,12)
    if k<len(levels)-1:
     y2=levels[k+1]
     for zp in (z0,z1):metal.tube((inner,y,zp),(outer,y2,zp),.018,12);metal.tube((outer,y,zp),(inner,y2,zp),.018,12)
     for x in (inner,outer):metal.tube((x,y,z0),(x,y2,z1),.017,12)
   # box plate feet bolted to slab, dark steel backing isolator.
   metal.box((lo-.065,.075,z0-.075),(hi+.065,.11,z1+.075))
   dark.box((lo-.055,.055,z0-.065),(hi+.055,.075,z1+.065))
   for x in (lo-.035,hi+.035):
    for zp in (z0-.04,z1+.04):metal.tube((x,.11,zp),(x,.145,zp),.027,8)
   # collar sleeves and joint bands distinctly machined.
   for y in (2.08,4.02):
    for x in (inner,outer):
     for zp in (z0,z1):
      metal.tube((x,y-.055,zp),(x,y+.055,zp),.055,24)
      dark.tube((x,y-.038,zp),(x,y-.021,zp),.057,24)
      dark.tube((x,y+.021,zp),(x,y+.038,zp),.057,24)
  # Four horizontal chords with cross-bracing on front/back and underside.
  xl,xr=-3.43,3.43;yb,yt=5.55,5.89
  for y in (yb,yt):
   for zp in (z0,z1):metal.tube((xl,y,zp),(xr,y,zp),.047,24)
  xs=np.linspace(xl,xr,13)
  for k,x in enumerate(xs):
   for zp in (z0,z1):metal.tube((x,yb,zp),(x,yt,zp),.021,12)
   for y in (yb,yt):metal.tube((x,y,z0),(x,y,z1),.019,12)
   if k<len(xs)-1:
    x2=xs[k+1]
    for zp in (z0,z1):
     metal.tube((x,yb,zp),(x2,yt,zp),.018,12);metal.tube((x,yt,zp),(x2,yb,zp),.018,12)
    for y in (yb,yt):metal.tube((x,y,z0),(x2,y,z1),.017,12)
 for sign in (-1,1):
  for x in (sign*3.11,sign*3.43):
   for y in (1.0,2.8,4.7,5.76):metal.tube((x,y,-1.35),(x,y,1.35),.027,16)
  metal.tube((sign*3.27,3.8,-1.35),(sign*3.27,4.7,1.35),.022,16)
 for x in (-3.11,-1.55,0,1.55,3.11):
  metal.tube((x,5.76,-1.35),(x,5.76,1.35),.027,16)
 # thinner dedicated manifolds: align with existing nozzle stems. Middle row suspended from longitudinal carrier.
 for zz in (-1.5,0,1.5):
  for sign in (-1,1):
   metal.tube((sign*3.105,.16,zz),(sign*3.105,5.535,zz),.047,24)
   for y in (.4,1,1.75,2.55,3.4,4.2):
    metal.tube((sign*3.105,y,zz),(sign*3.019,y,zz),.028,16)
   for y in (.75,2.8,4.7):
    dark.tube((sign*3.105,y-.025,zz),(sign*3.105,y+.025,zz),.055,16)
  metal.tube((-3.105,5.535,zz),(3.105,5.535,zz),.045,24)
  for x in (-2.55,-1.7,-.85,0,.85,1.7,2.55):
   metal.tube((x,5.535,zz),(x,5.48,zz),.027,16)
 for x in (-3.105,0,3.105):metal.tube((x,5.535,0),(x,5.76,0),.035,16)
 # Longitudinal feed connection to pump elbow at the original location.
 metal.tube((3.105,1.10,-1.5),(3.105,1.10,1.5),.042,24)
 metal.tube((3.105,1.10,0),(3.62,1.10,.10),.043,24)
 metal.write(lookup['body_steel']);dark.write(lookup['body_steelDark'])
 # Keep all mapped scene nodes, widen only existing gantry collision boxes to fit the new structure.
 for shape in shapes:
  name=shape.get('name')
  if name not in ('columnCollision','beamCollision'):continue
  old=np.array([list(map(float,v.get('p').split())) for v in shape.find('Vertices')]);lo=old.min(0);hi=old.max(0);zz=(lo[2]+hi[2])/2
  if abs(zz)>1:
   if name=='columnCollision':
    sign=1 if lo[0]>0 else -1;lo[0],hi[0]=sorted((sign*3.045,sign*3.48));lo[2],hi[2]=zz-.20,zz+.20;hi[1]=5.94
   else:lo[0],hi[0]=-3.48,3.48;lo[1],hi[1]=5.50,5.94;lo[2],hi[2]=zz-.20,zz+.20
  else:
   if name=='columnCollision':
    sign=1 if lo[0]>0 else -1;lo[0],hi[0]=sorted((sign*3.045,sign*3.16));lo[2],hi[2]=-.065,.065;hi[1]=5.54
   else:lo[0],hi[0]=-3.16,3.16;lo[1],hi[1]=5.49,5.59;lo[2],hi[2]=-.065,.065
  m=Mesh();m.box(lo,hi);m.write(shape)
 scene.find(".//TransformGroup[@name='testEnd']").set('translation','4.35000 6.15000 6.10000')

 # Physically suggestive pressure stream: concentrated short core -> moving broken packets -> diffuse mist.
 nozzles=[]
 for zz in (-1.5,0,1.5):
  for sign in (-1,1):
   for y in (.4,1,1.75,2.55,3.4,4.2):
    nozzles.append((np.array([sign*2.945,y,zz]),np.array([-sign,-.045,0.0]),2.55 if y>.65 else 2.15))
  for x in (-2.55,-1.7,-.85,0,.85,1.7,2.55):
   nozzles.append((np.array([x,5.405,zz]),np.array([0,-1,0]),4.25 if abs(x)<1.8 else 4.7))
 assert len(nozzles)==57
 def ribbon(mesh,a,b,w0,w1,side):
  n=unit(np.cross(side,b-a));mesh.quad([a-side*w0,a+side*w0,b+side*w1,b-side*w1],n,[(0,0),(1,0),(1,1),(0,1)],True)
 def puff(mesh,p,r,axis,angle):
  e=unit(np.cross(axis,[0,0,1] if abs(axis[2])<.85 else [1,0,0]));f=np.cross(axis,e)
  e2=e*math.cos(angle)+f*math.sin(angle);f2=np.cross(axis,e2)
  # two intersecting ellipses in non-axis-aligned planes
  for side in (e2,f2):ribbon(mesh,p-axis*r*.85,p+axis*r*.85,r,r,side)
 for phase in range(8):
  jets=Mesh();mist=Mesh()
  for ni,(o,axis,L) in enumerate(nozzles):
   g=np.random.default_rng(61333+ni*97)
   vertical=abs(axis[1])>.8
   axis=unit(axis+np.array([g.uniform(-.045,.045) if vertical else 0,0,g.uniform(-.065,.065)]))
   e=unit(np.cross(axis,[0,0,1]));f=np.cross(axis,e)
   coreL=g.uniform(.44,.86)
   # forceful core is strong but short; atomisation begins within the first metre
   for side in (e,f):ribbon(jets,o,o+axis*coreL,.014,.046,side)
   # Independent advection offsets keep streams from pulsing in lockstep.
   for j in range(15):
    q=((j+phase/8+g.random()*.7)/15)%1
    if q<.15:continue
    d=coreL+(L-coreL)*q
    scatter=(.025+.24*q**1.35)
    pos=o+axis*d+e*g.normal(0,scatter*.45)+f*g.normal(0,scatter*.55)
    if not vertical:pos[1]-=min(.18,max(.02,o[1]-.14))*q*q
    seg=g.uniform(.085,.245)*(1-.24*q)
    direction=unit(axis+e*g.uniform(-.12,.12)+f*g.uniform(-.12,.12))
    side=unit(np.cross(direction,e if j%2 else f))
    width=g.uniform(.018,.049)*(1+.55*q)
    ribbon(jets,pos-direction*seg*.5,pos+direction*seg*.5,width,width*.65,side)
   # dispersed overlapping spray patches behind the concentrated stream;
   # irregular impact-region fog, not a single uniform cloud across the bay.
   for j in range(8):
    q=.18+.8*((j+phase/8+g.random()*.8)/8%1)
    dist=coreL+(L-coreL)*q
    p=o+axis*dist+e*g.normal(0,.045+.15*q)+f*g.normal(0,.045+.17*q)
    if not vertical:p[1]=max(.13,p[1]-min(.20,o[1]-.12)*q*q)
    r=g.uniform(.10,.21)+.14*q
    puff(mist,p,r,axis,g.uniform(0,math.pi))
  jets.write(lookup[f'sprayPhase{phase+1}_droplet']);mist.write(lookup[f'sprayPhase{phase+1}_mist'])
 # Original diffuse and gloss map, standard I3D material. Keep shader compatibility:
 # no third-party atlas or unverified tangent-based normal-map path.
 files=root.find('Files');files.find("File[@fileId='5']").set('filename','../images/yardWater/aluminiumTruss.dds')
 ET.SubElement(files,'File',fileId='27',filename='../images/yardWater/aluminiumGloss.dds')
 mat=root.find("Materials/Material[@name='steel']")
 mat.set('specularColor','0.88 1 0');ET.SubElement(mat,'Glossmap',fileId='27')
 changes={'i3d/agriculturalWashBay.i3d':b'', 'modDesc.xml':z.read('modDesc.xml').replace(b'<version>0.3.12.0</version>',b'<version>0.3.13.0</version>'),
 'images/yardWater/aluminiumTruss.dds':dds(al_texture(),'dxt1'),
 'images/yardWater/aluminiumGloss.dds':dds(gloss_texture(),'dxt1'),
 'images/yardWater/droplet.dds':dds(water_texture(False),'dxt5'),
 'images/yardWater/mist.dds':dds(water_texture(True),'dxt5')}
 assert changes['modDesc.xml']!=z.read('modDesc.xml')
 ET.indent(root,space='  ');changes['i3d/agriculturalWashBay.i3d']=ET.tostring(root,encoding='utf-8',xml_declaration=True)
 with zipfile.ZipFile(OUT,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as out:
  for i in z.infolist():out.writestr(i,changes.pop(i.filename,z.read(i.filename)))
  for f,b in changes.items():out.writestr(f,b)
 print('Truss triangles:',len(metal.t),'dark hardware triangles:',len(dark.t),'spray triangles per phase:',len(jets.t)+len(mist.t))
