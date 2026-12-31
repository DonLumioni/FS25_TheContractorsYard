# water.py <Yard 0.3.16.3 zip> <new zip>
# The wash bay sprays with the water of the game's own pressure washer: its jet on every nozzle and its
# mist on every third one. Both are cloned from the game's lance while the wash bay loads; nothing of the
# game is copied into the mod. The pictures from before stay in the i3d and are used if the lance is not found.
import sys, zipfile
src, dst = sys.argv[1:3]
LANCE = "$data/handTools/kaercher/hds9184M/hds9184MLance.i3d"
rows, i = [], 0
Z = (-1.5, 0, 1.5)
def add(x, y, d, reach, k):
    for j, z in enumerate(Z):
        rows.append(f'      <nozzle position="{x:g} {y:g} {z:g}" direction="{d}" reach="{reach}"' + (' mist="true"' if j == k % 3 else '') + ' />\n')
for side in (-1, 1):
    for k, y in enumerate((.4, 1, 1.75, 2.55, 3.4, 4.2)): add(2.98 * side, y, f"{-side} 0 0", 1.6, k + (side > 0))
for k, x in enumerate((-2.55, -1.7, -.85, 0, .85, 1.7, 2.55)): add(x, 5.44, "0 -1 0", 2, k)
assert len(rows) == 57
XML = f'''    <water filename="{LANCE}" jet="0|0|0|0" mist="0|0|0|1" forward="0|4">
{"".join(rows)}      <jet>
        <effectNode effectNode="0&gt;" materialType="WASHER" fadeTime="0.3" />
      </jet>
      <mist>
        <effectNode effectNode="0&gt;" effectClass="ParticleEffect" particleType="WASHER_WATER" emitCountScale="3500" />
      </mist>
    </water>
  </yardWater>'''
def edit(s, pairs):
    for a, b in pairs: assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
    return s
LUA = [
('''        SoundManager.registerSampleXMLPaths(schema,key..".sounds","water")
    end
''', '''        SoundManager.registerSampleXMLPaths(schema,key..".sounds","water")
    end
    local water=key..".water"
    schema:register(XMLValueType.STRING,water.."#filename","The game's pressure washer lance")
    schema:register(XMLValueType.STRING,water.."#jet","Its water jet, child numbers from the root of the file")
    schema:register(XMLValueType.STRING,water.."#mist","The shape its mist comes from")
    schema:register(XMLValueType.STRING,water.."#forward","A node whose z axis points where the lance sprays")
    schema:register(XMLValueType.STRING,water..".nozzle(?)#position","x y z in metres")
    schema:register(XMLValueType.STRING,water..".nozzle(?)#direction","Where it sprays, x y z")
    schema:register(XMLValueType.FLOAT,water..".nozzle(?)#reach","Length of the jet in metres")
    schema:register(XMLValueType.BOOL,water..".nozzle(?)#mist","Mist as well as a jet")
    EffectManager.registerEffectXMLPaths(schema,water..".jet")
    EffectManager.registerEffectXMLPaths(schema,water..".mist")
'''),
('''-- Client-only animated alpha-sprite spray; no new nodes are generated during play.
''', '''local function numbers(text)
    local v={}
    for n in string.gmatch(text or "","%S+") do v[#v+1]=tonumber(n) end
    return v[1] or 0,v[2] or 0,v[3] or 0
end
local function findChild(node,path)
    for i in string.gmatch(path or "","%d+") do
        local index=tonumber(i)
        if node==nil or index>=getNumOfChildren(node) then return nil end
        node=getChildAt(node,index)
    end
    return path~=nil and node or nil
end
-- Puts a copy of one of the lance's shapes on a nozzle, turned so that it sprays along the nozzle's
-- z axis. With a reach it is scaled to that length and starts at the nozzle, wherever its own middle is.
local function putOnNozzle(shape,forward,nozzle,reach)
    local fx,fy,fz=localDirectionToLocal(shape,forward,0,0,1)
    local ux,uy,uz=localDirectionToLocal(shape,forward,0,1,0)
    local sx,sy,sz=getScale(shape)
    local cx,cy,cz,radius=getShapeBoundingSphere(shape)
    local node=clone(shape,false,false,false)
    link(nozzle,node)
    setTranslation(node,0,0,0)
    setDirection(node,fx,fy,fz,ux,uy,uz)
    local start=0
    if reach~=nil and radius>0.01 then
        local size=reach/(2*radius)
        sx,sy,sz=size,size,size
        start=reach/2
    end
    setScale(node,sx,sy,sz)
    local x,y,z=localToLocal(node,nozzle,cx,cy,cz)
    setTranslation(node,-x,-y,start-z)
    return node
end
-- The water of the game's own pressure washer. Returns false when the lance is not as expected.
local function loadWater(self,s,xml,key)
    if g_effectManager==nil or not xml:hasProperty(key) then return false end
    local filename=xml:getValue(key.."#filename")
    if filename==nil or s.spray==nil or s.spray==0 then return false end
    local lance,requestId=g_i3DManager:loadSharedI3DFile(Utils.getFilename(filename,self.baseDirectory),false,false)
    s.lanceRequestId=requestId
    if lance==nil or lance==0 then
        Logging.warning("TheContractorsYard: the pressure washer's water was not found, the wash bay uses its own pictures")
        return false
    end
    local jet=findChild(lance,xml:getValue(key.."#jet"))
    local mist=findChild(lance,xml:getValue(key.."#mist"))
    local forward=findChild(lance,xml:getValue(key.."#forward"))
    if jet==nil or mist==nil or forward==nil or not getHasClassId(jet,ClassIds.SHAPE) or not getHasClassId(mist,ClassIds.SHAPE) then
        Logging.warning("TheContractorsYard: the pressure washer looks different, the wash bay uses its own pictures")
        delete(lance)
        return false
    end
    local effects,jets,mists={},0,0
    local function load(node,what)
        for _,effect in ipairs(g_effectManager:loadEffect(xml,key.."."..what,{{node=node}},self,nil)) do
            effects[#effects+1]=effect
        end
    end
    local parent=getParent(s.spray)
    xml:iterate(key..".nozzle",function(_,k)
        local nozzle=createTransformGroup("nozzle")
        link(parent,nozzle)
        setTranslation(nozzle,numbers(xml:getValue(k.."#position")))
        local x,y,z=numbers(xml:getValue(k.."#direction"))
        if math.abs(y)>0.9 then setDirection(nozzle,x,y,z,0,0,1) else setDirection(nozzle,x,y,z,0,1,0) end
        local node=putOnNozzle(jet,forward,nozzle,xml:getValue(k.."#reach",1.6))
        setVisibility(node,false) -- the effect shows it when it starts
        load(node,"jet")
        jets=jets+1
        if xml:getValue(k.."#mist",false) then
            load(putOnNozzle(mist,forward,nozzle),"mist")
            mists=mists+1
        end
    end)
    local _,_,_,radius=getShapeBoundingSphere(jet)
    delete(lance)
    if #effects==0 then return false end
    g_effectManager:setEffectTypeInfo(effects,FillType.WATER)
    s.water=effects
    Logging.info("TheContractorsYard: wash bay water from the game's pressure washer, %d jets (%.2f m in the game) and %d mists",jets,radius*2,mists)
    return true
end
-- Client-only animated alpha-sprite spray; no new nodes are generated during play.
-- Only used when the game's own water could not be loaded.
'''),
('''        show(s.spray,washing)
''', '''        show(s.spray,washing and s.water==nil)
        if s.water~=nil and washing~=(s.waterRuns==true) then
            s.waterRuns=washing
            if washing then g_effectManager:startEffects(s.water) else g_effectManager:stopEffects(s.water) end
        end
'''),
('''        if washing then
            if s.frame==nil''', '''        if washing and s.water==nil then
            if s.frame==nil'''),
('''            if s.ready then self:raiseActive() end
        else
''', '''            if s.ready then self:raiseActive() end
        elseif s.water==nil then
'''),
('''    if not self.isClient or s.kind~="wash" or s.state~=W.STATE.WASHING then return end
''', '''    if not self.isClient or s.kind~="wash" or s.state~=W.STATE.WASHING or s.water~=nil then return end
'''),
('''        if g_soundManager~=nil and AudioGroup~=nil then
''', '''        loadWater(self,s,xml,key..".water")
        if g_soundManager~=nil and AudioGroup~=nil then
'''),
('''        s.ready=false
        if s.samples''', '''        s.ready=false
        if s.water~=nil then
            g_effectManager:deleteEffects(s.water)
            s.water=nil
        end
        if s.lanceRequestId~=nil then
            g_i3DManager:releaseSharedI3DFile(s.lanceRequestId)
            s.lanceRequestId=nil
        end
        if s.samples'''),
]
if __name__ == "__main__":
    with zipfile.ZipFile(src) as a, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as b:
        for e in a.infolist():
            d = a.read(e)
            f = {"modDesc.xml": [("<version>0.3.16.3<", "<version>0.3.17.0<")], "xml/agriculturalWashBay.xml": [("  </yardWater>", XML)], "scripts/PlaceableYardWater.lua": LUA}.get(e.filename)
            if f:
                crlf = b"\r\n" in d; t = edit(d.decode().replace("\r\n", "\n"), f); d = (t.replace("\n", "\r\n") if crlf else t).encode()
            b.writestr(e, d)
