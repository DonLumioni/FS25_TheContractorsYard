-- Contractors Yard utilities; independent of external water mods.
-- Pure flow functions are intentionally separated from the GIANTS lifecycle.
PlaceableYardWater = {}
local W = PlaceableYardWater
W.sources = setmetatable({}, {__mode="k"})
W.consumers = setmetatable({}, {__mode="k"})
W.TICK_MS = 250
W.SPRAY_FRAME_MS = 46
W.STATE = {IDLE=0, WASHING=1, DRY=2}
W.RAYS_PER_FRAME = 8 -- how many nozzles look for a vehicle each frame
-- The room round a driver's eyes that stays dry, in metres: to each side, up, down, forwards and back.
W.CAB = {side=0.8, up=0.6, down=1.6, front=1.3, back=0.9}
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
-- Where a line from x,y,z to x2,y2,z2 meets a box, as a share of its length (0 to 1); nil when it misses.
-- The box is a table with the lowest and highest x, y and z.
function W.meetsBox(x,y,z,x2,y2,z2,box)
    local first,last=0,1
    for i,a in ipairs({x,y,z}) do
        local d=({x2,y2,z2})[i]-a
        local low,high=box[i],box[i+3]
        if math.abs(d)<1e-6 then
            if a<low or a>high then return nil end
        else
            local t1,t2=(low-a)/d,(high-a)/d
            if t1>t2 then t1,t2=t2,t1 end
            first,last=math.max(first,t1),math.min(last,t2)
            if first>last then return nil end
        end
    end
    return first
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
    schema:register(XMLValueType.STRING,key.."#valve","saveId of the animated object that is the water valve; no water while it is shut")
    schema:register(XMLValueType.BOOL,key.."#ownPump","The wash bay has its own pump: water never runs out")
    for _, field in ipairs({"origin","spray","dryLamp","activeLamp"}) do
        schema:register(XMLValueType.NODE_INDEX,key.."#"..field,"Yard water "..field)
    end
    for _, field in ipairs({"needle","signOpen","signClose","signOn","signOff","doorTrigger","valveTrigger"}) do
        schema:register(XMLValueType.NODE_INDEX,key..".cabinet#"..field,"Pump cabinet "..field)
    end
    schema:register(XMLValueType.STRING,key..".cabinet#door","saveId of the animated object that is the cabinet's door")
    for _, field in ipairs({"origin","stream","floor"}) do
        schema:register(XMLValueType.NODE_INDEX,key..".foam#"..field,"Foam "..field)
    end
    schema:register(XMLValueType.FLOAT,key..".foam#soakSeconds","How long a vehicle stands in the foam until it is covered")
    schema:register(XMLValueType.FLOAT,key..".foam#withoutFoam","How fast water alone cleans, as a share of water after foam")
    schema:register(XMLValueType.STRING,key..".foam.nozzle(?)#position","x y z in metres, from the foam arch's own middle")
    schema:register(XMLValueType.STRING,key..".foam.nozzle(?)#direction","Where it sprays, x y z")
    schema:register(XMLValueType.FLOAT,key..".foam.nozzle(?)#reach","How far the foam flies in metres")
    schema:register(XMLValueType.BOOL,key..".foam.nozzle(?)#mist","Mist as well as a jet")
    if SoundManager ~= nil and SoundManager.registerSampleXMLPaths ~= nil then
        SoundManager.registerSampleXMLPaths(schema,key..".sounds","foam")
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
-- The nozzles of an arch: each a node on the tip that looks where it sprays. x, y, z: what their positions are measured from.
local function makeNozzles(xml,key,parent,x0,y0,z0)
    local spots={}
    xml:iterate(key..".nozzle",function(_,k)
        local nozzle=createTransformGroup("nozzle")
        link(parent,nozzle)
        local x,y,z=numbers(xml:getValue(k.."#position"))
        setTranslation(nozzle,x+x0,y+y0,z+z0)
        x,y,z=numbers(xml:getValue(k.."#direction"))
        if math.abs(y)>0.9 then setDirection(nozzle,x,y,z,0,0,1) else setDirection(nozzle,x,y,z,0,1,0) end
        spots[#spots+1]={node=nozzle,reach=xml:getValue(k.."#reach",1.6),share=1,clear=1,jets={},mist=xml:getValue(k.."#mist",false)}
    end)
    return spots
end
-- The water of the game's own pressure washer. Returns false when the lance is not as expected.
-- s: the arch that gets it, for the foam with its own nozzles (spots) and number of strands; 0 is mist only.
local function loadWater(self,s,xml,key,spots,foamStrands)
    if g_effectManager==nil or not xml:hasProperty(key) then return false end
    local filename=xml:getValue(key.."#filename")
    if filename==nil or (spots==nil and (s.spray==nil or s.spray==0)) then return false end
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
    s.mists={}
    local function load(node,what,list)
        for _,effect in ipairs(g_effectManager:loadEffect(xml,key.."."..what,{{node=node}},self,nil)) do
            list[#list+1]=effect
        end
    end
    s.nozzles=spots or makeNozzles(xml,key,getParent(s.spray),0,0,0)
    local strands=foamStrands or math.max(1,math.min(3,xml:getValue(key.."#strands",1)))
    local fromTip=false
    for _,spot in ipairs(s.nozzles) do
        -- more than one strand on a nozzle, each rolled a bit further, makes a fuller jet
        local nozzle,reach=spot.node,spot.reach
        for strand=1,strands do
            local node,isFromTip=putOnNozzle(jet,forward,nozzle,reach,(strand-1)*math.pi/strands)
            local px,py,pz=getTranslation(node)
            local size=getScale(node)
            spot.jets[strand]={node=node,x=px,y=py,z=pz,size=size}
            fromTip=isFromTip
            setVisibility(node,false) -- the effect shows it when it starts
            load(node,"jet",effects)
        end
        if strands>0 then jets=jets+1 end
        if spot.mist then
            load(putOnNozzle(mist,forward,nozzle),"mist",s.mists)
            mists=mists+1
        end
    end
    local _,_,_,radius=getShapeBoundingSphere(jet)
    delete(lance)
    if #effects==0 and strands>0 then return false end
    if #effects>0 then g_effectManager:setEffectTypeInfo(effects,FillType.WATER) end
    if #s.mists>0 then g_effectManager:setEffectTypeInfo(s.mists,FillType.WATER) end
    s.water=effects
    Logging.info("TheContractorsYard: wash bay %s from the game's pressure washer, %d jets (%.2f m in the game, drawn from its %s) and %d mists",spots~=nil and "foam" or "water",jets,radius*2,fromTip and "tip" or "middle",mists)
    return true
end
-- Makes the jets of a nozzle shorter, from its tip, so that they end where the water lands.
local function setShare(spot,share)
    if math.abs(share-spot.share)<0.004 then return end
    spot.share=share
    for _,jet in ipairs(spot.jets) do
        setTranslation(jet.node,jet.x*share,jet.y*share,jet.z*share)
        setScale(jet.node,jet.size*share,jet.size*share,jet.size*share)
    end
end
-- The driver's own eyes: the vehicle the player sits in, and its camera, when the view is from inside.
local function cabView()
    local player=g_localPlayer
    local vehicle=player~=nil and player.getCurrentVehicle~=nil and player:getCurrentVehicle() or nil
    if vehicle==nil or vehicle.rootNode==nil or vehicle.getActiveCamera==nil then return nil end
    local camera=vehicle:getActiveCamera()
    if camera==nil or not camera.isInside or camera.cameraNode==nil then return nil end
    return vehicle.rootNode,camera.cameraNode
end
function W:yardWaterRaycastCallback(nodeId,_,_,_,distance)
    if nodeId~=nil and nodeId~=0 then self.yardWater.hit=distance end
    return false
end
-- Runs while the bay washes. Each nozzle looks along its jet, a few of them every frame, and its jets end at
-- the first vehicle they meet: on the paint, the roof or a window. From the driver's seat the jets
-- also end outside the cab, because not every vehicle is solid round its windows, and the mist stops.
-- s: the bay itself for the water, or its foam arch.
local function aimWater(self,bay,s,dt)
    local root,eyes=cabView()
    local box,near
    if root~=nil then
        local ex,ey,ez=getWorldTranslation(eyes)
        local lx,_,lz=worldToLocal(s.origin,ex,ey,ez)
        near=math.abs(lx)<bay.halfWidth+2 and math.abs(lz)<bay.halfLength+4
        if near then
            local x,y,z=worldToLocal(root,ex,ey,ez)
            local c=W.CAB
            box={x-c.side,y-c.down,z-c.back,x+c.side,y+c.up,z+c.front}
        end
    end
    local calm=near==true
    if calm~=(s.mistStopped==true) and #s.mists>0 then
        s.mistStopped=calm
        if calm then g_effectManager:stopEffects(s.mists) else g_effectManager:startEffects(s.mists) end
    end
    local count=#s.nozzles
    for _=1,math.min(W.RAYS_PER_FRAME,count) do
        s.nextRay=(s.nextRay or 0)%count+1
        local spot=s.nozzles[s.nextRay]
        local x,y,z=getWorldTranslation(spot.node)
        local dx,dy,dz=localDirectionToWorld(spot.node,0,0,1)
        bay.hit=nil
        raycastClosest(x,y,z,dx,dy,dz,spot.reach,"yardWaterRaycastCallback",self,CollisionFlag.VEHICLE)
        spot.clear=bay.hit~=nil and clamp(bay.hit/spot.reach,0.03,1) or 1
    end
    for _,spot in ipairs(s.nozzles) do
        local share=spot.clear
        if box~=nil then
            local x,y,z=localToLocal(spot.node,root,0,0,0)
            local x2,y2,z2=localToLocal(spot.node,root,0,0,spot.reach)
            local t=W.meetsBox(x,y,z,x2,y2,z2,box)
            if t~=nil then share=math.min(share,math.max(t,0.03)) end
        end
        -- shorter at once, longer again over a third of a second
        if share>spot.share then share=math.min(share,spot.share+dt/300) end
        setShare(spot,share)
    end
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
local function runWater(s,runs)
    if s.water==nil or runs==(s.waterRuns==true) then return end
    s.waterRuns=runs
    if runs then
        if #s.water>0 then g_effectManager:startEffects(s.water) end
        if #s.mists>0 then g_effectManager:startEffects(s.mists) end
        s.mistStopped=false
    else
        if #s.water>0 then g_effectManager:stopEffects(s.water) end
        if #s.mists>0 then g_effectManager:stopEffects(s.mists) end
    end
end
local function applyVisuals(self)
    local s=self.yardWater
    if self.isClient and s.kind=="wash" then
        local washing=s.state==W.STATE.WASHING
        show(s.spray,washing and s.water==nil)
        runWater(s,washing)
        local foaming=s.foam~=nil and s.foam.state==W.STATE.WASHING
        if s.foam~=nil then runWater(s.foam,foaming) end
        if foaming and s.ready then self:raiseActive() end
        show(s.activeLamp,washing or foaming)
        show(s.dryLamp,s.state==W.STATE.DRY or (s.foam~=nil and s.foam.state==W.STATE.DRY))
        if washing and s.water~=nil and s.ready then self:raiseActive() end
        if washing and s.water==nil then
            if s.frame==nil or s.frame==0 then s.frameMs=0;setFrame(s,1) end
            if s.ready then self:raiseActive() end
        elseif s.water==nil then
            setFrame(s,0)
        end
        if s.samples and g_soundManager then
            -- the pump runs for either arch, the water and the foam each for its own
            s.playing=s.playing or {}
            for name,runs in pairs({pump=washing or foaming,water=washing,foam=foaming}) do
                local sample=s.samples[name]
                if sample~=nil and runs and s.ready and not s.playing[name] then
                    g_soundManager:playSample(sample)
                    s.playing[name]=true
                elseif sample~=nil and not runs and s.playing[name] then
                    g_soundManager:stopSample(sample)
                    s.playing[name]=false
                end
            end
        end
    end
end
local function updateVisuals(self,s,dt)
    if not self.isClient or s.kind~="wash" then return end
    if s.foam~=nil and s.foam.nozzles~=nil and s.foam.state==W.STATE.WASHING then
        self:raiseActive()
        aimWater(self,s,s.foam,dt)
    end
    if s.state~=W.STATE.WASHING then return end
    self:raiseActive()
    if s.water~=nil then
        aimWater(self,s,s,dt)
        return
    end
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
-- A bay with a valve has water only while the valve is open. It is an animated object of the game, which
-- keeps its position in the savegame and sends it to the other players.
local function valveTime(self,s)
    if s.valveId==nil then return 1 end
    if s.valve==nil and self.getAnimatedObjectBySaveId~=nil then s.valve=self:getAnimatedObjectBySaveId(s.valveId) end
    if s.valve==nil or s.valve.animation==nil then return 1 end
    return s.valve.animation.time or 0
end
local function valveOpen(self,s) return valveTime(self,s)>=0.5 end
local function doorTime(self,s)
    if s.door==nil and s.doorId~=nil and self.getAnimatedObjectBySaveId~=nil then s.door=self:getAnimatedObjectBySaveId(s.doorId) end
    if s.door==nil or s.door.animation==nil then return 0 end
    return s.door.animation.time or 0
end
local function vehicleInside(v, s, origin)
    if v.rootNode==nil or v.rootNode==0 then return false end
    local x,y,z=getWorldTranslation(v.rootNode)
    local lx,ly,lz=worldToLocal(origin,x,y,z)
    return W.inZone(lx,ly,lz,s.halfWidth,s.halfLength,s.clearHeight)
end
local function collect(s,farmId,origin)
    local result={}
    local vs=g_currentMission.vehicleSystem
    for _,v in ipairs(vs and vs.vehicles or {}) do
        -- The vehicle system includes attached vehicles individually. Never
        -- wash the entire road train just because the tractor reached a jet.
        if not v.isDeleted and v.getOwnerFarmId~=nil and v:getOwnerFarmId()==farmId and
            v.addDirtAmount~=nil and v.getDirtAmount~=nil and vehicleInside(v,s,origin) then
            result[#result+1]=v
        end
    end
    return result
end
-- The signs, the gauge and the foam: on each player's own computer, every frame.
local function startShow(self,s)
    if not self.isClient or s.show~=nil or (s.cabinetParts==nil and s.foamParts==nil) or g_currentMission.addUpdateable==nil then return end
    local spraying=function() return s.state==W.STATE.WASHING or (s.foam~=nil and s.foam.state==W.STATE.WASHING) end
    local cabinet=s.cabinetParts~=nil and YardPumpCabinet.new(s.cabinetParts,function() return doorTime(self,s) end,function() return valveTime(self,s) end,spraying) or nil
    local foam=s.foamParts~=nil and YardFoam.new(s.foamParts,s.foam.nozzles,function(origin) return collect(s,self:getOwnerFarmId(),origin) end) or nil
    s.show={cabinet=cabinet,foam=foam,update=function(_,dt)
        if cabinet~=nil then cabinet:update(dt) end
        if foam~=nil then foam:update(dt,s.foam.state==W.STATE.WASHING,s.state==W.STATE.WASHING) end
    end}
    g_currentMission:addUpdateable(s.show)
end
function W.registerFunctions(t)
    SpecializationUtil.registerFunction(t,"yardWaterRaycastCallback",W.yardWaterRaycastCallback)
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
    elseif s.ownPump then
        table.insert(infoTable,{title="Water supply",text=string.format("Own pump, %.0f L/min",s.rate)})
        table.insert(infoTable,{title="Water used",text=string.format("%.0f L",s.meter)})
        table.insert(infoTable,{title="Wash bay",text=not valveOpen(self,s) and "Water is turned off at the pump" or s.foam~=nil and s.foam.state==W.STATE.WASHING and (s.state==W.STATE.WASHING and "Foam and rinse" or "Foam") or s.state==W.STATE.WASHING and (s.foam~=nil and "Rinse" or "Washing") or "Ready / idle"})
    else
        table.insert(infoTable,{title="Wash water",text=string.format("%.0f / %.0f L",s.buffer,s.capacity)})
        table.insert(infoTable,{title="Wash bay",text=({"Ready / idle","Washing","No water"})[s.state+1]})
    end
end
function W:onLoad(savegame)
    local key="placeable.yardWater"
    local xml=self.xmlFile
    local function num(field, default, part)
        local value=xml:getValue(key..(part or "").."#"..field,default)
        if not valid(value) then return default end
        return value
    end
    local function node(field, part)
        return xml:getValue(key..(part or "").."#"..field,nil,self.components,self.i3dMappings)
    end
    local kind=xml:getValue(key.."#kind","wash")
    local s={kind=kind,rate=num("rate",kind=="mains" and 250 or 120),radius=num("radius",25),
        capacity=num("capacity",2000),tariff=num("tariff",2.5),halfWidth=num("halfWidth",3),
        halfLength=num("halfLength",2),clearHeight=num("clearHeight",5.5),cleanSeconds=math.max(1,num("cleanSeconds",6)),
        origin=node("origin"),spray=node("spray"),dryLamp=node("dryLamp"),activeLamp=node("activeLamp"),
        buffer=0,meter=0,lastSentMeter=0,ownPump=kind=="wash" and xml:getValue(key.."#ownPump",false)==true,state=W.STATE.IDLE,elapsed=0,ready=false,flag=self:getNextDirtyFlag(),lastSentBuffer=0}
    s.valveId=xml:getValue(key.."#valve")
    if xml:hasProperty(key..".cabinet") then
        s.doorId=xml:getValue(key..".cabinet#door")
        local parts={needle=node("needle",".cabinet"),open=node("signOpen",".cabinet"),close=node("signClose",".cabinet"),on=node("signOn",".cabinet"),off=node("signOff",".cabinet"),
            doorTrigger=node("doorTrigger",".cabinet"),valveTrigger=node("valveTrigger",".cabinet")}
        if self.isClient then s.cabinetParts=parts end
    end
    if kind=="wash" and xml:hasProperty(key..".foam") then
        local parts={origin=node("origin",".foam"),stream=node("stream",".foam"),floor=node("floor",".foam"),rinse=s.origin}
        if parts.origin~=nil and parts.origin~=0 then
            s.foam={origin=parts.origin,state=W.STATE.IDLE,soakSeconds=math.max(0.5,num("soakSeconds",3,".foam")),withoutFoam=clamp(num("withoutFoam",0.35,".foam"),0,1),coats=setmetatable({},{__mode="k"})}
            if self.isClient and parts.stream~=nil then
                s.foamParts=parts
                s.foam.mists={}
                s.foam.nozzles=makeNozzles(xml,key..".foam",getParent(parts.origin),getTranslation(parts.origin))
            end
        end
    end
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
        -- the foam has neither these jets nor the mist, unless its nozzles ask for mist: YardFoam draws its spray
        if s.foam~=nil and s.foam.nozzles~=nil then loadWater(self,s.foam,xml,key..".water",s.foam.nozzles,0) end
        if g_soundManager~=nil and AudioGroup~=nil then
            s.samples={}
            s.samples.pump=g_soundManager:loadSampleFromXML(xml,key..".sounds","pump",self.baseDirectory,self.components,0,AudioGroup.ENVIRONMENT,self.i3dMappings,nil)
            s.samples.water=g_soundManager:loadSampleFromXML(xml,key..".sounds","water",self.baseDirectory,self.components,0,AudioGroup.ENVIRONMENT,self.i3dMappings,nil)
            if s.foam~=nil then s.samples.foam=g_soundManager:loadSampleFromXML(xml,key..".sounds","foam",self.baseDirectory,self.components,0,AudioGroup.ENVIRONMENT,self.i3dMappings,nil) end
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
        elseif not s.ownPump then
            W.consumers[self]=s
        end
    end
    s.ready=true
    applyVisuals(self)
    startShow(self,s)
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
        if s.show~=nil then
            g_currentMission:removeUpdateable(s.show)
            if s.show.foam~=nil then s.show.foam:delete() end
            s.show=nil
        end
        for _,arch in pairs({water=s,foam=s.foam}) do
            if arch.water~=nil then
                if #arch.water>0 then g_effectManager:deleteEffects(arch.water) end
                if arch.mists~=nil and #arch.mists>0 then g_effectManager:deleteEffects(arch.mists) end
                arch.water=nil
            end
            if arch.lanceRequestId~=nil then
                g_i3DManager:releaseSharedI3DFile(arch.lanceRequestId)
                arch.lanceRequestId=nil
            end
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
    local sources,source
    if s.ownPump then
        -- the pump stands beside the bay and comes with it: always water, nothing else to place or to pay for
        s.buffer=s.capacity
    else
        local x,_,z=getWorldTranslation(s.origin)
        sources=updateSources()
        source=W.findSource(sources,farm,x,z)
    end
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
    local open=valveOpen(self,s)
    if s.foam~=nil then
        -- first the foam: it takes no dirt off, but after it the water cleans at full speed
        local foam=s.foam
        local before=foam.state
        local covered=collect(s,farm,foam.origin)
        foam.state=#covered==0 and W.STATE.IDLE or open and W.STATE.WASHING or W.STATE.DRY
        if foam.state==W.STATE.WASHING then
            for _,v in ipairs(covered) do foam.coats[v]=math.min(1,(foam.coats[v] or 0)+ms/(foam.soakSeconds*1000)) end
        end
        if before~=foam.state then
            self:raiseDirtyFlags(s.flag)
            applyVisuals(self)
        end
    end
    local targets=collect(s,farm,s.origin)
    local previous=s.state
    s.state=W.STATE.IDLE
    if #targets>0 then
        local delivered,share=0,0
        if open then s.buffer,delivered,share=W.draw(s.buffer,s.rate,ms) end
        s.state=delivered>0 and W.STATE.WASHING or W.STATE.DRY
        if s.ownPump then s.meter=s.meter+delivered end
        if delivered>0 then
            for _,v in ipairs(targets) do
                local speed=1
                if s.foam~=nil then
                    local coat=s.foam.coats[v] or 0
                    if coat<=0 then speed=s.foam.withoutFoam end
                    -- a full coat of foam lasts for one and a half times a whole wash
                    s.foam.coats[v]=coat>0 and coat-ms/(s.cleanSeconds*1500) or nil
                end
                v:addDirtAmount(-ms/(s.cleanSeconds*1000)*share*speed)
                if v.addWetnessAmount~=nil then v:addWetnessAmount(ms/2000*share) end -- wet paint and windows, as in the rain
            end
        end
    end
    if previous~=s.state or math.abs(s.lastSentBuffer-s.buffer)>=1 or (s.ownPump and s.meter-s.lastSentMeter>=5) then
        s.lastSentBuffer=s.buffer
        s.lastSentMeter=s.meter
        self:raiseDirtyFlags(s.flag)
    end
    if previous~=s.state then applyVisuals(self) end
end
local function writeState(s,id)
    streamWriteUIntN(id,s.state,2); streamWriteUIntN(id,s.foam~=nil and s.foam.state or 0,2); streamWriteFloat32(id,s.buffer); streamWriteFloat32(id,s.meter)
end
local function readState(self,id)
    local s=self.yardWater
    s.state=streamReadUIntN(id,2)
    local foamState=streamReadUIntN(id,2)
    if s.foam~=nil then s.foam.state=foamState end
    s.buffer=streamReadFloat32(id); s.meter=streamReadFloat32(id)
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
