"""An office in a saved game: its sofa and table must go upstairs once, be saved there, and leave with the office; moved or sold ones stay as they are. Arguments: Yard folder, test_yard_furnished.py."""
import sys, re
src = open(sys.argv[2]).read(); exec(src[:src.index('for key in ("headOffice"')]); exec(src[src.index("SAVE ="):src.index('for key in ("headOffice", "stoneFarmhouse", "chillOut")')])
MOVED = re.findall(r'<moved filename="(.*?)" from="(.*?)" to="(.*?)" turn="(.*?)"', open(MOD + "/xml/headOffice.xml").read()); assert len(MOVED) == 2
def go(before="", broken=()):
    L, e = game("headOffice", .7, broken=()); g = L.globals(); old = [tuple(x) for x in e]; n = len(e) // 2
    items = [(i.getAttribute("filename"), i.getAttribute("translation"), float(i.getAttribute("turn"))) for i in md.parse(MOD + "/xml/headOffice.xml").getElementsByTagName("earlier")[0].getElementsByTagName("item")]
    L.execute(SAVE); g.ITEMS = L.table_from([L.table_from(dict(filename=a, translation=b, turn=c)) for a, b, c in items]); g.MOVED = L.table_from([L.table_from({"filename": a, "from": b, "to": c, "turn": float(d)}) for a, b, c, d in MOVED])
    L.execute('''timers={} for i=#placeables,1,-1 do if placeables[i]~=office then table.remove(placeables,i) end end
      office.xmlFile.iterate=function(_,k,f) local T=k:find("moved") and MOVED or ITEMS for i=1,#T do f(i,k.."("..(i-1)..")") end end
      office.xmlFile.getValue=function(_,k) local i,a=k:match("%((%d+)%)#(%a+)$") if i==nil then return 2 end return (k:find("moved") and MOVED or ITEMS)[i+1][a] end
      office.ev.onLoad(office) office.ev.onFinalizePlacement(office) run() file=newfile() PlaceableYardFurnished.saveToXMLFile(office,file,"k")
      function reload(f) office.ev.onDelete(office) office.isLoadedFromSavegame=true office.yardForShow=nil office.yardSavedPlaces=nil office.ev.onLoad(office) PlaceableYardFurnished.loadFromXMLFile(office,f,"k") office.ev.onFinalizePlacement(office) run() end ''')
    first = places(g.placeables); assert len(first) == len(items); L.execute(before); g.BROKEN = L.table_from({b: True for b in broken}); mid = places(g.placeables); L.execute("loads=0 reload(file) local c=newfile() PlaceableYardFurnished.saveToXMLFile(office,c,'k') file=c"); return L, g, mid
UP = lambda P: [p for p in P if p[2] > 52]
L, g, a = go(); b = places(g.placeables); assert len(a) == len(b) and len(UP(b)) == 2 and not UP(a) and g.loads == 2, (len(a), len(b), g.loads)
L.execute("loads=0 reload(file)"); assert places(g.placeables) == b and g.loads == 0      # only once
L.execute("office.ev.onSell(office) office.ev.onDelete(office) run()"); assert not places(g.placeables)
L, g, a = go('for _,p in ipairs(placeables) do if p.configFileName=="furn/xml/sofaThree.xml" then p.rootNode[1]=p.rootNode[1]+2 end end'); b = places(g.placeables); assert len(UP(b)) == 1 and len(a) == len(b)      # the player had moved the sofa
L, g, a = go(broken=("furn/xml/sofaThree.xml",)); b = places(g.placeables); assert len(a) == len(b) and len(UP(b)) == 1      # a sofa that cannot be loaded: the old one stays
print("moves ok")
