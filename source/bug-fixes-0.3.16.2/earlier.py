# earlier.py <unpacked public Yard 0.3.5.0> <unpacked Yard 0.3.16.1, changed in place>
import sys,re
old,new=sys.argv[1:3]
def edit(p,pairs):
    s=open(p,newline='').read()
    for a,b in pairs:
        assert s.count(a)==1,(p,a,s.count(a)); s=s.replace(a,b)
    open(p,'w',newline='').write(s)
for b in 'headOffice','stoneFarmhouse':
    items=re.findall(r'<item filename=.*?/>',re.search(r'<yardFurniture[ >].*?</yardFurniture>',open(f'{old}/xml/{b}.xml').read(),re.S)[0])
    assert len(items)>20
    block='        <!-- how it came until 0.3.14: saves from before 0.3.6 do not say, and selling needs it -->\n        <earlier>\n'+''.join('            '+i+'\n' for i in items)+'        </earlier>\n    </yardFurniture>'
    edit(f'{new}/xml/{b}.xml',[('    </yardFurniture>',block)])
edit(f'{new}/scripts/PlaceableYardFurnished.lua',[
('''    local key = basePath .. ".yardFurniture.item(?)"
    schema:register(XMLValueType.INT, basePath .. ".yardFurniture#storeys", "Floors with furniture, 1 if it is not given")
    schema:register(XMLValueType.STRING, key .. "#filename", "XML file of the piece, in the Furniture mod")
    schema:register(XMLValueType.STRING, key .. "#translation", "x y z in metres, from the middle of the office")
    schema:register(XMLValueType.FLOAT, key .. "#turn", "Turn in degrees")
    schema:register(XMLValueType.BOOL, key .. "#forShow", "A wardrobe that is only for show: no prompt and no marker")
''','''    schema:register(XMLValueType.INT, basePath .. ".yardFurniture#storeys", "Floors with furniture, 1 if it is not given")
    -- "earlier" is how the building was furnished before, for saves that have no list of their own
    for _, key in ipairs({ basePath .. ".yardFurniture.item(?)", basePath .. ".yardFurniture.earlier.item(?)" }) do
        schema:register(XMLValueType.STRING, key .. "#filename", "XML file of the piece, in the Furniture mod")
        schema:register(XMLValueType.STRING, key .. "#translation", "x y z in metres, from the middle of the office")
        schema:register(XMLValueType.FLOAT, key .. "#turn", "Turn in degrees")
        schema:register(XMLValueType.BOOL, key .. "#forShow", "A wardrobe that is only for show: no prompt and no marker")
    end
'''),
('-- A savegame from before this list was kept has none, then the list in the building\'s XML counts.',
 '-- A savegame from before this list was kept has none. Then the building\'s earlier furniture counts,\n-- or the list in its XML when it always came the same way.'),
('''    if #places == 0 then
        return
    end
    self.yardSavedPlaces''','''    if #places == 0 then
        places = self.yardEarlierPlaces or places
    end
    if #places == 0 then
        return
    end
    self.yardSavedPlaces'''),
('''    local places = {}
    self.xmlFile:iterate("placeable.yardFurniture.item", function(_, key)
        table.insert(places, {
            name = self.xmlFile:getValue(key .. "#filename"),
            translation = self.xmlFile:getValue(key .. "#translation"),
            degrees = self.xmlFile:getValue(key .. "#turn") or 0,
            forShow = self.xmlFile:getValue(key .. "#forShow")
        })
    end)
''','''    local function getPlaces(path)
        local places = {}
        self.xmlFile:iterate(path, function(_, key)
            table.insert(places, {
                name = self.xmlFile:getValue(key .. "#filename"),
                translation = self.xmlFile:getValue(key .. "#translation"),
                degrees = self.xmlFile:getValue(key .. "#turn") or 0,
                forShow = self.xmlFile:getValue(key .. "#forShow")
            })
        end)
        return places
    end
    local places = getPlaces("placeable.yardFurniture.item")
    self.yardEarlierPlaces = getPlaces("placeable.yardFurniture.earlier.item")
'''),
])
edit(f'{new}/modDesc.xml',[('<version>0.3.16.1</version>','<version>0.3.16.2</version>')])
