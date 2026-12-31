-- The workshop's vehicle lift: four posts with two rails to drive on. One prompt raises it, stops it and lowers it.
-- The rails are a moving solid body, so the machine on them is really carried. The server moves it, the height is
-- synchronised and saved. It stops by itself below the crane and the roof, and above anybody standing under it.
PlaceableYardLift = {}
PlaceableYardLift.SPEED = 0.16       -- m per second
PlaceableYardLift.LOOK = 200         -- ms between two looks at what is on and under it
PlaceableYardLift.TEXT = { PEOPLE = "Somebody is under the lift", THINGS = "There is something under the lift", HEADROOM = "No more headroom above the machine" }
PlaceableYardLift.NOTICES = { "PEOPLE", "THINGS", "HEADROOM" }

local LiftActivatable = {}
local LiftActivatable_mt = Class(LiftActivatable)

function PlaceableYardLift.prerequisitesPresent(specializations)
    return true
end

function PlaceableYardLift.registerXMLPaths(schema, basePath)
    local key = basePath .. ".yardLift"
    schema:register(XMLValueType.NODE_INDEX, key .. "#deckNode", "The part that goes up and down")
    schema:register(XMLValueType.NODE_INDEX, key .. "#rampNode", "The ramps, turning on the deck's front edge")
    schema:register(XMLValueType.NODE_INDEX, key .. "#playerTriggerNode", "Where the player gets the prompt")
    schema:register(XMLValueType.VECTOR_2, key .. "#size", "Width and length of the deck")
    schema:register(XMLValueType.FLOAT, key .. "#maxHeight", "How far it goes up")
    schema:register(XMLValueType.FLOAT, key .. "#headroom", "From the deck on the floor to the lowest thing above it")
end

function PlaceableYardLift.registerSavegameXMLPaths(schema, basePath)
    schema:register(XMLValueType.FLOAT, basePath .. "#height", "How far the lift is up")
end

function PlaceableYardLift.registerFunctions(placeableType)
    for _, name in ipairs({ "yardLiftTriggerCallback", "setYardLiftHeight", "setYardLiftDirection", "onYardLiftObject" }) do
        SpecializationUtil.registerFunction(placeableType, name, PlaceableYardLift[name])
    end
end

function PlaceableYardLift.registerEventListeners(placeableType)
    for _, name in ipairs({ "onLoad", "onDelete", "onUpdate", "onReadStream", "onWriteStream", "onReadUpdateStream", "onWriteUpdateStream" }) do
        SpecializationUtil.registerEventListener(placeableType, name, PlaceableYardLift)
    end
end

function PlaceableYardLift:onLoad(savegame)
    local get = function(name, ...) return self.xmlFile:getValue("placeable.yardLift#" .. name, ...) end
    local lift = { height = 0, shownHeight = 0, direction = 0, lastDirection = -1, look = 0 }
    lift.deck = get("deckNode", nil, self.components, self.i3dMappings)
    if lift.deck == nil then
        return
    end
    lift.x, lift.y, lift.z = getTranslation(lift.deck)
    lift.ramp = get("rampNode", nil, self.components, self.i3dMappings)
    lift.size = get("size", nil, true)
    lift.maxHeight = get("maxHeight", 1.9)
    lift.headroom = get("headroom", 4.4)
    lift.trigger = get("playerTriggerNode", nil, self.components, self.i3dMappings)
    lift.dirtyFlag = self:getNextDirtyFlag()
    self.yardLift = lift
    if self.isClient and lift.trigger ~= nil then
        lift.activatable = LiftActivatable.new(self)
        addTrigger(lift.trigger, "yardLiftTriggerCallback", self)
    end
end

function PlaceableYardLift:onDelete()
    local lift = self.yardLift
    if lift ~= nil and lift.activatable ~= nil then
        g_currentMission.activatableObjectsSystem:removeActivatable(lift.activatable)
        removeTrigger(lift.trigger)
        lift.activatable = nil
    end
end

function PlaceableYardLift:saveToXMLFile(xmlFile, key, usedModNames)
    if self.yardLift ~= nil then
        xmlFile:setFloat(key .. "#height", self.yardLift.height)
    end
end

function PlaceableYardLift:loadFromXMLFile(xmlFile, key)
    if self.yardLift ~= nil then
        local height = math.clamp(xmlFile:getFloat(key .. "#height") or 0, 0, self.yardLift.maxHeight)
        self.yardLift.lastDirection = height > 0 and 1 or -1
        self:setYardLiftHeight(height)
    end
end

function PlaceableYardLift:onWriteStream(streamId, connection)
    if self.yardLift ~= nil then
        streamWriteFloat32(streamId, self.yardLift.height)
        streamWriteUIntN(streamId, self.yardLift.direction + 1, 2)
        streamWriteUIntN(streamId, self.yardLift.lastDirection + 1, 2)
    end
end

function PlaceableYardLift:onReadStream(streamId, connection)
    local lift = self.yardLift
    if lift ~= nil then
        self:setYardLiftHeight(streamReadFloat32(streamId))
        lift.direction = streamReadUIntN(streamId, 2) - 1
        lift.lastDirection = streamReadUIntN(streamId, 2) - 1
    end
end

function PlaceableYardLift:onWriteUpdateStream(streamId, connection, dirtyMask)
    local lift = self.yardLift
    if lift ~= nil and not connection:getIsServer() then
        if streamWriteBool(streamId, bitAND(dirtyMask, lift.dirtyFlag) ~= 0) then
            streamWriteFloat32(streamId, lift.height)
            streamWriteUIntN(streamId, lift.direction + 1, 2)
            streamWriteUIntN(streamId, lift.lastDirection + 1, 2)
        end
    end
end

function PlaceableYardLift:onReadUpdateStream(streamId, timestamp, connection)
    local lift = self.yardLift
    if lift ~= nil and connection:getIsServer() then
        if streamReadBool(streamId) then
            lift.height = streamReadFloat32(streamId)
            lift.direction = streamReadUIntN(streamId, 2) - 1
            lift.lastDirection = streamReadUIntN(streamId, 2) - 1
            self:raiseActive()
        end
    end
end

-- The ramps lie on the floor while the deck is down and stand up as wheel stops once it is up.
function PlaceableYardLift:setYardLiftHeight(height, isOnlyShown)
    local lift = self.yardLift
    if not isOnlyShown then
        lift.height = height
    end
    lift.shownHeight = height
    setTranslation(lift.deck, lift.x, lift.y + height, lift.z)
    if lift.ramp ~= nil then
        setRotation(lift.ramp, -math.rad(45) * math.min(height / 0.4, 1), 0, 0)
    end
end

function PlaceableYardLift:onYardLiftObject(node)
    local object = node ~= 0 and g_currentMission:getNodeObject(node) or nil
    if object ~= nil and object ~= self then
        self.yardLift.found[object] = true
    end
    return true
end

local MASK_FALLBACK = 0x30000

local function getObjects(placeable, y0, y1)
    local lift = placeable.yardLift
    local x, y, z = localToWorld(placeable.rootNode, lift.x, lift.y + (y0 + y1) / 2, lift.z)
    local rx, ry, rz = getWorldRotation(placeable.rootNode)
    local mask = CollisionFlag ~= nil and CollisionFlag.VEHICLE + CollisionFlag.DYNAMIC_OBJECT or MASK_FALLBACK
    lift.found = {}
    overlapBox(x, y, z, rx, ry, rz, lift.size[1] / 2, (y1 - y0) / 2, lift.size[2] / 2, "onYardLiftObject", placeable, mask, true, true, false, true)
    return lift.found
end

local function getIsPlayerUnder(placeable)
    local lift = placeable.yardLift
    for _, player in pairs(g_currentMission.playerSystem.players) do
        if player.rootNode ~= nil and not player:getIsInVehicle() then
            local x, y, z = worldToLocal(placeable.rootNode, getWorldTranslation(player.rootNode))
            -- the origin of a player may be at the feet or at the middle: both are well below someone riding on the deck
            if math.abs(x - lift.x) < lift.size[1] / 2 + 0.2 and math.abs(z - lift.z) < lift.size[2] / 2 + 0.2 and y < lift.y + lift.height - 0.25 then
                return true
            end
        end
    end
    return false
end

-- Down to the floor it goes only as long as nobody and nothing is under it.
local function getObstacle(placeable)
    local lift = placeable.yardLift
    if getIsPlayerUnder(placeable) then
        return "PEOPLE"
    end
    if lift.height > 0.5 and next(getObjects(placeable, -0.05, lift.height - 0.35)) ~= nil then
        return "THINGS"
    end
    return nil
end

function PlaceableYardLift:onUpdate(dt)
    local lift = self.yardLift
    if lift == nil then
        return
    end
    if not self.isServer then
        local gap = lift.height - lift.shownHeight
        if math.abs(gap) > 0.001 then
            self:setYardLiftHeight(math.abs(gap) > 0.5 and lift.height or lift.shownHeight + gap * math.min(dt / 120, 1), true)
            self:raiseActive()
        end
        return
    end
    if lift.direction == 0 then
        return
    end
    self:raiseActive()
    lift.look = lift.look - dt
    if lift.look <= 0 then
        lift.look = PlaceableYardLift.LOOK
        local notice
        if lift.direction < 0 then
            notice = getObstacle(self)
        end
        lift.top = lift.maxHeight
        lift.load = {}
        for object in pairs(getObjects(self, lift.height + 0.1, lift.height + 3.5)) do
            table.insert(lift.load, object)
            local height = object.size ~= nil and object.size.height or 0
            lift.top = math.min(lift.top, lift.headroom - height)
        end
        if lift.direction > 0 and lift.top < lift.maxHeight and lift.height >= lift.top - 0.01 then
            notice = "HEADROOM"
        end
        if notice ~= nil then
            self:setYardLiftDirection(0, notice)
            return
        end
        -- a parked machine is asleep and would hang in the air
        for _, object in ipairs(lift.load) do
            if object.wakeUp ~= nil then
                object:wakeUp()
            end
        end
    end
    local height = math.clamp(lift.height + lift.direction * PlaceableYardLift.SPEED * dt / 1000, 0, math.max(lift.height, lift.top or lift.maxHeight))
    self:setYardLiftHeight(height)
    self:raiseDirtyFlags(lift.dirtyFlag)
    if (lift.direction < 0 and height <= 0) or (lift.direction > 0 and height >= lift.maxHeight) then
        self:setYardLiftDirection(0)
    end
end

function PlaceableYardLift.show(placeable, notice)
    local text = PlaceableYardLift.TEXT[notice]
    if text ~= nil and g_localPlayer ~= nil and calcDistanceFrom(g_localPlayer.rootNode, placeable.yardLift.deck) < 15 then
        g_currentMission:addIngameNotification(FSBaseMission.INGAME_NOTIFICATION_INFO, text)
    end
end

-- Only on the server.
function PlaceableYardLift:setYardLiftDirection(direction, notice)
    local lift = self.yardLift
    if direction ~= 0 then
        lift.lastDirection = direction
        lift.look = 0
    end
    lift.direction = direction
    self:raiseDirtyFlags(lift.dirtyFlag)
    self:raiseActive()
    if notice ~= nil then
        g_server:broadcastEvent(YardLiftEvent.new(self, notice), false, nil, self)
        PlaceableYardLift.show(self, notice)
    end
end

-- Called by the upgrades script: whether ADS has the lift installed.
function PlaceableYardLift.onUpgradeChanged(placeable, isThere)
    local lift = placeable.yardLift
    if lift ~= nil then
        lift.isAway = not isThere
        if not isThere then
            lift.direction = 0
            placeable:setYardLiftHeight(0)
        end
    end
end

function PlaceableYardLift:yardLiftTriggerCallback(triggerId, otherId, onEnter, onLeave, onStay)
    if (onEnter or onLeave) and g_localPlayer ~= nil and otherId == g_localPlayer.rootNode then
        if onEnter then
            g_currentMission.activatableObjectsSystem:addActivatable(self.yardLift.activatable)
        else
            g_currentMission.activatableObjectsSystem:removeActivatable(self.yardLift.activatable)
        end
    end
end

-- What the next press does: stop while it moves, else the other way, and always the only way at either end.
local function getNext(lift)
    if lift.direction ~= 0 then
        return 0
    elseif lift.height <= 0.01 then
        return 1
    elseif lift.height >= lift.maxHeight - 0.01 then
        return -1
    end
    return -lift.lastDirection
end

function LiftActivatable.new(placeable)
    local self = setmetatable({}, LiftActivatable_mt)
    self.placeable = placeable
    self.activateText = "Raise the lift"
    return self
end

function LiftActivatable:getIsActivatable()
    local placeable = self.placeable
    if placeable.yardLift.isAway or placeable:getOwnerFarmId() ~= g_currentMission:getFarmId() or g_localPlayer:getIsInVehicle() then
        return false
    end
    local direction = getNext(placeable.yardLift)
    self.activateText = direction == 0 and "Stop the lift" or direction > 0 and "Raise the lift" or "Lower the lift"
    return true
end

function LiftActivatable:getDistance(x, y, z)
    local tx, ty, tz = getWorldTranslation(self.placeable.yardLift.trigger)
    return MathUtil.vector3Length(x - tx, y - ty, z - tz)
end

function LiftActivatable:run()
    if g_server ~= nil then
        self.placeable:setYardLiftDirection(getNext(self.placeable.yardLift))
    else
        g_client:getServerConnection():sendEvent(YardLiftEvent.new(self.placeable))
    end
end

-- To the server: the button. From the server: why it stopped.
YardLiftEvent = {}
local YardLiftEvent_mt = Class(YardLiftEvent, Event)
InitEventClass(YardLiftEvent, "YardLiftEvent")

function YardLiftEvent.emptyNew()
    return Event.new(YardLiftEvent_mt)
end

function YardLiftEvent.new(placeable, notice)
    local self = YardLiftEvent.emptyNew()
    self.placeable, self.notice = placeable, 0
    for i, name in ipairs(PlaceableYardLift.NOTICES) do
        if name == notice then
            self.notice = i
        end
    end
    return self
end

function YardLiftEvent:writeStream(streamId, connection)
    NetworkUtil.writeNodeObject(streamId, self.placeable)
    streamWriteUIntN(streamId, self.notice, 2)
end

function YardLiftEvent:readStream(streamId, connection)
    self.placeable = NetworkUtil.readNodeObject(streamId)
    self.notice = streamReadUIntN(streamId, 2)
    self:run(connection)
end

function YardLiftEvent:run(connection)
    local placeable = self.placeable
    if placeable == nil or placeable.yardLift == nil then
        return
    end
    if connection:getIsServer() then
        PlaceableYardLift.show(placeable, PlaceableYardLift.NOTICES[self.notice])
        return
    end
    local player = g_currentMission.playerSystem:getPlayerByConnection(connection)
    if player ~= nil and player.farmId == placeable:getOwnerFarmId() and not placeable.yardLift.isAway then
        placeable:setYardLiftDirection(getNext(placeable.yardLift))
    end
end
