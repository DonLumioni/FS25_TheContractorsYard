"""Yard 0.3.4.0, on a copy of 0.3.3.0, before farmhouse.py. Argument: that folder."""
import sys; p = sys.argv[1] + "/scripts/PlaceableYardFurnished.lua"; s = open(p, encoding="utf-8").read()
def one(s, a, b): assert s.count(a) == 1, (s.count(a), a); return s.replace(a, b)
s = one(s, "function PlaceableYardFurnished.keepToFloor(placeable)\n", "function PlaceableYardFurnished.keepToFloor(placeable)\n    placeable.yardKeepsToFloor = true\n    PlaceableYardFurnished.keepStaffToFloor()\n")
s = one(s, "-- The TV, the cooker and the fire measure", '''-- Is the local player on another floor than this piece of a house with two floors?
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

-- The TV, the cooker and the fire measure''')
a = s.index("                local player = g_localPlayer\n                if player ~= nil and player.rootNode ~= nil and placeable.rootNode"); b = s.index("                return getPlayerDistance(self)", a)
s = s[:a] + "                if PlaceableYardFurnished.isOnOtherFloor(placeable) then\n                    return math.huge\n                end\n" + s[b:]
open(p, "w", encoding="utf-8", newline="\n").write(s)
import re; q = sys.argv[1] + "/modDesc.xml"; m = open(q, encoding="utf-8").read(); open(q, "w", encoding="utf-8", newline="\n").write(re.sub(r"<version>.*?</version>", "<version>0.3.4.0</version>", m, count=1))
