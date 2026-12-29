"""Yard 0.3.6.0, on a copy of 0.3.5.0. Argument: that folder. Each building remembers in the savegame which furniture it came with."""
import sys, re; Y = sys.argv[1]; p = Y + "/scripts/PlaceableYardFurnished.lua"; s = open(p, encoding="utf-8").read()
def one(s, a, b): assert s.count(a) == 1, (s.count(a), a); return s.replace(a, b)
s = one(s, "function PlaceableYardFurnished.registerFunctions(", '''function PlaceableYardFurnished.registerSavegameXMLPaths(schema, basePath)
    local key = basePath .. ".item(?)"
    schema:register(XMLValueType.STRING, key .. "#filename", "XML file of a piece this building came with")
    schema:register(XMLValueType.STRING, key .. "#translation", "x y z in metres, from the middle of the building")
    schema:register(XMLValueType.FLOAT, key .. "#turn", "Turn in degrees")
    schema:register(XMLValueType.BOOL, key .. "#forShow", "A wardrobe that is only for show")
end

function PlaceableYardFurnished.registerFunctions(''')
a = s.index("    local pieces = {}\n"); b = s.index("    self.yardStoreys = ", a)
s = s[:a] + '''    local places = {}
    self.xmlFile:iterate("placeable.yardFurniture.item", function(_, key)
        table.insert(places, {
            name = self.xmlFile:getValue(key .. "#filename"),
            translation = self.xmlFile:getValue(key .. "#translation"),
            degrees = self.xmlFile:getValue(key .. "#turn") or 0,
            forShow = self.xmlFile:getValue(key .. "#forShow")
        })
    end)
''' + s[b:]
s = one(s, "    self.yardFurniture = pieces\n", "    self.yardFurniture = PlaceableYardFurnished.getPieces(places, directory)\n")
s = one(s, "function PlaceableYardFurnished:onLoad(savegame)\n", '''-- The list of pieces from what a building's XML or a savegame says.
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

-- A savegame from before this list was kept has none, then the list in the building's XML counts.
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
        return
    end
    self.yardSavedPlaces = places
    local directory = PlaceableYardFurnished.getFurnitureDirectory()
    if self.yardFurniture ~= nil and directory ~= nil then
        self.yardFurniture = PlaceableYardFurnished.getPieces(places, directory)
    end
end

function PlaceableYardFurnished:onLoad(savegame)
''')
s = one(s, "    local function onLoaded(_, placeable, loadingState)\n", '''    local function onLoaded(_, placeable, loadingState)
        if self.yardFurniture == nil then -- sold before all of it had arrived
            if placeable ~= nil then
                placeable:delete()
            end
            return
        end
''')
open(p, "w", encoding="utf-8", newline="\n").write(s)
q = Y + "/modDesc.xml"; m = open(q, encoding="utf-8").read(); m, n = re.subn(r"<version>.*?</version>", "<version>0.3.6.0</version>", m, count=1); assert n; open(q, "w", encoding="utf-8", newline="\n").write(m)
