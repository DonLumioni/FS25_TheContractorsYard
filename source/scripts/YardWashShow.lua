-- What the players see at a wash bay, apart from the game's own water: the round signs and the pressure gauge
-- at the pump cabinet (YardPumpCabinet), and the foam of the longer bay (YardFoam). Each player's own game works
-- this out from the door, the valve and the state of the bay, so nothing here is saved or sent.
YardPumpCabinet = {}
local Cabinet_mt = {__index=YardPumpCabinet}
YardPumpCabinet.FULL = 8 -- bar with the valve open
YardPumpCabinet.RUNNING = 7.2 -- bar while water or foam is spraying
YardPumpCabinet.DEGREES = 22.5 -- of the dial for each bar
YardPumpCabinet.DOOR_RANGE = 14 -- metres from which a sign shows
YardPumpCabinet.VALVE_RANGE = 7
YardPumpCabinet.REACH = 1.9 -- this close, the sign of what the key does now is full size
local function usable(node) return node~=nil and node~=0 end
local function near(a,b,share) return a+(b-a)*math.max(0,math.min(1,share)) end

-- parts: needle, open, close, on, off, doorTrigger, valveTrigger (nodes)
function YardPumpCabinet.new(parts,getDoor,getValve,isSpraying)
    local self=setmetatable({},Cabinet_mt)
    self.parts,self.getDoor,self.getValve,self.isSpraying=parts,getDoor,getValve,isSpraying
    self.bar=nil
    self.time=0
    self.sizes={}
    for _,name in ipairs({"open","close","on","off"}) do
        if usable(parts[name]) then setVisibility(parts[name],false) end
    end
    return self
end
function YardPumpCabinet:updateGauge(dt)
    local valve=self.getValve()
    local target=YardPumpCabinet.FULL*math.max(0,math.min(1,valve))
    if self.isSpraying() then
        target=math.min(target,YardPumpCabinet.RUNNING)+0.07*math.sin(self.time*0.021)+0.05*math.sin(self.time*0.0137)
    end
    if self.bar==nil then self.bar=target end -- a saved game starts with the needle where it belongs
    self.bar=near(self.bar,target,dt/350)
    if math.abs(self.bar-target)<0.004 then self.bar=target end
    if self.bar~=self.shown and usable(self.parts.needle) then
        self.shown=self.bar
        setRotation(self.parts.needle,0,0,-math.rad(YardPumpCabinet.DEGREES*math.max(0,self.bar)))
    end
end
-- The sign, and how far away it shows; nil while the door or the wheel is still moving
function YardPumpCabinet:getSigns()
    local door,valve=self.getDoor(),self.getValve()
    if door<0.02 then return {"open"} end
    if door<0.98 then return {} end
    if valve<0.02 then return {"close","on"} end
    if valve>0.98 then return {"close","off"} end
    return {"close"}
end
function YardPumpCabinet:updateSigns(dt)
    local player=g_localPlayer
    local camera=g_cameraManager~=nil and g_cameraManager:getActiveCamera() or nil
    local wanted={}
    if player~=nil and usable(player.rootNode) and usable(camera) and not (player.getIsInVehicle~=nil and player:getIsInVehicle()) then
        local px,py,pz=getWorldTranslation(player.rootNode)
        local function distance(node)
            if not usable(node) then return math.huge end
            local x,y,z=getWorldTranslation(node)
            if math.abs(y-py)>4 then return math.huge end
            return math.sqrt((x-px)^2+(z-pz)^2)
        end
        local toDoor,toValve=distance(self.parts.doorTrigger),distance(self.parts.valveTrigger)
        for _,name in ipairs(self:getSigns()) do
            local isValve=name=="on" or name=="off"
            local away=isValve and toValve or toDoor
            if away<(name=="open" and YardPumpCabinet.DOOR_RANGE or YardPumpCabinet.VALVE_RANGE) then
                -- the game gives the key to the nearest of the two: that sign is full size, the other one is small
                local isNext=away<YardPumpCabinet.REACH and (name=="open" or (isValve and toValve<=toDoor) or (not isValve and toDoor<toValve))
                wanted[name]=isNext and 1+0.05*math.sin(self.time*0.005) or 0.62
            end
        end
    end
    for _,name in ipairs({"open","close","on","off"}) do
        local node=self.parts[name]
        if usable(node) then
            local size=near(self.sizes[name] or 0,wanted[name] or 0,dt/110)
            if size<0.03 then size=0 end
            if size>0 then
                if self.sizes[name]==nil or self.sizes[name]==0 then setVisibility(node,true) end
                setScale(node,size,size,size)
                local cx,cy,cz=getWorldTranslation(camera or node)
                local x,y,z=getWorldTranslation(node)
                local dx,dy,dz=worldDirectionToLocal(getParent(node),cx-x,cy-y,cz-z)
                local flat=math.sqrt(dx*dx+dz*dz)
                if flat>0.01 then setRotation(node,-math.atan2(dy,flat),math.atan2(dx,dz),0) end
            elseif (self.sizes[name] or 0)>0 then
                setVisibility(node,false)
            end
            self.sizes[name]=size
        end
    end
end
function YardPumpCabinet:update(dt)
    self.time=(self.time+dt)%3600000
    self:updateGauge(dt)
    self:updateSigns(dt)
end

-- ---------------------------------------------------------------------------------------------------------------
YardFoam = {}
local Foam_mt = {__index=YardFoam}
YardFoam.STREAMS = 3 -- lengths of spray that follow each other out of each nozzle
YardFoam.LONG = 0.8 -- how long each is, as a share of the way to the vehicle
YardFoam.FLIGHT = 520 -- milliseconds from leaving the nozzle until all of it has landed
YardFoam.NARROW = 0.05 -- metres wide at the nozzle
YardFoam.WIDE = 0.85 -- and at the end of a side jet, 3.2 m on
YardFoam.LANDS = 75 -- lumps a second that may stick to the vehicle, all nozzles together
YardFoam.MAX_LUMPS = 170 -- on one vehicle
YardFoam.KEEP_MS = 240000 -- foam that nobody rinses off is gone after four minutes
YardFoam.SPREAD = 0.3 -- how far a lump may land from the middle of its jet, as a share of the way
-- parts: stream, lumps (the group of shapes), floor, origin (foam arch), rinse (water arch)
-- nozzles: of PlaceableYardWater, which looks where each jet ends: node (z is the way it sprays), reach, share
function YardFoam.new(parts,nozzles,halfWidth,halfLength,cab)
    local self=setmetatable({},Foam_mt)
    self.parts,self.nozzles,self.halfWidth,self.halfLength,self.cab=parts,nozzles,halfWidth,halfLength,cab
    self.coats={} -- the foam on each vehicle
    self.yardFoamRaycastCallback=YardFoam.yardFoamRaycastCallback
    self.level=0
    self.streams={}
    self.casts=0
    self.sprayed=0
    for n,nozzle in ipairs(nozzles) do
        -- turns about the jet so that the spray is always seen flat on, never edge on
        local roll=createTransformGroup("yardFoamSpray")
        link(nozzle.node,roll)
        local stream={nozzle=nozzle,node=roll,at=(n*0.381966)%1,parts={}}
        for i=1,YardFoam.STREAMS do
            local node=clone(parts.stream,false,false,false)
            link(roll,node)
            setVisibility(node,false)
            stream.parts[i]={node=node,flies=false,shown=false,t=0,wide=0.85+((n*7+i*5)%11)*0.03}
        end
        self.streams[n]=stream
    end
    if usable(parts.floor) then setVisibility(parts.floor,false) end
    return self
end
function YardFoam:delete()
    for _,coat in pairs(self.coats) do
        if entityExists(coat.node) then delete(coat.node) end
    end
    self.coats={}
    for _,stream in ipairs(self.streams) do
        if entityExists(stream.node) then delete(stream.node) end
    end
    self.streams={}
end
local function vehicleOf(node)
    local object
    if g_currentMission.getNodeObject~=nil then object=g_currentMission:getNodeObject(node)
    elseif g_currentMission.nodeToObject~=nil then object=g_currentMission.nodeToObject[node] end
    if object==nil or not usable(object.rootNode) or object.getDirtAmount==nil then return nil end
    return object
end
-- The room round the driver's eyes, in the vehicle's own metres: no foam in there.
function YardFoam:cabOf(vehicle)
    local spec=vehicle.spec_enterable
    for _,camera in ipairs(spec~=nil and spec.cameras or {}) do
        if camera.isInside and usable(camera.cameraNode) then
            local x,y,z=localToLocal(camera.cameraNode,vehicle.rootNode,0,0,0)
            local c=self.cab
            return {x-c.side,y-c.down,z-c.back,x+c.side,y+c.up,z+c.front}
        end
    end
    return nil
end
function YardFoam:yardFoamRaycastCallback(node,x,y,z,distance,nx,ny,nz)
    if usable(node) then self.hit={node=node,x=x,y=y,z=z,distance=distance,nx=nx or 0,ny=ny or 1,nz=nz or 0} end
    return false
end
-- Looks where a bit of foam from this nozzle lands, a little beside the middle of the jet, and leaves a lump there.
function YardFoam:land(nozzle)
    local spread=YardFoam.SPREAD
    local dx,dy,dz=(math.random()-0.5)*2*spread,(math.random()-0.5)*2*spread,1
    local length=math.sqrt(dx*dx+dy*dy+1)
    local x,y,z=getWorldTranslation(nozzle.node)
    local wx,wy,wz=localDirectionToWorld(nozzle.node,dx/length,dy/length,dz/length)
    self.hit=nil
    raycastClosest(x,y,z,wx,wy,wz,nozzle.reach,"yardFoamRaycastCallback",self,CollisionFlag.VEHICLE)
    local hit=self.hit
    if hit==nil then return end
    local vehicle=vehicleOf(hit.node)
    if vehicle==nil then return end
    local lx,ly,lz=worldToLocal(vehicle.rootNode,hit.x,hit.y,hit.z)
    local box=self:cabOf(vehicle)
    -- not through an open window
    if box~=nil and lx>box[1] and ly>box[2] and lz>box[3] and lx<box[4] and ly<box[5] and lz<box[6] then return end
    local nx,ny,nz=worldDirectionToLocal(vehicle.rootNode,hit.nx,hit.ny,hit.nz)
    self:stick({vehicle=vehicle,x=lx,y=ly,z=lz,nx=nx,ny=ny,nz=nz})
end
-- A lump of foam that stays on that spot of the vehicle.
function YardFoam:stick(land)
    local vehicle=land.vehicle
    if vehicle.isDeleted or not entityExists(vehicle.rootNode) then return end
    local coat=self.coats[vehicle]
    if coat==nil then
        coat={node=createTransformGroup("yardFoam"),lumps={},age=0}
        link(getRootNode(),coat.node)
        self.coats[vehicle]=coat
        self:follow(vehicle,coat)
    end
    coat.age=0
    if #coat.lumps>=YardFoam.MAX_LUMPS then return end
    local nx,ny,nz=land.nx,land.ny,land.nz
    -- on a side that is upright, one in four is a long run of foam that hangs down
    local upright=math.abs(ny)<0.5
    local count=getNumOfChildren(self.parts.lumps)
    local index=upright and math.random()<0.25 and count-1 or math.random(0,math.max(0,count-2))
    local node=clone(getChildAt(self.parts.lumps,index),false,false,false)
    link(coat.node,node)
    setTranslation(node,land.x,land.y,land.z)
    local ux,uy,uz=0,1,0
    if not upright then
        local a=math.random()*2*math.pi
        ux,uy,uz=math.cos(a),0,math.sin(a)
    end
    setDirection(node,nx,ny,nz,ux,uy,uz)
    setScale(node,0.02,0.02,0.02)
    coat.lumps[#coat.lumps+1]={node=node,x=land.x,y=land.y,z=land.z,size=0.02,full=1.1+math.random()*0.8,goes=false}
    coat.busy=true
end
function YardFoam:follow(vehicle,coat)
    setWorldTranslation(coat.node,getWorldTranslation(vehicle.rootNode))
    setWorldRotation(coat.node,getWorldRotation(vehicle.rootNode))
end
function YardFoam:updateCoats(dt,rinsing)
    for vehicle,coat in pairs(self.coats) do
        if vehicle.isDeleted or not entityExists(vehicle.rootNode) then
            delete(coat.node)
            self.coats[vehicle]=nil
        else
            self:follow(vehicle,coat)
            coat.age=coat.age+dt
            local isOld=coat.age>YardFoam.KEEP_MS
            if rinsing or isOld then
                -- the water takes what is under its arch, a little at a time
                for _,lump in ipairs(coat.lumps) do
                    if not lump.goes and math.random()<dt/450 then
                        local x,_,z=localToLocal(coat.node,self.parts.rinse,lump.x,lump.y,lump.z)
                        if isOld or (math.abs(z)<self.halfLength+0.3 and math.abs(x)<self.halfWidth+0.5) then
                            lump.goes=true
                            -- what the water misses runs off by itself a few seconds later
                            coat.age=math.max(coat.age,YardFoam.KEEP_MS-9000)
                            coat.busy=true
                        end
                    end
                end
            end
            if coat.busy then
                coat.busy=false
                for i=#coat.lumps,1,-1 do
                    local lump=coat.lumps[i]
                    local size=lump.size
                    if lump.goes then size=size-dt/500 else size=math.min(lump.full,size+dt/700) end
                    if size<=0.02 and lump.goes then
                        delete(lump.node)
                        table.remove(coat.lumps,i)
                    elseif size~=lump.size then
                        lump.size=size
                        setScale(lump.node,size,size,size*0.6) -- a layer, not a heap
                        coat.busy=true
                    end
                end
            end
            if #coat.lumps==0 then
                delete(coat.node)
                self.coats[vehicle]=nil
            end
        end
    end
end
-- The spray: lengths of foam that leave each nozzle one after the other, get wider on the way, and end where
-- the jet ends.
function YardFoam:updateStreams(dt,spraying)
    if spraying then self.sprayed=self.sprayed+dt else self.sprayed=0 end
    if not spraying and not self.flying then return end
    self.flying=false
    local camera=g_cameraManager~=nil and g_cameraManager:getActiveCamera() or nil
    local cx,cy,cz
    if usable(camera) then cx,cy,cz=getWorldTranslation(camera) end
    for _,stream in ipairs(self.streams) do
        local nozzle=stream.nozzle
        local before=stream.at
        stream.at=(before+dt/YardFoam.FLIGHT)%1
        local far=nozzle.reach*nozzle.share
        local any=false
        for i,part in ipairs(stream.parts) do
            local t=(stream.at+i/YardFoam.STREAMS)%1
            -- a length that has landed leaves again only while the foam is on
            if t<part.t or not part.flies then part.flies=spraying and t<part.t end
            part.t=t
            local long=YardFoam.LONG*far
            local head=t*(far+long)
            local tail=math.max(0,head-long)
            head=math.min(far,head)
            local shows=part.flies and head-tail>0.02
            if shows then
                local wide=(YardFoam.NARROW+(YardFoam.WIDE-YardFoam.NARROW)*(head+tail)/6.4)*part.wide
                setTranslation(part.node,0,0,tail)
                setScale(part.node,wide,wide,head-tail)
            end
            if shows~=part.shown then
                part.shown=shows
                setVisibility(part.node,shows)
            end
            any=any or part.flies
        end
        if any then
            self.flying=true
            if cx~=nil then
                local x,y=worldToLocal(nozzle.node,cx,cy,cz)
                if x*x+y*y>0.0001 then setRotation(stream.node,0,0,math.atan2(-x,y)) end
            end
        end
    end
    if spraying and self.sprayed>YardFoam.FLIGHT*0.5 and #self.streams>0 then
        self.casts=math.min(6,self.casts+dt*YardFoam.LANDS/1000)
        while self.casts>=1 do
            self.casts=self.casts-1
            self:land(self.nozzles[math.random(1,#self.nozzles)])
        end
    end
end
-- Foam gathers on the floor under the arch, and drains away in half a minute.
function YardFoam:updateFloor(dt,spraying)
    local level=math.max(0,math.min(1,self.level+(spraying and dt/7000 or -dt/30000)))
    if level==self.level or not usable(self.parts.floor) then return end
    if (level>0.02)~=(self.level>0.02) then setVisibility(self.parts.floor,level>0.02) end
    self.level=level
    setScale(self.parts.floor,0.55+0.45*level,math.max(0.02,level),0.55+0.45*level)
end
function YardFoam:update(dt,spraying,rinsing)
    dt=math.min(dt,100)
    self:updateStreams(dt,spraying)
    self:updateCoats(dt,rinsing)
    self:updateFloor(dt,spraying)
end
