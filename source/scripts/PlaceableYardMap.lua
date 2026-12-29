-- Shows a building of this mod on the map, with this mod's own picture. The game only
-- marks places where something can be delivered, bought or picked up, so a building that
-- is just a building would not be seen there.
PlaceableYardMap = {}
PlaceableYardMap.WIDTH = 32   -- on a screen of 1920 x 1080
PlaceableYardMap.HEIGHT = 36
PlaceableYardMap.PICTURE = Utils.getFilename("images/mapBuilding.dds", g_currentModDirectory)

YardMapHotspot = {}
local YardMapHotspot_mt = Class(YardMapHotspot, MapHotspot)

function YardMapHotspot.new(x, z, name)
    local self = MapHotspot.new(YardMapHotspot_mt)
    self.yardX, self.yardZ, self.yardName = x, z, name
    self.width, self.height = getNormalizedScreenValues(PlaceableYardMap.WIDTH, PlaceableYardMap.HEIGHT)
    self.icon = Overlay.new(PlaceableYardMap.PICTURE, 0, 0, self.width, self.height)
    self:setColor(1, 1, 1)
    return self
end

function YardMapHotspot:getCategory()
    return MapHotspot.CATEGORY_OTHER
end

function YardMapHotspot:getWorldPosition()
    return self.yardX, self.yardZ
end

function YardMapHotspot:getName()
    return self.yardName
end

function YardMapHotspot:hasMouseOverlap(x, y)
    return false
end

function PlaceableYardMap.prerequisitesPresent(specializations)
    return true
end

function PlaceableYardMap.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onPostFinalizePlacement", PlaceableYardMap)
    SpecializationUtil.registerEventListener(placeableType, "onOwnerChanged", PlaceableYardMap)
    SpecializationUtil.registerEventListener(placeableType, "onDelete", PlaceableYardMap)
end

-- Only once it stands, so not while the player is still choosing the place.
function PlaceableYardMap:onPostFinalizePlacement()
    if g_dedicatedServer ~= nil or self.yardMapHotspot ~= nil or g_currentMission.addMapHotspot == nil then
        return
    end
    local x, _, z = getWorldTranslation(self.rootNode)
    self.yardMapHotspot = YardMapHotspot.new(x, z, self:getName())
    self.yardMapHotspot:setOwnerFarmId(self:getOwnerFarmId())
    g_currentMission:addMapHotspot(self.yardMapHotspot)
end

function PlaceableYardMap:onOwnerChanged()
    if self.yardMapHotspot ~= nil then
        self.yardMapHotspot:setOwnerFarmId(self:getOwnerFarmId())
    end
end

function PlaceableYardMap:onDelete()
    if self.yardMapHotspot ~= nil then
        g_currentMission:removeMapHotspot(self.yardMapHotspot)
        self.yardMapHotspot:delete()
        self.yardMapHotspot = nil
    end
end
