"""Yard 0.3.3.0, on a copy of 0.3.2.0, before farmhouse.py and headoffice.py. Argument: that folder."""
import sys; p = sys.argv[1] + "/scripts/PlaceableYardFurnished.lua"; s = open(p, encoding="utf-8").read()
def one(s, a, b): assert s.count(a) == 1, (s.count(a), a); return s.replace(a, b)
s = one(s, '    schema:register(XMLValueType.STRING, key .. "#filename"', '    schema:register(XMLValueType.INT, basePath .. ".yardFurniture#storeys", "Floors with furniture, 1 if it is not given")\n    schema:register(XMLValueType.STRING, key .. "#filename"')
s = one(s, "    self.yardFurniture = pieces\n", '    self.yardStoreys = self.xmlFile:getValue("placeable.yardFurniture#storeys") or 1\n    self.yardFurniture = pieces\n')
s = one(s, "PlaceableYardFurnished.TRIES = 150\n", "PlaceableYardFurnished.TRIES = 150\nPlaceableYardFurnished.FLOOR = 1.5  -- m, a player further above or below is on another floor\n")
s = one(s, "-- The pieces arrive after the building,", '''-- The TV, the cooker and the fire measure how far the player is on the plan. In a house with
-- two floors their prompts would come through the ceiling, and push away those of the doors.
function PlaceableYardFurnished.keepToFloor(placeable)
    for _, name in ipairs({ "officeTv", "officeBrew", "officeFire" }) do
        local switch = placeable[name] ~= nil and placeable[name].switch or nil
        if switch ~= nil and switch.getPlayerDistance ~= nil and not switch.yardKeepsToFloor then
            local getPlayerDistance = switch.getPlayerDistance
            switch.yardKeepsToFloor = true
            switch.getPlayerDistance = function(self)
                local player = g_localPlayer
                if player ~= nil and player.rootNode ~= nil and placeable.rootNode ~= nil then
                    local _, py = getWorldTranslation(player.rootNode)
                    local _, y = getWorldTranslation(placeable.rootNode)
                    if math.abs(py - y) > PlaceableYardFurnished.FLOOR then
                        return math.huge
                    end
                end
                return getPlayerDistance(self)
            end
        end
    end
end

-- The pieces arrive after the building,''')
s = one(s, "missing = missing or (piece.forShow and not done[piece])", "missing = missing or ((piece.forShow or building.yardStoreys == 2) and not done[piece])")
s = one(s, "if piece.forShow and not done[piece] then", "if (piece.forShow or building.yardStoreys == 2) and not done[piece] then")
s = one(s, "                    PlaceableYardFurnished.makeForShow(placeable)\n", "                    if piece.forShow then\n                        PlaceableYardFurnished.makeForShow(placeable)\n                    end\n                    if building.yardStoreys == 2 then\n                        PlaceableYardFurnished.keepToFloor(placeable)\n                    end\n")
s = s.replace("PlaceableYardFurnished.findPiece(place, farmId, {})", "PlaceableYardFurnished.findPiece(place, farmId)").replace("findPiece(piece, farmId, taken)", "findPiece(piece, farmId)").replace("if taken[placeable] == nil and placeable.rootNode", "if placeable.rootNode")
open(p, "w", encoding="utf-8", newline="\n").write(s)
