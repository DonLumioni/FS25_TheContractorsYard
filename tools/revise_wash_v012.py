from pathlib import Path
import zipfile, xml.etree.ElementTree as ET, math, struct, subprocess, tempfile
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from collections import defaultdict
import hashlib, json, sys
if len(sys.argv)!=3: raise SystemExit('Usage: python revise_wash_v012.py BASE_0.3.11.0.zip OUTPUT_0.3.12.0.zip')
BASE=Path(sys.argv[1]); OUT=Path(sys.argv[2])
if BASE.resolve()==OUT.resolve(): raise SystemExit('Refusing to overwrite the baseline ZIP')
rng=np.random.default_rng(12031)
def norm(a):
 a=np.array(a,float)
 return a/max(1e-12,np.linalg.norm(a))
def fmt(a):return ' '.join(f'{v:.6f}' for v in a)
def dds(im,compression):
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);im.save(p/'src.png')
  subprocess.run(['magick',str(p/'src.png'),'-define','dds:compression='+compression,'-define','dds:mipmaps='+str(int(math.log2(max(im.size)))+1),str(p/'out.dds')],check=True)
  data=(p/'out.dds').read_bytes()
  assert data[:4]==b'DDS '
  return data

def seamless_noise(n,sigma):
 a=gaussian_filter(rng.standard_normal((n,n),dtype=np.float32),sigma,mode='wrap')
 return (a-a.mean())/(a.std()+1e-6)
def steel_texture(n=2048,dark=False):
 # subtle, continuous galvanised texture: small zinc crystal variation with fine grain,
 # not a high-contrast tiled pixel pattern.
 micro=seamless_noise(n,.65); fine=seamless_noise(n,2.3); med=seamless_noise(n,8); broad=seamless_noise(n,30)
 level=(102 if dark else 158)+micro*(1.7 if dark else 2.2)+fine*2.1+med*2.9+broad*1.6
 # subtle directional brushed grain, softly varied rather than black/white streaks
 grain=gaussian_filter(rng.standard_normal((n,n),dtype=np.float32),(12,.6),mode='wrap')
 grain=grain/(grain.std()+1e-6)
 level+=grain*1.2
 rgb=np.stack([level-2,level,level+1],axis=-1)
 return Image.fromarray(np.uint8(np.clip(rgb,0,255)),'RGB')
def spray_texture(mist=False,n=512):
 # V runs along the nozzle jet, U across it. Both ends and edges fade.
 u=np.linspace(-1,1,n,dtype=np.float32)[None,:]
 v=np.linspace(0,1,n,dtype=np.float32)[:,None]
 edge=np.maximum(0,1-np.abs(u))
 fade=np.minimum(1,v/.035)*np.minimum(1,(1-v)/.22)
 if mist:
  alpha=35*np.exp(-3.9*u*u)*edge**.6*fade
  detail=seamless_noise(n,7)
  alpha*=np.clip(1+detail*.21,.3,1.5)
 else:
  core=np.exp(-12*u*u)
  feather=np.exp(-2.9*u*u)*edge
  variation=.88+.12*np.sin(38*v+11*u)
  alpha=(99*core+30*feather)*fade*variation
  alpha*=(.95-.37*v)
 rgb=np.zeros((n,n,4),np.uint8)
 rgb[:,:,:3]=(218,231,237) if not mist else (216,227,231)
 rgb[:,:,3]=np.uint8(np.clip(alpha,0,255))
 return Image.fromarray(rgb,'RGBA')
def smooth_mesh(shape):
 vs=shape.find('Vertices'); groups=defaultdict(list)
 normals=[]
 for i,v in enumerate(vs):
  groups[tuple(round(float(x),5) for x in v.get('p').split())].append(i)
  normals.append(norm([float(x) for x in v.get('n').split()]))
 n=np.array(normals); count=0
 for inds in groups.values():
  arr=n[inds]
  # Merge near-aligned face normals at shared vertices; retain hard 90-degree corners.
  unique=np.unique(np.round(arr,5),axis=0)
  for i in inds:
   good=unique[unique@n[i]>.79]
   new=norm(good.sum(0))
   if np.linalg.norm(new-n[i])>1e-4:
    vs[i].set('n',fmt(new));count+=1
 return count

# Nozzle tips obtained from the existing brass and zinc geometry.
nozzles=[]
for z in (-1.5,0,1.5):
 for sign in (-1,1):
  for y in (.4,1,1.75,2.55,3.4,4.2):
   nozzles.append((np.array([sign*2.945,y,z]),np.array([-sign,0,0]),2.65 if y>.65 else 2.2))
 for x in (-2.55,-1.7,-.85,0,.85,1.7,2.55):
  nozzles.append((np.array([x,5.405,z]),np.array([0,-1,0]),4.95 if abs(x)>1.8 else 4.25))
assert len(nozzles)==57
def rebuild_shape(s,phase,mist):
 verts=[];tris=[]
 # Keyframed meshes: continuous ribbons, variable spray envelope, not disconnected particles.
 def quad(p1,p2,p3,p4,uvs):
  n=norm(np.cross(p2-p1,p3-p1))
  k=len(verts)
  verts.extend([(p1,n,uvs[0]),(p2,n,uvs[1]),(p3,n,uvs[2]),(p4,n,uvs[3])])
  # double-sided geometry (material remains compatible with existing rendering)
  tris.extend([(k,k+1,k+2),(k,k+2,k+3),(k+2,k+1,k),(k+3,k+2,k)])
 for ni,(o,axis,length) in enumerate(nozzles):
  a=2*math.pi*phase/8+ni*.73
  vertical=abs(axis[1])>.9
  for plane in (0,1):
   # Orthogonal crossed ribbons so nozzles read from front or side.
   side=np.array([1,0,0]) if vertical and plane==0 else np.array([0,0,1]) if (vertical or plane==1) else np.array([0,1,0])
   steps=7; nodes=[]
   for j in range(steps+1):
    t=j/steps
    if mist:
     # Start mist after atomisation, no broad white cloud at the nozzle.
     q=.18+.82*t
     width=.035+(.21 if vertical else .19)*q**1.2
    else:
     q=t
     width=.010+(.060 if vertical else .055)*q**.82
    wiggle=.017*math.sin(a+q*7)*q
    center=o+axis*length*q
    if not vertical:
     center=center+np.array([0,-min(o[1]-.09,.17)*q*q,wiggle])
    else:
     center=center+np.array([wiggle,0,.014*math.cos(a+q*5)*q])
    width*=1+.09*math.sin(a+q*8)
    nodes.append((center-side*width,center+side*width,q))
   for j in range(steps):
    l,r,q=nodes[j];l2,r2,q2=nodes[j+1]
    # DDS vertical orientation does not matter to the edge fade; use consistent longitudinal UV.
    uv0=j/steps;uv1=(j+1)/steps
    quad(l,r,r2,l2,[(0,uv0),(1,uv0),(1,uv1),(0,uv1)])
 for c in list(s):s.remove(c)
 vv=ET.SubElement(s,'Vertices',count=str(len(verts)),normal='true',uv0='true')
 for p,n,uv in verts:ET.SubElement(vv,'v',p=fmt(p),n=fmt(n),t0=fmt(uv))
 tt=ET.SubElement(s,'Triangles',count=str(len(tris)))
 for t in tris:ET.SubElement(tt,'t',vi=' '.join(map(str,t)))
 ss=ET.SubElement(s,'Subsets',count='1')
 ET.SubElement(ss,'Subset',firstVertex='0',numVertices=str(len(verts)),firstIndex='0',numIndices=str(len(tris)*3))
 s.set('bvCenter','0 0 0');s.set('bvRadius',f'{max(np.linalg.norm(p) for p,_,_ in verts)+.03:.5f}')
 return len(tris)

with zipfile.ZipFile(BASE) as z:
 old=z.read('i3d/agriculturalWashBay.i3d')
 root=ET.fromstring(old)
 shapes=root.find('Shapes')
 before=sum(int(s.find('Triangles').get('count')) for s in shapes if 'sprayPhase' in s.get('name',''))
 smooth_count=0; after=0
 # Unique textures for the wash gantry, do not alter MWC or its assets.
 files=root.find('Files')
 for fileid,filename in [(5,'washSteelFine.dds'),(6,'washSteelDarkFine.dds')]:
  files.find(f"File[@fileId='{fileid}']").set('filename','../images/yardWater/'+filename)
 for s in shapes:
  name=s.get('name','')
  if name in ('body_steel','body_steelDark','body_zinc','body_brass','body_rubber'):
   smooth_count+=smooth_mesh(s)
  if name.startswith('sprayPhase'):
   phase=int(name.split('_')[0].replace('sprayPhase',''))-1
   after+=rebuild_shape(s,phase,name.endswith('_mist'))
 # white material tint would overexpose already light alpha, keep diffuse texture.
 root.find("Materials/Material[@name='steel']").set('specularColor','0.32 1 0')
 root.find("Materials/Material[@name='steelDark']").set('specularColor','0.20 1 0')
 # retain existing material IDs and alphaBlending; no new runtime API dependency
 tex={
  'images/yardWater/washSteelFine.dds':dds(steel_texture(), 'dxt1'),
  'images/yardWater/washSteelDarkFine.dds':dds(steel_texture(dark=True),'dxt1'),
  'images/yardWater/droplet.dds':dds(spray_texture(False),'dxt5'),
  'images/yardWater/mist.dds':dds(spray_texture(True),'dxt5')
 }
 # preserve header/schema attrs without changing scene hierarchy via ET namespace mapping
 ET.indent(root,space='  ')
 modified={'i3d/agriculturalWashBay.i3d':ET.tostring(root,encoding='utf-8',xml_declaration=True),
 'modDesc.xml':z.read('modDesc.xml').replace(b'<version>0.3.11.0</version>',b'<version>0.3.12.0</version>'), **tex}
 assert modified['modDesc.xml']!=z.read('modDesc.xml')
 with zipfile.ZipFile(OUT,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as out:
  for i in z.infolist():
   out.writestr(i,modified.pop(i.filename,z.read(i.filename)))
  for f,b in modified.items():out.writestr(f,b)
 print('smoothed vertices',smooth_count,'spray triangles before/after',before,after)
 print('SHA256',hashlib.sha256(OUT.read_bytes()).hexdigest())

