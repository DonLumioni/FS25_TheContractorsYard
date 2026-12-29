-- Names the light switches of a building, and tells the game where its door and light
-- switch are when the model does not (the game offers whichever is nearest).
PlaceableYardPrompts = {}

function PlaceableYardPrompts.prerequisitesPresent(specializations)
    return true
end

function PlaceableYardPrompts.registerXMLPaths(schema, basePath)
    schema:register(XMLValueType.STRING, basePath .. ".yardPrompts#lights", "Names of the light groups, in order, with | between them")
    schema:register(XMLValueType.STRING, basePath .. ".yardPrompts#door", "x y z of the only door, from the middle of the building")
    schema:register(XMLValueType.STRING, basePath .. ".yardPrompts#switch", "x y z of the only light switch, from the middle of the building")
end

function PlaceableYardPrompts.registerEventListeners(placeableType)
    SpecializationUtil.registerEventListener(placeableType, "onLoad", PlaceableYardPrompts)
end

local function measureFrom(placeable, activatable, text)
    local x, y, z = string.match(text or "", "^(%S+) (%S+) (%S+)$")
    x, y, z = tonumber(x), tonumber(y), tonumber(z)
    if activatable == nil or x == nil or y == nil or z == nil then
        return
    end
    activatable.getDistance = function(_, px, py, pz)
        local wx, wy, wz = localToWorld(placeable.rootNode, x, y, z)
        return MathUtil.vector3Length(px - wx, py - wy, pz - wz)
    end
end

function PlaceableYardPrompts:onLoad(savegame)
    local lights = self.spec_lights
    if lights ~= nil and lights.groups ~= nil then
        local index = 0
        for name in string.gmatch(self.xmlFile:getValue("placeable.yardPrompts#lights") or "", "[^|]+") do
            index = index + 1
            if lights.groups[index] ~= nil then
                lights.groups[index].name = name
            end
        end
        measureFrom(self, lights.activatable, self.xmlFile:getValue("placeable.yardPrompts#switch"))
    end
    local doors = self.spec_animatedObjects
    if doors ~= nil and doors.animatedObjects ~= nil and doors.animatedObjects[1] ~= nil then
        measureFrom(self, doors.animatedObjects[1].activatable, self.xmlFile:getValue("placeable.yardPrompts#door"))
    end
end
