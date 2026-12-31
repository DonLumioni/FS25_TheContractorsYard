-- Where a member of staff stands behind the supplies desk. The Contractor shows workers with
-- nothing to do on its own standing spots; this makes a place in the building count as one, so
-- his mod picks who stands there, and lets the player choose who (its own key and dialog).
-- Nothing here runs without The Contractor.
PlaceableYardStandingSpot = {}

function PlaceableYardStandingSpot.prerequisitesPresent(specializations)
    return true
end

function PlaceableYardStandingSpot.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.NODE_INDEX, basePath .. ".yardStandingSpot#node", "Where the person stands, facing +Z")
end

function PlaceableYardStandingSpot.registerSavegameXMLPaths(schema, basePath)
    schema:register(XMLValueType.INT, basePath .. ".staff(?)#id", "Who the spot is kept for")
end

function PlaceableYardStandingSpot.registerEventListeners(placeableType)
    for _, name in ipairs({ "onLoad", "onFinalizePlacement", "onReadStream", "onWriteStream" }) do
        SpecializationUtil.registerEventListener(placeableType, name, PlaceableYardStandingSpot)
    end
end

-- The Contractor's part this needs, or nil without it or if it is not as expected.
function PlaceableYardStandingSpot.getSpots()
    local tc = FS25_TheContractor
    local spots = tc ~= nil and tc.PlaceableTCStandingSpot or nil
    if spots == nil or spots.KEY == nil or spots.newFilter == nil then
        return nil
    end
    return spots
end

function PlaceableYardStandingSpot:onLoad(savegame)
    self.yardStandingSpot = { staffIds = {}, node = self.xmlFile:getValue("placeable.yardStandingSpot#node", nil, self.components, self.i3dMappings) }
end

-- Only a building that has been placed has the spot, not the one under the cursor.
function PlaceableYardStandingSpot:onFinalizePlacement()
    local spots, data = PlaceableYardStandingSpot.getSpots(), self.yardStandingSpot
    if spots == nil or data.node == nil then
        return
    end
    -- without an area of its own, no outline is drawn around it in build mode
    data.spot = {
        startNode = data.node, widthNode = data.node, heightNode = data.node, standNode = data.node,
        keepBlocker = false, isBlockerActive = false, filter = spots.newFilter(data.staffIds)
    }
    self[spots.KEY] = data.spot
end

-- Who it is kept for now: The Contractor changes the list on its spot itself.
local function getStaffIds(placeable)
    local data = placeable.yardStandingSpot
    if data.spot ~= nil and data.spot.filter ~= nil and data.spot.filter.staffIds ~= nil then
        return data.spot.filter.staffIds
    end
    return data.staffIds
end

local function setStaffIds(placeable, staffIds)
    local spots, data = PlaceableYardStandingSpot.getSpots(), placeable.yardStandingSpot
    data.staffIds = staffIds
    if spots ~= nil and data.spot ~= nil then
        data.spot.filter = spots.newFilter(staffIds)
    end
end

function PlaceableYardStandingSpot:saveToXMLFile(xmlFile, key, usedModNames)
    for i, id in ipairs(getStaffIds(self)) do
        xmlFile:setInt(string.format("%s.staff(%d)#id", key, i - 1), id)
    end
end

function PlaceableYardStandingSpot:loadFromXMLFile(xmlFile, key)
    local staffIds = {}
    while true do
        local id = xmlFile:getInt(string.format("%s.staff(%d)#id", key, #staffIds))
        if id == nil then
            break
        end
        table.insert(staffIds, id)
    end
    setStaffIds(self, staffIds)
end

function PlaceableYardStandingSpot:onWriteStream(streamId, connection)
    local staffIds = getStaffIds(self)
    streamWriteUInt16(streamId, #staffIds)
    for _, id in ipairs(staffIds) do
        streamWriteInt32(streamId, id)
    end
end

function PlaceableYardStandingSpot:onReadStream(streamId, connection)
    local staffIds = {}
    for _ = 1, streamReadUInt16(streamId) do
        table.insert(staffIds, streamReadInt32(streamId))
    end
    setStaffIds(self, staffIds)
end
