-- A second spot in the workshop, beside the game's own one: the same area, but to sell machines.
PlaceableYardWorkshop = {}

function PlaceableYardWorkshop.prerequisitesPresent(specializations)
    return true
end

function PlaceableYardWorkshop.registerXMLPaths(schema, basePath)
    VehicleSellingPoint.registerXMLPaths(schema, basePath .. ".yardWorkshop.sellingPoint")
end

function PlaceableYardWorkshop.registerOverwrittenFunctions(placeableType)
    SpecializationUtil.registerOverwrittenFunction(placeableType, "setOwnerFarmId", PlaceableYardWorkshop.setOwnerFarmId)
end

function PlaceableYardWorkshop.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableYardWorkshop)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableYardWorkshop)
end

function PlaceableYardWorkshop:onLoad(savegame)
    local point = VehicleSellingPoint.new()
    point:load(self.components, self.xmlFile, "placeable.yardWorkshop.sellingPoint", self.i3dMappings)
    point:setOwnerFarmId(self:getOwnerFarmId())
    point.owningPlaceable = self
    point.activatable.activateText = "Sell machines"
    self.yardSalesPoint = point
end

function PlaceableYardWorkshop:onDelete()
    if self.yardSalesPoint ~= nil then
        self.yardSalesPoint:delete()
        self.yardSalesPoint = nil
    end
end

function PlaceableYardWorkshop:setOwnerFarmId(superFunc, ownerFarmId, noEventSend)
    superFunc(self, ownerFarmId, noEventSend)
    if self.yardSalesPoint ~= nil then
        self.yardSalesPoint:setOwnerFarmId(ownerFarmId)
    end
end
