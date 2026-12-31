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
-- Client-only animated alpha-sprite spray; no new nodes are generated during play.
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
        show(s.spray,washing)
        show(s.activeLamp,washing)
        show(s.dryLamp,s.state==W.STATE.DRY)
        if washing then
            if s.frame==nil or s.frame==0 then s.frameMs=0;setFrame(s,1) end
            if s.ready then self:raiseActive() end
        else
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
    if not self.isClient or s.kind~="wash" or s.state~=W.STATE.WASHING then return end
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
        table.insert(infoTable,{title="Wash water",text=string.format("%.0f / %.0f L",s.buffer,s.capacity)})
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
    local s={kind=kind,rate=num("rate",kind=="mains" and 250 or 120),radius=num("radius",25),
        capacity=num("capacity",2000),tariff=num("tariff",2.5),halfWidth=num("halfWidth",3),
        halfLength=num("halfLength",2),clearHeight=num("clearHeight",5.5),cleanSeconds=math.max(1,num("cleanSeconds",6)),
        origin=node("origin"),spray=node("spray"),dryLamp=node("dryLamp"),activeLamp=node("activeLamp"),
        buffer=0,meter=0,state=W.STATE.IDLE,elapsed=0,ready=false,flag=self:getNextDirtyFlag(),lastSentBuffer=0}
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
    local targets=collect(s,farm)
    local previous=s.state
    s.state=W.STATE.IDLE
    if #targets>0 then
        local delivered,share
        s.buffer,delivered,share=W.draw(s.buffer,s.rate,ms)
        s.state=delivered>0 and W.STATE.WASHING or W.STATE.DRY
        if delivered>0 then
            for _,v in ipairs(targets) do
                v:addDirtAmount(-ms/(s.cleanSeconds*1000)*share)
            end
        end
    end
    if previous~=s.state or math.abs(s.lastSentBuffer-s.buffer)>=1 then
        s.lastSentBuffer=s.buffer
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
