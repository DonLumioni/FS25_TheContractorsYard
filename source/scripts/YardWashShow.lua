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
YardFoam.CLOUDS = 6 -- soft clouds of fine drops in the air for each nozzle
YardFoam.FLIGHT = 950 -- milliseconds from leaving the nozzle until a cloud is gone
YardFoam.SMALL = 0.16 -- metres across at the nozzle
YardFoam.BIG = 1.45 -- and at the end, 3.2 m on
YardFoam.BIG_FROM_SEAT = 0.8 -- the same while the player sits in the vehicle, so that none reaches into the cab
YardFoam.NEAREST_FROM_SEAT = 1.5 -- and none nearer to the eyes than this
YardFoam.SPREAD = 0.42 -- how far a cloud may leave the straight line, as a share of the way
YardFoam.SINK = 0.35 -- metres that it sinks on the way
-- The coating on a vehicle is the game's own layer of snow, which its shader lays over the paint: thin and broken
-- at first, out of the corners and edges, and almost closed in the end. Nothing of it is saved or sent.
YardFoam.LAYER = "scratches_dirt_snow_wetness" -- the third number is the snow
YardFoam.FULL = 1.2 -- of that layer with all the foam on; above 1 it also closes over smooth panels
YardFoam.COAT_MS = 7000 -- under the foam until a vehicle is covered
YardFoam.RINSE_MS = 4500 -- under the water until it is off again
YardFoam.DRAIN_MS = 15000 -- foam that the water missed, or that has dried, runs off this fast
YardFoam.KEEP_MS = 240000 -- foam that nobody rinses off starts to go after four minutes
YardFoam.STEP_MS = 60 -- how often the coating changes
-- No foam in a cab. The room round the driver's eyes, in metres: to each side, up, down, forwards and back, and how
-- big a part may be (radius). INSIDE: parts that never get foam. NEAR: bigger ones round it, such as a door with its
-- handle, which are clean only while the player looks out from that driver's seat.
YardFoam.INSIDE = {side=0.85, up=0.6, down=1.7, front=1.3, back=1.0, radius=0.7}
YardFoam.NEAR = {side=1.15, up=0.9, down=1.5, front=1.3, back=1.2, radius=1.3}
YardFoam.CAB_GROUPS = {"pedal", "steeringwheel", "steeringcolumn", "joystick", "armrest", "dashboard"} -- in the name of a part or of a group round it
YardFoam.CAB_PARTS = {"interior", "indoor", "seat"} -- in the name of the part itself
YardFoam.coats = {} -- the foam on each vehicle, for all bays together
-- parts: stream (the clouds: four different ones, each from thick to almost gone), floor, origin (foam arch), rinse (water arch)
-- nozzles: of PlaceableYardWater, which looks where each jet ends: node (z is the way it sprays), reach, share
-- getVehicles: the vehicles under an arch, by its node
function YardFoam.new(parts,nozzles,getVehicles)
    local self=setmetatable({},Foam_mt)
    self.parts,self.nozzles,self.getVehicles=parts,nozzles,getVehicles
    self.wait=0
    self.level=0
    self.streams={}
    for n,nozzle in ipairs(nozzles) do
        local group=createTransformGroup("yardFoamSpray")
        link(nozzle.node,group)
        local stream={nozzle=nozzle,node=group,at=(n*0.381966)%1,parts={}}
        local kinds=getNumOfChildren(parts.stream)
        for i=1,YardFoam.CLOUDS do
            local node=clone(getChildAt(parts.stream,(n*3+i)%kinds),false,false,false)
            link(group,node)
            local part={node=node,steps={},flies=false,step=0,t=0,x=0,y=0,size=1}
            for k=1,getNumOfChildren(node) do
                part.steps[k]=getChildAt(node,k-1)
                setVisibility(part.steps[k],false)
            end
            stream.parts[i]=part
        end
        self.streams[n]=stream
    end
    if usable(parts.floor) then setVisibility(parts.floor,false) end
    return self
end
function YardFoam:delete()
    for vehicle,coat in pairs(YardFoam.coats) do
        if coat.owner==self then
            coat.amount=0
            YardFoam.show(vehicle,coat)
            YardFoam.coats[vehicle]=nil
        end
    end
    for _,stream in ipairs(self.streams) do
        if entityExists(stream.node) then delete(stream.node) end
    end
    self.streams={}
end
local function fits(room,x,y,z,radius)
    return radius<room.radius and math.abs(x)<room.side and y<room.up and y>-room.down and z<room.front and z>-room.back
end
local function named(node,words)
    local name=string.lower(getName(node) or "")
    for _,word in ipairs(words) do
        if string.find(name,word,1,true)~=nil then return true end
    end
    return false
end
-- Where a part is: "inside" a cab, "near" it, or nil for the outside of the vehicle.
function YardFoam.placeOf(vehicle,node,eyes)
    if named(node,YardFoam.CAB_PARTS) then return "inside" end
    local group=node
    while group~=nil and group~=0 and group~=vehicle.rootNode do
        if named(group,YardFoam.CAB_GROUPS) then return "inside" end
        group=getParent(group)
    end
    if #eyes==0 or not getHasClassId(node,ClassIds.SHAPE) then return nil end
    local cx,cy,cz,radius=getShapeBoundingSphere(node)
    local x,y,z=localToLocal(node,vehicle.rootNode,cx,cy,cz)
    local x2,y2,z2=localToLocal(node,vehicle.rootNode,cx,cy+radius,cz)
    radius=math.sqrt((x2-x)^2+(y2-y)^2+(z2-z)^2)
    local place
    for _,eye in ipairs(eyes) do
        if fits(YardFoam.INSIDE,x-eye[1],y-eye[2],z-eye[3],radius) then return "inside" end
        if fits(YardFoam.NEAR,x-eye[1],y-eye[2],z-eye[3],radius) then place="near" end
    end
    return place
end
-- Does the player look out from a seat in this vehicle?
local function seenFromSeat(vehicle)
    local player=g_localPlayer
    if player==nil or player.getCurrentVehicle==nil or player:getCurrentVehicle()~=vehicle or vehicle.getActiveCamera==nil then return false end
    local camera=vehicle:getActiveCamera()
    return camera~=nil and camera.isInside==true
end
-- The painted parts of a vehicle, as the game keeps them for its dirt. The value of each is false where the vehicle
-- itself says that the part never gets wet, which is how the newer ones mark their cab.
function YardFoam.newCoat(vehicle,owner)
    local coat={nodes={},amount=0,age=0,rinsed=false,owner=owner}
    local eyes={}
    for _,camera in ipairs(vehicle.spec_enterable~=nil and vehicle.spec_enterable.cameras or {}) do
        if camera.isInside and usable(camera.cameraNode) then eyes[#eyes+1]={localToLocal(camera.cameraNode,vehicle.rootNode,0,0,0)} end
    end
    local spec=vehicle.spec_washable
    for _,data in ipairs(spec~=nil and spec.washableNodes or {}) do
        for node,getsWet in pairs(data.nodes or {}) do
            local place=getsWet==false and "inside" or nil
            if entityExists(node) and getHasShaderParameter(node,YardFoam.LAYER) then
                place=place or YardFoam.placeOf(vehicle,node,eyes)
            else
                place="inside"
            end
            if place~="inside" then
                local _,_,snow=getShaderParameter(node,YardFoam.LAYER)
                coat.nodes[#coat.nodes+1]={node=node,snow=snow or 0,near=place=="near"}
            end
        end
    end
    return coat
end
function YardFoam.show(vehicle,coat)
    if vehicle.isDeleted or vehicle.rootNode==nil or not entityExists(vehicle.rootNode) then return end
    local fromSeat=seenFromSeat(vehicle)
    if coat.shown==coat.amount and coat.fromSeat==fromSeat then return end
    coat.shown,coat.fromSeat=coat.amount,fromSeat
    for _,part in ipairs(coat.nodes) do
        if entityExists(part.node) then
            -- the other three are the game's: scratches, dirt and wetness stay as they are
            local scratches,dirt,_,wetness=getShaderParameter(part.node,YardFoam.LAYER)
            setShaderParameter(part.node,YardFoam.LAYER,scratches,dirt,math.max(part.snow,part.near and fromSeat and 0 or YardFoam.FULL*coat.amount),wetness,false)
        end
    end
end
function YardFoam:updateCoats(dt,spraying,rinsing)
    self.wait=self.wait+dt
    if self.wait<YardFoam.STEP_MS then return end
    local ms=self.wait
    self.wait=0
    local coats=YardFoam.coats
    if spraying then
        for _,vehicle in ipairs(self.getVehicles(self.parts.origin)) do
            local coat=coats[vehicle]
            if coat==nil then
                coat=YardFoam.newCoat(vehicle,self)
                coats[vehicle]=coat
            end
            coat.owner,coat.age,coat.rinsed=self,0,false
            coat.amount=math.min(1,coat.amount+ms/YardFoam.COAT_MS)
        end
    end
    if rinsing then
        for _,vehicle in ipairs(self.getVehicles(self.parts.rinse)) do
            local coat=coats[vehicle]
            if coat~=nil then
                coat.rinsed=true
                coat.amount=coat.amount-ms/YardFoam.RINSE_MS
            end
        end
    end
    for vehicle,coat in pairs(coats) do
        if coat.owner==self then
            coat.age=coat.age+ms
            if coat.rinsed or coat.age>YardFoam.KEEP_MS then coat.amount=coat.amount-ms/YardFoam.DRAIN_MS end
            coat.amount=math.max(0,coat.amount)
            YardFoam.show(vehicle,coat)
            if coat.amount==0 or vehicle.isDeleted then coats[vehicle]=nil end
        end
    end
end
-- How thick a cloud is on its way: thin as it leaves the nozzle, thick, then thinner and thinner. 1 is the thickest
-- picture, 4 the thinnest.
function YardFoam.stepOf(t)
    if t<0.06 then return 3 elseif t<0.14 then return 2 elseif t<0.42 then return 1 elseif t<0.62 then return 2 elseif t<0.82 then return 3 end
    return 4
end
-- The spray: clouds of fine drops that leave each nozzle one after the other, each a little to one side, slow down,
-- grow, thin out and sink. They end where PlaceableYardWater finds a vehicle, and always face the camera.
function YardFoam:updateStreams(dt,spraying)
    if not spraying and not self.flying then return end
    self.flying=false
    local camera=g_cameraManager~=nil and g_cameraManager:getActiveCamera() or nil
    if not usable(camera) then return end
    local cx,cy,cz=getWorldTranslation(camera)
    local player=g_localPlayer
    local vehicle=player~=nil and player.getCurrentVehicle~=nil and player:getCurrentVehicle() or nil
    local fromSeat=vehicle~=nil and seenFromSeat(vehicle)
    local big=fromSeat and YardFoam.BIG_FROM_SEAT or YardFoam.BIG
    local nearest=fromSeat and YardFoam.NEAREST_FROM_SEAT or 0.3
    for _,stream in ipairs(self.streams) do
        local nozzle=stream.nozzle
        stream.at=(stream.at+dt/YardFoam.FLIGHT)%1
        local far=nozzle.reach*nozzle.share
        local ex,ey,ez,ux,uy,uz
        for i,part in ipairs(stream.parts) do
            local t=(stream.at+i/YardFoam.CLOUDS)%1
            if t<part.t then
                -- the last one is gone; the next leaves only while the foam is on
                part.flies=spraying
                local angle=math.random()*2*math.pi
                local aside=YardFoam.SPREAD*math.sqrt(math.random())
                part.x,part.y,part.size=math.cos(angle)*aside,math.sin(angle)*aside,0.8+math.random()*0.4
            end
            part.t=t
            local step=0
            if part.flies then
                self.flying=true
                if ex==nil then
                    ex,ey,ez=worldToLocal(nozzle.node,cx,cy,cz)
                    ux,uy,uz=worldDirectionToLocal(nozzle.node,0,1,0)
                end
                local way=math.max(0.1,far-0.14*nozzle.reach)*(1-(1-t)*(1-t)) -- a little short of the paint
                local sink=YardFoam.SINK*t*t
                local x,y,z=part.x*way-ux*sink,part.y*way-uy*sink,way-uz*sink
                local dx,dy,dz=ex-x,ey-y,ez-z
                local length=math.sqrt(dx*dx+dy*dy+dz*dz)
                if length>nearest then
                    step=YardFoam.stepOf(t)
                    dx,dy,dz=dx/length,dy/length,dz/length
                    setTranslation(part.node,x,y,z)
                    if math.abs(dx*ux+dy*uy+dz*uz)<0.98 then
                        setDirection(part.node,dx,dy,dz,ux,uy,uz)
                    elseif math.abs(dz)<0.9 then
                        setDirection(part.node,dx,dy,dz,0,0,1)
                    else
                        setDirection(part.node,dx,dy,dz,1,0,0)
                    end
                    local size=(YardFoam.SMALL+(big-YardFoam.SMALL)*math.min(1,way/3.2))*part.size
                    setScale(part.node,size,size,size)
                end
            end
            if step~=part.step then
                if part.step>0 then setVisibility(part.steps[part.step],false) end
                if step>0 then setVisibility(part.steps[step],true) end
                part.step=step
            end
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
    self:updateCoats(dt,spraying,rinsing)
    self:updateFloor(dt,spraying)
end
