-- Small rooms whose light comes on by itself: while somebody is in the room it is on, and a
-- moment after the last one has left it goes off again. Every computer works it out for
-- itself from where the players stand, so nothing has to be sent or saved.
PlaceableYardAutoLights = {}
PlaceableYardAutoLights.LOOK = 150   -- ms between two looks
PlaceableYardAutoLights.STAY = 1500  -- ms the light stays on after the last one has left
PlaceableYardAutoLights.NEAR = 40    -- m from the building, further away nobody can be inside

function PlaceableYardAutoLights.prerequisitesPresent(specializations)
    return true
end

function PlaceableYardAutoLights.registerXMLPaths(schema, basePath)
    local room = basePath .. ".yardAutoLights.room(?)"
    schema:register(XMLValueType.STRING, room .. "#from", "x y z of the room's lowest corner, from the middle of the building")
    schema:register(XMLValueType.STRING, room .. "#to", "x y z of the room's highest corner")
    for _, profile in ipairs({ "low", "high" }) do
        schema:register(XMLValueType.NODE_INDEX, room .. "." .. profile .. "(?)#node", "Light or glowing lamp, for the low or the high light setting")
    end
end

function PlaceableYardAutoLights.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableYardAutoLights)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableYardAutoLights)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableYardAutoLights)
end

local function corner(text)
    local x, y, z = string.match(text or "", "^(%S+) (%S+) (%S+)$")
    return tonumber(x), tonumber(y), tonumber(z)
end

local function show(placeable, room, isOn)
    local isHigh = placeable.getUseHighProfile == nil or placeable:getUseHighProfile()
    room.isOn, room.isHigh = isOn, isHigh
    for _, node in ipairs(room.low) do
        setVisibility(node, isOn and not isHigh)
    end
    for _, node in ipairs(room.high) do
        setVisibility(node, isOn and isHigh)
    end
end

function PlaceableYardAutoLights:onLoad(savegame)
    if not self.isClient then
        return
    end
    local rooms = {}
    self.xmlFile:iterate("placeable.yardAutoLights.room", function(_, key)
        local room = { low = {}, high = {}, left = 0 }
        room.x0, room.y0, room.z0 = corner(self.xmlFile:getValue(key .. "#from"))
        room.x1, room.y1, room.z1 = corner(self.xmlFile:getValue(key .. "#to"))
        if room.x0 == nil or room.x1 == nil then
            Logging.xmlWarning(self.xmlFile, "The Contractors Yard: '%s' has no place", key)
            return
        end
        for _, profile in ipairs({ "low", "high" }) do
            self.xmlFile:iterate(key .. "." .. profile, function(_, lightKey)
                local node = self.xmlFile:getValue(lightKey .. "#node", nil, self.components, self.i3dMappings)
                if node ~= nil then
                    table.insert(room[profile], node)
                end
            end)
        end
        show(self, room, false)
        table.insert(rooms, room)
    end)
    if #rooms > 0 then
        self.yardAutoRooms = rooms
    end
end

-- Only a building that stands, not the picture of one under the mouse in the shop.
function PlaceableYardAutoLights:onFinalizePlacement()
    if self.yardAutoRooms == nil or self.yardAutoWatch ~= nil then
        return
    end
    local placeable, wait = self, 0
    self.yardAutoWatch = {
        update = function(_, dt)
            wait = wait + dt
            if wait >= PlaceableYardAutoLights.LOOK then
                PlaceableYardAutoLights.look(placeable, wait)
                wait = 0
            end
        end
    }
    g_currentMission:addUpdateable(self.yardAutoWatch)
end

function PlaceableYardAutoLights:onDelete()
    if self.yardAutoWatch ~= nil then
        g_currentMission:removeUpdateable(self.yardAutoWatch)
        self.yardAutoWatch = nil
    end
    self.yardAutoRooms = nil
end

-- Where the players near this building stand, seen from its middle.
function PlaceableYardAutoLights.getPlayersInside(placeable)
    local places = {}
    local function add(player)
        if player == nil or player.rootNode == nil or player.rootNode == 0 or not entityExists(player.rootNode) then
            return
        end
        local x, y, z = worldToLocal(placeable.rootNode, getWorldTranslation(player.rootNode))
        if math.abs(x) < PlaceableYardAutoLights.NEAR and math.abs(z) < PlaceableYardAutoLights.NEAR then
            table.insert(places, { x, y, z })
        end
    end
    local system = g_currentMission.playerSystem
    if system ~= nil and system.players ~= nil then
        for _, player in pairs(system.players) do
            add(player)
        end
    end
    if g_localPlayer ~= nil then
        add(g_localPlayer)
    end
    return places
end

function PlaceableYardAutoLights.look(placeable, dt)
    if placeable.yardAutoRooms == nil or placeable.rootNode == nil then
        return
    end
    local places = PlaceableYardAutoLights.getPlayersInside(placeable)
    for _, room in ipairs(placeable.yardAutoRooms) do
        local isInside = false
        for _, p in ipairs(places) do
            isInside = isInside or (p[1] > room.x0 and p[1] < room.x1 and p[2] > room.y0 and p[2] < room.y1 and p[3] > room.z0 and p[3] < room.z1)
        end
        room.left = isInside and PlaceableYardAutoLights.STAY or math.max(room.left - dt, 0)
        local isOn = room.left > 0
        if isOn ~= room.isOn or (isOn and placeable.getUseHighProfile ~= nil and placeable:getUseHighProfile() ~= room.isHigh) then
            show(placeable, room, isOn)
        end
    end
end
