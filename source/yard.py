"""Builds The Contractors Yard from the finished Furniture (Office) folder. Arguments: that folder, designs.py's folder, the new folder.
The models are already converted, so they are copied as they are. Names inside the mod start with yard instead of
office, because two mods may not both add a customise choice called officeWalls."""
import os, re, shutil, sys
SRC, DESIGNS_AT, OUT = sys.argv[1:4]; sys.path.insert(0, DESIGNS_AT); from designs import DESIGNS
VERSION = "0.1.0.0"
# name in the shop, text, for each building
SHOP = {
    "officeBuilding": ("Large office", "An empty office, 14 x 10 m, with a boardroom, a staff room and your company name over the door."),
    "officeMedium": ("Medium office", "An office, 12 x 8 m, with a boardroom, a staff kitchen, a toilet and your company name over the door."),
    "officeSmall": ("Small office", "An office, 8 x 6 m, with a toilet and your company name over the door."),
    "chillOut": ("Chill-out building", "A building for the breaks, 11 x 8 m, with room for a pool table and sofas, and a pipe through the roof for a log burner."),
    "shedOfficeSmall": ("Small office for inside a shed", "An office, 5 x 3.6 m, to stand inside a workshop or a large shed."),
    "shedOfficeLarge": ("Large office for inside a shed", "An office, 8 x 4.6 m, to stand inside a workshop or a large shed, with a staff room behind glass."),
    "shedBootRoom": ("Boot room for inside a shed", "A boot room, 5 x 3.6 m, to stand inside a workshop or a large shed."),
    "openOfficeMedium": ("Medium open-plan office", "An open-plan office with low glass sides and no roof, 8 x 5 m, to stand inside a workshop or a large shed."),
    "openOfficeLarge": ("Large open-plan office", "An open-plan office with low glass sides and no roof, 12 x 6 m, to stand inside a workshop or a large shed."),
    "openChill": ("Open chill-out area for inside a shed", "A break area with low glass sides and no roof, 10 x 6 m, to stand inside a workshop or a large shed."),
}
rd = lambda p: open(f"{SRC}/{p}", encoding="utf-8").read()
def put(p, t): os.makedirs(os.path.dirname(f"{OUT}/{p}"), exist_ok=True); open(f"{OUT}/{p}", "w", encoding="utf-8", newline="\n").write(t)
def copy(p, q=None): os.makedirs(os.path.dirname(f"{OUT}/{q or p}") or OUT, exist_ok=True); shutil.copyfile(f"{SRC}/{p}", f"{OUT}/{q or p}")
def ours(t):
    for a, b in (("PlaceableOffice", "PlaceableYard"), ("TheContractorOffice:", "TheContractorsYard:"), ("The Contractor Office:", "The Contractors Yard:")): t = t.replace(a, b)
    return re.sub(r"\b(office)(Colour|Logo|Award|Furnished|Furniture|Walls)", lambda m: "yard" + m[2], t)
def one(t, a, b): assert t.count(a) == 1, (t.count(a), a); return t.replace(a, b)
def model(name):
    copy(f"i3d/{name}.i3d"); copy(f"i3d/{name}.i3d.shapes")
    for q in re.findall(r'filename="\.\./([^"]+)"', open(f"{SRC}/i3d/{name}.i3d", encoding="latin-1").read()): copy(q)

shutil.rmtree(OUT, ignore_errors=True)
price = lambda k: int(re.search(r"<price>(\d+)", rd(f"xml/{k}.xml"))[1])
for key, (name, says) in SHOP.items():
    t = rd(f"xml/{key}.xml"); pieces = re.findall(r'<item filename="xml/(\w+)\.xml"', t); empty = DESIGNS[key]["price"]; inside = price(key) - empty
    assert 0 <= inside - sum(map(price, pieces)) < 500, key   # the furnished price was rounded up to 500
    if pieces: says += " Customise: with its furniture, if you also have The Contractors Furniture, or empty."
    if "officeWallsConfigurations" in t: says += " Pick brick, larch, render or stone for the outside."
    t = re.sub(r"<name>.*?</name>", f"<name>{name}</name>", t, count=1); t = re.sub(r"<function>.*?</function>", f"<function>{says}</function>", t)
    t = re.sub(r"<price>\d+<", f"<price>{empty}<", t); t = re.sub(r"<showInStore>\w+<", "<showInStore>true<", t); t = one(t, "<tab>contractorOffice</tab>", "<tab>contractorsYard</tab>")
    t = ours(t)
    if pieces:
        t = one(t, "    </storeData>\n", "    </storeData>\n" '    <yardFurnitureConfigurations title="Furniture">\n'
                f'        <yardFurnitureConfiguration name="Furnished" price="{inside}" saveId="yardFurnished" isDefault="true"/>\n'
                '        <yardFurnitureConfiguration name="Empty" saveId="yardEmpty"/>\n    </yardFurnitureConfigurations>\n')
    put(f"xml/{key}.xml", t); model(key); copy(f"images/{key}.dds"); print(f"{name}: empty {empty}, furnished {price(key)}, {len(pieces)} pieces")
for name in ("officeOverlay", "officeLetters"): model(name)
for i in range(1, 8):
    for s in ("", "_normal"): copy(f"images/colour/officeWalls_{i}{s}.dds", f"images/colour/yardWalls_{i}{s}.dds")
copy("images/officeBuilding.dds", "icon.dds")

lua = ours(rd("scripts/PlaceableOfficeColour.lua"))
lua, n = re.subn(r"PlaceableYardColour\.KINDS = \{.*?\n[^\n]*\} \}\n", 'PlaceableYardColour.KINDS = { { name = "yardWalls", title = "Outside walls" } }\n', lua, flags=re.S); assert n == 1
put("scripts/PlaceableYardColour.lua", lua)
for n in ("Logo", "Award"): put(f"scripts/PlaceableYard{n}.lua", ours(rd(f"scripts/PlaceableOffice{n}.lua")))

lua = ours(rd("scripts/PlaceableOfficeFurnished.lua"))
lua = lua[lua.index("PlaceableYardFurnished = {}"):]
lua = ("-- A building that can be bought with furniture. The pieces come from the separate mod\n-- The Contractors Furniture. Without that mod the building\n-- works just the same, but only the choice \"Empty\" is offered.\n"
       "-- When it is bought furnished, the pieces listed in its XML are placed inside as\n-- ordinary items of the same farm. When it is sold, the pieces that still stand where\n-- they came go with it.\n" + lua)
lua = one(lua, "-- m, how far a piece may be from its place and still count as unmoved\n", """-- m, how far a piece may be from its place and still count as unmoved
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
""")
lua = one(lua, "XML file of the piece, in this mod", "XML file of the piece, in the Furniture mod")
lua = one(lua, "function PlaceableYardFurnished:onLoad(savegame)\n", """function PlaceableYardFurnished:onLoad(savegame)
    local directory = PlaceableYardFurnished.getFurnitureDirectory()
    local choice = self.configurations ~= nil and self.configurations["yardFurniture"] or nil
    if directory == nil or choice ~= PlaceableYardFurnished.FURNISHED then
        return
    end
""")
lua = one(lua, "Utils.getFilename(name, self.baseDirectory)", "Utils.getFilename(name, directory)")
lua = one(lua, "function PlaceableYardFurnished:onSell()\n    if not self.isServer then", "function PlaceableYardFurnished:onSell()\n    if not self.isServer or self.yardFurniture == nil then")
put("scripts/PlaceableYardFurnished.lua", lua)

spec = lambda n: f'        <specialization name="yard{n}" className="PlaceableYard{n}" filename="scripts/PlaceableYard{n}.lua"/>\n'
kind = lambda n, s: f'        <type name="{n}" parent="simplePlaceable" className="Placeable" filename="$dataS/scripts/placeables/Placeable.lua">' + "".join(f'<specialization name="yard{q}"/>' for q in s) + "</type>\n"
put("modDesc.xml", '<?xml version="1.0" encoding="utf-8"?>\n<modDesc descVersion="116">\n    <author>DonLumioni</author>\n    <version>' + VERSION + '</version>\n    <title><en>The Contractors Yard</en></title>\n'
    "    <description><en>Buildings for a contractor's yard: offices, a chill-out building and rooms to stand inside a shed. Needs The Contractors Furniture, so the buildings can come furnished. With The Contractor by Ozz they show your own logo and company name.</en></description>\n"
    '    <iconFilename>icon.dds</iconFilename>\n    <multiplayer supported="true"/>\n    <storeItems>\n' + "".join(f'        <storeItem xmlFilename="xml/{k}.xml"/>\n' for k in SHOP) +
    '    </storeItems>\n    <constructionCategories>\n        <tab categoryName="buildings" name="contractorsYard" title="The Contractors Yard"/>\n    </constructionCategories>\n    <placeableSpecializations>\n' +
    "".join(map(spec, ("Colour", "Logo", "Award", "Furnished"))) + "    </placeableSpecializations>\n    <placeableTypes>\n" + kind("officeBuilding", ("Colour", "Logo", "Award")) + kind("yardFurnished", ("Colour", "Logo", "Award", "Furnished")) +
    "    </placeableTypes>\n    <dependencies>\n        <dependency>FS25_TheContractorsFurniture</dependency>\n    </dependencies>\n</modDesc>\n")
