-- The workshop's overhead crane. At its box on the wall the player takes the remote control and then walks along:
-- the bridge runs on its rails, the trolley across it, the hook up and down, and the hook takes a machine, a pallet
-- or a bale under it. The hook is a moving solid body; the load hangs from it on a springy joint, like the things
-- a player carries by hand. The server moves everything, the places are synchronised and saved.
PlaceableYardCrane = {}
PlaceableYardCrane.SPEED = 0.6          -- m per second along and across
PlaceableYardCrane.HOIST = 0.3          -- m per second up and down
PlaceableYardCrane.ACCELERATION = 0.5   -- m per second per second
PlaceableYardCrane.STIFFNESS = 250      -- spring of the joint per ton: the load sags 4 cm
PlaceableYardCrane.SLACK = 0.015        -- sagging less than this m means that the load stands on something
PlaceableYardCrane.REACH = 2.2          -- how far under the hook a load may be, in m
PlaceableYardCrane.RANGE = 30           -- how far the remote control works, in m
PlaceableYardCrane.TEXT = {
    NOTHING = "Nothing under the hook. Bring the hook over a machine, pallet or bale",
    HEAVY = "That is too heavy for this crane",
    NOTYOURS = "That does not belong to your farm",
    HITCHED = "Unhitch that first",
    OCCUPIED = "Somebody sits in that machine",
    AWAY = "The crane cannot get over the middle of that",
    SETDOWN = "Set the load down first",
    INUSE = "Somebody else has the remote control",
    HOOKED = "Hooked up",
    UNHOOKED = "Unhooked"
}
PlaceableYardCrane.NOTICES = { "NOTHING", "HEAVY", "NOTYOURS", "HITCHED", "OCCUPIED", "AWAY", "SETDOWN", "INUSE", "HOOKED", "UNHOOKED" }
PlaceableYardCrane.TAKE, PlaceableYardCrane.PUTBACK, PlaceableYardCrane.MOVE, PlaceableYardCrane.HOOK = 0, 1, 2, 3

local CraneActivatable = {}
local CraneActivatable_mt = Class(CraneActivatable)
local RemoteActivatable = {}
local RemoteActivatable_mt = Class(RemoteActivatable)

function PlaceableYardCrane.prerequisitesPresent(specializations)
    return true
end

function PlaceableYardCrane.registerXMLPaths(schema, basePath)
    local key = basePath .. ".yardCrane"
    schema:register(XMLValueType.NODE_INDEX, key .. "#bridgeNode", "Runs along z")
    schema:register(XMLValueType.NODE_INDEX, key .. "#trolleyNode", "Runs along x on the bridge")
    schema:register(XMLValueType.NODE_INDEX, key .. "#ropeNode", "Rope of 1 m, hanging down from the trolley")
    schema:register(XMLValueType.NODE_INDEX, key .. "#hookNode", "Goes up and down under the trolley")
    schema:register(XMLValueType.NODE_INDEX, key .. "#bodyNode", "The hook's moving solid body")
    schema:register(XMLValueType.NODE_INDEX, key .. "#chainsNode", "Four chains of 1 m along z, on the hook")
    schema:register(XMLValueType.NODE_INDEX, key .. "#playerTriggerNode", "Where the player gets the prompt")
    schema:register(XMLValueType.VECTOR_2, key .. "#rangeX", "Where the trolley can go")
    schema:register(XMLValueType.VECTOR_2, key .. "#rangeZ", "Where the bridge can go")
    schema:register(XMLValueType.VECTOR_2, key .. "#rangeDrop", "The hook's least and greatest distance under the trolley")
    schema:register(XMLValueType.FLOAT, key .. "#limit", "Greatest weight in tons")
end

function PlaceableYardCrane.registerSavegameXMLPaths(schema, basePath)
    schema:register(XMLValueType.VECTOR_3, basePath .. "#place", "Trolley, bridge and hook")
    schema:register(XMLValueType.BOOL, basePath .. "#isLoaded", "Something hangs on the hook")
end

function PlaceableYardCrane.registerFunctions(placeableType)
    for _, name in ipairs({ "yardCraneTriggerCallback", "onYardCraneRay", "onYardCraneObject", "onYardCraneLoadDeleted" }) do
        SpecializationUtil.registerFunction(placeableType, name, PlaceableYardCrane[name])
    end
end

function PlaceableYardCrane.registerEventListeners(placeableType)
    for _, name in ipairs({ "onLoad", "onDelete", "onUpdate", "onReadStream", "onWriteStream", "onReadUpdateStream", "onWriteUpdateStream" }) do
        SpecializationUtil.registerEventListener(placeableType, name, PlaceableYardCrane)
    end
end

-- ---------- where everything is ----------

local function show(crane)
    local s = crane.shown
    setTranslation(crane.bridge, crane.bridgeX, crane.bridgeY, s[2])
    setTranslation(crane.trolley, s[1] - crane.bridgeX, 0, 0)
    setTranslation(crane.hook, 0, -s[3], 0)
    setScale(crane.rope, 1, math.max(s[3] - crane.ropeStart, 0.01), 1)
end

-- From the hook to four places on top of the load.
local function showChains(crane)
    local load = crane.load
    if crane.chains == nil then
        return
    end
    local isShown = load ~= nil and load.node ~= nil and entityExists(load.node)
    setVisibility(crane.chains, isShown)
    if not isShown then
        return
    end
    local hx, hy, hz = getWorldTranslation(crane.chains)
    for i = 0, 3 do
        local sx, sz = i % 2 * 2 - 1, i < 2 and 1 or -1
        local x, y, z = localToWorld(load.node, load.x + sx * load.width, load.y, load.z + sz * load.length)
        x, y, z = x - hx, y - hy, z - hz
        local length = MathUtil.vector3Length(x, y, z)
        if length > 0.01 then
            local dx, dy, dz = worldDirectionToLocal(crane.chains, x / length, y / length, z / length)
            local chain = getChildAt(crane.chains, i)
            setDirection(chain, dx, dy, dz, 0, 0, 1)
            setScale(chain, 1, 1, length)
        end
    end
end

function PlaceableYardCrane:onLoad(savegame)
    local get = function(name, ...) return self.xmlFile:getValue("placeable.yardCrane#" .. name, ...) end
    local part = function(name) return get(name, nil, self.components, self.i3dMappings) end
    local crane = { bridge = part("bridgeNode") }
    if crane.bridge == nil then
        return
    end
    for name, node in pairs({ trolley = "trolleyNode", rope = "ropeNode", hook = "hookNode", body = "bodyNode", chains = "chainsNode", trigger = "playerTriggerNode" }) do
        crane[name] = part(node)
    end
    crane.bridgeX, crane.bridgeY = getTranslation(crane.bridge)
    local _
    _, crane.ropeStart = getTranslation(crane.rope)
    crane.ropeStart = -crane.ropeStart
    crane.range = { get("rangeX", nil, true), get("rangeZ", nil, true), get("rangeDrop", nil, true) }
    crane.limit = get("limit", 5)
    -- it waits at the back with the hook up
    crane.place = { (crane.range[1][1] + crane.range[1][2]) / 2, crane.range[2][1], crane.range[3][1] }
    crane.shown = { unpack(crane.place) }
    crane.speed = { 0, 0, 0 }
    crane.input = { 0, 0, 0 }
    crane.sent = { 0, 0, 0 }
    crane.sinceInput = 0
    crane.dirtyFlag = self:getNextDirtyFlag()
    self.yardCrane = crane
    show(crane)
    showChains(crane)
    if self.isClient and crane.trigger ~= nil then
        crane.activatable = CraneActivatable.new(self)
        crane.remote = RemoteActivatable.new(self)
        addTrigger(crane.trigger, "yardCraneTriggerCallback", self)
    end
end

local release

function PlaceableYardCrane:onDelete()
    local crane = self.yardCrane
    if crane == nil then
        return
    end
    release(self)
    if crane.activatable ~= nil then
        g_currentMission.activatableObjectsSystem:removeActivatable(crane.activatable)
        g_currentMission.activatableObjectsSystem:removeActivatable(crane.remote)
        removeTrigger(crane.trigger)
        crane.activatable = nil
    end
end

function PlaceableYardCrane:saveToXMLFile(xmlFile, key, usedModNames)
    local crane = self.yardCrane
    if crane ~= nil then
        xmlFile:setValue(key .. "#place", unpack(crane.place))
        xmlFile:setBool(key .. "#isLoaded", crane.joint ~= nil)
    end
end

function PlaceableYardCrane:loadFromXMLFile(xmlFile, key)
    local crane = self.yardCrane
    if crane == nil then
        return
    end
    local place = xmlFile:getValue(key .. "#place", nil, true)
    if place ~= nil then
        for i = 1, 3 do
            crane.place[i] = math.clamp(place[i], crane.range[i][1], crane.range[i][2])
            crane.shown[i] = crane.place[i]
        end
        show(crane)
    end
    if xmlFile:getBool(key .. "#isLoaded") then
        crane.takeAgain = 20000 -- the machine that hung there is loaded after the building
        self:raiseActive()
    end
end

local function writePlace(crane, streamId)
    for i = 1, 3 do
        streamWriteFloat32(streamId, crane.place[i])
    end
end

local function readPlace(crane, streamId)
    for i = 1, 3 do
        crane.place[i] = streamReadFloat32(streamId)
    end
end

local LOADNUMBERS = { "x", "y", "z", "width", "length" }

local function writeLoad(crane, streamId)
    local load = crane.load
    if streamWriteBool(streamId, load ~= nil) then
        NetworkUtil.writeNodeObject(streamId, load.object)
        for _, name in ipairs(LOADNUMBERS) do
            streamWriteFloat32(streamId, load[name])
        end
    end
end

local function getNode(object)
    return object ~= nil and (object.components ~= nil and object.components[1] ~= nil and object.components[1].node or object.nodeId) or nil
end

local function readLoad(crane, streamId)
    crane.load = nil
    if streamReadBool(streamId) then
        local load = { object = NetworkUtil.readNodeObject(streamId) }
        for _, name in ipairs(LOADNUMBERS) do
            load[name] = streamReadFloat32(streamId)
        end
        load.node = getNode(load.object)
        crane.load = load
    end
end

function PlaceableYardCrane:onWriteStream(streamId, connection)
    if self.yardCrane ~= nil then
        writePlace(self.yardCrane, streamId)
        writeLoad(self.yardCrane, streamId)
    end
end

function PlaceableYardCrane:onReadStream(streamId, connection)
    local crane = self.yardCrane
    if crane ~= nil then
        readPlace(crane, streamId)
        readLoad(crane, streamId)
        crane.shown = { unpack(crane.place) }
        show(crane)
        self:raiseActive()
    end
end

function PlaceableYardCrane:onWriteUpdateStream(streamId, connection, dirtyMask)
    local crane = self.yardCrane
    if crane ~= nil and not connection:getIsServer() then
        if streamWriteBool(streamId, bitAND(dirtyMask, crane.dirtyFlag) ~= 0) then
            writePlace(crane, streamId)
            writeLoad(crane, streamId)
        end
    end
end

function PlaceableYardCrane:onReadUpdateStream(streamId, timestamp, connection)
    local crane = self.yardCrane
    if crane ~= nil and connection:getIsServer() then
        if streamReadBool(streamId) then
            readPlace(crane, streamId)
            readLoad(crane, streamId)
            self:raiseActive()
        end
    end
end

-- ---------- the load ----------

-- The middle of the weight of all parts of a machine, in the world.
local function getMiddle(object, node)
    local x, y, z, mass = 0, 0, 0, 0
    for _, component in ipairs(object.components or { { node = node } }) do
        local m = getMass(component.node)
        local cx, cy, cz = localToWorld(component.node, getCenterOfMass(component.node))
        x, y, z, mass = x + cx * m, y + cy * m, z + cz * m, mass + m
    end
    if mass <= 0 then
        local wx, wy, wz = getWorldTranslation(node)
        return wx, wy, wz, 0
    end
    return x / mass, y / mass, z / mass, mass
end

function PlaceableYardCrane:onYardCraneRay(node, x, y, z, distance)
    local object = node ~= nil and node ~= 0 and g_currentMission:getNodeObject(node) or nil
    if object ~= nil and object ~= self and getNode(object) ~= nil then
        if self.yardCrane.found == nil or y > self.yardCrane.found.y then
            self.yardCrane.found = { object = object, y = y }
        end
        return false
    end
    return true
end

function PlaceableYardCrane:onYardCraneObject(node)
    local object = node ~= 0 and g_currentMission:getNodeObject(node) or nil
    if object ~= nil and object ~= self and getNode(object) ~= nil and self.yardCrane.found == nil then
        self.yardCrane.found = { object = object }
    end
    return true
end

-- What is under the hook and may be lifted, or why not.
local function getCandidate(placeable)
    local crane = placeable.yardCrane
    local mask = CollisionFlag.VEHICLE + CollisionFlag.DYNAMIC_OBJECT
    local hx, hy, hz = getWorldTranslation(crane.hook)
    crane.found = nil
    for _, o in ipairs({ { 0, 0 }, { 0.3, 0 }, { -0.3, 0 }, { 0, 0.3 }, { 0, -0.3 } }) do
        raycastAll(hx + o[1], hy + 0.1, hz + o[2], 0, -1, 0, PlaceableYardCrane.REACH, "onYardCraneRay", placeable, mask)
    end
    if crane.found == nil then
        local reach = PlaceableYardCrane.REACH / 2
        overlapBox(hx, hy - reach, hz, 0, 0, 0, 0.5, reach, 0.5, "onYardCraneObject", placeable, mask, true, true, false, true)
    end
    local found = crane.found
    crane.found = nil
    if found == nil then
        return nil, "NOTHING"
    end
    local object, node = found.object, getNode(found.object)
    if getRigidBodyType(node) ~= RigidBodyType.DYNAMIC then
        return nil, "NOTHING"
    elseif not g_currentMission.accessHandler:canFarmAccess(placeable:getOwnerFarmId(), object) then
        return nil, "NOTYOURS"
    elseif (object.getAttacherVehicle ~= nil and object:getAttacherVehicle() ~= nil) or (object.getAttachedImplements ~= nil and #object:getAttachedImplements() > 0) then
        return nil, "HITCHED"
    elseif object.getIsControlled ~= nil and object:getIsControlled() then
        return nil, "OCCUPIED"
    end
    local x, y, z, mass = getMiddle(object, node)
    if mass > crane.limit then
        return nil, "HEAVY"
    end
    local tx, _, tz = worldToLocal(placeable.rootNode, x, y, z)
    if tx < crane.range[1][1] or tx > crane.range[1][2] or tz < crane.range[2][1] or tz > crane.range[2][2] then
        return nil, "AWAY"
    end
    local top = found.y or hy - 0.3
    local size = object.size or {}
    local lx, ly, lz = worldToLocal(node, x, top, z)
    local load = { object = object, node = node, mass = mass, x = lx, y = ly, z = lz }
    load.width = math.min((size.width or object.width or 0.8) * 0.3, 0.8)
    load.length = math.min((size.length or object.length or 0.8) * 0.3, 1.4)
    return load, nil, tx, tz
end

-- The load hangs with the middle of its weight right under the hook, level and without turning.
local function hookUp(placeable, load)
    local crane = placeable.yardCrane
    local x, y, z = getMiddle(load.object, load.node)
    local hx, _, hz = getWorldTranslation(crane.body)
    local joint = JointConstructor.new()
    joint:setActors(crane.body, load.node)
    joint:setJointWorldPositions(hx, y, hz, x, y, z)
    local ax, ay, az = localDirectionToWorld(load.node, 1, 0, 0)
    joint:setJointWorldAxes(ax, ay, az, ax, ay, az)
    ax, ay, az = localDirectionToWorld(load.node, 0, 1, 0)
    joint:setJointWorldNormals(ax, ay, az, ax, ay, az)
    for i = 0, 2 do
        joint:setTranslationLimit(i, true, 0, 0)
        joint:setRotationLimit(i, 0, 0)
    end
    joint:setEnableCollision(false)
    local spring = load.mass * PlaceableYardCrane.STIFFNESS
    local damper = 2 * math.sqrt(load.mass * spring)
    joint:setTranslationLimitSpring(spring, damper, spring, damper, spring, damper)
    joint:setRotationLimitSpring(spring, damper, spring, damper, spring, damper)
    crane.joint = joint:finalize()
    load.hang = { worldToLocal(crane.body, hx, y, hz) }
    load.middle = { worldToLocal(load.node, x, y, z) }
    crane.load = load
    if load.object.addDeleteListener ~= nil then
        load.object:addDeleteListener(placeable, "onYardCraneLoadDeleted")
    end
    if load.object.wakeUp ~= nil then
        load.object:wakeUp()
    end
    placeable:raiseDirtyFlags(crane.dirtyFlag)
    placeable:raiseActive()
end

release = function(placeable, isDeleted)
    local crane = placeable.yardCrane
    if crane.joint ~= nil then
        if crane.load ~= nil and entityExists(crane.load.node) then
            removeJoint(crane.joint)
            if not isDeleted and crane.load.object.removeDeleteListener ~= nil then
                crane.load.object:removeDeleteListener(placeable, "onYardCraneLoadDeleted")
            end
            if crane.load.object.wakeUp ~= nil then
                crane.load.object:wakeUp()
            end
        end
        crane.joint = nil
        placeable:raiseDirtyFlags(crane.dirtyFlag)
    end
    crane.load = nil
    crane.goTo = nil
    showChains(crane)
end

function PlaceableYardCrane:onYardCraneLoadDeleted(object)
    local crane = self.yardCrane
    if crane ~= nil and crane.load ~= nil and crane.load.object == object then
        -- the object's bodies still exist here, and a joint must go before them
        release(self, true)
    end
end

-- How far the load is from where the hook holds it, in the building's directions.
local function getGap(placeable)
    local crane = placeable.yardCrane
    local load = crane.load
    local x, y, z = localToWorld(load.node, unpack(load.middle))
    local hx, hy, hz = localToWorld(crane.body, unpack(load.hang))
    return worldDirectionToLocal(placeable.rootNode, x - hx, y - hy, z - hz)
end

-- ---------- moving, on the server ----------

local function setNotice(placeable, notice)
    local crane = placeable.yardCrane
    if crane.user == nil then
        return
    elseif crane.user == true then
        PlaceableYardCrane.show(notice)
    else
        crane.user:sendEvent(YardCraneEvent.newNotice(placeable, notice))
    end
end

function PlaceableYardCrane.show(notice)
    local text = PlaceableYardCrane.TEXT[notice]
    if text ~= nil then
        g_currentMission:addIngameNotification((notice == "HOOKED" or notice == "UNHOOKED") and FSBaseMission.INGAME_NOTIFICATION_OK or FSBaseMission.INGAME_NOTIFICATION_INFO, text)
    end
end

-- user is true for the player at this computer, else the player's connection
function PlaceableYardCrane.command(placeable, user, kind, x, z, y)
    local crane = placeable.yardCrane
    if crane == nil then
        return
    end
    if kind == PlaceableYardCrane.TAKE then
        if crane.isAway or (crane.user ~= nil and crane.user ~= user) then
            if user == true then
                PlaceableYardCrane.show("INUSE")
                crane.remote:stop()
            else
                user:sendEvent(YardCraneEvent.newNotice(placeable, "INUSE"))
            end
            return
        end
        crane.user = user
    end
    if crane.user ~= user then
        return
    end
    crane.sinceInput = 0
    if kind == PlaceableYardCrane.PUTBACK then
        crane.user = nil
        crane.input = { 0, 0, 0 }
    elseif kind == PlaceableYardCrane.MOVE then
        crane.input = { x, z, y }
    elseif kind == PlaceableYardCrane.HOOK and crane.goTo == nil then
        if crane.joint ~= nil then
            local _, gap = getGap(placeable)
            if gap > -PlaceableYardCrane.SLACK then
                release(placeable)
                setNotice(placeable, "UNHOOKED")
            else
                setNotice(placeable, "SETDOWN")
            end
        else
            local load, why, tx, tz = getCandidate(placeable)
            if load == nil then
                setNotice(placeable, why)
            else
                crane.goTo = { x = tx, z = tz, load = load, time = 0 }
            end
        end
    end
    placeable:raiseActive()
end

-- Over the middle of the load by itself, then the chains go on.
local function centre(placeable, dt)
    local crane = placeable.yardCrane
    local goTo = crane.goTo
    goTo.time = goTo.time + dt
    if goTo.time > 8000 or not entityExists(goTo.load.node) then
        crane.goTo = nil
        return
    end
    local step = PlaceableYardCrane.SPEED * dt / 1000
    local left = 0
    for i, target in ipairs({ goTo.x, goTo.z }) do
        local gap = target - crane.place[i]
        crane.place[i] = crane.place[i] + math.clamp(gap, -step, step)
        left = math.max(left, math.abs(target - crane.place[i]))
        crane.speed[i] = 0
    end
    if left < 0.005 then
        crane.goTo = nil
        crane.shown = { unpack(crane.place) }
        show(crane)
        hookUp(placeable, goTo.load)
        setNotice(placeable, "HOOKED")
    end
end

local function move(placeable, dt)
    local crane = placeable.yardCrane
    local gaps = { 0, 0, 0 }
    if crane.joint ~= nil then
        local gx, gy, gz = getGap(placeable)
        gaps = { gx, gz, -gy } -- down counts as plus
    end
    local seconds = dt / 1000
    for i = 1, 3 do
        local top = i == 3 and PlaceableYardCrane.HOIST or PlaceableYardCrane.SPEED
        local wanted = math.clamp(crane.input[i], -1, 1) * top
        if crane.joint ~= nil then
            if i == 3 then
                if wanted > 0 and gaps[3] < 0 then
                    wanted = 0 -- it stands on the floor
                    crane.speed[3] = math.min(crane.speed[3], 0)
                elseif wanted < 0 and gaps[3] > 0.25 then
                    wanted = 0 -- it is caught on something
                    crane.speed[3] = 0
                end
            elseif math.abs(gaps[i]) > 0.25 and gaps[i] * wanted < 0 then
                wanted = 0 -- it stands against something
                crane.speed[i] = 0
            end
        end
        local step = PlaceableYardCrane.ACCELERATION * seconds
        crane.speed[i] = crane.speed[i] + math.clamp(wanted - crane.speed[i], -step, step)
        local place = crane.place[i] + crane.speed[i] * seconds
        crane.place[i] = math.clamp(place, crane.range[i][1], crane.range[i][2])
        if place ~= crane.place[i] then
            crane.speed[i] = 0
        end
    end
end

function PlaceableYardCrane:onUpdate(dt)
    local crane = self.yardCrane
    if crane == nil then
        return
    end
    if crane.remote ~= nil and crane.remote.isHeld then
        crane.remote:update(dt)
        self:raiseActive()
    end
    if self.isServer then
        if crane.takeAgain ~= nil then
            crane.takeAgain = crane.takeAgain - dt
            local load = getCandidate(self)
            if load ~= nil then
                hookUp(self, load)
                crane.takeAgain = nil
            elseif crane.takeAgain <= 0 then
                crane.takeAgain = nil
            end
            self:raiseActive()
        end
        if crane.user ~= nil then
            crane.sinceInput = crane.sinceInput + dt
            if crane.sinceInput > 1500 then
                crane.input = { 0, 0, 0 }
            end
            if crane.sinceInput > 6000 then
                crane.user = nil -- the player has gone
            end
            self:raiseActive()
        end
        local x, z, y = unpack(crane.place)
        if crane.goTo ~= nil then
            centre(self, dt)
        else
            move(self, dt)
        end
        if x ~= crane.place[1] or z ~= crane.place[2] or y ~= crane.place[3] then
            for i = 1, 3 do
                crane.shown[i] = crane.place[i]
            end
            show(crane)
            self:raiseDirtyFlags(crane.dirtyFlag)
        end
        if crane.joint ~= nil and (not entityExists(crane.load.node) or crane.load.object.isAddedToPhysics == false) then
            crane.joint = nil -- reset, sold or stored: its body and the joint are gone already
            release(self)
            self:raiseDirtyFlags(crane.dirtyFlag)
        end
        if crane.joint ~= nil and crane.load.object.wakeUp ~= nil then
            crane.load.object:wakeUp() -- a parked machine falls asleep and would hang in the air
        end
        if crane.joint ~= nil or crane.goTo ~= nil or crane.speed[1] ~= 0 or crane.speed[2] ~= 0 or crane.speed[3] ~= 0 then
            self:raiseActive()
        end
    else
        local far = 0
        for i = 1, 3 do
            local gap = crane.place[i] - crane.shown[i]
            crane.shown[i] = crane.shown[i] + gap * math.min(dt / 120, 1)
            far = math.max(far, math.abs(gap))
        end
        show(crane)
        if far > 0.001 or crane.load ~= nil then
            self:raiseActive()
        end
    end
    showChains(crane)
end

-- Called by the upgrades script: whether ADS has the crane installed.
function PlaceableYardCrane.onUpgradeChanged(placeable, isThere)
    local crane = placeable.yardCrane
    if crane ~= nil then
        crane.isAway = not isThere
        if not isThere then
            release(placeable)
            crane.user = nil
            if crane.remote ~= nil then
                crane.remote:stop()
            end
        end
    end
end

-- ---------- the player ----------

local function send(placeable, kind, x, z, y)
    if g_server ~= nil then
        PlaceableYardCrane.command(placeable, true, kind, x, z, y)
    else
        g_client:getServerConnection():sendEvent(YardCraneEvent.new(placeable, kind, x, z, y))
    end
end

function PlaceableYardCrane:yardCraneTriggerCallback(triggerId, otherId, onEnter, onLeave, onStay)
    if (onEnter or onLeave) and g_localPlayer ~= nil and otherId == g_localPlayer.rootNode then
        if onEnter then
            g_currentMission.activatableObjectsSystem:addActivatable(self.yardCrane.activatable)
        else
            g_currentMission.activatableObjectsSystem:removeActivatable(self.yardCrane.activatable)
        end
    end
end

function CraneActivatable.new(placeable)
    local self = setmetatable({}, CraneActivatable_mt)
    self.placeable = placeable
    self.activateText = "Take the crane's remote control"
    return self
end

function CraneActivatable:getIsActivatable()
    local placeable = self.placeable
    local crane = placeable.yardCrane
    return not crane.isAway and not crane.remote.isHeld and placeable:getOwnerFarmId() == g_currentMission:getFarmId() and not g_localPlayer:getIsInVehicle()
end

function CraneActivatable:getDistance(x, y, z)
    local tx, ty, tz = getWorldTranslation(self.placeable.yardCrane.trigger)
    return MathUtil.vector3Length(x - tx, y - ty, z - tz)
end

function CraneActivatable:run()
    self.placeable.yardCrane.remote:start()
end

function RemoteActivatable.new(placeable)
    local self = setmetatable({}, RemoteActivatable_mt)
    self.placeable = placeable
    self.activateText = "Put the remote control back"
    self.isHeld = false
    self.keys = { 0, 0, 0 }
    self.sinceSent = 0
    return self
end

function RemoteActivatable:start()
    self.isHeld = true
    self.keys = { 0, 0, 0 }
    g_currentMission.activatableObjectsSystem:addActivatable(self)
    send(self.placeable, PlaceableYardCrane.TAKE)
    self.placeable:raiseActive()
end

function RemoteActivatable:stop()
    if self.isHeld then
        self.isHeld = false
        g_currentMission.activatableObjectsSystem:removeActivatable(self)
    end
end

function RemoteActivatable:getIsActivatable()
    return self.isHeld and not g_localPlayer:getIsInVehicle()
end

-- While it is held it comes before every other prompt.
function RemoteActivatable:getDistance(x, y, z)
    return -1
end

function RemoteActivatable:registerCustomInput(inputContext)
    local add = function(action, callback, always, text)
        local _, id = g_inputBinding:registerActionEvent(action, self, callback, false, not always, always, true)
        g_inputBinding:setActionEventTextPriority(id, GS_PRIO_VERY_HIGH)
        g_inputBinding:setActionEventTextVisibility(id, true)
        g_inputBinding:setActionEventText(id, text)
        return id
    end
    add(InputAction.YARD_CRANE_SIDE, self.onSide, true, "Crane left / right")
    add(InputAction.YARD_CRANE_FORWARD, self.onForward, true, "Crane away / towards you")
    add(InputAction.YARD_CRANE_HOIST, self.onHoist, true, "Hook up / down")
    self.hookEvent = add(InputAction.YARD_CRANE_HOOK, self.onHook, false, "Hook up what is under the hook")
    add(InputAction.ACTIVATE_HANDTOOL, self.onPutBack, false, self.activateText)
end

function RemoteActivatable:removeCustomInput(inputContext)
    g_inputBinding:removeActionEventsByTarget(self)
    self.hookEvent = nil
    self.keys = { 0, 0, 0 }
end

function RemoteActivatable:onSide(actionName, inputValue)
    self.keys[1] = inputValue
end

function RemoteActivatable:onForward(actionName, inputValue)
    self.keys[2] = inputValue
end

function RemoteActivatable:onHoist(actionName, inputValue)
    self.keys[3] = inputValue
end

function RemoteActivatable:onHook()
    send(self.placeable, PlaceableYardCrane.HOOK)
end

function RemoteActivatable:onPutBack()
    self:stop()
    send(self.placeable, PlaceableYardCrane.PUTBACK)
end

function RemoteActivatable:run()
    self:onPutBack()
end

-- Away and to the side are meant as the player looks: the nearest of the building's four directions.
function RemoteActivatable:getDirection()
    local side, away = self.keys[1], self.keys[2]
    local dx, _, dz = localDirectionToWorld(g_cameraManager:getActiveCamera(), 0, 0, -1)
    dx, _, dz = worldDirectionToLocal(self.placeable.rootNode, dx, 0, dz)
    if math.abs(dx) > math.abs(dz) then
        dx, dz = dx > 0 and 1 or -1, 0
    else
        dx, dz = 0, dz > 0 and 1 or -1
    end
    return dx * away - dz * side, dz * away + dx * side
end

function RemoteActivatable:update(dt)
    local placeable = self.placeable
    local crane = placeable.yardCrane
    if g_localPlayer:getIsInVehicle() or calcDistanceFrom(g_localPlayer.rootNode, crane.bridge) > PlaceableYardCrane.RANGE then
        self:onPutBack()
        return
    end
    if self.hookEvent ~= nil then
        g_inputBinding:setActionEventText(self.hookEvent, crane.load ~= nil and "Unhook the load" or "Hook up what is under the hook")
    end
    local x, z = self:getDirection()
    local y = -self.keys[3]
    self.sinceSent = self.sinceSent + dt
    local sent = crane.sent
    if math.abs(x - sent[1]) + math.abs(z - sent[2]) + math.abs(y - sent[3]) > 0.05 or self.sinceSent > 500 then
        crane.sent = { x, z, y }
        self.sinceSent = 0
        send(placeable, PlaceableYardCrane.MOVE, x, z, y)
    end
end

-- To the server: what the player does. From the server: a word to that player.
YardCraneEvent = {}
local YardCraneEvent_mt = Class(YardCraneEvent, Event)
InitEventClass(YardCraneEvent, "YardCraneEvent")

function YardCraneEvent.emptyNew()
    return Event.new(YardCraneEvent_mt)
end

function YardCraneEvent.new(placeable, kind, x, z, y)
    local self = YardCraneEvent.emptyNew()
    self.placeable, self.kind, self.x, self.z, self.y = placeable, kind, x or 0, z or 0, y or 0
    return self
end

function YardCraneEvent.newNotice(placeable, notice)
    local kind = 0
    for i, name in ipairs(PlaceableYardCrane.NOTICES) do
        if name == notice then
            kind = i
        end
    end
    return YardCraneEvent.new(placeable, kind)
end

function YardCraneEvent:writeStream(streamId, connection)
    NetworkUtil.writeNodeObject(streamId, self.placeable)
    streamWriteUIntN(streamId, self.kind, 4)
    streamWriteFloat32(streamId, self.x)
    streamWriteFloat32(streamId, self.z)
    streamWriteFloat32(streamId, self.y)
end

function YardCraneEvent:readStream(streamId, connection)
    self.placeable = NetworkUtil.readNodeObject(streamId)
    self.kind = streamReadUIntN(streamId, 4)
    self.x = streamReadFloat32(streamId)
    self.z = streamReadFloat32(streamId)
    self.y = streamReadFloat32(streamId)
    self:run(connection)
end

function YardCraneEvent:run(connection)
    local placeable = self.placeable
    if placeable == nil or placeable.yardCrane == nil then
        return
    end
    if connection:getIsServer() then
        local notice = PlaceableYardCrane.NOTICES[self.kind]
        PlaceableYardCrane.show(notice)
        if notice == "INUSE" and placeable.yardCrane.remote ~= nil then
            placeable.yardCrane.remote:stop()
        end
        return
    end
    local player = g_currentMission.playerSystem:getPlayerByConnection(connection)
    if player ~= nil and player.farmId == placeable:getOwnerFarmId() then
        PlaceableYardCrane.command(placeable, connection, self.kind, self.x, self.z, self.y)
    end
end
