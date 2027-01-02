"""The lookout's share of the settings: the sofa and table go upstairs, in new offices and in those of a saved game. Argument: the Yard folder (changed in place)."""
import sys
Y = sys.argv[1]; p = Y + "/xml/headOffice.xml"; s = open(p, encoding="utf-8").read(); head, tail = s.split("<earlier>")
def one(a, b):
    global head; assert head.count(a) == 1, a; head = head.replace(a, b)
MOVES = [("sofaThree", "-5.42 0.01 3.55", 90, "-2.5 3.22 6.25", 0), ("coffeeTable", "-4.1 0.01 3.55", 90, "-2.5 3.22 7.58", 0)]
one("    <yardFurniture>", '    <yardFurniture storeys="2">'); last = ""
for n, a, t, b, u in MOVES: last = f'        <item filename="xml/{n}.xml" translation="{b}" turn="{u}"/>\n'; one(f'        <item filename="xml/{n}.xml" translation="{a}" turn="{t}"/>\n', last)
one(last, last + "".join(f'        <item filename="xml/plant.xml" translation="{q}" turn="0"/>\n' for q in ("-0.62 3.22 7.5", "-0.45 3.22 5.15")))
tail = tail.replace("        </earlier>\n", "        </earlier>\n        <!-- the spiral staircase stands where these stood: in a saved game they move upstairs, if they still stand there -->\n" + "".join(f'        <moved filename="xml/{n}.xml" from="{a}" to="{b}" turn="{u}"/>\n' for n, a, t, b, u in MOVES), 1)
open(p, "w", encoding="utf-8", newline="\n").write(head + "<earlier>" + tail)
p = Y + "/scripts/PlaceableYardFurnished.lua"; s = open(p, encoding="utf-8", newline="").read(); assert "\r" not in s
def r(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
r('''        schema:register(XMLValueType.BOOL, key .. "#forShow", "A wardrobe that is only for show: no prompt and no marker")
    end
''', '''        schema:register(XMLValueType.BOOL, key .. "#forShow", "A wardrobe that is only for show: no prompt and no marker")
    end
    -- "moved" is a piece whose old place is needed for something else now
    local moved = basePath .. ".yardFurniture.moved(?)"
    schema:register(XMLValueType.STRING, moved .. "#filename", "XML file of the piece, in the Furniture mod")
    schema:register(XMLValueType.STRING, moved .. "#from", "x y z where it stood until now")
    schema:register(XMLValueType.STRING, moved .. "#to", "x y z where it stands now")
    schema:register(XMLValueType.FLOAT, moved .. "#turn", "Turn in degrees at its new place")
''')
r('''    self.yardStoreys = self.xml''', '''    self.yardMoves = {}
    self.xmlFile:iterate("placeable.yardFurniture.moved", function(_, key)
        table.insert(self.yardMoves, {
            name = self.xmlFile:getValue(key .. "#filename"),
            from = self.xmlFile:getValue(key .. "#from"),
            to = self.xmlFile:getValue(key .. "#to"),
            degrees = self.xmlFile:getValue(key .. "#turn") or 0
        })
    end)
    self.yardStoreys = self.xml''')
r('''    PlaceableYardFurnished.watchForShow(self, PlaceableYardFurnished.TRIES)
    if not''', '''    PlaceableYardFurnished.watchForShow(self, PlaceableYardFurnished.TRIES)
    if self.isServer and self.isLoadedFromSavegame then
        PlaceableYardFurnished.movePieces(self, PlaceableYardFurnished.TRIES)
    end
    if not''')
r('''-- Where each piece belongs in the world.
''', '''-- In a saved game a piece may still stand where this version has something else, such as stairs.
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
''')
open(p, "w", encoding="utf-8", newline="").write(s)
