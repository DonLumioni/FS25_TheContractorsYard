-- Shows in the building what the farm has bought for its own workshop in Advanced Damage System:
-- each piece of equipment stands there once ADS has installed it, and crates while it is on its way.
-- Until it is there, orange barriers or an outline on the floor mark its room. Floating icons show the prompts of
-- the lift and the crane once they are there.
-- Without ADS, or with its workshop progression off, everything is there.
-- Also fills an inspection pit's hole in the ground when the building is sold.
PlaceableYardUpgrades = {}
PlaceableYardUpgrades.INTERVAL = 1000
PlaceableYardUpgrades.ICON = "$data/shared/assets/marker/markerIconWrench.i3d"

local OUT, COMING, IN = 0, 1, 2

function PlaceableYardUpgrades.prerequisitesPresent(specializations)
    return true
end

function PlaceableYardUpgrades.registerXMLPaths(schema, basePath)
    local key = basePath .. ".yardUpgrades.upgrade(?)"
    schema:register(XMLValueType.STRING, key .. "#id", "The equipment's id in ADS")
    schema:register(XMLValueType.NODE_INDEX, key .. "#node", "What is seen once it is installed")
    schema:register(XMLValueType.NODE_INDEX, key .. "#collision", "Its solid parts")
    schema:register(XMLValueType.NODE_INDEX, key .. "#coming", "What is seen while it is being installed")
    schema:register(XMLValueType.NODE_INDEX, key .. "#moving", "Its moving parts")
    schema:register(XMLValueType.NODE_INDEX, key .. "#space", "What marks its room until it is there")
    schema:register(XMLValueType.NODE_INDEX, key .. "#spaceCollision", "The solid parts of that")
    schema:register(XMLValueType.NODE_INDEX, key .. "#icon", "Where a floating icon shows its prompt")
    schema:register(XMLValueType.VECTOR_TRANS, key .. "#middle", "Middle of the room it needs")
    schema:register(XMLValueType.VECTOR_TRANS, key .. "#size", "Size of the room it needs")
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".yardUpgrades.pit#startNode", "Corner of the ground to fill on sale")
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".yardUpgrades.pit#widthNode", "Its width")
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".yardUpgrades.pit#heightNode", "Its length")
end

function PlaceableYardUpgrades.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "updateYardUpgrades", PlaceableYardUpgrades.updateYardUpgrades)
    SpecializationUtil.registerFunction(placeableType, "onYardUpgradeIconLoaded", PlaceableYardUpgrades.onYardUpgradeIconLoaded)
    SpecializationUtil.registerFunction(placeableType, "onYardUpgradeInTheWay", PlaceableYardUpgrades.onYardUpgradeInTheWay)
end

function PlaceableYardUpgrades.registerEventListeners(placeableType)
    for _, name in ipairs({ "onLoad", "onFinalizePlacement", "onDelete", "onSell" }) do
        SpecializationUtil.registerEventListener(placeableType, name, PlaceableYardUpgrades)
    end
end

-- All moving solid parts under a node.
local function addBodies(node, bodies)
    if getRigidBodyType(node) == RigidBodyType.KINEMATIC then
        table.insert(bodies, node)
    end
    for i = 0, getNumOfChildren(node) - 1 do
        addBodies(getChildAt(node, i), bodies)
    end
    return bodies
end

function PlaceableYardUpgrades:onLoad(savegame)
    local data = { upgrades = {}, settled = false, pitNodes = {} }
    self.yardUpgrades = data
    for i, name in ipairs({ "startNode", "widthNode", "heightNode" }) do
        data.pitNodes[i] = self.xmlFile:getValue("placeable.yardUpgrades.pit#" .. name, nil, self.components, self.i3dMappings)
    end
    self.xmlFile:iterate("placeable.yardUpgrades.upgrade", function(_, key)
        local get = function(name) return self.xmlFile:getValue(key .. name, nil, self.components, self.i3dMappings) end
        local upgrade = { id = self.xmlFile:getValue(key .. "#id"), node = get("#node"), collision = get("#collision"), coming = get("#coming"), moving = get("#moving") }
        upgrade.bodies = upgrade.moving ~= nil and addBodies(upgrade.moving, {}) or {}
        upgrade.middle = self.xmlFile:getValue(key .. "#middle", nil, true)
        upgrade.size = self.xmlFile:getValue(key .. "#size", nil, true)
        if upgrade.id ~= nil and upgrade.node ~= nil then
            table.insert(data.upgrades, upgrade)
            for _, name in ipairs({ "coming", "space", "icon" }) do
                upgrade[name] = get("#" .. name)
                if upgrade[name] ~= nil then
                    setVisibility(upgrade[name], false)
                end
            end
            upgrade.spaceCollision = get("#spaceCollision")
        end
    end)
end

-- The building under the cursor and in the shop shows everything; a placed one follows ADS.
function PlaceableYardUpgrades:onFinalizePlacement()
    local data = self.yardUpgrades
    for _, upgrade in ipairs(data.upgrades) do
        upgrade.shown = IN
        if upgrade.spaceCollision ~= nil then
            removeFromPhysics(upgrade.spaceCollision)
        end
        if upgrade.icon ~= nil and self.isClient then
            upgrade.iconRequest = g_i3DManager:loadSharedI3DFileAsync(Utils.getFilename(PlaceableYardUpgrades.ICON, self.baseDirectory), false, false, self.onYardUpgradeIconLoaded, self, upgrade)
        end
    end
    self:updateYardUpgrades()
    if #data.upgrades > 0 then
        data.timer = addTimer(PlaceableYardUpgrades.INTERVAL, "updateYardUpgrades", self)
    end
end

function PlaceableYardUpgrades:onDelete()
    if self.yardUpgrades ~= nil and self.yardUpgrades.timer ~= nil then
        removeTimer(self.yardUpgrades.timer)
        self.yardUpgrades.timer = nil
    end
    for _, upgrade in ipairs(self.yardUpgrades ~= nil and self.yardUpgrades.upgrades or {}) do
        if upgrade.iconMarker ~= nil then
            g_currentMission:removeTriggerMarker(upgrade.iconMarker)
            upgrade.iconMarker = nil
        end
        if upgrade.iconRequest ~= nil then
            g_i3DManager:releaseSharedI3DFile(upgrade.iconRequest)
            upgrade.iconRequest = nil
        end
    end
end

function PlaceableYardUpgrades:onYardUpgradeIconLoaded(node, failedReason, upgrade)
    if node ~= nil and node ~= 0 then
        link(upgrade.icon, node)
        upgrade.iconMarker = node
        g_currentMission:addTriggerMarker(node) -- so that the game's own setting for icons counts too
    end
end

-- What ADS says about one piece of equipment of a farm.
function PlaceableYardUpgrades.getState(id, farmId)
    local ads = FS25_AdvancedDamageSystem
    local own = ads ~= nil and ads.ADS_OwnWorkshop or nil
    if own == nil or own.getRecord == nil or own.hasEquipment == nil then
        return IN
    end
    local record = own.getRecord(farmId)
    if own.hasEquipment(record, id) then
        return IN
    end
    for _, item in pairs(record ~= nil and record.plan or {}) do
        if item.kind == "buy" and item.target == id then
            return COMING
        end
    end
    return OUT
end

function PlaceableYardUpgrades:onYardUpgradeInTheWay(node)
    local object = node ~= 0 and g_currentMission:getNodeObject(node) or nil
    local size = object ~= nil and object.size or nil
    if size ~= nil and math.max(size.width or 0, size.length or 0) < 1.5 then
        return true -- a canister or a box of parts
    end
    if object ~= nil and object ~= self then
        self.yardUpgrades.inTheWay = true
        return false
    end
    return true
end

-- A machine standing where something is about to be put up must drive out first.
local function getIsClear(placeable, upgrade)
    if not placeable.isServer or upgrade.collision == nil or upgrade.middle == nil or upgrade.size == nil then
        return true
    end
    local data, root = placeable.yardUpgrades, placeable.rootNode
    local x, y, z = localToWorld(root, unpack(upgrade.middle))
    local rx, ry, rz = getWorldRotation(root)
    local sx, sy, sz = unpack(upgrade.size)
    data.inTheWay = false
    overlapBox(x, y, z, rx, ry, rz, sx / 2, sy / 2, sz / 2, "onYardUpgradeInTheWay", placeable, CollisionFlag.VEHICLE + CollisionFlag.DYNAMIC_OBJECT, true, true, false, true)
    return not data.inTheWay
end

function PlaceableYardUpgrades:updateYardUpgrades()
    local data = self.yardUpgrades
    local farmId = self:getOwnerFarmId()
    -- what was there in the save goes back up round whatever is parked in it
    if not g_currentMission.isMissionStarted then
        return true -- while a save loads everything stays up, or a machine on the lift would fall
    end
    local isStarting = not data.settled
    data.settled = true
    for _, upgrade in ipairs(data.upgrades) do
        local state = PlaceableYardUpgrades.getState(upgrade.id, farmId)
        if state == IN and upgrade.shown ~= IN and not isStarting and not getIsClear(self, upgrade) then
            state = COMING
        end
        if upgrade.icon ~= nil then
            setVisibility(upgrade.icon, state == IN and farmId == g_currentMission:getFarmId())
        end
        if state ~= upgrade.shown then
            if (state == IN) ~= (upgrade.shown == IN) then
                setVisibility(upgrade.node, state == IN)
                local setPhysics = state == IN and addToPhysics or removeFromPhysics
                if upgrade.collision ~= nil then
                    setPhysics(upgrade.collision)
                end
                if upgrade.space ~= nil then
                    setVisibility(upgrade.space, state ~= IN)
                end
                if upgrade.spaceCollision ~= nil then
                    (state == IN and removeFromPhysics or addToPhysics)(upgrade.spaceCollision)
                end
                if upgrade.moving ~= nil then
                    setVisibility(upgrade.moving, state == IN)
                end
                for _, node in ipairs(upgrade.bodies) do
                    setPhysics(node)
                end
                if upgrade.id == "lift" then
                    PlaceableYardLift.onUpgradeChanged(self, state == IN)
                elseif upgrade.id == "crane" then
                    PlaceableYardCrane.onUpgradeChanged(self, state == IN)
                end
            end
            if upgrade.coming ~= nil then
                setVisibility(upgrade.coming, state == COMING)
            end
            upgrade.shown = state
        end
    end
    return true
end

function PlaceableYardUpgrades:onSell()
    if not self.isServer or g_terrainNode == nil or TerrainDeformation == nil then
        return
    end
    local nodes = self.yardUpgrades.pitNodes
    if #nodes < 3 then
        return
    end
    local x, y, z = getWorldTranslation(nodes[1])
    local wx, wy, wz = getWorldTranslation(nodes[2])
    local hx, hy, hz = getWorldTranslation(nodes[3])
    local job = TerrainDeformation.new(g_terrainNode)
    job:addArea(x, y, z, wx - x, wy - y, wz - z, hx - x, hy - y, hz - z, -1, false)
    job:setOutsideAreaConstraints(1, math.rad(75), math.rad(75))
    local target = {}
    target.onFilled = function()
        g_asyncTaskManager:addTask(function()
            job:delete()
        end)
    end
    g_terrainDeformationQueue:queueJob(job, false, "onFilled", target)
end
