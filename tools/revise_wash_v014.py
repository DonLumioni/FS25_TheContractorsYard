"""AWB-120 native GIANTS particle migration. Input must be the exact v0.3.13.0 test ZIP."""
import sys, math, hashlib, zipfile, copy, xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np

BASE, OUT = map(Path,sys.argv[1:])
assert hashlib.sha256(BASE.read_bytes()).hexdigest() == 'fa400d8837b6fd4105a82f18a8c6f2a7395ee2dc1ed6886d1e78c2c1fc789483'
assert BASE.resolve()!=OUT.resolve()
def unit(a):
    a=np.asarray(a,dtype=float); return a/np.linalg.norm(a)
def fmt(a): return ' '.join(f'{x:.6f}' for x in a)
def xml(r): return ET.tostring(r,encoding='utf-8',xml_declaration=True)

NATIVE = r'''-- Native GIANTS WASHER_WATER; original non-rendered nozzle emitter meshes.
-- Speeds in metres/ms; normal/tangent are directional factors, lifespan in ms.
-- Equal-area tiny emitter faces put droplets at the physical brass nozzle tips.
-- Nine banks, two profiles each. Only clones are modified, not the shared template.
local function clearNative(s)
    if s.nativeParticles then
        for _,ps in ipairs(s.nativeParticles) do
            pcall(ParticleUtil.setEmittingState,ps,false)
            pcall(ParticleUtil.deleteParticleSystem,ps)
        end
    end
    s.nativeParticles=nil
    s.nativeEmitting=false
end
local function warnNative(s,reason)
    if not s.nativeWarned then
        print("[Contractors Yard AWB-120] Native water unavailable: "..tostring(reason))
        s.nativeWarned=true
    end
end
local function ensureNative(s)
    if s.nativeParticles then return true end
    if s.nativeFailed then return false end
    if not g_particleSystemManager or not ParticleUtil or not g_particleSystemManager.getParticleSystem then
        warnNative(s,"particle manager not ready")
        return false
    end
    local template=g_particleSystemManager:getParticleSystem("WASHER_WATER")
    if not template or not template.shape then
        warnNative(s,"WASHER_WATER template not available")
        return false
    end
    if not s.spray or s.spray==0 then
        warnNative(s,"missing emitter root"); s.nativeFailed=true; return false
    end
    local children={}
    for i=0,getNumOfChildren(s.spray)-1 do children[#children+1]=getChildAt(s.spray,i) end
    if #children~=18 then
        warnNative(s,"expected 18 emitter banks; found "..#children)
        s.nativeFailed=true; return false
    end
    s.nativeParticles={}
    local ok,err=pcall(function()
        local originalGeometry=getGeometry(template.shape)
        for i,emitter in ipairs(children) do
            local mist=i%2==0
            local top=math.floor((i-1)/2)%3==2
            local nozzleCount=top and 7 or 6
            local ps=ParticleUtil.copyParticleSystem(nil,nil,template,emitter)
            assert(ps and ps.shape and ps.shape~=template.shape,"native clone missing")
            s.nativeParticles[#s.nativeParticles+1]=ps
            local geometry=getGeometry(ps.shape)
            assert(geometry and geometry~=0 and geometry~=originalGeometry,"native particle geometry not independent")
            ParticleUtil.setEmittingState(ps,false)
            ParticleUtil.setParticleSystemSpeed(ps,mist and (top and 0.006 or 0.0045) or (top and 0.015 or 0.012))
            ParticleUtil.setParticleSystemSpeedRandom(ps,mist and 0.0025 or 0.003)
            ParticleUtil.setParticleSystemNormalSpeed(ps,1)
            ParticleUtil.setParticleSystemTangentSpeed(ps,mist and 0.65 or 0.10)
            ParticleUtil.setParticleLifespan(ps,mist and (top and 540 or 480) or (top and 300 or 225))
            -- Explicit bounded emission, avoiding arbitrary huge count multipliers.
            setNumOfParticlesToEmitPerMs(geometry,nozzleCount*(mist and 0.019 or 0.055))
            setMaxNumOfParticles(geometry,mist and 100 or 160)
            ParticleUtil.setEmitCountScale(ps,1)
            local sx=ParticleUtil.getParticleSystemSpriteScaleX(ps)
            local sy=ParticleUtil.getParticleSystemSpriteScaleY(ps)
            ParticleUtil.setParticleSystemSpriteScaleX(ps,math.max(0.001,sx*(mist and 0.90 or 0.45)))
            ParticleUtil.setParticleSystemSpriteScaleY(ps,math.max(0.001,sy*(mist and 0.90 or 0.70)))
            ParticleUtil.setParticleSystemVelocityScale(ps,0)
        end
    end)
    if not ok then
        clearNative(s); s.nativeFailed=true; warnNative(s,err); return false
    end
    s.nativeEmitting=false
    print("[Contractors Yard AWB-120] Native GIANTS WASHER_WATER ready: 18 banks / 57 nozzle positions")
    return true
end
local function setNative(s,enabled)
    if enabled and not ensureNative(s) then return end
    if not s.nativeParticles or s.nativeEmitting==enabled then return end
    for _,ps in ipairs(s.nativeParticles) do ParticleUtil.setEmittingState(ps,enabled) end
    s.nativeEmitting=enabled
end
'''
with zipfile.ZipFile(BASE) as src:
    r=ET.fromstring(src.read('i3d/agriculturalWashBay.i3d'))
    shapes=r.find('Shapes'); scene=r.find('Scene'); root=scene[0]
    spray=next(n for n in root if n.get('name')=='spray')
    original_body=[ET.tostring(n) for n in root if n is not spray]
    preserved_shapes={s.get('shapeId'):ET.tostring(s) for s in shapes if not 18<=int(s.get('shapeId'))<=33}
    for n in list(spray): spray.remove(n)
    spray.set('visibility','true')
    for s in list(shapes):
        if 18<=int(s.get('shapeId'))<=33: shapes.remove(s)
    for section,attr in [('Files','fileId'),('Materials','materialId')]:
        parent=r.find(section)
        for e in list(parent):
            if e.get(attr) in ('25','26'): parent.remove(e)
    bank=0; actual_nozzles=0
    for row,z in enumerate((-1.5,0,1.5)):
        groups=[]
        for side in (-1,1):
            groups.append(([(side*2.945,y,z) for y in (.4,1,1.75,2.55,3.4,4.2)],(-side,-.045,0)))
        groups.append(([(x,5.405,z) for x in (-2.55,-1.7,-.85,0,.85,1.7,2.55)],(0,-1,0)))
        for nozzles,axis in groups:
            actual_nozzles+=len(nozzles)
            for mist in (False,True):
                bank+=1
                name=f'native_{row+1}_{(bank-1)//2%3+1}_'+('mist' if mist else 'jet')
                shape_id=52+bank; node_id=80+bank
                shape=ET.SubElement(shapes,'IndexedTriangleSet',name=name,shapeId=str(shape_id),bvCenter='0 0 0',bvRadius='7')
                vv=ET.SubElement(shape,'Vertices',count=str(len(nozzles)*4),normal='true',uv0='true')
                tt=ET.SubElement(shape,'Triangles',count=str(len(nozzles)*2))
                for j,p in enumerate(nozzles):
                    p=np.array(p); n=unit(np.array(axis)+np.array((0,.018*((j%3)-1),.035*((j%3)-1))))
                    u=unit(np.cross((0,0,1),n)); v=np.cross(n,u)
                    # Original invisible equal-area emission patch, not a visible water mesh.
                    size=.010 if not mist else .014
                    p=p+n*(.008 if not mist else .016)
                    for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                        q=p+size*(a*u+b*v)
                        ET.SubElement(vv,'v',p=fmt(q),n=fmt(n),t0=fmt(((a+1)/2,(b+1)/2)))
                    for t in ((0,1,2),(0,2,3)): ET.SubElement(tt,'t',vi=' '.join(str(4*j+k) for k in t))
                    assert np.dot(np.cross(u,v),n)>.999
                sub=ET.SubElement(shape,'Subsets',count='1')
                ET.SubElement(sub,'Subset',firstVertex='0',numVertices=str(len(nozzles)*4),firstIndex='0',numIndices=str(len(nozzles)*6))
                ET.SubElement(spray,'Shape',nodeId=str(node_id),name=name,shapeId=str(shape_id),materialIds='20',nonRenderable='true',castsShadows='false',receiveShadows='false')
    assert bank==18 and actual_nozzles==57
    assert [ET.tostring(n) for n in root if n is not spray]==original_body
    assert all(ET.tostring(s)==preserved_shapes[s.get('shapeId')] for s in shapes if s.get('shapeId') in preserved_shapes)
    p=ET.fromstring(src.read('xml/agriculturalWashBay.xml'))
    maps=p.find('i3dMappings')
    for m in list(maps):
        if m.get('id','').startswith('sprayPhase'): maps.remove(m)
    code=src.read('scripts/PlaceableYardWater.lua').decode()
    code=code.replace('W.SPRAY_FRAME_MS = 46\n','')
    a=code.index('-- Client-only animated'); b=code.index('local function applyVisuals',a)
    code=code[:a]+NATIVE+code[b:]
    code=code.replace('        show(s.spray,washing)','        setNative(s,washing and s.ready)')
    a=code.index('        if washing then\n');b=code.index('        if s.samples',a)
    code=code[:a]+'        if washing and s.ready then self:raiseActive() end\n'+code[b:]
    a=code.index('local function updateVisuals');b=code.index('function W.registerOverwrittenFunctions',a)
    code=code[:a]+'''local function updateVisuals(self,s,dt)
    if not self.isClient or s.kind~="wash" or s.state~=W.STATE.WASHING then return end
    self:raiseActive()
    -- Retry a temporarily unavailable template at most once every two seconds.
    if not s.nativeParticles and not s.nativeFailed then
        s.nativeRetry=(s.nativeRetry or 0)+math.max(0,dt)
        if s.nativeRetry>=2000 then s.nativeRetry=0; setNative(s,true) end
    end
end
'''+code[b:]
    a=code.index('        s.phases={};');b=code.index('        if g_soundManager',a)
    code=code[:a]+code[b:]
    code=code.replace('        s.ready=false\n        if s.samples','        s.ready=false\n        clearNative(s)\n        if s.samples')
    assert 'setFrame' not in code and 's.phases' not in code
    mod=src.read('modDesc.xml').replace(b'<version>0.3.13.0</version>',b'<version>0.3.14.0</version>')
    changes={'i3d/agriculturalWashBay.i3d':xml(r),'xml/agriculturalWashBay.xml':xml(p),'scripts/PlaceableYardWater.lua':code.encode(),'modDesc.xml':mod}
    # Keep shared texture files because MWC-250 still references them.
    remove=set()
    with zipfile.ZipFile(OUT,'w') as dst:
        for info in src.infolist():
            if info.filename not in remove: dst.writestr(copy.copy(info),changes.get(info.filename,src.read(info.filename)))
    with zipfile.ZipFile(OUT) as dst:
        assert dst.testzip() is None
        assert set(src.namelist())-set(dst.namelist())==remove
        assert {n for n in dst.namelist() if src.read(n)!=dst.read(n)}==set(changes)
        assert len(ET.fromstring(dst.read('modDesc.xml')).find('storeItems'))==20
    print('PASS: exact baseline, 18 invisible emitter banks, 57 nozzles, body/collisions identical, ZIP CRC, 20 store entries, 4 changed/0 removed files.')
    print('SHA256:',hashlib.sha256(OUT.read_bytes()).hexdigest())
