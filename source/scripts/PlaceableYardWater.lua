-- Contractors Yard utilities; independent of external water mods.
-- Pure flow functions are intentionally separated from the GIANTS lifecycle.
PlaceableYardWater = {}
local W = PlaceableYardWater
W.sources = setmetatable({}, {__mode="k"})
W.consumers = setmetatable({}, {__mode="k"})
W.TICK_MS = 250
W.SPRAY_FRAME_MS = 46
W.STATE = {IDLE=0, WASHING=1, DRY=2}
local function clamp(n, a, b) return math.max(a, math.min(b, n)) end
local function valid(n) return type(n) == "number" and n == n and n >= 0 and n < math.huge end
function W.newSource(rate, now)
    return {rate=rate, last=now, available=0, delivered=0}
end
-- A one-second bucket prevents unlimited accumulation while idle. All consumers
-- share this same bucket and a server clock, not one independent quota per bay.
function W.take(source, requested, now)
    if not valid(requested) or not valid(now) then return 0 end
    local elapsed = clamp(now - source.last, 0, 1000)
    source.last = math.max(source.last, now)
    source.available = math.min(source.rate / 60, source.available + source.rate * elapsed / 60000)
    local amount = math.min(requested, source.available)
    source.available = source.available - amount
    source.delivered = source.delivered + amount
    return amount
end
function W.inZone(x,y,z,halfWidth,halfLength,clearHeight)
    return math.abs(x) <= halfWidth and y >= -0.5 and y <= clearHeight and math.abs(z) <= halfLength
end
-- Water never has a negative balance. Cleaning scales to actual liquid applied.
function W.draw(buffer, rate, ms)
    local requested = rate * math.max(0, ms) / 60000
    local delivered = math.min(buffer, requested)
    return buffer - delivered, delivered, requested > 0 and delivered / requested or 0
end
function W.findSource(sources, farmId, x, z)
    local best, dist
    for _, source in pairs(sources) do
        if source.farmId == farmId and source.farmId > 0 then
            local d = (x-source.x)^2 + (z-source.z)^2
            if d <= source.radius^2 and (dist == nil or d < dist) then best,dist=source,d end
        end
    end
    return best
end

function W.prerequisitesPresent(_) return true end
function W.registerXMLPaths(schema,basePath)
    local key=basePath..".yardWater"
    schema:register(XMLValueType.STRING,key.."#kind","mains or wash")
    schema:register(XMLValueType.BOOL,key.."#selfSupply","Integrated pump; does not need a separate mains connection")
    for _, field in ipairs({"rate","radius","capacity","tariff","halfWidth","halfLength","clearHeight","cleanSeconds"}) do
        schema:register(XMLValueType.FLOAT,key.."#"..field,"Yard water "..field)
    end
    for _, field in ipairs({"origin","spray","dryLamp","activeLamp"}) do
        schema:register(XMLValueType.NODE_INDEX,key.."#"..field,"Yard water "..field)
    end
    if SoundManager ~= nil and SoundManager.registerSampleXMLPaths ~= nil then
        SoundManager.registerSampleXMLPaths(schema,key..".sounds","pump")
        SoundManager.registerSampleXMLPaths(schema,key..".sounds","water")
    end
    local water=key..".water"
    schema:register(XMLValueType.STRING,water.."#filename","The game's pressure washer lance")
    schema:register(XMLValueType.STRING,water.."#jet","Its water jet, child numbers from the root of the file")
    schema:register(XMLValueType.STRING,water.."#mist","The shape its mist comes from")
    schema:register(XMLValueType.STRING,water.."#forward","A node whose z axis points where the lance sprays")
    schema:register(XMLValueType.INT,water.."#strands","Jets on each nozzle, 1 to 3")
    schema:register(XMLValueType.STRING,water..".nozzle(?)#position","x y z in metres")
    schema:register(XMLValueType.STRING,water..".nozzle(?)#direction","Where it sprays, x y z")
    schema:register(XMLValueType.FLOAT,water..".nozzle(?)#reach","Length of the jet in metres")
    schema:register(XMLValueType.BOOL,water..".nozzle(?)#mist","Mist as well as a jet")
    EffectManager.registerEffectXMLPaths(schema,water..".jet")
    EffectManager.registerEffectXMLPaths(schema,water..".mist")
end
function W.registerSavegameXMLPaths(schema,basePath)
    schema:register(XMLValueType.FLOAT,basePath.."#buffer","Litres in the wash reservoir")
    schema:register(XMLValueType.FLOAT,basePath.."#meter","Cumulative litres supplied")
end
function W.registerEventListeners(t)
    for _, name in ipairs({"onLoad","onFinalizePlacement","onDelete","onOwnerChanged","onUpdate",
        "onReadStream","onWriteStream","onReadUpdateStream","onWriteUpdateStream"}) do
        SpecializationUtil.registerEventListener(t,name,W)
    end
end
local function now() return g_currentMission.time or g_time or 0 end
local function show(node, enabled) if node ~= nil and node ~= 0 then setVisibility(node, enabled) end end
local function numbers(text)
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
-- z axis. With a reach it is scaled to that length and starts at the tip of the nozzle. The game's jet is
-- drawn from its own origin, so that point goes on the tip; only a jet drawn round its middle is moved by
-- its middle. turn rolls it about the direction it sprays in.
local function putOnNozzle(shape,forward,nozzle,reach,turn)
    local fx,fy,fz=localDirectionToLocal(shape,forward,0,0,1)
    local ux,uy,uz=localDirectionToLocal(shape,forward,0,1,0)
    local sx,sy,sz=getScale(shape)
    local cx,cy,cz,radius=getShapeBoundingSphere(shape)
    local node=clone(shape,false,false,false)
    link(nozzle,node)
    setTranslation(node,0,0,0)
    setDirection(node,fx,fy,fz,ux,uy,uz)
    if reach~=nil and radius>0.01 then
        local size=reach/(2*radius)
        sx,sy,sz=size,size,size
    end
    setScale(node,sx,sy,sz)
    local x,y,z=localToLocal(node,nozzle,cx,cy,cz)
    local fromTip=false
    if reach==nil then
        setTranslation(node,-x,-y,-z)
    else
        fromTip=z>reach*0.45 and z<reach*0.55
        if not fromTip then setTranslation(node,-x,-y,reach/2-z) end
    end
    if turn~=nil and turn~=0 then
        local roll=createTransformGroup("roll")
        link(nozzle,roll)
        setRotation(roll,0,0,turn)
        link(roll,node)
    end
    return node,fromTip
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
    local strands=math.max(1,math.min(3,xml:getValue(key.."#strands",1)))
    local fromTip=false
    xml:iterate(key..".nozzle",function(_,k)
        local nozzle=createTransformGroup("nozzle")
        link(parent,nozzle)
        setTranslation(nozzle,numbers(xml:getValue(k.."#position")))
        local x,y,z=numbers(xml:getValue(k.."#direction"))
        if math.abs(y)>0.9 then setDirection(nozzle,x,y,z,0,0,1) else setDirection(nozzle,x,y,z,0,1,0) end
        -- more than one strand on a nozzle, each rolled a bit further, makes a fuller jet
        for strand=1,strands do
            local node,isFromTip=putOnNozzle(jet,forward,nozzle,xml:getValue(k.."#reach",1.6),(strand-1)*math.pi/strands)
            fromTip=isFromTip
            setVisibility(node,false) -- the effect shows it when it starts
            load(node,"jet")
        end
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
    Logging.info("TheContractorsYard: wash bay water from the game's pressure washer, %d jets (%.2f m in the game, drawn from its %s) and %d mists",jets,radius*2,fromTip and "tip" or "middle",mists)
    return true
end
-- Client-only animated alpha-sprite spray; no new nodes are generated during play.
-- Only used when the game's own water could not be loaded.
local function setFrame(s,index)
    if s.phases==nil or #s.phases==0 then return end
    if s.frame==index then return end
    if s.frame and s.frame>0 then show(s.phases[s.frame],false) end
    s.frame=index
    if index>0 then show(s.phases[index],true) end
end
local function applyVisuals(self)
    local s=self.yardWater
    if self.isClient and s.kind=="wash" then
        local washing=s.state==W.STATE.WASHING
        show(s.spray,washing and s.water==nil)
        if s.water~=nil and washing~=(s.waterRuns==true) then
            s.waterRuns=washing
            if washing then g_effectManager:startEffects(s.water) else g_effectManager:stopEffects(s.water) end
        end
        show(s.activeLamp,washing)
        show(s.dryLamp,s.state==W.STATE.DRY)
        if washing and s.water==nil then
            if s.frame==nil or s.frame==0 then s.frameMs=0;setFrame(s,1) end
            if s.ready then self:raiseActive() end
        elseif s.water==nil then
            setFrame(s,0)
        end
        if s.samples and g_soundManager then
            if washing and s.ready and not s.soundPlaying then
                g_soundManager:playSamples(s.samples)
                s.soundPlaying=true
            elseif not washing and s.soundPlaying then
                g_soundManager:stopSamples(s.samples)
                s.soundPlaying=false
            end
        end
    end
end
local function updateVisuals(self,s,dt)
    if not self.isClient or s.kind~="wash" or s.state~=W.STATE.WASHING or s.water~=nil then return end
    self:raiseActive()
    if s.phases and #s.phases>0 then
        s.frameMs=(s.frameMs or 0)+math.max(0,dt)
        local steps=math.floor(s.frameMs/W.SPRAY_FRAME_MS)
        if steps>0 then
            s.frameMs=s.frameMs-steps*W.SPRAY_FRAME_MS
            local frame=math.max(1,s.frame or 1)
            setFrame(s,(frame-1+steps)%#s.phases+1)
        end
    end
end
function W.registerOverwrittenFunctions(t)
    SpecializationUtil.registerOverwrittenFunction(t,"updateInfo",W.updateInfo)
end
function W:updateInfo(superFunc,infoTable)
    superFunc(self,infoTable)
    local s=self.yardWater
    if s==nil then return end
    if s.kind=="mains" then
        table.insert(infoTable,{title="Supply capacity",text=string.format("%.0f L/min",s.rate)})
        table.insert(infoTable,{title="Water supplied",text=string.format("%.0f L",s.meter)})
    else
        if s.selfSupply then
            table.insert(infoTable,{title="Water supply",text="Integrated pump"})
            table.insert(infoTable,{title="Water used",text=string.format("%.0f L",s.meter)})
        else
            table.insert(infoTable,{title="Wash water",text=string.format("%.0f / %.0f L",s.buffer,s.capacity)})
        end
        table.insert(infoTable,{title="Wash bay",text=({"Ready / idle","Washing","No water"})[s.state+1]})
    end
end
function W:onLoad(savegame)
    local key="placeable.yardWater"
    local xml=self.xmlFile
    local function num(field, default)
        local value=xml:getValue(key.."#"..field,default)
        if not valid(value) then return default end
        return value
    end
    local function node(field)
        return xml:getValue(key.."#"..field,nil,self.components,self.i3dMappings)
    end
    local kind=xml:getValue(key.."#kind","wash")
    local s={kind=kind,selfSupply=kind=="wash" and xml:getValue(key.."#selfSupply",false)==true,rate=num("rate",kind=="mains" and 250 or 120),radius=num("radius",25),
        capacity=num("capacity",2000),tariff=num("tariff",2.5),halfWidth=num("halfWidth",3),
        halfLength=num("halfLength",2),clearHeight=num("clearHeight",5.5),cleanSeconds=math.max(1,num("cleanSeconds",6)),
        origin=node("origin"),spray=node("spray"),dryLamp=node("dryLamp"),activeLamp=node("activeLamp"),
        buffer=0,meter=0,state=W.STATE.IDLE,elapsed=0,ready=false,flag=self:getNextDirtyFlag(),lastSentBuffer=0,lastSentMeter=0}
    self.yardWater=s
    if s.origin==nil or s.origin==0 or (kind~="wash" and kind~="mains") then
        Logging.xmlError(xml,"Missing or invalid yardWater configuration")
        self:setLoadingState(PlaceableLoadingState.ERROR)
        return
    end
    if self.isClient and kind=="wash" then
        s.phases={};s.frame=0;s.frameMs=0
        if s.spray and s.spray~=0 and getNumOfChildren~=nil and getChildAt~=nil then
            for i=0,getNumOfChildren(s.spray)-1 do
                local phase=getChildAt(s.spray,i)
                s.phases[#s.phases+1]=phase
                show(phase,false)
            end
        end
        loadWater(self,s,xml,key..".water")
        if g_soundManager~=nil and AudioGroup~=nil then
            s.samples={}
            s.samples.pump=g_soundManager:loadSampleFromXML(xml,key..".sounds","pump",self.baseDirectory,self.components,0,AudioGroup.ENVIRONMENT,self.i3dMappings,nil)
            s.samples.water=g_soundManager:loadSampleFromXML(xml,key..".sounds","water",self.baseDirectory,self.components,0,AudioGroup.ENVIRONMENT,self.i3dMappings,nil)
        end
    end
    applyVisuals(self)
end
-- Savegame XML is read on the server after construction, and never contains
-- a sellable WATER fill type: only private litres and a meter.
function W:saveToXMLFile(xmlFile,key,usedModNames)
    local s=self.yardWater
    if s==nil then return end
    xmlFile:setValue(key.."#buffer",s.buffer)
    xmlFile:setValue(key.."#meter",s.meter)
end
function W:onFinalizePlacement(savegame)
    local s=self.yardWater
    if s==nil or s.origin==nil or s.origin==0 then return end
    if self.isServer then
        if s.kind=="mains" then
            s.flow=W.newSource(s.rate,now())
            W.sources[self]=s
        else
            W.consumers[self]=s
        end
    end
    s.ready=true
    applyVisuals(self)
    self:raiseActive()
end
-- Placeable save/load dispatch supplies the exact specialization key.
function W:loadFromXMLFile(xmlFile,key)
    local s=self.yardWater
    if s~=nil then
        s.buffer=clamp(xmlFile:getValue(key.."#buffer",0),0,s.capacity)
        s.meter=math.max(0,xmlFile:getValue(key.."#meter",0))
    end
    return true
end
function W:onOwnerChanged()
    local s=self.yardWater
    if s~=nil and s.ready and self.isServer then
        -- Do not retain a previous farm's stored credits or water on transfer.
        s.buffer=0
        if s.flow~=nil then s.flow=W.newSource(s.rate,now()) end
        self:raiseDirtyFlags(s.flag)
    end
end
function W:onDelete()
    W.sources[self]=nil
    W.consumers[self]=nil
    if self.yardWater~=nil then
        local s=self.yardWater
        s.ready=false
        if s.water~=nil then
            g_effectManager:deleteEffects(s.water)
            s.water=nil
        end
        if s.lanceRequestId~=nil then
            g_i3DManager:releaseSharedI3DFile(s.lanceRequestId)
            s.lanceRequestId=nil
        end
        if s.samples and g_soundManager then
            g_soundManager:stopSamples(s.samples)
            g_soundManager:deleteSamples(s.samples)
            s.samples=nil
        end
    end
end
local function updateSources()
    local result={}
    for p,s in pairs(W.sources) do
        if s.ready and s.origin~=nil and not p.isDeleted then
            local x,_,z=getWorldTranslation(s.origin)
            result[#result+1]={farmId=p:getOwnerFarmId(),x=x,z=z,radius=s.radius,spec=s,placeable=p}
        end
    end
    return result
end
local function buyWater(source, requested, farmId)
    if not source or requested<=0 then return 0 end
    local moneyType=MoneyType and MoneyType.PURCHASE_WATER
    if moneyType==nil or g_currentMission.addMoney==nil then return 0 end
    local s=source.spec
    -- Native account transaction; no source inventory can be sold/unloaded.
    local litres=W.take(s.flow,requested,now())
    if litres>0 then
        g_currentMission:addMoney(-litres*s.tariff/1000,farmId,moneyType,false,false)
        s.meter=s.meter+litres
        source.placeable:raiseDirtyFlags(s.flag)
    end
    return litres
end
function W.pumpWater(rate,ms)
    if not valid(rate) or not valid(ms) then return 0,0 end
    local delivered=rate*ms/60000
    return delivered,delivered>0 and 1 or 0
end
local function integratedWater(s,ms,farmId)
    local litres,share=W.pumpWater(s.rate,ms)
    if litres>0 then
        local moneyType=MoneyType and MoneyType.PURCHASE_WATER
        -- Meter water only while actually washing. Same tariff as the former mains supply.
        if moneyType~=nil and g_currentMission.addMoney~=nil and s.tariff>0 then
            g_currentMission:addMoney(-litres*s.tariff/1000,farmId,moneyType,false,false)
        end
        s.meter=s.meter+litres
    end
    return litres,share
end
local function vehicleInside(v, s)
    if v.rootNode==nil or v.rootNode==0 then return false end
    local x,y,z=getWorldTranslation(v.rootNode)
    local lx,ly,lz=worldToLocal(s.origin,x,y,z)
    return W.inZone(lx,ly,lz,s.halfWidth,s.halfLength,s.clearHeight)
end
local function collect(s,farmId)
    local result={}
    local vs=g_currentMission.vehicleSystem
    for _,v in ipairs(vs and vs.vehicles or {}) do
        -- The vehicle system includes attached vehicles individually. Never
        -- wash the entire road train just because the tractor reached a jet.
        if not v.isDeleted and v.getOwnerFarmId~=nil and v:getOwnerFarmId()==farmId and
            v.addDirtAmount~=nil and v.getDirtAmount~=nil and vehicleInside(v,s) then
            result[#result+1]=v
        end
    end
    return result
end
function W:onUpdate(dt)
    local s=self.yardWater
    if s==nil or not s.ready then return end
    updateVisuals(self,s,dt)
    if not self.isServer or s.kind~="wash" then return end
    self:raiseActive()
    s.elapsed=s.elapsed+math.min(math.max(dt,0),1000)
    if s.elapsed<W.TICK_MS then return end
    local ms=s.elapsed; s.elapsed=0
    local farm=self:getOwnerFarmId()
    if farm==nil or farm<=0 then return end
    if not s.selfSupply then
    local x,_,z=getWorldTranslation(s.origin)
    local sources=updateSources()
    local source=W.findSource(sources,farm,x,z)
    if source~=nil then
        -- Reserve equal flow shares among currently underfilled same-source bays.
        -- The global source token bucket is still the authoritative total cap.
        local count=0
        for p,c in pairs(W.consumers) do
            if c.ready and not p.isDeleted and p:getOwnerFarmId()==farm and c.origin~=nil and c.buffer<c.capacity then
                local cx,_,cz=getWorldTranslation(c.origin)
                local which=W.findSource(sources,farm,cx,cz)
                if which and which.placeable==source.placeable then count=count+1 end
            end
        end
        local limit=source.spec.rate*ms/60000/math.max(1,count)
        s.buffer=s.buffer+buyWater(source,math.min(s.capacity-s.buffer,limit),farm)
    end
    else
        s.buffer=0 -- direct pump, no water tank
    end
    local targets=collect(s,farm)
    local previous=s.state
    s.state=W.STATE.IDLE
    if #targets>0 then
        local delivered,share
        if s.selfSupply then
            delivered,share=integratedWater(s,ms,farm)
        else
            s.buffer,delivered,share=W.draw(s.buffer,s.rate,ms)
        end
        s.state=delivered>0 and W.STATE.WASHING or W.STATE.DRY
        if delivered>0 then
            for _,v in ipairs(targets) do
                v:addDirtAmount(-ms/(s.cleanSeconds*1000)*share)
            end
        end
    end
    if previous~=s.state or math.abs(s.lastSentBuffer-s.buffer)>=1 or math.abs((s.lastSentMeter or 0)-s.meter)>=1 then
        s.lastSentBuffer=s.buffer
        s.lastSentMeter=s.meter
        self:raiseDirtyFlags(s.flag)
    end
    if previous~=s.state then applyVisuals(self) end
end
local function writeState(s,id)
    streamWriteUIntN(id,s.state,2); streamWriteFloat32(id,s.buffer); streamWriteFloat32(id,s.meter)
end
local function readState(self,id)
    local s=self.yardWater
    s.state=streamReadUIntN(id,2); s.buffer=streamReadFloat32(id); s.meter=streamReadFloat32(id)
    applyVisuals(self)
end
function W:onWriteStream(id,connection)
    if not connection:getIsServer() then writeState(self.yardWater,id) end
end
function W:onReadStream(id,connection)
    if connection:getIsServer() then readState(self,id) end
end
function W:onWriteUpdateStream(id,connection,mask)
    if not connection:getIsServer() then
        if streamWriteBool(id,bit32.band(mask,self.yardWater.flag)~=0) then writeState(self.yardWater,id) end
    end
end
function W:onReadUpdateStream(id,timestamp,connection)
    if connection:getIsServer() and streamReadBool(id) then readState(self,id) end
end
