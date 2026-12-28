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
    local key = basePath .. ".yardFurniture.item(?)"
    schema:register(XMLValueType.STRING, key .. "#filename", "XML file of the piece, in the Furniture mod")
    schema:register(XMLValueType.STRING, key .. "#translation", "x y z in metres, from the middle of the office")
    schema:register(XMLValueType.FLOAT, key .. "#turn", "Turn in degrees")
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

function PlaceableYardFurnished:onLoad(savegame)
    local directory = PlaceableYardFurnished.getFurnitureDirectory()
    local choice = self.configurations ~= nil and self.configurations["yardFurniture"] or nil
    if directory == nil or choice ~= PlaceableYardFurnished.FURNISHED then
        return
    end
    local pieces = {}
    self.xmlFile:iterate("placeable.yardFurniture.item", function(_, key)
        local name = self.xmlFile:getValue(key .. "#filename")
        local x, y, z = string.match(self.xmlFile:getValue(key .. "#translation") or "", "^(%S+) (%S+) (%S+)$")
        if name ~= nil and tonumber(x) ~= nil and tonumber(y) ~= nil and tonumber(z) ~= nil then
            local filename = Utils.getFilename(name, directory)
            table.insert(pieces, { filename = filename, x = tonumber(x), y = tonumber(y), z = tonumber(z), turn = math.rad(self.xmlFile:getValue(key .. "#turn") or 0) })
        else
            Logging.warning("The Contractors Yard: furniture '%s' is not complete", key)
        end
    end)
    self.yardFurniture = pieces
end

function PlaceableYardFurnished:onDelete()
    self.yardFurniture = nil
end

-- Only a new office gets its furniture. One from a savegame has its pieces in that savegame.
function PlaceableYardFurnished:onFinalizePlacement()
    if not self.isServer or self.isLoadedFromSavegame or self.isPreplaced or self.yardFurniture == nil then
        return
    end
    Timer.createOneshot(PlaceableYardFurnished.DELAY, function()
        if self.yardFurniture ~= nil then
            self:placeOfficeFurniture()
        end
    end)
end

-- Where each piece belongs in the world.
function PlaceableYardFurnished:getOfficeFurniture()
    local list = {}
    for _, piece in ipairs(self.yardFurniture or {}) do
        local x, y, z = localToWorld(self.rootNode, piece.x, piece.y, piece.z)
        local dx, _, dz = localDirectionToWorld(self.rootNode, math.sin(piece.turn), 0, math.cos(piece.turn))
        table.insert(list, { filename = piece.filename, x = x, y = y, z = z, turn = MathUtil.getYRotationFromDirection(dx, dz) })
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
