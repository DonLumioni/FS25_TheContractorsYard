"""Yard 0.3.2.0, on a copy of 0.3.1.0, before farmhouse.py and headoffice.py. Argument: that folder."""
import re, shutil, sys, os; Y = sys.argv[1] + "/"; HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
from PIL import Image, ImageDraw
rd = lambda p: open(Y + p, encoding="utf-8").read(); wr = lambda p, s: open(Y + p, "w", encoding="utf-8", newline="\n").write(s)
def one(s, a, b): assert s.count(a) == 1, (s.count(a), a); return s.replace(a, b)
for n in ("Map", "Prompts"): shutil.copyfile(f"{HERE}PlaceableYard{n}.lua", f"{Y}scripts/PlaceableYard{n}.lua")
HOLD = "officeBuilding officeMedium officeSmall shedOfficeSmall shedOfficeLarge shedBootRoom openOfficeMedium openOfficeLarge openChill".split()
for k in HOLD: wr(f"xml/{k}.xml", one(rd(f"xml/{k}.xml"), "<showInStore>true<", "<showInStore>false<"))      # on hold, but one already placed stays in its save
wr("xml/chillOut.xml", one(rd("xml/chillOut.xml"), "    <yardLogo ", '    <yardPrompts lights="chill-out" door="0 1 4" switch="1.6 1 3.85"/>\n    <yardLogo '))
m = rd("modDesc.xml")
m = one(m, "    </placeableSpecializations>", "".join(f'        <specialization name="yard{n}" className="PlaceableYard{n}" filename="scripts/PlaceableYard{n}.lua"/>\n' for n in ("Map", "Prompts")) + "    </placeableSpecializations>")
m = one(m, '<specialization name="yardAward"/></type>', '<specialization name="yardAward"/><specialization name="yardMap"/></type>'); m = one(m, '<specialization name="yardFurnished"/></type>', '<specialization name="yardFurnished"/><specialization name="yardMap"/><specialization name="yardPrompts"/></type>')
m = re.sub(r"Buildings for a contractor's yard: .*? Needs", "Buildings for a contractor's yard: a modern head office, a stone farmhouse office and a chill-out building. Needs", m); wr("modDesc.xml", m)
s = rd("scripts/PlaceableYardFurnished.lua")
s = one(s, '    schema:register(XMLValueType.FLOAT, key .. "#turn", "Turn in degrees")\n', '    schema:register(XMLValueType.FLOAT, key .. "#turn", "Turn in degrees")\n    schema:register(XMLValueType.BOOL, key .. "#forShow", "A wardrobe that is only for show: no prompt and no marker")\n')
s = one(s, 'turn = math.rad(self.xmlFile:getValue(key .. "#turn") or 0) })', 'turn = math.rad(self.xmlFile:getValue(key .. "#turn") or 0), forShow = self.xmlFile:getValue(key .. "#forShow") })')
s = one(s, "turn = MathUtil.getYRotationFromDirection(dx, dz) })", "turn = MathUtil.getYRotationFromDirection(dx, dz), forShow = piece.forShow })")
s = one(s, "function PlaceableYardFurnished:onFinalizePlacement()\n", "function PlaceableYardFurnished:onFinalizePlacement()\n    PlaceableYardFurnished.watchForShow(self, PlaceableYardFurnished.TRIES)\n")
s = one(s, "PlaceableYardFurnished.FURNISHED = 1", "PlaceableYardFurnished.WAIT = 2000  -- ms between two looks for the pieces that are only for show\nPlaceableYardFurnished.TRIES = 150\nPlaceableYardFurnished.FURNISHED = 1")
s = one(s, "-- Where each piece belongs in the world.\n", '''-- The piece of this list that still stands where it came, or nil.
function PlaceableYardFurnished.findPiece(piece, farmId, taken)
    local reach = PlaceableYardFurnished.REACH
    for _, placeable in ipairs(g_currentMission.placeableSystem.placeables) do
        if taken[placeable] == nil and placeable.rootNode ~= nil and placeable.configFileName == piece.filename and placeable:getOwnerFarmId() == farmId then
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

-- The pieces arrive after the building, bought or from a savegame, on every player's
-- computer, so look a few times until all are found.
function PlaceableYardFurnished.watchForShow(building, tries)
    local done = building.yardForShow or {}
    building.yardForShow = done
    local missing = false
    for _, piece in ipairs(building.yardFurniture or {}) do
        missing = missing or (piece.forShow and not done[piece])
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
            if piece.forShow and not done[piece] then
                local placeable = PlaceableYardFurnished.findPiece(place, farmId, {})
                if placeable ~= nil then
                    PlaceableYardFurnished.makeForShow(placeable)
                    done[piece] = true
                end
            end
        end
        PlaceableYardFurnished.watchForShow(building, tries - 1)
    end)
end

-- Where each piece belongs in the world.
''')
wr("scripts/PlaceableYardFurnished.lua", s)
# the picture on the map: a green tile with an office building
S = 8; im = Image.new("RGBA", (128 * S, 144 * S), (22, 60, 40, 0)); d = ImageDraw.Draw(im); q = lambda *p: [v * S for v in p]
def tile(g, c): d.rounded_rectangle(q(4 + g, 4 + g, 124 - g, 126 - g), (20 - g) * S, fill=c); d.polygon(q(40 + g, 124 - g, 88 - g, 124 - g, 64, 139 - g), fill=c)
tile(0, (20, 40, 30, 255)); tile(5, (38, 128, 72, 255)); w = (255, 255, 255, 255)
d.line(q(24, 52, 64, 26, 104, 52), fill=w, width=6 * S, joint="curve"); d.line(q(30, 50, 30, 102, 98, 102, 98, 50), fill=w, width=6 * S, joint="curve")
for x in (40, 76): d.rectangle(q(x, 58, x + 12, 70), fill=w)
d.rectangle(q(56, 74, 72, 102), fill=w); d.ellipse(q(60, 116, 68, 124), fill=w)
im = im.resize((128, 144), Image.LANCZOS); im.save(HERE + "mapBuilding.png"); im.resize((128, 128), Image.LANCZOS).save(Y + "images/mapBuilding.dds", pixel_format="DXT5")
