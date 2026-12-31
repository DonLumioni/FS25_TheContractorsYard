-- New machines (or pallets and bags) delivered to a building of the farm instead of the shop.
-- The prompt in the building switches it on and off, one building of each kind per farm.
-- Each delivery costs a share of the price. Without room at the building it all goes to the shop
-- as usual, free of charge. The server decides; the choice is saved with the building.
PlaceableYardDelivery = {}
PlaceableYardDelivery.FEE = 0.025
PlaceableYardDelivery.TEXT = {
    machines = "delivery of new machines here",
    pallets = "delivery of new pallets and bags here",
    all = "delivery of all new orders here"
}
PlaceableYardDelivery.SMALL = { "pallet", "bigbag", "purchase", "canister", "consumablepack", "chainoil", "box" }
PlaceableYardDelivery.buildings = {}

local DeliveryActivatable = {}
local DeliveryActivatable_mt = Class(DeliveryActivatable)

function PlaceableYardDelivery.prerequisitesPresent(specializations)
    return true
end

function PlaceableYardDelivery.registerXMLPaths(schema, basePath)
    local key = basePath .. ".yardDelivery"
    schema:register(XMLValueType.NODE_INDEX, key .. "#playerTriggerNode", "Where the player gets the prompt")
    schema:register(XMLValueType.NODE_INDEX, key .. "#placeNode", "Left end of the row in which things are put down, looking out of the building")
    schema:register(XMLValueType.FLOAT, key .. "#width", "Length of that row in m")
    schema:register(XMLValueType.STRING, key .. "#kind", "machines, pallets or all")
end

function PlaceableYardDelivery.registerSavegameXMLPaths(schema, basePath)
    schema:register(XMLValueType.BOOL, basePath .. "#isOn", "New things are delivered here")
end

function PlaceableYardDelivery.registerFunctions(placeableType)
    SpecializationUtil.registerFunction(placeableType, "yardDeliveryTriggerCallback", PlaceableYardDelivery.yardDeliveryTriggerCallback)
    SpecializationUtil.registerFunction(placeableType, "setYardDelivery", PlaceableYardDelivery.setYardDelivery)
end

function PlaceableYardDelivery.registerEventListeners(placeableType)
    for _, name in ipairs({ "onLoad", "onFinalizePlacement", "onDelete", "onReadStream", "onWriteStream" }) do
        SpecializationUtil.registerEventListener(placeableType, name, PlaceableYardDelivery)
    end
end

function PlaceableYardDelivery:onLoad(savegame)
    local delivery = { isOn = false }
    delivery.place = self.xmlFile:getValue("placeable.yardDelivery#placeNode", nil, self.components, self.i3dMappings)
    delivery.width = self.xmlFile:getValue("placeable.yardDelivery#width", 10)
    delivery.kind = self.xmlFile:getValue("placeable.yardDelivery#kind", "machines")
    self.yardDelivery = delivery
    if self.isClient then
        delivery.activatable = DeliveryActivatable.new(self)
        delivery.trigger = self.xmlFile:getValue("placeable.yardDelivery#playerTriggerNode", nil, self.components, self.i3dMappings)
        if delivery.trigger ~= nil then
            addTrigger(delivery.trigger, "yardDeliveryTriggerCallback", self)
        end
    end
end

function PlaceableYardDelivery:onFinalizePlacement()
    PlaceableYardDelivery.buildings[self] = true
end

function PlaceableYardDelivery:onDelete()
    PlaceableYardDelivery.buildings[self] = nil
    local delivery = self.yardDelivery
    if delivery == nil then
        return
    end
    if delivery.activatable ~= nil then
        g_currentMission.activatableObjectsSystem:removeActivatable(delivery.activatable)
    end
    if delivery.trigger ~= nil then
        removeTrigger(delivery.trigger)
        delivery.trigger = nil
    end
end

function PlaceableYardDelivery:saveToXMLFile(xmlFile, key, usedModNames)
    xmlFile:setBool(key .. "#isOn", self.yardDelivery.isOn)
end

function PlaceableYardDelivery:loadFromXMLFile(xmlFile, key)
    self.yardDelivery.isOn = xmlFile:getBool(key .. "#isOn") or false
end

function PlaceableYardDelivery:onWriteStream(streamId, connection)
    streamWriteBool(streamId, self.yardDelivery.isOn)
end

function PlaceableYardDelivery:onReadStream(streamId, connection)
    self.yardDelivery.isOn = streamReadBool(streamId)
end

function PlaceableYardDelivery:yardDeliveryTriggerCallback(triggerId, otherId, onEnter, onLeave, onStay)
    if (onEnter or onLeave) and g_localPlayer ~= nil and otherId == g_localPlayer.rootNode then
        if onEnter then
            g_currentMission.activatableObjectsSystem:addActivatable(self.yardDelivery.activatable)
        else
            g_currentMission.activatableObjectsSystem:removeActivatable(self.yardDelivery.activatable)
        end
    end
end

-- Whether orders of this kind can go there. A building for all orders and one for some of them overlap.
function PlaceableYardDelivery.getTakes(placeable, kind)
    local own = placeable.yardDelivery.kind
    return own == kind or own == "all" or kind == "all"
end

-- Switched on here means switched off at the farm's other buildings of the same kind.
function PlaceableYardDelivery:setYardDelivery(isOn, noEventSend)
    if not noEventSend then
        if g_server ~= nil then
            g_server:broadcastEvent(YardDeliveryEvent.new(self, isOn), nil, nil, self)
        else
            g_client:getServerConnection():sendEvent(YardDeliveryEvent.new(self, isOn))
        end
    end
    if isOn then
        for other in pairs(PlaceableYardDelivery.buildings) do
            if other ~= self and PlaceableYardDelivery.getTakes(other, self.yardDelivery.kind) and other:getOwnerFarmId() == self:getOwnerFarmId() then
                other.yardDelivery.isOn = false
            end
        end
    end
    self.yardDelivery.isOn = isOn
end

function DeliveryActivatable.new(placeable)
    local self = setmetatable({}, DeliveryActivatable_mt)
    self.placeable = placeable
    self.activateText = ""
    return self
end

function DeliveryActivatable:getIsActivatable()
    local delivery = self.placeable.yardDelivery
    self.activateText = string.format("%s %s (%.1f%% of the price)", delivery.isOn and "Stop" or "Start", PlaceableYardDelivery.TEXT[delivery.kind], PlaceableYardDelivery.FEE * 100)
    return self.placeable:getOwnerFarmId() == g_currentMission:getFarmId() and not g_localPlayer:getIsInVehicle()
end

function DeliveryActivatable:getDistance(x, y, z)
    local tx, ty, tz = getWorldTranslation(self.placeable.yardDelivery.trigger)
    return MathUtil.vector3Length(x - tx, y - ty, z - tz)
end

function DeliveryActivatable:run()
    local isOn = not self.placeable.yardDelivery.isOn
    self.placeable:setYardDelivery(isOn)
    g_currentMission:addIngameNotification(FSBaseMission.INGAME_NOTIFICATION_OK, isOn and "New orders come here from now on" or "New orders go to the shop again")
end

YardDeliveryEvent = {}
local YardDeliveryEvent_mt = Class(YardDeliveryEvent, Event)
InitEventClass(YardDeliveryEvent, "YardDeliveryEvent")

function YardDeliveryEvent.emptyNew()
    return Event.new(YardDeliveryEvent_mt)
end

function YardDeliveryEvent.new(placeable, isOn)
    local self = YardDeliveryEvent.emptyNew()
    self.placeable, self.isOn = placeable, isOn
    return self
end

function YardDeliveryEvent:writeStream(streamId, connection)
    NetworkUtil.writeNodeObject(streamId, self.placeable)
    streamWriteBool(streamId, self.isOn)
end

function YardDeliveryEvent:readStream(streamId, connection)
    self.placeable = NetworkUtil.readNodeObject(streamId)
    self.isOn = streamReadBool(streamId)
    self:run(connection)
end

function YardDeliveryEvent:run(connection)
    local placeable = self.placeable
    if placeable == nil or placeable.setYardDelivery == nil then
        return
    end
    if not connection:getIsServer() then
        local player = g_currentMission.playerSystem:getPlayerByConnection(connection)
        if player == nil or player.farmId ~= placeable:getOwnerFarmId() then
            return
        end
        g_server:broadcastEvent(YardDeliveryEvent.new(placeable, self.isOn), false, connection, placeable)
    end
    placeable:setYardDelivery(self.isOn, true)
end

-- ---------- a purchase ----------

local function getPlaces(placeable)
    local delivery = placeable.yardDelivery
    local place = { yOffset = 1, maxWidth = math.huge, maxLength = math.huge, maxHeight = math.huge, width = delivery.width }
    place.startX, place.startY, place.startZ = getWorldTranslation(delivery.place)
    place.rotX, place.rotY, place.rotZ = getWorldRotation(delivery.place)
    place.dirX, place.dirY, place.dirZ = localDirectionToWorld(delivery.place, 1, 0, 0)
    place.dirPerpX, place.dirPerpY, place.dirPerpZ = localDirectionToWorld(delivery.place, 0, 0, 1)
    return { place }
end

-- The same size and the same search as the game's own delivery at the shop.
local function hasRoom(data, places)
    local rotation = data.storeItem.rotation or 0
    if data.storeItem.spawnRotationOffset ~= nil then
        rotation = rotation + data.storeItem.spawnRotationOffset[2]
    end
    local size = StoreItemUtil.getSizeValues(data.storeItem.xmlFilename, "vehicle", rotation, data.configurations)
    size.width = math.max(size.width, VehicleLoadingData.MIN_SPAWN_PLACE_WIDTH) + VehicleLoadingData.SPAWN_WIDTH_OFFSET
    size.length = math.max(size.length, VehicleLoadingData.MIN_SPAWN_PLACE_LENGTH)
    size.height = math.max(size.height, VehicleLoadingData.MIN_SPAWN_PLACE_HEIGHT)
    return PlacementUtil.getPlace(places, size, {}, true, true, false, true) ~= nil
end

function PlaceableYardDelivery.getBuilding(farmId, kind)
    for placeable in pairs(PlaceableYardDelivery.buildings) do
        local delivery = placeable.yardDelivery
        if delivery.isOn and PlaceableYardDelivery.getTakes(placeable, kind) and delivery.place ~= nil and placeable:getOwnerFarmId() == farmId then
            return placeable
        end
    end
    return nil
end

-- Whether an order is a machine, or pallets, bags, cans and the like, from the type in its file.
function PlaceableYardDelivery.getKind(filename)
    local xmlFile = XMLFile.load("yardDeliveryOrder", filename, nil)
    if xmlFile == nil then
        return "machines"
    end
    local kind = string.lower(xmlFile:getString("vehicle#type") or "")
    local several = xmlFile:hasProperty("vehicle.multipleItemPurchase")
    xmlFile:delete()
    if several then
        return "pallets"
    end
    for _, word in ipairs(PlaceableYardDelivery.SMALL) do
        if string.find(kind, word, 1, true) ~= nil and string.find(kind, "fork", 1, true) == nil then
            return "pallets"
        end
    end
    return "machines"
end

function PlaceableYardDelivery.buy(data, superFunc, storePlaces, usedStorePlaces, ...)
    if g_server ~= nil and data.storeItem ~= nil then
        local building = PlaceableYardDelivery.getBuilding(data.ownerFarmId, PlaceableYardDelivery.getKind(data.storeItem.xmlFilename))
        if building ~= nil then
            local places = getPlaces(building)
            if hasRoom(data, places) then
                local price = data.price or 0
                if price == 0 and not data.isFreeOfCharge then
                    price = g_currentMission.economyManager:getBuyPrice(data.storeItem, data.configurations, data.saleItem) or 0
                end
                local fee = data.isFreeOfCharge and 0 or math.floor(price * PlaceableYardDelivery.FEE + 0.5)
                if fee > 0 then
                    g_currentMission:addMoney(-fee, data.ownerFarmId, MoneyType.SHOP_VEHICLE_BUY, true, true)
                end
                return superFunc(data, places, {}, ...)
            end
            if g_currentMission:getFarmId() == data.ownerFarmId then
                g_currentMission:addIngameNotification(FSBaseMission.INGAME_NOTIFICATION_INFO, "No room in front of the building, so your order is at the shop")
            end
        end
    end
    return superFunc(data, storePlaces, usedStorePlaces, ...)
end

BuyVehicleData.buy = Utils.overwrittenFunction(BuyVehicleData.buy, PlaceableYardDelivery.buy)
