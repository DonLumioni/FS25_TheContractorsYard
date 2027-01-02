-- A building that can be bought with furniture. The pieces come from the separate mod
-- The Contractors Furniture. Without that mod the building
-- works just the same, but only the choice "Empty" is offered.
-- When it is bought furnished, the pieces listed in its XML are placed inside as
-- ordinary items of the same farm. When it is sold, the pieces that still stand where
-- they came go with it.
PlaceableYardFurnished = {}
PlaceableYardFurnished.DELAY = 1000 -- ms, so that the ground is level and the office stands still first
PlaceableYardFurnished.REACH = 0.1  -- m, how far a piece may be from its place and still count as unmoved
PlaceableYardFurnished.MODS = { "FS25_TheContractorsFurniture", "FS25_TheContractorOffice" }  -- the name now, and until 0.1.22.0
PlaceableYardFurnished.WAIT = 2000  -- ms between two looks for the pieces that are only for show
PlaceableYardFurnished.TRIES = 150
PlaceableYardFurnished.FLOOR = 1.5  -- m, a player further above or below is on another floor
PlaceableYardFurnished.FURNISHED = 1  -- the first choice under customise

-- The Furniture mod's folder, or nil while that mod is not switched on.
function PlaceableYardFurnished.getFurnitureDirectory()
    for _, name in ipairs(PlaceableYardFurnished.MODS) do
        if g_modIsLoaded[name] then
            return g_modNameToDirectory[name]
        end
    end
    return nil
end

-- The choice "Furnished" can only be picked with the Furniture mod.
local YardFurnitureChoice = {}
Class(YardFurnitureChoice, PlaceableConfigurationItem)

function YardFurnitureChoice.postLoad(xmlFile, baseKey, baseDir, customEnvironment, isMod, configurationItems, storeItem, configName)
    PlaceableConfigurationItem.postLoad(xmlFile, baseKey, baseDir, customEnvironment, isMod, configurationItems, storeItem, configName)
    local furnished = configurationItems[PlaceableYardFurnished.FURNISHED]
    if furnished ~= nil and PlaceableYardFurnished.getFurnitureDirectory() == nil then
        furnished.isSelectable = false
    end
end

function PlaceableYardFurnished.initSpecialization()
    g_placeableConfigurationManager:addConfigurationType("yardFurniture", "Furniture", nil, YardFurnitureChoice)
end

function PlaceableYardFurnished.prerequisitesPresent(specializations)
    return true
end

function PlaceableYardFurnished.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.INT, basePath .. ".yardFurniture#storeys", "Floors with furniture, 1 if it is not given")
    -- "earlier" is how the building was furnished before, for saves that have no list of their own
    for _, key in ipairs({ basePath .. ".yardFurniture.item(?)", basePath .. ".yardFurniture.earlier.item(?)" }) do
        schema:register(XMLValueType.STRING, key .. "#filename", "XML file of the piece, in the Furniture mod")
        schema:register(XMLValueType.STRING, key .. "#translation", "x y z in metres, from the middle of the office")
        schema:register(XMLValueType.FLOAT, key .. "#turn", "Turn in degrees")
        schema:register(XMLValueType.BOOL, key .. "#forShow", "A wardrobe that is only for show: no prompt and no marker")
    end
    -- "moved" is a piece whose old place is needed for something else now
    local moved = basePath .. ".yardFurniture.moved(?)"
    schema:register(XMLValueType.STRING, moved .. "#filename", "XML file of the piece, in the Furniture mod")
    schema:register(XMLValueType.STRING, moved .. "#from", "x y z where it stood until now")
    schema:register(XMLValueType.STRING, moved .. "#to", "x y z where it stands now")
    schema:register(XMLValueType.FLOAT, moved .. "#turn", "Turn in degrees at its new place")
end

function PlaceableYardFurnished.registerSavegameXMLPaths(schema, basePath)
    local key = basePath .. ".item(?)"
    schema:register(XMLValueType.STRING, key .. "#filename", "XML file of a piece this building came with")
    schema:register(XMLValueType.STRING, key .. "#translation", "x y z in metres, from the middle of the building")
    schema:register(XMLValueType.FLOAT, key .. "#turn", "Turn in degrees")
    schema:register(XMLValueType.BOOL, key .. "#forShow", "A wardrobe that is only for show")
end

function PlaceableYardFurnished.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "getOfficeFurniture", PlaceableYardFurnished.getOfficeFurniture)
    SpecializationUtil.registerFunction(placeableType, "placeOfficeFurniture", PlaceableYardFurnished.placeOfficeFurniture)
end

function PlaceableYardFurnished.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableYardFurnished)
    SpecializationUtil.registerEventListener(placeableType, "onFinalizePlacement", PlaceableYardFurnished)
    SpecializationUtil.registerEventListener(placeableType, "onSell", PlaceableYardFurnished)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableYardFurnished)
end

-- The list of pieces from what a building's XML or a savegame says.
function PlaceableYardFurnished.getPieces(places, directory)
    local pieces = {}
    for _, place in ipairs(places) do
        local x, y, z = string.match(place.translation or "", "^(%S+) (%S+) (%S+)$")
        if place.name ~= nil and tonumber(x) ~= nil and tonumber(y) ~= nil and tonumber(z) ~= nil then
            local filename = Utils.getFilename(place.name, directory)
            table.insert(pieces, { filename = filename, place = place, x = tonumber(x), y = tonumber(y), z = tonumber(z), turn = math.rad(place.degrees), forShow = place.forShow })
        else
            Logging.warning("The Contractors Yard: furniture '%s' is not complete", tostring(place.name))
        end
    end
    return pieces
end

-- A later version of this mod may furnish the same building in another way. So each building
-- keeps the list of what it came with, and selling it takes those pieces and not the new ones.
function PlaceableYardFurnished:saveToXMLFile(xmlFile, key, usedModNames)
    local places = self.yardSavedPlaces or {}
    if self.yardFurniture ~= nil then
        places = {}
        for _, piece in ipairs(self.yardFurniture) do
            table.insert(places, piece.place)
        end
    end
    for i, place in ipairs(places) do
        local itemKey = string.format("%s.item(%d)", key, i - 1)
        xmlFile:setString(itemKey .. "#filename", place.name)
        xmlFile:setString(itemKey .. "#translation", place.translation)
        xmlFile:setFloat(itemKey .. "#turn", place.degrees)
        if place.forShow then
            xmlFile:setBool(itemKey .. "#forShow", true)
        end
    end
end

-- A savegame from before this list was kept has none. Then the building's earlier furniture counts,
-- or the list in its XML when it always came the same way.
function PlaceableYardFurnished:loadFromXMLFile(xmlFile, key)
    local places = {}
    while true do
        local itemKey = string.format("%s.item(%d)", key, #places)
        local name = xmlFile:getString(itemKey .. "#filename")
        if name == nil then
            break
        end
        table.insert(places, {
            name = name,
            translation = xmlFile:getString(itemKey .. "#translation"),
            degrees = xmlFile:getFloat(itemKey .. "#turn") or 0,
            forShow = xmlFile:getBool(itemKey .. "#forShow") or nil
        })
    end
    if #places == 0 then
        places = self.yardEarlierPlaces or places
    end
    if #places == 0 then
        return
    end
    -- a wardrobe that has since become only for show is so in the buildings that stand already, too
    for _, place in ipairs(places) do
        for _, piece in ipairs(self.yardFurniture or {}) do
            if piece.forShow and piece.place.name == place.name and piece.place.translation == place.translation then
                place.forShow = true
            end
        end
    end
    self.yardSavedPlaces = places
    local directory = PlaceableYardFurnished.getFurnitureDirectory()
    if self.yardFurniture ~= nil and directory ~= nil then
        self.yardFurniture = PlaceableYardFurnished.getPieces(places, directory)
    end
end

function PlaceableYardFurnished:onLoad(savegame)
    local directory = PlaceableYardFurnished.getFurnitureDirectory()
    local choice = self.configurations ~= nil and self.configurations["yardFurniture"] or nil
    if directory == nil or choice ~= PlaceableYardFurnished.FURNISHED then
        return
    end
    local function getPlaces(path)
        local places = {}
        self.xmlFile:iterate(path, function(_, key)
            table.insert(places, {
                name = self.xmlFile:getValue(key .. "#filename"),
                translation = self.xmlFile:getValue(key .. "#translation"),
                degrees = self.xmlFile:getValue(key .. "#turn") or 0,
                forShow = self.xmlFile:getValue(key .. "#forShow")
            })
        end)
        return places
    end
    local places = getPlaces("placeable.yardFurniture.item")
    self.yardEarlierPlaces = getPlaces("placeable.yardFurniture.earlier.item")
    self.yardMoves = {}
    self.xmlFile:iterate("placeable.yardFurniture.moved", function(_, key)
        table.insert(self.yardMoves, {
            name = self.xmlFile:getValue(key .. "#filename"),
            from = self.xmlFile:getValue(key .. "#from"),
            to = self.xmlFile:getValue(key .. "#to"),
            degrees = self.xmlFile:getValue(key .. "#turn") or 0
        })
    end)
    self.yardStoreys = self.xmlFile:getValue("placeable.yardFurniture#storeys") or 1
    self.yardFurniture = PlaceableYardFurnished.getPieces(places, directory)
end

function PlaceableYardFurnished:onDelete()
    self.yardFurniture = nil
end

-- Only a new office gets its furniture. One from a savegame has its pieces in that savegame.
function PlaceableYardFurnished:onFinalizePlacement()
    PlaceableYardFurnished.watchForShow(self, PlaceableYardFurnished.TRIES)
    if self.isServer and self.isLoadedFromSavegame then
        PlaceableYardFurnished.movePieces(self, PlaceableYardFurnished.TRIES)
    end
    if not self.isServer or self.isLoadedFromSavegame or self.isPreplaced or self.yardFurniture == nil then
        return
    end
    Timer.createOneshot(PlaceableYardFurnished.DELAY, function()
        if self.yardFurniture ~= nil then
            self:placeOfficeFurniture()
        end
    end)
end

-- The piece of this list that still stands where it came, or nil.
function PlaceableYardFurnished.findPiece(piece, farmId)
    local reach = PlaceableYardFurnished.REACH
    for _, placeable in ipairs(g_currentMission.placeableSystem.placeables) do
        if placeable.rootNode ~= nil and placeable.configFileName == piece.filename and placeable:getOwnerFarmId() == farmId then
            local x, y, z = getWorldTranslation(placeable.rootNode)
            if math.abs(x - piece.x) < reach and math.abs(y - piece.y) < 1 and math.abs(z - piece.z) < reach then
                return placeable
            end
        end
    end
    return nil
end

-- Takes the prompt and the floating marker off one wardrobe. Only this one piece: the same
-- piece bought in the shop works as ever.
function PlaceableYardFurnished.makeForShow(placeable)
    local wardrobe = placeable.spec_wardrobe
    if wardrobe ~= nil and wardrobe.wardrobeTrigger ~= nil then
        g_currentMission.activatableObjectsSystem:removeActivatable(wardrobe.activatable)
        removeTrigger(wardrobe.wardrobeTrigger)
        wardrobe.wardrobeTrigger = nil
    end
    local markers = placeable.spec_triggerMarkers
    if markers ~= nil and markers.triggerMarkers ~= nil then
        for _, marker in ipairs(markers.triggerMarkers) do
            local parent = getParent(marker.node)
            if parent ~= placeable.rootNode then
                setVisibility(parent, false)
            end
        end
    end
end

-- Is the local player on another floor than this piece of a house with two floors?
function PlaceableYardFurnished.isOnOtherFloor(placeable)
    local player = g_localPlayer
    if placeable == nil or not placeable.yardKeepsToFloor or placeable.rootNode == nil or player == nil or player.rootNode == nil then
        return false
    end
    local _, py = getWorldTranslation(player.rootNode)
    local _, y = getWorldTranslation(placeable.rootNode)
    return math.abs(py - y) > PlaceableYardFurnished.FLOOR
end

-- The Contractor's "Talk to" and "Choose who sits here" go by the distance on the plan too.
-- Only when the nearest one is on another floor of our house, it is asked again without those.
function PlaceableYardFurnished.keepStaffToFloor()
    local tc = FS25_TheContractor
    if tc == nil then
        return
    end
    local isOther = PlaceableYardFurnished.isOnOtherFloor
    local talk, idle = tc.TCYardTalkWorld, tc.TCIdleStaff
    if talk ~= nil and talk.findNearest ~= nil and idle ~= nil and not talk.yardKeepsToFloor then
        local findNearest = talk.findNearest
        talk.yardKeepsToFloor = true
        talk.findNearest = function(...)
            local target, distance = findNearest(...)
            local spot = target ~= nil and target.figure ~= nil and target.figure.spot or nil
            if spot == nil or type(idle.figures) ~= "table" or not isOther(spot.placeable) then
                return target, distance
            end
            local all, near = idle.figures, {}
            for id, figure in pairs(all) do
                if figure.spot == nil or not isOther(figure.spot.placeable) then
                    near[id] = figure
                end
            end
            idle.figures = near
            local ok, other, otherDistance = pcall(findNearest, ...)
            idle.figures = all
            if ok then
                return other, otherDistance
            end
            return nil, math.huge
        end
    end
    local seats = tc.TCStandingSpotActivatable
    if seats ~= nil and seats.getOwnSpotNear ~= nil and not seats.yardKeepsToFloor then
        local getOwnSpotNear = seats.getOwnSpotNear
        seats.yardKeepsToFloor = true
        seats.getOwnSpotNear = function(...)
            local spot = getOwnSpotNear(...)
            local mission = g_currentMission
            if spot == nil or not isOther(spot) or mission == nil or mission.placeableSystem == nil then
                return spot
            end
            local system, near = mission.placeableSystem, {}
            for _, placeable in ipairs(system.placeables) do
                if not isOther(placeable) then
                    table.insert(near, placeable)
                end
            end
            mission.placeableSystem = setmetatable({ placeables = near }, { __index = system })
            local ok, other = pcall(getOwnSpotNear, ...)
            mission.placeableSystem = system
            return ok and other or nil
        end
    end
end

-- The TV, the cooker and the fire measure how far the player is on the plan. In a house with
-- two floors their prompts would come through the ceiling, and push away those of the doors.
function PlaceableYardFurnished.keepToFloor(placeable)
    placeable.yardKeepsToFloor = true
    PlaceableYardFurnished.keepStaffToFloor()
    for _, name in ipairs({ "officeTv", "officeBrew", "officeFire" }) do
        local switch = placeable[name] ~= nil and placeable[name].switch or nil
        if switch ~= nil and switch.getPlayerDistance ~= nil and not switch.yardKeepsToFloor then
            local getPlayerDistance = switch.getPlayerDistance
            switch.yardKeepsToFloor = true
            switch.getPlayerDistance = function(self)
                if PlaceableYardFurnished.isOnOtherFloor(placeable) then
                    return math.huge
                end
                return getPlayerDistance(self)
            end
        end
    end
end

-- The pieces arrive after the building, bought or from a savegame, on every player's
-- computer, so look a few times until all are found.
function PlaceableYardFurnished.watchForShow(building, tries)
    local done = building.yardForShow or {}
    building.yardForShow = done
    local missing = false
    for _, piece in ipairs(building.yardFurniture or {}) do
        missing = missing or ((piece.forShow or building.yardStoreys == 2) and not done[piece])
    end
    if not missing or tries <= 0 then
        return
    end
    Timer.createOneshot(PlaceableYardFurnished.WAIT, function()
        if building.yardFurniture == nil or building.rootNode == nil then
            return
        end
        local farmId = building:getOwnerFarmId()
        for index, place in ipairs(building:getOfficeFurniture()) do
            local piece = building.yardFurniture[index]
            if (piece.forShow or building.yardStoreys == 2) and not done[piece] then
                local placeable = PlaceableYardFurnished.findPiece(place, farmId)
                if placeable ~= nil then
                    if piece.forShow then
                        PlaceableYardFurnished.makeForShow(placeable)
                    end
                    if building.yardStoreys == 2 then
                        PlaceableYardFurnished.keepToFloor(placeable)
                    end
                    done[piece] = true
                end
            end
        end
        PlaceableYardFurnished.watchForShow(building, tries - 1)
    end)
end

-- In a saved game a piece may still stand where this version has something else, such as stairs.
-- The same piece is put at its new place and the old one goes. One that the player has moved or
-- sold is not found at its old place, and then nothing happens.
function PlaceableYardFurnished.movePieces(building, tries)
    local waiting = {}
    for index, piece in ipairs(building.yardFurniture or {}) do
        for _, move in ipairs(building.yardMoves or {}) do
            if move.from ~= nil and move.to ~= nil and piece.place.name == move.name and piece.place.translation == move.from then
                table.insert(waiting, { index = index, piece = piece, move = move })
            end
        end
    end
    if #waiting == 0 or tries <= 0 then
        return
    end
    Timer.createOneshot(PlaceableYardFurnished.WAIT, function()
        if building.yardFurniture == nil or building.rootNode == nil then
            return
        end
        local farmId = building:getOwnerFarmId()
        local stands = building:getOfficeFurniture()
        for _, entry in ipairs(waiting) do
            local old = not entry.piece.isMoving and PlaceableYardFurnished.findPiece(stands[entry.index], farmId) or nil
            if old ~= nil then
                PlaceableYardFurnished.movePiece(building, entry, old, farmId)
            end
        end
        PlaceableYardFurnished.movePieces(building, tries - 1)
    end)
end

-- First the new one, then the old one goes, so that nothing is lost if it cannot be loaded.
function PlaceableYardFurnished.movePiece(building, entry, old, farmId)
    local storeItem = g_storeManager:getItemByXMLFilename(entry.piece.filename)
    local place = { name = entry.move.name, translation = entry.move.to, degrees = entry.move.degrees, forShow = entry.piece.forShow }
    local new = PlaceableYardFurnished.getPieces({ place }, PlaceableYardFurnished.getFurnitureDirectory())[1]
    entry.piece.isMoving = true
    if storeItem == nil or new == nil then
        return
    end
    local x, y, z = localToWorld(building.rootNode, new.x, new.y, new.z)
    local dx, _, dz = localDirectionToWorld(building.rootNode, math.sin(new.turn), 0, math.cos(new.turn))
    local data = PlaceableLoadingData.new()
    data:setStoreItem(storeItem)
    data:setPosition(x, y, z)
    data:setRotation(0, MathUtil.getYRotationFromDirection(dx, dz), 0)
    data:setOwnerFarmId(farmId)
    data:load(function(_, placeable, loadingState)
        if building.yardFurniture == nil or loadingState ~= PlaceableLoadingState.OK or placeable == nil then
            if placeable ~= nil then
                placeable:delete()
            end
            return
        end
        placeable:finalizePlacement()
        building.yardFurniture[entry.index] = new
        if building.yardStoreys == 2 then
            PlaceableYardFurnished.keepToFloor(placeable)
        end
        if old.rootNode ~= nil and not old.isDeleted then
            old:delete()
        end
    end, PlaceableYardFurnished)
end

-- Where each piece belongs in the world.
function PlaceableYardFurnished:getOfficeFurniture()
    local list = {}
    for _, piece in ipairs(self.yardFurniture or {}) do
        local x, y, z = localToWorld(self.rootNode, piece.x, piece.y, piece.z)
        local dx, _, dz = localDirectionToWorld(self.rootNode, math.sin(piece.turn), 0, math.cos(piece.turn))
        table.insert(list, { filename = piece.filename, x = x, y = y, z = z, turn = MathUtil.getYRotationFromDirection(dx, dz), forShow = piece.forShow })
    end
    return list
end

-- One piece after the other. A piece that cannot be loaded is left out.
function PlaceableYardFurnished:placeOfficeFurniture()
    local list = self:getOfficeFurniture()
    local farmId = self:getOwnerFarmId()
    local index = 0
    local placeNext
    local function onLoaded(_, placeable, loadingState)
        if self.yardFurniture == nil then -- sold before all of it had arrived
            if placeable ~= nil then
                placeable:delete()
            end
            return
        end
        if loadingState == PlaceableLoadingState.OK and placeable ~= nil then
            placeable:finalizePlacement()
        else
            Logging.warning("The Contractors Yard: could not place '%s'", tostring(list[index].filename))
            if placeable ~= nil then
                placeable:delete()
            end
        end
        placeNext()
    end
    placeNext = function()
        index = index + 1
        local piece = list[index]
        if piece == nil then
            return
        end
        local storeItem = g_storeManager:getItemByXMLFilename(piece.filename)
        if storeItem == nil then
            Logging.warning("The Contractors Yard: '%s' is not in the shop", tostring(piece.filename))
            return placeNext()
        end
        local data = PlaceableLoadingData.new()
        data:setStoreItem(storeItem)
        data:setPosition(piece.x, piece.y, piece.z)
        data:setRotation(0, piece.turn, 0)
        data:setOwnerFarmId(farmId)
        -- a rug that comes with a building has any of its colours
        local rugColours = storeItem.configurations ~= nil and storeItem.configurations["officeRug"] or nil
        if rugColours ~= nil and #rugColours > 0 then
            data:setConfigurations({ officeRug = math.random(#rugColours) })
        end
        data:load(onLoaded, PlaceableYardFurnished)
    end
    placeNext()
end

function PlaceableYardFurnished:onSell()
    if not self.isServer or self.yardFurniture == nil then
        return
    end
    local reach = PlaceableYardFurnished.REACH
    local farmId = self:getOwnerFarmId()
    local leaving = {}
    for _, piece in ipairs(self:getOfficeFurniture()) do
        for _, placeable in ipairs(g_currentMission.placeableSystem.placeables) do
            if placeable ~= self and leaving[placeable] == nil and placeable.rootNode ~= nil and placeable.configFileName == piece.filename and placeable:getOwnerFarmId() == farmId then
                local x, y, z = getWorldTranslation(placeable.rootNode)
                if math.abs(x - piece.x) < reach and math.abs(y - piece.y) < 1 and math.abs(z - piece.z) < reach then
                    leaving[placeable] = true
                    break
                end
            end
        end
    end
    -- not while the game is still busy selling the office itself
    Timer.createOneshot(100, function()
        for placeable in pairs(leaving) do
            if placeable.rootNode ~= nil and not placeable.isDeleted then
                placeable:delete()
            end
        end
    end)
end
